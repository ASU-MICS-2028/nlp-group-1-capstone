---
title: Claude Opus 5.5 translates Twi in the app
status: Accepted
date: 2026-12-17
decided-by: Alice Kara-Acquah
ai-use: Claude Code ran the comparison and drafted this record; Alice chose
---

# 0018. Claude Opus 5.5 translates Twi in the app

## Context

Issue #81 lets people ask in Twi and read the answer in Twi. The app needs one translator for both directions:
the Twi question into English for the search, and the checked English answer into Twi.

## Options considered

Measured on the 30 Twi questions in `eval/results/t-twi/` ([[opus-translates-twi-questions-best-for-search]]):

- **Claude Opus 5.5:** the translated question finds the same top 3 speeches as the English question in 60% of
  questions (top-3 overlap 0.78). Native-speaker ratings of its Twi answers: meaning 5.0, fluency 5.0.
- **Claude Haiku 5.5:** same top 3 in 27% (overlap 0.48). Ratings: meaning 5.0, fluency 5.0. Cheaper per call.
- **GhanaNLP Khaya:** not measured; every call was refused (HTTP 401, invalid key) on 2026-12-16.
- **No translation** (search the Twi as typed): same top 3 in 3%. Not usable.

## Decision

Use Claude Opus 5.5 for Twi in the app. The ratings could not tell the two Claude models apart (every answer got
5), so the search result decides: Opus keeps the question's meaning far better, and a wrong search gives a wrong
answer however well it is translated. The translator is told to write Asante Twi, not Akuapem, and to write
"Minister" as ɔsoafoɔ (the rater's word list, `TWI_WORDS` in `pipeline/answer/twi.py`).

## Consequences

- Each Twi question costs more than with Haiku (two Opus calls on top of the answer); the app's daily spend cap
  still applies, and Twi falls back to English with a note when the cap is reached.
- The "not Akuapem" instruction and the word list were added after the measurements, so the saved results are for
  the earlier instruction.
- Khaya is still untested; with a working key it can be compared with `eval/results/t-twi/run_eval.py`.
