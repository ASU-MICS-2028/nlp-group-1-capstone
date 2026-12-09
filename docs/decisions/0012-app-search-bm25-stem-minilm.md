---
title: The app searches with stemmed BM25 reranked by MiniLM
status: Accepted
date: 2026-12-09
decided-by: Joseph
ai-use: Claude ran the #8 comparison, set out the options and made the change; Joseph chose
---

# 0012. The app searches with stemmed BM25 reranked by MiniLM

## Context

The app searched with plain BM25 since day 1 (decision 0003). The #8 comparison ([r-retrieval](../../eval/results/r-retrieval/run.md)) measured better options on the same 93 questions, filtered to the MP as the app searches. The server is one e2-medium VM with 4 GB and no GPU (decision 0008).

## Options considered

- **Plain BM25 (keep):** nDCG@10 0.426. Nothing to change.
- **BM25 + stemming, then the MiniLM cross-encoder (`cross-encoder/ms-marco-MiniLM-L-6-v2`) on the top 50:** 0.597, better on 71 questions and worse on 16 (p = 2e-9). No corpus embeddings; about 1.6 s a question on a laptop CPU. Adds PyTorch (CPU build, about 200 MB) and PyStemmer.
- **Hybrid (BM25 + bge-base embeddings) then MiniLM:** 0.641, better than the option above on 45 questions vs 18 (p = 0.0009). Needs all 326,637 speeches embedded (about 10 GPU minutes) and a 0.5 to 1 GB vector index held in the 4 GB VM next to the speeches.

## Decision

Stemmed BM25's top 50, reranked by MiniLM on the CPU. Hybrid is better but its memory cost on this VM, and the embedding step on every corpus rebuild, are not worth 0.04 nDCG four days before the deadline.

## Consequences

- `python -m pipeline.retrieval.bm25` now builds a stemmed index; the server's setup script rebuilds it on the next deploy.
- The first search after a restart loads the model (a few seconds); later ones take about 1 to 2 s.
- The reranker's top score separates no-answer questions well (AUC 0.92 in #8). The app could use it to say "nothing found"; not done yet.
- Hybrid stays the stronger option if the app moves to a bigger server.
