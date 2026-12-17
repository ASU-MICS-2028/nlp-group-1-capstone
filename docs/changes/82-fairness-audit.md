---
title: F: coverage and fairness audit by region, party and gender (#82)
owner: Joseph Delali Kodzo Etse. This was Bernard Marfo's issue; it was due 16 Dec with nothing on GitHub, so Joseph took it over on 17 Dec to have the numbers for the report.
issue: "#82"
pr: "#113"
ai-use: Claude Code did the work under Joseph's direction.
---

# F: coverage and fairness audit by region, party and gender (#82)

## What changed

- `common/mps.csv` gets `gender` and `gender_source` for the 8th and 9th Parliaments, from Wikidata's "sex or gender" for each MP's Wikipedia article (8th: 40 women, 230 men, 5 unknown; 9th: 41 women, 214 men, 23 unknown). Other parliaments are `unknown`. Every reader of `mps.csv` ignores extra columns; all tests pass. Note: `scripts/build_mps.py` does not write these columns, so rerun `gender.py` after rebuilding the MP list.
- `eval/results/f-fairness/`: `gender.py` (the gender source, checked against Wikipedia's list of the 40 women in the 8th Parliament), `fairness.py` (speeches per MP, MPs with no speech, linked share, search nDCG@10 and find-MP by group, from saved files only) and `run.md`.
- Main findings: women MPs have fewer speeches on record (9th Parliament median 12 against 20 for men), mostly because they speak less; the linker lost more of women's speeches only in the 8th Parliament (linked share 0.858 against 0.933), mostly one MP. The governing party in the 9th (NDC) has 28 of 187 MPs with no linked speech, against 4 of 87 for the NPP. Find-MP finds 6 of 20 Greater Accra places (14 neighbourhood names missed).
- `learnings/women-and-backbench-mps-have-thinner-records.md`.

## Who did it

Joseph Delali Kodzo Etse. This was Bernard Marfo's issue; it was due 16 Dec with nothing on GitHub, so Joseph took it over on 17 Dec to have the numbers for the report.

## AI use

Claude Code did the work under Joseph's direction.
- What AI did (which parts, which tool): Claude Code (Opus 5.5) wrote `gender.py` and `fairness.py`, ran them, and wrote `run.md`, the learning note and this PR.
- What I did myself: set the scope (saved files only, no model runs on the laptop; gender from a cited source with `unknown` rather than a guess).
- How I checked the AI's part: the gender source was checked against Wikipedia's list of the 40 women in the 8th Parliament (34 of 35 matched seats agree, `gender_check.txt`); the numbers in `run.md` were copied from `scores.json`; 199 tests pass.

## Produced

- `eval/results/f-fairness/run.md`, `scores.json`, `gender_check.txt`, `gender_evidence.csv`
- `learnings/women-and-backbench-mps-have-thinner-records.md`
- No new decision.
