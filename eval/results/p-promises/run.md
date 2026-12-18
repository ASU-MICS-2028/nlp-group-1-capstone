---
title: Promise tracking, pledges and later mentions in Parliament
stage: P
owner: Joseph Etse
metric: "pledge precision 0.875, recall 0.78 within candidates; same-pledge link precision 0.89; person-checked labels (see j-jev-check)"
---

# Promise tracking (#25, decision 0010)

**Date:** 2026-12-06 · **Who:** Joseph, with Claude · **Cost:** about US$4.60 in all (three versions, Opus judging included)

## What runs

1. `pipeline/promises/candidates.py`: a keyword filter over the 173,052 linked speeches finds 2,569 commitment-sounding
   sentences from 370 MPs. No word boundaries: the corpus PDF text lost spaces at line breaks ("I willensure").
2. `pipeline/promises/extract.py`: Haiku 5.5 (Batch API) decides if each is a concrete pledge; Sonnet 5.5 re-checks
   the ones Haiku kept.
3. `pipeline/promises/followups.py`: BM25 finds the 5 most similar later speeches per pledge (any speaker); Haiku
   labels each pair; Sonnet re-checks the pairs Haiku kept.
4. `pipeline/promises/news.py`: live, in the app, per pledge on request (below).

Output (git-ignored, it quotes the corpus): `data/promises/pledges.jsonl`, `followups.jsonl`.

## How it is measured

`sample.py` draws 200 rows into `data/promises/label_sheet.csv`: 100 random candidate sentences, 50 random
commitment-sounding sentences the keyword filter dropped, and 50 random (pledge, later speech) pairs that BM25 proposed.
`score.py judge` has Opus 5.5 label every row; `score.py` scores, and a person's `gold` label overrides Opus's.
`labels*.csv` here keep the ids and labels only.

The table below uses Opus's labels. **Person check (2026-12-11, `../j-jev-check/run.md`):** Jev labelled every row too and Joseph decided the 22 disagreements; on those labels v3 scores pledge precision 0.875, recall 0.778, same-pledge link precision 0.889, status label accuracy 0.80 (`scores.json`).

## Results

| | v1 Haiku | v2 Haiku, stricter prompts | **v3 Haiku + Sonnet re-check** |
|---|---|---|---|
| Pledges kept / 2,569 candidates | 790 | 451 | **229** |
| Pledge precision | 0.55 | 0.54 | **0.75** |
| Pledge recall (within candidates) | 1.00 | 1.00 | 0.86 |
| Real pledges the keyword filter dropped | 1 of 50 | 0 of 50 | 0 of 50 |
| Later speech is about the same pledge (precision) | 0.50 | 0.50 | **0.78** |
| Status label agrees with Opus | 0.86 | 0.78 | 0.92 |
| Later mentions kept | 685 | 544 | **201** (for 116 pledges) |

- v1's sample (seed 554) is the one I read to rewrite the prompts, so v2 and v3 use a new draw (seed 2026). v2 and v3
  share it, so they compare directly.
- Stricter prompts did nothing for Haiku: it kept ministry plan language ("the Ministry will continue efforts to...")
  and linked any later speech on the same sector. A second, stronger model only on what Haiku kept fixed most of it
  for US$0.90, and Opus (the judge) is not the checker, so it is not marking its own work.
- 226 of the 229 pledges are made for the government, mostly by ministers presenting a budget or answering
  questions. MPs almost never pledge personally in Parliament: that is a finding, and it shapes the page (it shows the
  pledges of whichever MP is selected, with "for the government" marked).
- Status labels of the 201 later mentions: 116 in progress, 31 not done, 29 promised again, 25 done.

## Live news check

`news.py`: Opus 5.5 with web search, at most 3 searches, Ghanaian news first; an item is dropped unless its link was in
the search results; saved in `data/promise_checks.sqlite` for 30 days. On the Tamale–Yendi road it found the June 2022
sod-cutting and the ministry's progress figures, with 2 searches, for about US$0.18 (32k input tokens are mostly
search results). The newer `web_search_20260318` spent its search budget inside code execution and returned nothing;
`web_search_20250305` is used. Ghana is not an accepted search location, so the prompt names the news sites instead.

## Follow-ups

- Done: a person's labels on the sheet (11 Dec, see the person check above).
- Done: a sample of 20 news checks in `../p-news/`; a person has not yet read whether each item is relevant.
