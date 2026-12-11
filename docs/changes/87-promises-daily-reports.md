---
title: Promises from the Daily Reports (2024–26)
owner: Joseph Etse (asked for it). Claude made the change and ran it.
issue: "#87"
pr: "#89"
ai-use: Claude Code extended the promise pipeline to the Daily Reports and ran the four batch steps.
---

# Promises from the Daily Reports (2024–26)

## What changed

Current MPs now have pledges. Promise tracking ran on the Daily Reports (Sep 2024 – Nov 2026): 819 candidate sentences, 119 pledges from 38 MPs confirmed by Sonnet, and 114 later mentions in Parliament (68 in progress, 25 promised again, 16 not done, 5 done), for US$0.44. `PROMISES_SOURCE=hansard` runs every step of `pipeline/promises/extract.py` and `followups.py` on `data/utterances_hansard.csv` into `data/promises_hansard/`; follow-ups read text from both tables. `load_promises` in `app/service.py` merges both folders per MP, newest first, so 125 MPs now have pledges (348 in all).

## Who did it

Joseph Etse (asked for it). Claude made the change and ran it.

## AI use

Claude Code extended the promise pipeline to the Daily Reports and ran the four batch steps.
- What AI did (which parts, which tool): Claude Code wrote the source switch, the merge in the app, 2 tests, ran the batches (Haiku and Sonnet) and wrote the run record.
- What I did myself: asked for the extension and provided the backup API key when the main key ran out.
- How I checked the AI's part: tests written first (2 new, 170 pass); sampled pledges read as concrete and checkable; the app loads both folders (Forson 13, Haruna 32 pledges).

## Produced

- `eval/results/p-promises-hansard/run.md`
