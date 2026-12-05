"""Score find_mp on eval/places.csv. A row is right when the returned seats equal the expected seats;
'hit' when at least one expected seat is returned; 'wrong' when seats come back but none is expected."""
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
                  "wrong": sum(o["wrong"] for o in out), "unchecked_labels": sum(o["checked"] != "yes" for o in out),
                  "per_row": out}, indent=1))
