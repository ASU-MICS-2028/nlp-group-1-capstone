---
title: Town gazetteer (GeoNames) for find_mp
owner: Joseph Etse
issue: "#43"
pr: "#44"
ai-use: A Claude research agent sourced the district splits from Wikipedia district pages; Claude wrote the code, tests and rescore.
---

# Town gazetteer (GeoNames) for find_mp

## What changed

`find_mp` now knows 10,973 towns and neighbourhoods from GeoNames (CC BY 4.0). Each town's district gives its seats. `common/district_splits.csv` (121 sourced splits, 2008–2019) handles towns GeoNames still files under an old parent district: "Legon" gives the 15 seats of the old Accra Metropolitan area instead of the 4 seats of today's (which would all be wrong). A name in several districts is dropped unless one copy is 10× bigger, and towns are never used for close spelling. On the unchanged 48-place test set, the right seat is in the list 81.2% of the time (was 64.6%), exact 52.1% (was 50%). One new wrong answer: Lashibi, which GeoNames files under Ashaiman; our label says Tema West. It was named as a risk in the plan.

## Who did it

Joseph Etse

## AI use

- A Claude research agent sourced the district splits from Wikipedia district pages; Claude wrote the code, tests and rescore.

- What AI did: the split research, `scripts/build_towns.py`, the find_mp tier, 6 tests (seen failing first), the rescore.
- What I did myself: asked for the gazetteer; the rule that a wrong MP is worse than none decides the drop rules.
- How I checked: 99/99 tests pass; before and after compared place by place in `eval/results/a-find-mp-gazetteer/`; a trial build without the split table showed Legon getting wrong seats, which is why the table exists.

## Produced

- [eval/results/a-find-mp-gazetteer/](eval/results/a-find-mp-gazetteer/run.md)
