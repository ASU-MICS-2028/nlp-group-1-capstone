"""Add gender and gender_source to common/mps.csv for the 8th and 9th Parliaments (#82).

    uv run python eval/results/f-fairness/gender.py      # needs the internet (Wikipedia and Wikidata APIs)

Source: Wikidata's "sex or gender" (P21) for the MP's English Wikipedia article, reached from "List of MPs elected
in the 2020 / 2024 Ghanaian general election" by constituency. No linked article, no Wikidata item or no P21 gives
"unknown". Other parliaments stay "unknown". Checked against Wikipedia's list of the women in the 8th Parliament
(gender_check.txt). Writes gender_evidence.csv (mp_id, parliament, constituency, article, wikidata, gender).
"""

import csv
import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MPS = ROOT / "common" / "mps.csv"
WIKI = "https://en.wikipedia.org/w/api.php?"
WIKIDATA = "https://www.wikidata.org/w/api.php?"
SEX = {"Q6581072": "female", "Q6581097": "male"}
LISTS = {8: "List of MPs elected in the 2020 Ghanaian general election",
         9: "List of MPs elected in the 2024 Ghanaian general election"}
WOMEN_8 = "List of female members of the Eighth Parliament of the Fourth Republic of Ghana"
ROW = re.compile(r"^\|\s*\[\[([^\]|]+)(?:\|([^\]]+))?\]\]\s*\|\|\s*\[\[([^\]|]+)")
CACHE = Path("/tmp/f-fairness-wiki-cache")  # ponytail: plain URL cache so a dropped network resumes, not restarts


def fetch(url: str) -> dict:
    CACHE.mkdir(exist_ok=True)
    hit = CACHE / (hashlib.md5(url.encode()).hexdigest() + ".json")
    if hit.exists():
        return json.loads(hit.read_text())
    req = urllib.request.Request(url, headers={"User-Agent": "ics554-capstone-research/1.0 (student project)"})
    for wait in (5, 15, 45, 0):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                out = json.loads(r.read())
            break
        except urllib.error.URLError as e:
            if getattr(e, "code", 429) != 429 or not wait:
                raise
            time.sleep(wait)
    hit.write_text(json.dumps(out))
    time.sleep(1)
    return out


def wiki(**params) -> dict:
    return fetch(WIKI + urllib.parse.urlencode({"format": "json", **params}))


def wikitext(title: str) -> str:
    return wiki(action="parse", prop="wikitext", page=title)["parse"]["wikitext"]["*"]


def key(name: str) -> str:
    return re.sub(r"[^a-z]", "", re.sub(r"\(.*?\)", "", name).lower())


def elected(title: str) -> dict[str, str]:
    """constituency key -> the elected MP's article title."""
    out = {}
    for line in wikitext(title).splitlines():
        m = ROW.match(line)
        if m:
            out[key(m.group(2) or m.group(1))] = m.group(3).strip()
    return out


def items(titles: list[str]) -> dict[str, str]:
    """article title -> Wikidata item id (normalised titles and redirects followed)."""
    out = {}
    for i in range(0, len(titles), 50):
        d = wiki(action="query", prop="pageprops", ppprop="wikibase_item", redirects=1, titles="|".join(titles[i:i + 50]))["query"]
        to = {m["from"]: m["to"] for m in d.get("normalized", []) + d.get("redirects", [])}
        q = {p["title"]: p.get("pageprops", {}).get("wikibase_item") for p in d["pages"].values()}
        for t in titles[i:i + 50]:
            final = to.get(to.get(t, t), to.get(t, t))
            if q.get(final):
                out[t] = q[final]
    return out


def sex(ids: list[str]) -> dict[str, str]:
    """Wikidata item id -> "female", "male" or "unknown" from P21 (sex or gender)."""
    out = {}
    for i in range(0, len(ids), 50):
        d = fetch(WIKIDATA + urllib.parse.urlencode({"format": "json", "action": "wbgetentities", "props": "claims",
                                                     "ids": "|".join(ids[i:i + 50])}))
        for q, e in d["entities"].items():
            vals = {c["mainsnak"].get("datavalue", {}).get("value", {}).get("id") for c in e.get("claims", {}).get("P21", [])}
            out[q] = SEX.get(vals.pop(), "unknown") if len(vals) == 1 else "unknown"
    return out


def main():
    rows = list(csv.DictReader(open(MPS, newline="", encoding="utf-8")))
    header = list(rows[0].keys()) + [c for c in ("gender", "gender_source") if c not in rows[0]]
    for r in rows:
        r["gender"], r["gender_source"] = "unknown", ""
    evidence = []
    for parl, title in LISTS.items():
        seats = elected(title)
        mine = [r for r in rows if r["parliament"] == str(parl)]
        articles = {r["mp_id"]: seats.get(key(r["constituency"])) for r in mine}
        qids = items(sorted({a for a in articles.values() if a}))
        genders = sex(sorted(set(qids.values())))
        for r in mine:
            a = articles[r["mp_id"]]
            q = qids.get(a, "") if a else ""
            g = genders.get(q, "unknown")
            r["gender"] = g
            r["gender_source"] = f"Wikidata {q} (P21), via Wikipedia: {a}" if g != "unknown" else ""
            evidence.append({"mp_id": r["mp_id"], "parliament": parl, "constituency": r["constituency"],
                             "article": a or "", "wikidata": q, "gender": g})
    with open(MPS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, header, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with open(HERE / "gender_evidence.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(evidence[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(evidence)

    women = set()  # constituencies in Wikipedia's list of the women in the 8th Parliament
    for block in wikitext(WOMEN_8).split("|-"):
        cells = [c[1:].strip() for c in block.strip().splitlines() if c.startswith("|") and not c.startswith("|}")]
        if len(cells) >= 3 and cells[0].isdigit():
            m = re.match(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", cells[2])
            women.add(key(m.group(2) or m.group(1)) if m else key(cells[2]))
    e8 = [e for e in evidence if e["parliament"] == 8]
    listed = [e for e in e8 if key(e["constituency"]) in women]
    lines = [f"women list rows: {len(women)}; matched to an 8th-Parliament seat in mps.csv: {len(listed)}",
             f"of those, Wikidata says female {sum(e['gender'] == 'female' for e in listed)}, "
             f"male {sum(e['gender'] == 'male' for e in listed)}, unknown {sum(e['gender'] == 'unknown' for e in listed)}",
             "male on Wikidata but on the women list: " + ", ".join(e["mp_id"] for e in listed if e["gender"] == "male"),
             "female on Wikidata but not on the women list: "
             + ", ".join(e["mp_id"] for e in e8 if e["gender"] == "female" and key(e["constituency"]) not in women)]
    for p in (8, 9):
        c = [e["gender"] for e in evidence if e["parliament"] == p]
        lines.append(f"parliament {p}: " + ", ".join(f"{g} {c.count(g)}" for g in ("female", "male", "unknown")))
    (HERE / "gender_check.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
