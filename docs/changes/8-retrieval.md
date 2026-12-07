---
title: Retrieval: BM25, stemming, dense, hybrid, rerankers compared (#8)
owner: Joseph Etse (slot R).
issue: "#8"
pr: "#61"
ai-use: Claude (an agent, then the main session) wrote the scorer, the retrieval code and the GPU job, and ran both halves.
---

# Retrieval: BM25, stemming, dense, hybrid, rerankers compared (#8)

## What changed

- **Scorer:** `eval/results/r-retrieval/score.py` gives Recall@10, nDCG@10, MRR@10 and top-1 AUC on `eval/questions.csv`, MP-filtered.
- **Rankings compared:** BM25, BM25 + stemming, dense (bge-small and bge-base), hybrid (RRF), and rerankers (MiniLM and bge-reranker).
- **Code:** `pipeline/retrieval/dense.py`, `hybrid.py` and `dense_kaggle.py` (the GPU job). `bm25.py` gets an optional `stem=True`, off by default.
- **`deploy/modal_gpu.py`:** runs any branch's GPU job on a Modal L4 with no queue. Its whole output is logged to a volume.

## Who did it

Joseph Etse (slot R).

## AI use

Claude (an agent, then the main session) wrote the scorer, the retrieval code and the GPU job, and ran both halves.
- What AI did (which parts, which tool): Claude Code wrote the code and the tests, ran the CPU part locally and the GPU part on Modal, and wrote `run.md`.
- What I did myself: chose the variants to compare and approved the use of Modal.
- How I checked the AI's part: the scorer is unchanged between the CPU and GPU runs, sign tests are in `significance.txt`, and the GPU logs are committed. The labels are machine-drafted (#9), and `run.md` says so.

## Produced

`eval/results/r-retrieval/`: hybrid + MiniLM reaches nDCG@10 0.641 vs BM25's 0.426. Hybrid is better on 76 questions and worse on 11 (p = 4e-13). The app's choice between the methods will be a decision record.
