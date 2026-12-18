"""Score find_mp on eval/places.csv. A row is right when the returned seats equal the expected seats;
'hit' when at least one expected seat is returned; 'wrong' when seats come back but none is expected.

Issue #39 (follow-up): the same 48 places after common/old_constituencies.csv (51 renames and splits) was
added. The same scorer was copied into each a-find-mp* folder, so every run is scored the same way and
the numbers can be compared. Seat names are compared through app.find_mp.key, so case, punctuation and
notes in brackets in the labels do not count. 'unverified_labels' counts rows whose checked column is
"no".

Run (from the repo root):

    PYTHONPATH=. uv run python eval/results/a-find-mp-old-names/score.py > eval/results/a-find-mp-old-names/scores.json

find_mp has changed since (the town gazetteer), so a run today gives the gazetteer numbers, not these.

Reads: eval/places.csv (place, expected seats separated by ";", kind, checked, source) and, through
app/find_mp.py, common/mps.csv and common/places.csv (scripts/build_places.py adds the old
seat names from common/old_constituencies.csv to it).
Writes: JSON to stdout (saved as scores.json): the share of rows that are exact and hit, the number of
wrong-only rows, the number of unchecked labels, and every row with the seats that came back."""
import csv, json
from app.find_mp import find_mp, key
rows, out = list(csv.DictReader(open("eval/places.csv", encoding="utf-8"))), []
for r in rows:
    want = {key(s) for s in r["expected"].split(";") if s}
    got = {key(m.constituency) for m in find_mp(r["place"])}
    out.append({**r, "got": sorted(got), "exact": got == want, "hit": bool(got & want) or (not want and not got),
                "wrong": bool(got) and not (got & want)})
n = len(out)
print(json.dumps({"rows": n, "exact": round(sum(o["exact"] for o in out) / n, 3), "hit": round(sum(o["hit"] for o in out) / n, 3),
                  "wrong": sum(o["wrong"] for o in out), "unverified_labels": sum(o["checked"] == "no" for o in out),
                  "per_row": out}, indent=1))
