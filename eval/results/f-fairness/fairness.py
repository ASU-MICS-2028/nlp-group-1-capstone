"""Coverage and fairness audit by region, party and gender, 8th and 9th Parliaments (#82).

    uv run python eval/results/f-fairness/fairness.py > eval/results/f-fairness/scores.json

Reads common/mps.csv (with gender from gender.py), data/utterances_*.csv (not in git), the saved app ranking
eval/results/r-retrieval/rankings/rerank_minilm_bm25_stem.csv with eval/questions.csv, and the saved find-MP
results in eval/results/a-find-mp-gazetteer/scores.json. Nothing is re-run; no model is loaded.

Per MP term (one mps.csv row of parliament 8 or 9), counting only sittings inside the term:
- speeches: utterances linked to the MP.
- maybe_missed: unlinked utterances whose printed speaker contains the MP's surname, where no other MP of that
  parliament has that word anywhere in their name (shared names such as Mensah or Alhassan are skipped). A rough count of speeches the linker
  may have lost, so linked_share = speeches / (speeches + maybe_missed) is an upper bound on what the app sees.
- zero: the MP has no linked speech at all in the term.
The corpus ends on 2024-07-30 and the Daily Reports start on 2024-09-03, so the 8th Parliament's last months
(Aug 2024 to Jan 2025) are missing for everyone.

Writes: scores.json (to stdout) with four parts: coverage per group (region, party, gender, and for the
9th Parliament returning or first-term MPs), the app's search nDCG@10 per group, find-MP results per
region, and the list of MP terms with no linked speech. run.md's tables come from it. Run gender.py first.
"""

import csv
import importlib.util
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
spec = importlib.util.spec_from_file_location("score", ROOT / "eval/results/r-retrieval/score.py")
score = importlib.util.module_from_spec(spec)
spec.loader.exec_module(score)
GROUPS = ("region", "party", "gender", "returning")


def terms():
    """Read the 8th and 9th Parliament rows of common/mps.csv, adding `end` (open terms run to 9999-12-31) and a lowercase `surname` (last name word, letters only)."""
    rows = [r for r in csv.DictReader(open(ROOT / "common/mps.csv", encoding="utf-8")) if r["parliament"] in ("8", "9")]
    for r in rows:
        r["end"] = r["end_date"] or "9999-12-31"
        r["surname"] = re.sub(r"[^a-z]", "", r["name"].split()[-1].lower())
    return rows


def count(rows):
    """Add `speeches` and `maybe_missed` to each MP term, from both utterance tables.

    Steps:
      1. Find the surnames that only one MP of a parliament has anywhere in their name, and that have
         4 letters or more; shorter or shared words would catch too many other speakers.
      2. For each linked utterance, count it for the MP's term that holds its sitting date.
      3. For each unlinked utterance, count it as maybe missed for any MP whose unique surname is a word
         of the printed speaker and whose term holds the date.

    Args:
        rows: MP terms from terms(); changed in place.
    """
    csv.field_size_limit(sys.maxsize)
    by_id = defaultdict(list)
    for r in rows:
        by_id[r["mp_id"]].append(r)
    unique = {}  # (parliament, surname) -> row, only when one MP of that parliament has the surname
    seen = Counter((r["parliament"], w) for r in rows for w in set(re.findall(r"[a-z]+", r["name"].lower())))
    for r in rows:
        if seen[(r["parliament"], r["surname"])] == 1 and len(r["surname"]) >= 4:
            unique[(r["parliament"], r["surname"])] = r
    for r in rows:
        r["speeches"] = r["maybe_missed"] = 0
    for f in ("utterances_corpus.csv", "utterances_hansard.csv"):
        for u in csv.DictReader(open(ROOT / "data" / f, encoding="utf-8")):
            d = u["sitting_date"]
            if u["mp_id"]:
                for r in by_id.get(u["mp_id"], ()):
                    if r["start_date"] <= d <= r["end"]:
                        r["speeches"] += 1
            else:
                words = set(re.findall(r"[a-z]+", u["speaker_raw"].lower()))
                for p in ("8", "9"):
                    for w in words:
                        r = unique.get((p, w))
                        if r and r["start_date"] <= d <= r["end"]:
                            r["maybe_missed"] += 1


def summarise(rows):
    """Coverage per group and parliament: MPs, median and mean speeches, MPs with none, and linked_share.

    The median is the headline number because a few MPs (ministers, leaders) speak far more than the rest
    and would pull a mean up. linked_share uses max(1, ...) so a group with no speeches does not divide by 0.

    Args:
        rows: MP terms after count().

    Returns:
        {group: {parliament: {value: stats}}}; a missing value counts as "unknown".
    """
    out = {}
    for g in GROUPS:
        out[g] = {}
        for p in ("8", "9"):
            groups = defaultdict(list)
            for r in rows:
                if r["parliament"] == p:
                    groups[r.get(g) or "unknown"].append(r)
            out[g][p] = {k: {"mps": len(v),
                             "median_speeches": statistics.median(r["speeches"] for r in v),
                             "mean_speeches": round(statistics.mean(r["speeches"] for r in v), 1),
                             "zero_speech_mps": sum(r["speeches"] == 0 for r in v),
                             "speeches": sum(r["speeches"] for r in v),
                             "maybe_missed": sum(r["maybe_missed"] for r in v),
                             "linked_share": round(sum(r["speeches"] for r in v) /
                                                   max(1, sum(r["speeches"] + r["maybe_missed"] for r in v)), 3)}
                         for k, v in sorted(groups.items())}
    return out


def search_by_group(rows):
    """nDCG@10 of the app's saved search ranking, averaged per group of the MP each question is about.

    Each MP is grouped by their latest term, so a returning MP counts once. Only questions with at least
    one relevant speech and an MP in the 8th or 9th Parliament count. nDCG@10 is r-retrieval/score.py's
    ndcg_at_k, loaded from its file, so it is the same number the retrieval run reports.

    Args:
        rows: MP terms from terms(), with `returning` set.

    Returns:
        {"questions": n, group: {value: {"questions": n, "ndcg10": mean}}}.
    """
    latest = {}
    for r in sorted(rows, key=lambda r: r["parliament"]):
        latest[r["mp_id"]] = r
    ranked = defaultdict(list)
    for h in csv.DictReader(open(ROOT / "eval/results/r-retrieval/rankings/rerank_minilm_bm25_stem.csv")):
        ranked[h["qid"]].append((int(h["rank"]), h["utt_id"]))
    per = []
    for q in csv.DictReader(open(ROOT / "eval/questions.csv", encoding="utf-8")):
        rel = {u for u in q["relevant_utt_ids"].split(";") if u}
        if not rel or q["mp_id"] not in latest:
            continue
        hits = [u for _, u in sorted(ranked[q["qid"]])]
        per.append((latest[q["mp_id"]], score.ndcg_at_k(hits, rel)))
    out = {"questions": len(per)}
    for g in GROUPS:
        groups = defaultdict(list)
        for r, v in per:
            groups[r.get(g) or "unknown"].append(v)
        out[g] = {k: {"questions": len(v), "ndcg10": round(statistics.mean(v), 3)} for k, v in sorted(groups.items())}
    return out


def find_mp_by_region():
    """Count find-MP results (rows, exact, hit, wrong) per region, from the saved a-find-mp-gazetteer/scores.json.

    A place's region is the region of its first expected seat, as today's mps.csv gives it; places with no
    expected seat form their own group.
    """
    region = {}  # today's regions: later parliaments overwrite earlier ones
    for r in sorted(csv.DictReader(open(ROOT / "common/mps.csv", encoding="utf-8")), key=lambda r: int(r["parliament"])):
        region[re.sub(r"[^a-z]", "", r["constituency"].lower())] = r["region"]
    groups = defaultdict(list)
    for row in json.load(open(ROOT / "eval/results/a-find-mp-gazetteer/scores.json"))["per_row"]:
        seats = [s for s in row["expected"].split(";") if s]
        reg = region.get(re.sub(r"[^a-z]", "", seats[0].lower()), "unknown") if seats else "no seat expected"
        groups[reg].append(row)
    return {k: {"rows": len(v), "exact": sum(r["exact"] for r in v), "hit": sum(r["hit"] for r in v),
                "wrong": sum(r["wrong"] for r in v)} for k, v in sorted(groups.items())}


def main():
    """Count, mark returning MPs, and print every table as one JSON document."""
    rows = terms()
    count(rows)
    in_8 = {r["mp_id"] for r in rows if r["parliament"] == "8"}
    for r in rows:
        r["returning"] = ("returning" if r["mp_id"] in in_8 else "first term in the 9th") if r["parliament"] == "9" else ""
    print(json.dumps({"coverage": summarise(rows), "search_ndcg10_app": search_by_group(rows),
                      "find_mp_by_region": find_mp_by_region(),
                      "zero_speech_mps": sorted(f"{r['name']} ({r['party']}, {r['constituency']}, P{r['parliament']}; "
                                                f"maybe missed {r['maybe_missed']})" for r in rows if r["speeches"] == 0)},
                     indent=1))


if __name__ == "__main__":
    main()
