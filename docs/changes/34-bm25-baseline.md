---
title: BM25 baseline search() over the utterance table
owner: Joseph Etse (standing in for Michael while he finishes Prosit 3; Michael owns slot R)
issue: "#34"
pr: "#35"
ai-use: Claude wrote the BM25 module, tests and timing script and ran them; Joseph reviewed the sample results.
---

# BM25 baseline search() over the utterance table

## What changed

`search(query, mp_id=None, k=10) -> list[Hit]` (decision 0003) now works on the real 2005–2024 table, so G (#12) and the app (#19) can build on real results.

- `uv run python -m pipeline.retrieval.bm25` builds a BM25 index (`bm25s`) into git-ignored `data/index/bm25/` in about 20 s. `from pipeline.retrieval.bm25 import search` loads it once.
- The MP filter is applied **before** taking the top k, so a quiet MP's speeches aren't crowded out. An MP with no matching speech gets `[]`, never someone else's speeches.
- Speeches under 5 words ("Order!", "Hear! Hear!") stay in the table but are not searchable.
- Speed and six sample queries are saved in `eval/results/r-bm25-baseline/`. Quality (recall, nDCG) waits for #9's questions and is compared with dense, hybrid and reranked search in #8.

## Who did it

Joseph Etse (standing in for Michael while he finishes Prosit 3; Michael owns slot R)

## AI use

- Claude wrote the BM25 module, tests and timing script and ran them; Joseph reviewed the sample results.

- What AI did: Claude Code wrote `pipeline/retrieval/bm25.py`, 5 tests (seen failing first), and the timing run.
- What I did myself: chose BM25 first so the other slots are unblocked, and reviewed the sample hits.
- How I checked: 76/76 tests pass; the timing run shows on-topic top hits for the sample queries; the limits are listed in `run.md`.

## Produced

- [eval/results/r-bm25-baseline/](eval/results/r-bm25-baseline/run.md)
