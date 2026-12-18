---
title: BM25 baseline search over the corpus table (speed and sample results)
stage: R
owner: Joseph Etse
metric: "326,637 speeches indexed in 21 s; median query 0.6 ms (quality measured later in ../r-retrieval/: nDCG@10 0.426)"
---

# BM25 baseline: speed and sample results

- **Issue:** #34 (split from #8)
- **Command:** `PYTHONPATH=. uv run python eval/results/r-bm25-baseline/timing.py > eval/results/r-bm25-baseline/scores.json` (under `/usr/bin/time -l`, log in `build.log`)
- **Data:** `data/utterances_corpus.csv` built 2026-12-04 from the full corpus (#6)
- **Settings:** `bm25s` 0.3.17, default BM25 parameters, English stopwords, no stemming; speeches under 5 words are not indexed
- **Files:** `scores.json` (build and load time, six fixed queries with time and top hits), `build.log` (memory), `timing.py`
- **Cost:** none (laptop, about 30 s, 1.3 GB peak memory)

**Result:** 326,637 of 346,173 speeches are indexed (the rest are under 5 words). Building takes 21 s, loading 0.8 s, and a query 0.6 ms (median), with or without an MP filter. The top hits for the six sample queries are on topic for "galamsey", "free senior high school" and the MP-filtered queries.

**Limits:**
- No quality number yet: recall and nDCG need the labelled questions from #9, and are compared against dense, hybrid and reranked search in #8.
- Run-together words in the corpus ("Roads andHighways") hide matches from BM25 (decision 0005).
- A person Wikipedia spells two ways has two `mp_id`s (e.g. `kwaku-agyemang-kwarteng` and `kwaku-agyeman-kwarteng`, #17's known limit), so filtering by one id misses the other's speeches.
- "roads in Tamale" for Haruna Iddrisu ranks "I am MP for Tamale South" first: BM25 rewards rare words, not meaning.
