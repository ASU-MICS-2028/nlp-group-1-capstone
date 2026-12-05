---
title: find_mp(place): place → constituency → MP
owner: Joseph Etse
issue: "#18"
pr: "#36"
ai-use: Claude wrote the place builder, the lookup, the tests and the labelled list, and ran the score; Joseph checks the labels.
---

# find_mp(place): place → constituency → MP

## What changed

`find_mp(place)` (decision 0003) gives the MPs sitting today for a constituency, district or town name: `from app.find_mp import find_mp; find_mp("Tamale")`.

- `common/places.csv` (671 names → 276 seats) is built from Wikipedia by `scripts/build_places.py`. The 10 seats that page spells differently are renamed to the MP list's spelling, so every seat lines up with `common/mps.csv`.
- Matching order: the exact constituency; then a district or capital together with seats named after the town ("Obuasi" → East and West); then a close spelling ("Tamle South"). Several seats can come back, and the app will let the person pick.
- By-election seats return the right MP for the date (Tamale Central: old MP before 30 Sep 2025, new MP after).
- Scored on 29 hand-labelled places (`eval/places.csv`): the right seat is in the list 97% of the time, the exact list 79%, and no place returned only wrong seats. **The labels are drafted by Claude and still need Joseph's check** (`checked=no`).

## Who did it

Joseph Etse

## AI use

- Claude wrote the place builder, the lookup, the tests and the labelled list, and ran the score; Joseph checks the labels.

- What AI did: Claude Code wrote `scripts/build_places.py`, `app/find_mp.py`, 10 tests, `eval/places.csv` and the scorer.
- What I did myself: set "show a short list, never one silent guess" as the rule, and the labels are mine to check.
- How I checked: 86/86 tests pass; every seat in `places.csv` matches a sitting MP; the score and every row's output are in `eval/results/a-find-mp/`.

## Produced

- [eval/results/a-find-mp/](eval/results/a-find-mp/run.md)
