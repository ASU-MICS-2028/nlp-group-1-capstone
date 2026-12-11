---
title: User study scorer: SUS, task success, trust
owner: Joseph Etse asked for it; Claude wrote it with tests.
issue: "#97"
pr: "#98"
ai-use: Claude Code wrote the scorer and tests.
---

# User study scorer: SUS, task success, trust

## What changed

- `eval/results/u-user-study/score.py`: reads the Google Form's CSV export (`data/user_study.csv`, never committed) and prints anonymous totals: SUS mean and range (odd statements answer − 1, even ones 5 − answer, sum × 2.5), each task's done / done with help / not done and median minutes, and the three trust answers.
- The protocol says how to run it.

## Who did it

Joseph Etse asked for it; Claude wrote it with tests.

## AI use

Claude Code wrote the scorer and tests.

## Produced

`score.py`, `tests/test_user_study.py`.
