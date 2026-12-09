---
title: Smoke test of the app's new search (stemmed BM25 + MiniLM reranker)
stage: A
owner: Joseph (run by Claude)
metric: "1 real query returned 8 reranked speeches by the right MP in 1.6 s on a laptop CPU (first call); quality numbers are in r-retrieval"
---

# Smoke test of the app's new search

- **Issue:** #66 (decision 0012)
- **Command:** the snippet in the PR: `reranked_search(BM25Search(data/index/bm25_stem).search, texts, CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2", device="cpu").predict)` for one question
- **Data:** full corpus table, stemmed index built during #8
- **Output:** [smoke.log](smoke.log)

This checks only that the wiring works end to end. How well the search ranks was measured in [r-retrieval](../r-retrieval/run.md) (nDCG@10 0.597 vs 0.426). One timing on a laptop is not a speed test; the VM's speed is checked after deploying.
