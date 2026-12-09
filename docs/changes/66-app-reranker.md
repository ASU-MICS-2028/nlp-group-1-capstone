---
title: #66 App search: stemmed BM25 + MiniLM reranker
owner: Joseph (lead), with Claude.
issue: "#66"
pr: "#67"
ai-use: Claude wrote the change, the test and the decision record; Joseph chose the option.
---

# #66 App search: stemmed BM25 + MiniLM reranker

## What changed

- The app now searches with stemmed BM25 (top 50), then reranks with the MiniLM cross-encoder on the CPU (decision 0012). In #8 this scored nDCG@10 0.597, against 0.426 for plain BM25.
- `python -m pipeline.retrieval.bm25` builds a stemmed index, so the server's setup script rebuilds it on the next deploy.
- Added PyTorch (CPU build on Linux, through the PyTorch CPU index), sentence-transformers and PyStemmer.
- README: removed "Who does what", because the issues already say who does what. Filled "Results at a glance" from the saved runs.

## Who did it

Joseph (lead), with Claude.

## AI use

Claude wrote the change, the test and the decision record; Joseph chose the option.
- Claude: `reranked_search` and its test, the app wiring, the dependency setup, decision 0012, the smoke test, the README edits.
- Joseph: chose stemmed BM25 + MiniLM over hybrid; asked for the README section to be removed.
- Checked: 153 tests pass. One real query returned 8 reranked speeches by the right MP in 1.6 s on the laptop's CPU (eval/results/a-app-reranker/).

## Produced

- docs/decisions/0012-app-search-bm25-stem-minilm.md
- eval/results/a-app-reranker/ (run.md, smoke.log)
