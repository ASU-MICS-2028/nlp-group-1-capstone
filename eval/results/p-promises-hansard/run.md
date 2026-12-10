---
title: Promise tracking on the Daily Reports, Sep 2024 – Nov 2026
stage: P
owner: Joseph Etse (run by Claude)
metric: "819 candidate sentences → 181 Haiku pledges → 119 confirmed by Sonnet, from 38 MPs; 114 later mentions for 58 of them; US$0.44"
---

# Promise tracking on the Daily Reports (#87)

- **Issue:** #87. Same method as the corpus run (`../p-promises/`, decision 0010), on `data/utterances_hansard.csv` (#32).
- **Commands** (each step as in `../p-promises/run.md`, with `PROMISES_SOURCE=hansard`):
  `extract submit` → `collect` → `verify` → `collect-verified` → `followups submit` → `collect` → `verify` → `collect-verified`.
  Output (git-ignored, it quotes the Daily Reports): `data/promises_hansard/pledges.jsonl`, `followups.jsonl`.
- **Later speeches** come from the whole search index (corpus and Daily Reports), dated on or after the pledge.
- **Settings and prompts:** unchanged from v3 of the corpus run (Haiku 5.5 decides, Sonnet 5.5 re-checks what Haiku kept).

## Results

| Step | Corpus 2005–Jul 2024 (`../p-promises/`) | Daily Reports Sep 2024–Nov 2026 |
|---|---|---|
| Linked speeches searched | 173,052 | 23,485 |
| Commitment-sounding candidates | 2,569 | 819 |
| Pledges Haiku kept | 451 | 181 |
| Pledges Sonnet confirmed | 229 (91 MPs) | 119 (38 MPs) |
| Later mentions confirmed | 201 | 114 (for 58 pledges) |

Later mentions, by label (Sonnet's, after re-checking 136 Haiku links): 68 reported in progress, 25 promised again, 16 reported not done, 5 reported done. All 114 are in the Daily Reports themselves.

Per step: Haiku pledges US$0.04, Sonnet pledge re-check US$0.20, Haiku follow-ups US$0.03, Sonnet follow-up re-check US$0.17.

Who: nearly all Daily Report pledges are the government's, made by ministers (116 of 119): the Finance Minister's budget statements, the Majority Leader, the Education and Roads Ministers. Examples: build the last road link from Bolgatanga to Wa (Mahama Ayariga, Jul 2025); upgrade 30 Category C schools to Category B (Ato Forson, Nov 2025).

**Cost:** US$0.44 in all (Haiku and Sonnet batch calls), on the backup key after the main key ran out of credit.

## Limits

- Not scored separately: the method and prompts are the ones measured on the corpus (pledge precision 0.75, link precision 0.78, Opus labels, `../p-promises/`), and the Daily Report text is cleaner than the corpus text.
- The window is short: a pledge from 2025 has at most about a year of later speeches, so "nothing found" is the usual result.
