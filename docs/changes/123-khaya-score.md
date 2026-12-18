---
title: Score Khaya on the 30 Twi questions
owner: Joseph Delali Kodzo Etse (ran the Khaya calls from his account).
issue: "#123"
pr: "#124"
ai-use: Claude Code wrote the call and scoring scripts and the write-up; Joseph supplied the Khaya access and ran it.
---

# Score Khaya on the 30 Twi questions

## What changed

Khaya is now measured on the same 30 Twi questions as the Claude translators. It finds the same top 3 speeches 0.30 of the time against Opus 0.60 and Haiku 0.27, so the app keeps Opus. The other rows were not re-run. Decision 0018 now carries the number.

## Who did it

Joseph Delali Kodzo Etse (ran the Khaya calls from his account).

## AI use

Claude Code wrote the call and scoring scripts and the write-up; Joseph supplied the Khaya access and ran it.
- What AI did (which parts, which tool): Claude Code (Opus 5.5) wrote khaya_curl.sh and khaya_web.py, scored the replies and updated run.md and decision 0018.
- What I did myself: got Khaya access (web app account) and asked for the comparison.
- How I checked the AI's part: the 30 replies are saved raw in khaya_raw.tsv; the Opus and Haiku rows in translations.csv are unchanged; 205 tests pass.

## Produced

- eval/results/t-twi/run.md, docs/decisions/0018-twi-translator-opus.md
