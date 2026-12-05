---
title: Old constituency names in find_mp
owner: Joseph Etse
issue: "#41"
pr: "#42"
ai-use: A Claude research agent sourced the renames; Claude wrote the code, test and rescore.
---

# Old constituency names in find_mp

## What changed

`find_mp` now understands old seat names. `common/old_constituencies.csv` holds 51 renames and splits since 2004, each with a source ("Ejisu-Juaben" → Ejisu and Juaben; "Weija" → Weija-Gbawe, Anyaa-Sowutuom and Bortianor-Ngleshie Amanfro; "Banda" → Banda Ahenkro). `scripts/build_places.py` adds them as `old_name` rows, and today's seat names still win. On the unchanged 48-place test set, the right seat is in the list 64.6% of the time (was 62.5%) and the exact list 50% (unchanged). The remaining misses are neighbourhoods, which need a gazetteer.

## Who did it

Joseph Etse

## AI use

- A Claude research agent sourced the renames; Claude wrote the code, test and rescore.

- What AI did: web research for the renames, the `old_name` rows, 1 test (seen failing first), the rescore.
- What I did myself: asked for the old names to be researched; inferred and partial rows stay out.
- How I checked: 93/93 tests pass; every old name points at a real seat; before and after are compared row by row in `eval/results/a-find-mp-old-names/`.

## Produced

- [eval/results/a-find-mp-old-names/](eval/results/a-find-mp-old-names/run.md)
