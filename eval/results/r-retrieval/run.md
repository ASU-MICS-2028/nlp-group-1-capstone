---
title: Retrieval compared on the question set (BM25 vs BM25 with stemming; dense, hybrid and reranker pending on Kaggle)
stage: R
owner: Joseph Etse
metric: "nDCG@10 BM25 0.426, BM25+stemming 0.446 (MP-filtered, 93 answered questions); GPU methods pending"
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

## Pending on Kaggle (GPU, decision 0006)

With the MP filter, only the 26 eval MPs' searchable speeches need embedding: **72,716 speeches (57 MB of text), 84,489 chunks** of at most 300 words (a speech scores as its best chunk). Nothing was embedded on the laptop.

`pipeline/retrieval/dense_kaggle.py` writes these rankings for `score.py`:

| Method | What |
|---|---|
| `dense_bge-small`, `dense_bge-base` | `BAAI/bge-small-en-v1.5` (33M parameters, 384-d) and `BAAI/bge-base-en-v1.5` (110M, 768-d): small, strong English retrievers (MTEB retrieval about 52 and 53), fast enough to encode a query on the app's CPU, MIT licence. e5-base-v2 is similar in score; bge was picked because one model family gives a clean small-vs-base comparison. |
| `hybrid_bge-small`, `hybrid_bge-base` | Reciprocal rank fusion (k = 60) of BM25+stemming top 50 and dense top 50: ranks only, so BM25 and cosine scores need no common scale. |
| `rerank_minilm_*`, `rerank_bge-reranker_*` | Cross-encoders `cross-encoder/ms-marco-MiniLM-L-6-v2` (22M, fast) and `BAAI/bge-reranker-base` (278M, stronger) re-scoring the top 50 of BM25+stemming and of the bge-base hybrid. |

**Expected cost:** 0.5 to 1 GPU hour of the free Kaggle T4 quota, US$0.

**Lead's steps:**
1. Upload `data/kaggle/speeches.csv` (written by command 1 above; columns utt_id, mp_id, text; 72,716 rows) as a **private** Kaggle dataset. It is corpus text under CC BY-NC-ND: never public, never in git.
2. New Kaggle notebook: accelerator **GPU T4**, internet **on**, attach the dataset. Run:
   ```
   !git clone -b 8-retrieval https://github.com/ASU-MICS-2028/nlp-group-1-capstone repo
   !cd repo && python -m pipeline.retrieval.dense_kaggle --speeches /kaggle/input/<dataset>/speeches.csv --out /kaggle/working
   ```
3. Download `/kaggle/working/rankings/*.csv` and `kaggle_run.log` into `eval/results/r-retrieval/` (`rankings/` and the folder itself). The `index_*` folders are corpus-derived embeddings: keep them in `data/` only, if at all.
4. Run command 2, add the rows to the table above with the real GPU time from `kaggle_run.log`, and pick the winner by nDCG@10.

## Limits

- **Labels are machine-drafted and incomplete** (`eval/results/r-question-set/run.md`): about 1 in 10 "relevant" may be a near-miss, and an unlabelled hit counts as wrong here though it may be relevant. Numbers are lower bounds, fair between methods except for the plain-BM25 pooling bias noted above. Dense methods may find relevant speeches no pool source saw, which this set would score as misses.
- 93 answered questions: differences under about 0.02 nDCG are within noise.
- Stemming is not in the app yet: adopting it needs PyStemmer as a dependency (with a decision record) and a rebuilt index; wait for the Kaggle results first, since the winner may be hybrid.
- The app would need the **whole** corpus embedded (326,637 speeches, about 4.5x this run) before it can use dense or hybrid search for every MP.
