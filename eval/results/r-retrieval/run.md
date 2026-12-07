---
title: Retrieval compared on the question set (BM25, stemming, dense, hybrid, rerankers)
stage: R
owner: Joseph Etse
metric: "nDCG@10 BM25 0.426, BM25+stemming 0.446, hybrid bge-base 0.618, hybrid + MiniLM reranker 0.641, BM25+stemming + MiniLM reranker 0.597 (MP-filtered, 93 answered questions)"
ai-use: Claude (as the agent doing #8) wrote the scorer, the ranking scripts, the Kaggle script and this file, and ran the CPU part
---

# Retrieval compared on the question set

- **Issue:** #8
- **Commands:** (data from the main checkout; `<data>` is the folder holding `utterances_corpus.csv` and `index/bm25/`)
  1. `uv run --with PyStemmer python eval/results/r-retrieval/bm25_rankings.py --data <data>` (under `/usr/bin/time -l`, log in `bm25_rankings.log`): builds the stemmed index into `<data>/index/bm25_stem/`, writes `rankings/bm25.csv` and `rankings/bm25_stem.csv`, and writes `<data>/kaggle/speeches.csv` for the GPU run.
  2. `uv run python eval/results/r-retrieval/score.py > eval/results/r-retrieval/scores.json` (scores every file in `rankings/`).
- **Data:** `eval/questions.csv` (#9: 103 questions, 26 MPs, 93 answered, 10 with no answer); `data/utterances_corpus.csv` built 2026-12-04 from the full corpus (#6); plain BM25 index from #34.
- **Settings:** `bm25s` 0.3.17, default parameters, English stopwords, speeches under 5 words not indexed; stemming is PyStemmer's Snowball English. Every search is **filtered to the question's MP**, as the app searches. Top 50 kept per question.
- **Files:** `score.py` (metrics), `bm25_rankings.py`, `rankings/*.csv` (qid, rank, utt_id, score), `scores.json` (means and per question), `bm25_rankings.log`.
- **Cost:** none (laptop CPU: 28 s, 1.6 GB peak memory, mostly building the stemmed index of 326,637 speeches).

## Metrics

On the 93 answered questions: **Recall@10** (share of the labelled speeches in the top 10), **nDCG@10** (binary gain; the ideal puts min(#relevant, 10) relevant speeches on top), **MRR@10** (1 / rank of the first relevant speech, 0 if none in the top 10). On the 10 no-answer questions: how many get **no hits** at all, and **AUC** of the top-1 score (the chance an answered question's best score beats a no-answer question's; 0.5 means a score threshold cannot tell them apart). The metric functions are tested in `tests/test_retrieval_eval.py`.

## Result (CPU)

| Method | Recall@10 | nDCG@10 | MRR@10 | No-answer Qs with no hits | Top-1 AUC |
|---|---|---|---|---|---|
| BM25 (as in the app) | 0.210 | 0.426 | 0.655 | 0 / 10 | 0.760 |
| BM25 + stemming | **0.227** | **0.446** | **0.672** | 0 / 10 | **0.779** |

In plain words: stemming ("roads" matches "road", "mining" matches "mine") is a small, steady gain on every metric. Per question it is better on 39, worse on 24 and equal on 30 (nDCG@10); a sign test gives p = 0.08, so the gain is likely but not proven on 93 questions. The labels were pooled partly from **plain** BM25's top 30, which favours plain BM25, so the stemmed gain is if anything understated.

Both still miss badly on some questions: 13 of 93 have nDCG@10 = 0 with either method. Recall@10 is low by design for wide questions (up to 66 relevant speeches; 10 hits can find at most 10).

**Refusal:** BM25 always returns something (every no-answer question shares some word with some speech by the MP), so the app cannot say "nothing found" from an empty result. A threshold on the top-1 score separates answered from no-answer questions with AUC about 0.77: useful as a hint, not reliable enough alone. Raw BM25 scores also grow with query length, which blurs any fixed threshold.

## Result (GPU)

Run on a Modal L4 (no queue; the Kaggle copy stayed queued) with `deploy/modal_gpu.py` on branch `8-retrieval` at
1607d81, on 2026-12-07: `modal_run.log` (everything printed, with `nvidia-smi` and the commit) and `gpu_run.log`
(timings). 72,716 speeches by the 26 eval MPs, cut into 84,489 windows of at most 300 words. About 10 minutes of GPU
work (bge-small embed 61 s, bge-base 120 s, rerankers 17 to 101 s) plus model downloads: under US$0.50.
Scored with the unchanged `score.py` (`scores.json`, `score.log`).

| Method | R@10 | nDCG@10 | MRR@10 | top-1 AUC |
|---|---|---|---|---|
| BM25 | 0.210 | 0.426 | 0.655 | 0.760 |
| BM25 + stemming | 0.227 | 0.446 | 0.672 | 0.779 |
| dense bge-small | 0.260 | 0.513 | 0.770 | 0.702 |
| dense bge-base | 0.299 | 0.558 | 0.793 | 0.755 |
| hybrid (RRF) bge-small | 0.308 | 0.585 | 0.829 | 0.785 |
| hybrid (RRF) bge-base | 0.328 | 0.618 | 0.822 | 0.841 |
| bge-reranker over BM25 + stemming | 0.279 | 0.518 | 0.773 | 0.826 |
| bge-reranker over hybrid bge-base | 0.286 | 0.529 | 0.780 | 0.809 |
| MiniLM reranker over BM25 + stemming | 0.314 | 0.597 | 0.839 | 0.923 |
| **MiniLM reranker over hybrid bge-base** | **0.346** | **0.641** | **0.880** | **0.930** |

Sign tests on per-question nDCG@10 (`significance.txt`):
- hybrid bge-base vs BM25 + stemming: better on 76, worse on 11, p = 4e-13.
- MiniLM over BM25 + stemming vs BM25 + stemming: better on 71, worse on 16, p = 2e-9.
- MiniLM over hybrid vs hybrid alone: 53 vs 38, p = 0.14, so the reranker adds nothing proven on top of hybrid.
- MiniLM over hybrid vs MiniLM over BM25 + stemming: 45 vs 18, p = 0.0009.

What it means:
- **Meaning beats word overlap, clearly**, and despite the labels favouring BM25 (half the pools came from its top 30).
- **The bigger reranker (bge-reranker-base) is worse than the small MiniLM one** here. It was trained on different
  data; it was not tuned, so this is not a general verdict.
- **The top-1 score now separates no-answer questions well** after MiniLM (AUC 0.92 to 0.93, from 0.78): the app could
  say "nothing found" from a low reranker score instead of always showing 8 speeches.
- **For the app:** MiniLM over BM25 + stemming needs no corpus embeddings and runs on the server's CPU (50 pairs a
  question); hybrid needs the whole corpus embedded (about 10 GPU minutes) and a 0.5 to 1 GB vector index in a 4 GB
  VM. Choosing between them is a decision record.

## Limits

- **Labels are machine-drafted and incomplete** (`eval/results/r-question-set/run.md`): about 1 in 10 "relevant" may be a near-miss, and an unlabelled hit counts as wrong here though it may be relevant. Numbers are lower bounds, fair between methods except for the plain-BM25 pooling bias noted above. Dense methods may find relevant speeches no pool source saw, which this set would score as misses.
- 93 answered questions: differences under about 0.02 nDCG are within noise.
- Stemming is not in the app yet: adopting it needs PyStemmer as a dependency (with a decision record) and a rebuilt index; wait for the Kaggle results first, since the winner may be hybrid.
- The app would need the **whole** corpus embedded (326,637 speeches, about 4.5x this run) before it can use dense or hybrid search for every MP.
