---
title: Corpus speaker → MP link coverage (2005–2024)
stage: D
owner: Joseph Etse
metric: "83.0% of named-member speeches linked; 60/60 spot-checked links correct"
---

# Corpus speaker → MP link coverage

- **Issue:** #6
- **Command:** `uv run python -m pipeline.data.build_corpus && PYTHONPATH=. uv run python eval/results/d-corpus-linking/measure.py > eval/results/d-corpus-linking/scores.json`
- **Data:** full corpus (`africa.csv`, Ghana rows, downloaded 2026-12-04), `common/mps.csv` after #17 (4th–9th Parliaments)
- **Settings:** `pipeline/data/link_speakers.py` as of this PR; no randomness except the spot-check sample (seed 554)
- **Files:** `scores.json` (counts), `spotcheck.txt` (60 random links + every surname-first fallback link), `build.log`
- **Cost:** none (about 10 seconds on the laptop)

**Result:** 346,173 speeches from 1,583 sittings. 208,384 are by a named member; the rest are the presiding Speaker, "Other" or groups, and stay `unknown` by design. Of the named-member speeches, **83.0% link to an MP**: 27,241 `exact`, 141,895 `parliament_list`, 3,916 `same_day`; 35,332 stay `unknown`. 704 different MPs are linked.

**Spot check:** 60 random distinct links were all the right MP. Reading every fallback link found one real bug, now fixed and tested: "Mr George" (398 speeches) linked to George Andah when it meant Sam George, whom Wikipedia lists as "Samuel George Nartey". A fallback is now skipped when a sitting MP has the word as a middle name.

**Limits:** coverage, not accuracy. Accuracy was checked in #7: all 97 judgeable links in a random 100 name the right MP (`../d-link-check/scores.json`, `../j-jev-check/run.md`). The biggest remaining unknowns are surnames shared by two sitting MPs ("Dr Prempeh"), non-MP ministers (correctly unknown), and names Wikipedia spells differently ("Owusu-Agyemang"). Corpus text has its digits stripped (decision 0005).
