---
title: Person check of the machine labels (#7, #13, #62)
owner: Joseph Etse: every final label on disagreeing rows. Claude: sheets, scripts, pre-fill, Jev runs, scoring and write-up.
issue: "#7"
pr: "#90"
ai-use: Opus 5.5 / Haiku 5.5 pre-filled labels; Jev (jev-1.14.0) gave a second opinion; Claude Code wrote the scripts and records. A person made every decision where the two models disagreed.
---

# Person check of the machine labels (#7, #13, #62)

## What changed

- Person check of four machine-labelled sheets: speaker links (#7), cited claims (#13), question relevance and promises (#62).
- Two models from different companies labelled every row (Claude pre-fill, TypeSafe Jev blind second opinion via `eval/results/j-jev-check/jev_check.py`); Joseph decided all 55 disagreements (`person_decisions.csv`).
- Results: links 97/97 right; claims 61/63 supported, 2 partly; relevance agreement 0.86; promises pledge precision 0.875, link label accuracy 0.80.
- Records: new `eval/results/j-jev-check/run.md`; g-cited-answers, r-question-set and p-promises run.md now point to the person check.
- Fix: change file 87 said 170 tests; it is 168.

## Who did it

Joseph Etse: every final label on disagreeing rows. Claude: sheets, scripts, pre-fill, Jev runs, scoring and write-up.

## AI use

Opus 5.5 / Haiku 5.5 pre-filled labels; Jev (jev-1.14.0) gave a second opinion; Claude Code wrote the scripts and records. A person made every decision where the two models disagreed.

## Produced

`eval/results/j-jev-check/` (run.md, decisions, Jev answers: ids and probabilities only), `*/person_scores.json`, `p-promises/scores.json`, `d-link-check/scores.json`. Sheets with speech text stay in `data/checks/` (git-ignored).
