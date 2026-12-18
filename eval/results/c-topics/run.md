---
title: Zero-shot topics for every linked speech (bge-small vs bge-base), and the procedure margin
stage: C
owner: Joseph (run by Claude)
metric: "bge-base: right topic for 42.5% of 1,808 on-topic speeches (bge-small 27.5%); when it names a real topic it is right 60.4% of the time; 70% of all speeches go to procedure; margin tuned on odd questions raised recall-style accuracy to 56.5% on even ones but lowered precision to 0.54, so the app keeps margin 0"
---

# Zero-shot topics for every linked speech

- **Issue:** #72 (the smaller version of #16, decision 0013)
- **Commands:**
  1. On Modal (L4): `modal run --detach deploy/modal_gpu.py --branch 72-stance-topics --name c-run2 --cmd "python repo/pipeline/stance/topics.py --table /vol/in/utterances_corpus.csv --out /vol/c-run2"` (the first run, `c-run`, was the same without saving similarities, plus the stance NLI job)
  2. `uv run python eval/results/c-topics/score.py data/topics > scores.json`
  3. `uv run python eval/results/c-topics/tune_margin.py data/topics bge-base > margin_bge-base.json` (and bge-small)
  4. `uv run python -m pipeline.stance.topics --counts data/topics --model bge-base --margin 0` → `common/topic_counts.csv`
- **Data:** the 168,289 linked speeches of 5 words or more (full corpus table, built 2026-12-04). Each speech's first 300 words.
- **Method:** cosine similarity between the speech and "topic: description" for the 15 topics of `common/topics.csv`, plus a "procedure" description (points of order, business of the House). Nearest wins. Models `BAAI/bge-small-en-v1.5` and `BAAI/bge-base-en-v1.5`.
- **Test set:** the 1,808 speeches `eval/questions.csv` marks relevant to a question, labelled with that question's topic (machine-drafted labels, `r-question-set`). Right = the assigned topic is one of the speech's topics.
- **Files:** `scores.json` (per model and per topic), `margin_*.json`, `gpu_run.log`, the scripts. Assignments and similarities stay in `data/topics/` (speech IDs from the corpus, not committed); `common/topic_counts.csv` holds counts only.
- **Cost:** two L4 runs of about 25 minutes each, about US$0.70 in all on Modal; no Claude calls.

## Result

| | bge-small | bge-base |
|---|---|---|
| On-topic speeches given their topic (margin 0) | 27.5% | **42.5%** |
| On-topic speeches sent to procedure | 225 | 534 |
| All speeches sent to procedure | 56% | 70% |

bge-base per topic ranges from 0.07 (corruption and accountability; foreign affairs and trade) to 0.69 (economy and budget), see `scores.json`.

**The procedure margin.** "Procedure" swallows 534 on-topic speeches, so we tried sending a speech there only when it beats the best real topic by a margin, chosen on odd-numbered questions and reported on even ones:

| Margin | Even-question accuracy | Precision when a real topic is named | All speeches to procedure |
|---|---|---|---|
| 0 | 46.8% | **0.604** | 70% |
| 0.03 | — | 0.573 | 58% |
| 0.06 | — | 0.554 | 44% |
| 0.13 (best on odd questions) | 56.5% | 0.537 | 10% |

The precision and "to procedure" columns were not saved to a file in this folder; `margin_bge-base.json` holds the accuracies and the procedure share at the chosen margin.

The tuned margin looks better on accuracy, but the test set has only on-topic speeches, so it rewards never saying "procedure". At 0.13 the procedural remarks of a party leader flood one topic (Haruna Iddrisu showed 1,529 "local government" speeches). For a chart of counts, how often a named topic is right matters more, so **the app uses margin 0**.

## What it shows

- **Zero-shot topics are rough.** About 6 in 10 named topics are right; some topics (corruption, foreign affairs) are rarely found. The chart is labelled as a rough picture.
- **The larger embedding model is clearly better** (42.5% vs 27.5%).
- **Most speech in Parliament is procedure** (70% at margin 0), which is believable but not measured: there is no labelled set of procedural speeches.

## Limits

- Labels come from the question set, which is machine-drafted and covers 26 MPs.
- Only the opening 300 words are read; a long speech that turns to a topic later is missed.
- Sanity check of the chart: Haruna Iddrisu's top topics are agriculture, economy and budget, local government; agriculture first may be noise. No coherence score: there are no discovered topics to score, only the 15 fixed ones.
- The fuller plan (BERTopic mapped to the 15 topics, #16) was not attempted.
