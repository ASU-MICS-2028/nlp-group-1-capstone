"""Add gender and gender_source to common/mps.csv for the 8th and 9th Parliaments (#82, #145).

    uv run python eval/results/f-fairness/gender.py      # needs the internet (Wikipedia and Wikidata APIs)

Sources, tried in order for each MP of the 8th and 9th Parliaments:
1. Constituency table in "List of MPs elected in the 2020 / 2024 Ghanaian general election" -> English Wikipedia
   article -> Wikidata P21 (sex or gender).
2. Direct English Wikipedia title lookup on the MP's exact name, kept only when the article intro mentions "Ghana"
   so a homonym is never linked -> Wikidata P21.
3. Wikidata entity search (`wbsearchentities`) on the MP's exact name, kept only when the label matches exactly AND
   the item mentions "Ghana" in its English description or has citizenship Ghana (P27 = Q117) -> Wikidata P21.

No linked item, no Ghana confirmation, or no unique P21 gives "unknown". Earlier parliaments stay "unknown".
Checked against Wikipedia's list of the women in the 8th Parliament (gender_check.txt).
Writes gender_evidence.csv (mp_id, parliament, constituency, article, wikidata, method, gender).
"""

import csv
import hashlib
import json
import re
import tempfile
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
GHANA_QID = "Q117"
LISTS = {
    8: "List of MPs elected in the 2020 Ghanaian general election",
    9: "List of MPs elected in the 2024 Ghanaian general election",
}
WOMEN_8 = "List of female members of the Eighth Parliament of the Fourth Republic of Ghana"
WIKILINK = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")
USER_AGENT = "ics554-capstone-research/1.0 (Ashesi University student project)"
CACHE = Path(tempfile.gettempdir()) / "f-fairness-wiki-cache"


def fetch(url: str) -> dict:
    """Fetch a JSON response from Wikipedia or Wikidata, caching each URL on disk and retrying HTTP 429."""
    CACHE.mkdir(parents=True, exist_ok=True)
    hit = CACHE / (hashlib.md5(url.encode()).hexdigest() + ".json")
    if hit.exists():
        return json.loads(hit.read_text(encoding="utf-8"))
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    out = None
    for wait in (5, 15, 45, 0):
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                out = json.loads(response.read())
            break
        except urllib.error.URLError as err:
            if getattr(err, "code", 429) != 429 or not wait:
                raise
            time.sleep(wait)
    hit.write_text(json.dumps(out), encoding="utf-8")
    time.sleep(1.0)
    return out


def wiki(**params) -> dict:
    """Call the English Wikipedia Action API with JSON output."""
    return fetch(WIKI + urllib.parse.urlencode({"format": "json", **params}))


def wikidata(**params) -> dict:
    """Call the Wikidata Action API with JSON output."""
    return fetch(WIKIDATA + urllib.parse.urlencode({"format": "json", **params}))


def wikitext(title: str) -> str:
    """Return the raw MediaWiki markup for an English Wikipedia page."""
    return wiki(action="parse", prop="wikitext", page=title)["parse"]["wikitext"]["*"]


def key(name: str) -> str:
    """Normalise a constituency or person name to lowercase ASCII letters, dropping bracketed notes."""
    no_brackets = re.sub(r"\(.*?\)", "", name)
    return re.sub(r"[^a-z]", "", no_brackets.lower())


def shares_name_word(mp_name: str, article_title: str) -> bool:
    """Return True if mp_name and a Wikipedia article title share at least one name word (len >= 3).

    Prevents a by-election MP (e.g. Alidu Mahama Seidu) from inheriting their predecessor's
    Wikipedia article and Wikidata QID via a constituency-only table match.
    """
    no_brackets = re.sub(r"\(.*?\)", "", article_title)
    art_words = {w for w in re.findall(r"[a-z]+", no_brackets.lower()) if len(w) >= 3}
    mp_words = {w for w in re.findall(r"[a-z]+", mp_name.lower()) if len(w) >= 3}
    return bool(art_words & mp_words)


def elected(title: str) -> dict[str, str]:
    """Parse an election results page into {constituency_key: wikipedia_article_title}.

    Handles both single-line rows (`| seat || mp`) and multi-line rows (`| seat\\n| mp`),
    as well as footnote templates (`{{efn|...}}`) and extra text outside links.
    """
    out = {}
    for block in wikitext(title).split("|-"):
        cells = []
        for raw_line in block.splitlines():
            line = raw_line.strip()
            if not line.startswith("|") or line.startswith("|}"):
                continue
            for part in line[1:].split("||"):
                cells.append(part.strip())
        if cells and cells[0].isdigit():
            cells = cells[1:]
        if len(cells) < 2:
            continue
        seat_match = WIKILINK.search(cells[0])
        mp_match = WIKILINK.search(cells[1])
        if seat_match and mp_match:
            seat_label = seat_match.group(2) or seat_match.group(1)
            out[key(seat_label)] = mp_match.group(1).strip()
    return out


def resolve_wiki_titles(titles: list[str], require_ghana: bool = False) -> dict[str, tuple[str, str]]:
    """Map requested Wikipedia titles to (resolved_title, wikidata_qid).

    When require_ghana is True, only keeps articles whose intro extract mentions "ghana".
    """
    out = {}
    step = 20 if require_ghana else 50
    for i in range(0, len(titles), step):
        batch = titles[i:i + step]
        params = {
            "action": "query",
            "prop": "pageprops|extracts" if require_ghana else "pageprops",
            "ppprop": "wikibase_item",
            "redirects": 1,
            "titles": "|".join(batch),
        }
        if require_ghana:
            params["exintro"] = 1
            params["explaintext"] = 1
            params["exsentences"] = 3
            params["exlimit"] = "max"
        query = wiki(**params)["query"]
        redirects = {}
        for item in query.get("normalized", []):
            redirects[item["from"]] = item["to"]
        for item in query.get("redirects", []):
            redirects[item["from"]] = item["to"]
        pages = {}
        for page in query["pages"].values():
            if "missing" in page:
                continue
            qid = page.get("pageprops", {}).get("wikibase_item", "")
            intro = (page.get("extract") or "").lower()
            if qid and (not require_ghana or "ghana" in intro):
                pages[page["title"]] = qid
        for title in batch:
            step1 = redirects.get(title, title)
            final = redirects.get(step1, step1)
            if final in pages:
                out[title] = (final, pages[final])
    return out


def search_wikidata_ghana(name: str) -> str:
    """Return a Wikidata QID if an exact-label match exists for a Ghanaian person, else ''."""
    res = wikidata(action="wbsearchentities", language="en", search=name, limit=5)
    target = key(name)
    candidates = []
    for hit in res.get("search", []):
        if key(hit.get("label", "")) == target:
            candidates.append(hit["id"])
    if not candidates:
        return ""
    entities = wikidata(
        action="wbgetentities",
        props="claims|descriptions",
        languages="en",
        ids="|".join(candidates),
    )["entities"]
    verified = []
    for qid in candidates:
        entity = entities.get(qid, {})
        desc = entity.get("descriptions", {}).get("en", {}).get("value", "").lower()
        claims = entity.get("claims", {})
        citizenships = set()
        for claim in claims.get("P27", []):
            val = claim.get("mainsnak", {}).get("datavalue", {}).get("value", {}).get("id")
            if val:
                citizenships.add(val)
        if "ghana" in desc or GHANA_QID in citizenships:
            verified.append(qid)
    if len(verified) == 1:
        return verified[0]
    return ""


def fetch_sex(ids: list[str]) -> dict[str, str]:
    """Map Wikidata QIDs to 'female', 'male', or 'unknown' from claim P21 (sex or gender)."""
    out = {}
    for i in range(0, len(ids), 50):
        batch = ids[i:i + 50]
        entities = wikidata(action="wbgetentities", props="claims", ids="|".join(batch))["entities"]
        for qid, entity in entities.items():
            vals = set()
            for claim in entity.get("claims", {}).get("P21", []):
                val = claim.get("mainsnak", {}).get("datavalue", {}).get("value", {}).get("id")
                if val:
                    vals.add(val)
            if len(vals) == 1:
                out[qid] = SEX.get(next(iter(vals)), "unknown")
            else:
                out[qid] = "unknown"
    return out


def check_women_8th(evidence: list[dict]) -> list[str]:
    """Compare 8th-Parliament gender results against Wikipedia's list of 40 women MPs."""
    women_seats = set()
    for block in wikitext(WOMEN_8).split("|-"):
        cells = []
        for raw_line in block.splitlines():
            line = raw_line.strip()
            if line.startswith("|") and not line.startswith("|}"):
                cells.append(line[1:].strip())
        if len(cells) >= 3 and cells[0].isdigit():
            match = WIKILINK.search(cells[2])
            seat = (match.group(2) or match.group(1)) if match else cells[2]
            women_seats.add(key(seat))
    e8 = [row for row in evidence if row["parliament"] == 8]
    listed = [row for row in e8 if key(row["constituency"]) in women_seats]
    female_n = 0
    male_rows = []
    unknown_n = 0
    for row in listed:
        if row["gender"] == "female":
            female_n += 1
        elif row["gender"] == "male":
            male_rows.append(f"{row['mp_id']} ({row['constituency']})")
        else:
            unknown_n += 1
    not_listed_women = []
    for row in e8:
        if row["gender"] == "female" and key(row["constituency"]) not in women_seats:
            not_listed_women.append(f"{row['mp_id']} ({row['constituency']})")
    lines = [
        f"women list rows: {len(women_seats)}; matched to an 8th-Parliament seat in mps.csv: {len(listed)}",
        f"of those, Wikidata says female {female_n}, male {len(male_rows)}, unknown {unknown_n}",
        "male on Wikidata but on the women list: " + ", ".join(male_rows),
        "female on Wikidata but not on the women list: " + ", ".join(not_listed_women),
    ]
    for parl in (8, 9):
        counts = {"female": 0, "male": 0, "unknown": 0}
        for row in evidence:
            if row["parliament"] == parl:
                counts[row["gender"]] += 1
        lines.append(
            f"parliament {parl}: female {counts['female']}, male {counts['male']}, unknown {counts['unknown']}"
        )
    return lines


def main() -> None:
    """Update common/mps.csv with gender and gender_source, and write evidence and check files."""
    with open(MPS, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    header = list(rows[0].keys())
    for col in ("gender", "gender_source"):
        if col not in header:
            header.append(col)
    for row in rows:
        row["gender"] = "unknown"
        row["gender_source"] = ""

    evidence = []
    for parl, list_title in LISTS.items():
        seats = elected(list_title)
        parl_rows = [row for row in rows if row["parliament"] == str(parl)]

        # Step 1: constituency table link -> Wikipedia -> Wikidata (guarded against by-election predecessors)
        table_articles = {}
        for row in parl_rows:
            article = seats.get(key(row["constituency"]))
            if article and shares_name_word(row["name"], article):
                table_articles[row["mp_id"]] = article
        table_resolved = resolve_wiki_titles(sorted(set(table_articles.values())), require_ghana=False)

        # Step 2: direct Wikipedia title fallback (guarded by "Ghana" in intro)
        missing_after_table = []
        for row in parl_rows:
            article = table_articles.get(row["mp_id"], "")
            if article not in table_resolved:
                missing_after_table.append(row["name"])
        direct_resolved = resolve_wiki_titles(sorted(set(missing_after_table)), require_ghana=True)

        # Step 3: Wikidata exact-label fallback (guarded by Ghana description or P27=Q117)
        row_matches = {}
        all_qids = set()
        for row in parl_rows:
            mid = row["mp_id"]
            table_art = table_articles.get(mid, "")
            if table_art in table_resolved:
                final_art, qid = table_resolved[table_art]
                row_matches[mid] = ("table_wiki", final_art, qid)
                all_qids.add(qid)
            elif row["name"] in direct_resolved:
                final_art, qid = direct_resolved[row["name"]]
                row_matches[mid] = ("direct_wiki", final_art, qid)
                all_qids.add(qid)
            else:
                qid = search_wikidata_ghana(row["name"])
                if qid:
                    row_matches[mid] = ("wikidata_search", "", qid)
                    all_qids.add(qid)
                else:
                    row_matches[mid] = ("none", table_art, "")

        genders = fetch_sex(sorted(all_qids))
        for row in parl_rows:
            method, article, qid = row_matches[row["mp_id"]]
            gender = genders.get(qid, "unknown") if qid else "unknown"
            row["gender"] = gender
            if gender != "unknown":
                if article:
                    row["gender_source"] = f"Wikidata {qid} (P21), via Wikipedia: {article}"
                else:
                    row["gender_source"] = f"Wikidata {qid} (P21), Ghana-verified search"
            else:
                row["gender_source"] = ""
            evidence.append({
                "mp_id": row["mp_id"],
                "parliament": parl,
                "constituency": row["constituency"],
                "article": article,
                "wikidata": qid,
                "method": method,
                "gender": gender,
            })

    with open(MPS, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, header, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    with open(HERE / "gender_evidence.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, list(evidence[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(evidence)

    lines = check_women_8th(evidence)
    (HERE / "gender_check.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
