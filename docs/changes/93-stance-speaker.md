---
title: Stance: tell the model who is speaking and whether their party governs
owner: Joseph Etse found the error on the live site and asked for the fix. Claude made the change, tests and evaluation.
issue: "#93"
pr: "#94"
ai-use: Claude Code wrote the change and tests; Opus 5.5 and Haiku 5.5 relabelled the evaluation set (US$0.68) plus Haiku-only variants (about US$0.05).
---

# Stance: tell the model who is speaking and whether their party governs

## What changed

- `pipeline/stance/stance.py`: the prompt gives the speaker and whether their party governs; the definition says the government is the one in office on the date, and a governing-party speaker blaming the previous administration is support.
- `app/service.py`: passes the speaker and their party on the sitting date.
- Re-ran the 120-pair stance evaluation (v3): Haiku 0.818 vs the v3 Opus labels (v2 Haiku on the same reference: 0.807). The Forson Mid-Year Review now reads support 3 of 3.

## Who did it

Joseph Etse found the error on the live site and asked for the fix. Claude made the change, tests and evaluation.

## AI use

Claude Code wrote the change and tests; Opus 5.5 and Haiku 5.5 relabelled the evaluation set (US$0.68) plus Haiku-only variants (about US$0.05).

## Produced

Updated `eval/results/c-stance/` (v2 files kept as `*_v2`, `variants_v3.log`).
