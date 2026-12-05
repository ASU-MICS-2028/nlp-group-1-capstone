---
title: Place → MP lookup with old seat names (51 sourced renames and splits)
stage: A
owner: Joseph Etse
metric: "right seat in list 64.6% (was 62.5%); exact 50%; 1 wrong-only (48 sourced places)"
---

# Place → MP lookup with old seat names

- **Issue:** #39 (follow-up)
- **Command:** `PYTHONPATH=. uv run python eval/results/a-find-mp-old-names/score.py > eval/results/a-find-mp-old-names/scores.json`
- **Data:** `eval/places.csv` (48 sourced places, unchanged from the baseline run `a-find-mp-verified`). New `common/old_constituencies.csv` holds 51 renames and splits since 2004, each with a source. Rows the research marked inferred or partial were left out (Atiwa, Fanteakwa, Hohoe North, Ho East, Mfantseman East), and so was "Bantama (pre-2004)", which clashes with today's Bantama.
- **Settings:** an old name is matched like a district or capital; today's seat names still win ("Ejisu" gives only Ejisu)
- **Files:** `scores.json`, `score.py`
- **Cost:** none

**Result:** compared with the baseline, two places changed. "Ejisu Juaben" now finds Ejisu and Juaben (it was a miss). Misspelt "Bolgatanaga" now also matches the old seat "Bolgatanga" and returns both Bolgatanga seats (it was exact). Right seat in the list: 62.5% → 64.6%. Exact list: 50% either way. Still one wrong-only place (Ablekuma).

**Limits:** the remaining 17 misses are all neighbourhoods. They need a town → seat gazetteer, which no list we have provides.
