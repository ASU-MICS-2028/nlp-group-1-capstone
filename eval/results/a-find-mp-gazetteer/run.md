---
title: Place → MP lookup with a GeoNames town gazetteer
stage: A
owner: Joseph Etse
metric: "right seat in list 81.2% (was 64.6%); exact 52.1% (was 50%); 2 wrong-only (was 1) on 48 sourced places"
---

# Place → MP lookup with a town gazetteer

- **Issue:** #43
- **Command:** `uv run python scripts/build_towns.py && PYTHONPATH=. uv run python eval/results/a-find-mp-gazetteer/score.py > eval/results/a-find-mp-gazetteer/scores.json`
- **Data:** `eval/places.csv` unchanged (48 sourced places). New `common/towns.csv` (10,973 towns, 16,513 rows) from GeoNames' Ghana dump (15,930 populated places with a district, downloaded 2026-12-05), and `common/district_splits.csv` (121 sourced splits, 2008–2019).
- **Settings:** towns are a tier after seat, district, capital and old name, and before close spelling; never used for close spelling. A town name in several districts is dropped unless one copy is 10× bigger. A district that was split stands for its whole old area.
- **Files:** `score.py` (same scorer as `a-find-mp-old-names`), `scores.json`
- **Cost:** none

**Result:** nine places changed, none for the worse among places that worked before.

| Place | Before | Now |
|---|---|---|
| Buduburam | nothing | Gomoa East (exact) |
| Haatso | nothing | Dome-Kwabenya, Madina (right one in 2) |
| Mallam | nothing | 4 seats incl. Weija-Gbawe |
| Ayeduase | nothing | 11 old-Kumasi seats incl. Oforikrom |
| Legon, Adabraka, Asylum Down, Jamestown | nothing | 15 old-Accra seats incl. the right one |
| Lashibi | nothing | **Ashaiman (wrong)** |

Right seat in the list: 64.6% → 81.2%. Exact: 50% → 52.1%.

**Wrong answers:** Ablekuma (the trap, unchanged) and Lashibi. GeoNames files Lashibi under Ashaiman; our sourced label says Tema West. Lashibi sits on that border, so either source could be out of date. Named as a risk in the issue plan before the run.

**Limits:**
- Old-Accra neighbourhoods give a list of 15 seats. Right, but long; the app shows them as choices.
- Still missed: East Legon, Labadi, Old Fadama, Maamobi, Frafraha, Sakumono, Fiapre (not in GeoNames, or a name in several districts).
- GeoNames spells Ledzokuku-Krowor "Ledzekuku-Krowor", so towns filed there (and Ledzokuku in the old-Accra list) are missed. Incomplete, not wrong.
- Left out of `district_splits.csv`: 3 rows the research could not source cleanly (Atiwa East's parent, and which of Gomoa Central / Gomoa East was the new district).
- Each town's district is GeoNames' word; it is not checked against the Electoral Commission.
