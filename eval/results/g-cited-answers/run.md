---
title: Cited answers from retrieved speeches (Claude Opus 5.5)
stage: G
owner: Joseph Etse
metric: "63/63 claims cite a retrieved speech; 58/63 (92%) supported by a Claude judge; 3/3 off-topic refused; US$0.58"
---

# Cited answers from retrieved speeches

- **Issue:** #12
- **Command:** `PYTHONPATH=. uv run python eval/results/g-cited-answers/run_eval.py > eval/results/g-cited-answers/scores.json 2> eval/results/g-cited-answers/run.log`
- **Data:** `questions.csv` in this folder: 10 topics for MPs with many speeches, and 3 off-topic questions that must be refused. BM25 top 8 for each, filtered to the MP (`pipeline/retrieval/bm25.py`).
- **Settings:** `claude-opus-5-5`, effort low, JSON schema output, speeches cut to 3,000 characters. Judge: the same model, one call per claim, shown the claim and the cited speech text only.
- **Files:** `questions.csv`, `run_eval.py`, `scores.json` (every answer, claim and judge verdict), `run.log`
- **Cost:** US$0.58 for 13 answers and 63 judge calls, so about US$0.03 per answer. Total spent so far: US$0.58 (ceiling US$100, decision 0006).

**Result:**

| Check | Result |
|---|---|
| Claims citing a speech the writer was given | 63/63 |
| Claims the judge found supported | 58/63 (92%) |
| Off-topic questions refused | 3/3 |
| Real questions answered | 8/10 |

The two refused real questions were right to refuse. BM25's speeches by Ayariga mention electricity from biogas, not tariffs, and Banda's mention allowances for boards, not teachers. That is a retrieval miss (#8), not a writer fault.

**The 5 unsupported claims:**
- Four add a small detail the speech text does not state: a year ("2018 Budget", "2009 budget"), "road" contracts, or which minister a project progressed under. The years probably came from the sitting date in the prompt, which the judge did not see.
- One (q05) overstates: it turns one of several options the MP gave into the only fix.

**Limits:** one run, 13 questions, and the judge is the same model as the writer. A person has since checked them (`../j-jev-check/run.md`): 61 of 63 supported, 2 partly; Joseph accepted years implied by the sitting date. A stricter rule ("no detail the speech text does not state, not even a year") is the next thing to try, on this same set.
