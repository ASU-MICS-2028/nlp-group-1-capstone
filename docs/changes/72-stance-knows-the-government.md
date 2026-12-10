---
title: Stance knows who was in government on the speech's date
owner: Joseph Etse (asked for the live check). Claude found the mislabel and made the fix.
issue: "#72"
pr: "#77"
ai-use: Claude Code found the mislabel on the live site, added the date to the stance prompt, and re-ran the stance eval.
---

# Stance knows who was in government on the speech's date

## What changed

The stance labels in the app now know who "the government" was on the speech's date. `pipeline/stance/stance.py` adds the date and the party in government then (NPP / NDC, from the transfers of power in 2009, 2017 and 2025) to the prompt, and `app/service.py` passes each speech's sitting date. Found on the live site: Finance Minister Ato Forson defending the new NDC government on galamsey (28 Mar 2025) was labelled "criticises the government". The stance eval was re-run on the same 120 speeches: Haiku's macro-F1 against Opus rose from 0.79 to 0.85.

## Who did it

Joseph Etse (asked for the live check). Claude found the mislabel and made the fix.

## AI use

Claude Code found the mislabel on the live site, added the date to the stance prompt, and re-ran the stance eval.
- What AI did (which parts, which tool): Claude Code wrote the change and 2 tests, re-ran `eval/results/c-stance/label.py` and `score.py` (US$0.64), and updated the run record, README and report.
- What I did myself: asked for the live check and approved the change.
- How I checked the AI's part: the failing speech now gets "support" (`date_check.log`); the first run's files are kept as `_v1` for comparison; 166 tests pass.

## Produced

- `eval/results/c-stance/` (run.md v2; labels/calls/scores v1 kept; date_check.log)
