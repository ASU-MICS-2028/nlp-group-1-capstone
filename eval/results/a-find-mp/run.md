---
title: Place → MP lookup on 29 hand-labelled places (labels not yet checked)
stage: A
owner: Joseph Etse
metric: "right seat in the list 97%; exact list 79%; wrong-only 0 (29 places, unchecked labels)"
---

# Place → MP lookup

- **Issue:** #18
- **Command:** `PYTHONPATH=. uv run python eval/results/a-find-mp/score.py > eval/results/a-find-mp/scores.json`
- **Data:** `eval/places.csv` (29 places, drafted by Claude from general knowledge, not from `common/places.csv`; **`checked=no` on every row until Joseph checks them**), `common/places.csv` and `common/mps.csv` as of this PR
- **Settings:** `app/find_mp.py` as of this PR; `difflib` cutoff 0.85; MPs sitting on the day the score ran
- **Files:** `scores.json` (every row with what came back), `score.py`
- **Cost:** none

**Result:** for 97% of places the right constituency is in the list (all but "Ejisu Juaben"). For 79% the list is exactly the expected seats. No place returned only wrong seats. When something comes back, the list has 1–5 seats (median 1), and the app lets the person pick.

**One change was made after seeing this list:** a capital match now also returns seats named after the town. "Obuasi" used to return only Obuasi West, which is the wrong MP for someone in Obuasi East. This lowered the exact score (86% → 79%: "Sunyani" now gives East and West) and fixed the two cases where a right seat was missing. Because it was tuned on this list, treat the score as optimistic until it is re-run on new places.

**Limits:**
- The labels are unchecked.
- "Kumasi" returns only the five Kumasi Metropolitan seats, not the newer municipal seats people also call Kumasi.
- Old constituency names ("Ejisu Juaben") and towns that are neither a capital nor part of a seat name return nothing. A gazetteer of towns would fix this.
- No GPS lookup.
