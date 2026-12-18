"""Score the person's link check (#7): share of linked speeches whose MP is right, by source and by link method.

    uv run python eval/results/d-link-check/score.py > eval/results/d-link-check/scores.json

sheet.csv: fill `correct` with yes / no / unsure (unsure rows are left out of the share).

Reads: sheet.csv (pre-filled by prefill.py, then reviewed by a person).
Writes: scores.json (to stdout): checked, correct and share for "all", per source (the part of utt_id
before the first ":", such as hansard_pdf) and per link method. The README and report cite its
97 of 97 result.
"""

import csv
import json
from collections import defaultdict
from pathlib import Path

rows = [r for r in csv.DictReader(open(Path(__file__).parent / "sheet.csv")) if r["correct"].strip().lower() in ("yes", "no")]
groups = defaultdict(list)
for r in rows:
    ok = r["correct"].strip().lower() == "yes"
    for g in ("all", r["utt_id"].split(":")[0], r["link_method"]):
        groups[g].append(ok)
print(json.dumps({g: {"checked": len(v), "correct": sum(v), "share": round(sum(v) / len(v), 3)} for g, v in groups.items()}, indent=1))
