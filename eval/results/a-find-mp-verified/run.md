---
title: Place → MP lookup on 48 web-verified places (baseline before old names and neighbourhoods)
stage: A
owner: Joseph Etse
metric: "right seat in list 62.5%; exact 50%; 1 wrong-only (48 places, sourced labels)"
---

# Place → MP lookup on web-verified labels

- **Issue:** #18 (follow-up)
- **Command:** `PYTHONPATH=. uv run python eval/results/a-find-mp-verified/score.py > eval/results/a-find-mp-verified/scores.json`
- **Data:** `eval/places.csv`, now 48 rows, each with a source. The first 29 were checked on the web on 2026-12-05 (26 confirmed, 3 corrected: Kasoa's spelling, Kumasi without the non-seat "Tafo Pankrono", Ejisu Juaben → Ejisu and Juaben). Sagnarigu was added to Tamale so it follows the same rule as Kumasi. 19 neighbourhoods were added that are neither capitals nor seat names (Legon, Teshie, Fiapre, …). Sources are Wikipedia, Daily Graphic, GNA, Joy Online and Citi Newsroom; the Electoral Commission site was unreachable, so the labels are well sourced but not EC-certified.
- **Settings:** `app/find_mp.py` unchanged since #18
- **Files:** `scores.json`, `score.py`
- **Cost:** none

**Result:** the right seat is in the list for 62.5% of places, and the list is exact for 50%. On the original 29 places the method still does as before; it falls on the new rows. The 18 misses are 17 neighbourhoods plus "Ejisu Juaben" (an old seat name). One place gets only wrong seats: **Ablekuma** town returns the four "Ablekuma …" seats, but it lies in Anyaa-Sowutuom. That is the trap of matching a town by the words in seat names.

**Limits:** these labels were seen while the next change (old seat names) was planned, but that change uses a separate sourced list, not these rows. Neighbourhoods need a gazetteer (town → seat), which we don't have yet.
