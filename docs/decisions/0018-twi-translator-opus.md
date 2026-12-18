---
title: Translate Twi questions and answers with Claude Opus
status: Accepted
date: 2026-12-17
decided-by: Joseph Delali Kodzo Etse (lead), from Alice Kara-Acquah's #81 comparison
ai-use: Claude Code ran the comparison and wrote this record; the choice follows the measured numbers
---

# 0018. Translate Twi questions and answers with Claude Opus

## Context

The app can take a question in Twi (#81). The speeches are in English, so the question is translated to English before the search and the checked answer is translated back. The translator had to be picked.

## Options considered

Each of 30 Twi questions was translated and searched for the same MP; we counted how often the top 3 speeches matched the English question's ([learning](../../learnings/opus-translates-twi-questions-best-for-search.md), [results](../../eval/results/t-twi/run.md)):

- No translation (search the Twi as typed): same top 3 0.03, overlap 0.24.
- Claude Haiku 5.5: 0.27, 0.48.
- Claude Opus 5.5: 0.60, 0.78.
- GhanaNLP Khaya: 0.30, 0.53 (measured 18 Dec 2026 through its web API, after the first key was refused with HTTP 401).

## Decision

Use Claude Opus 5.5 for both directions (`claude_translator(MODEL, ...)` in `app/service.py`).

## Consequences

Opus costs more per call than Haiku (US$4 / 20 against 0.10 / 0.50 per million tokens), but a question and a short answer are a few hundred tokens, and the daily spend cap still applies. The answer going back into Twi has not yet been rated by native speakers; if the ratings come in, they may change this. Khaya, measured later, finds the same top 3 half as often as Opus, so it does not change this.

## Later (notes added 18 Dec 2026, #142; the decision above stands as written)

- The native-speaker ratings came in: every Haiku and Opus answer got 5 of 5 for meaning and fluency, so they do not change this. Meta's NLLB-200 was also measured on 18 Dec: same top 3 0.40 (600M) and 0.37 (3.3B), below Opus's 0.60 (`eval/results/t-twi/run.md`).
