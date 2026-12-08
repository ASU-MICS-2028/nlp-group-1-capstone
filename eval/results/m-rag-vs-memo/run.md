---
title: RAG vs MeMo on the same 22 questions, with and without distractor speeches
stage: M
owner: Joseph Etse
metric: "claims a speech supports: MeMo 2/110 and 3/117, RAG 51/68 to 81/103; answers correct or partly correct: MeMo 5/22 and 4/22, RAG 10/22 to 16/22 (Opus judge)"
ai-use: Claude wrote the runner, ran it, and wrote this file; Opus 5.5 judged every answer
---

# RAG vs MeMo on the same 22 questions

- **Issue:** #11; plan in #10 and #11; paper note `knowledge/sources/memo-paper.md`.
- **Code:** `pipeline/memo/compare.py` (RAG answers, MeMo answers, judging, scoring); `pipeline/memo/modal_memory.py`
  (the memory model on a Modal L4, so the Claude calls and the key stay on the laptop).
- **Questions:** the 22 questions of `eval/questions.csv` about the 5 subset MPs (`eval/results/m-memo/run.md`), each
  prefixed with "<name>, MP for <seat>:". Two (q093, q095) have no answer in the record.
- **Memory models:** the rank-64, 4-epoch adapters. The planned rank 8 x 2 epochs remembered only 33 and 35 of 200
  training questions (`eval/results/m-memo/probe_*.json`); the retry remembered 115 of 200 in both conditions.
- **Files:** `predictions_*.jsonl` (answers; MeMo's include the memory model's replies), `verdicts.json`,
  `scores.json` (v2, reported), `scores_v1.json`, `*.log`.

## Systems

| System | Knowledge | Speeches it can draw on |
|---|---|---|
| memo-0xN | Qwen2.5-1.5B + LoRA trained on 12,114 synthetic QA pairs; Opus asks it up to 8 questions | the 1,269 speeches that answer, or nearly answer, the 22 questions |
| memo-1xN | as above, 24,537 pairs | + 955 distractor speeches by 284 other MPs |
| rag-0xN | BM25 top 8 over the subset, no MP filter, then `cited.py` (Opus) | 1,269 |
| rag-1xN | same | 2,224 |
| rag-1xN-filtered | as the app: BM25 limited to the MP's own speeches | 2,224 |

The same Opus 5.5 at low effort writes every final answer, so the systems differ only in where the knowledge comes from.

## Results (Opus judge, v2)

| System | Correct | Partly | Wrong | Faithful claims | Traceable claims |
|---|---|---|---|---|---|
| memo-0xN | 0 | 5 | 17 | 2/110 (2%) | 1/110 |
| memo-1xN | 0 | 4 | 18 | 3/117 (3%) | 1/117 |
| rag-0xN | 2 | 9 | 11 | 62/76 (82%) | 62/76 |
| rag-1xN | 2 | 8 | 12 | 51/68 (75%) | 51/68 |
| rag-1xN-filtered | 3 | 13 | 6 | 81/103 (79%) | 81/103 |

- **Faithful:** the claim's cited speech, or one of the question's relevant speeches, supports it.
- **Traceable:** the claim's own citation supports it (RAG's `utt_id`; MeMo's MP + date lookup).
- **No-answer questions (q093, q095):** every RAG system refused both. Both MeMo systems answered both with claims
  (2 to 7 each), all unsupported.

## What it shows

1. **MeMo, at this scale, makes things up fluently.** The memory model answers every question with a date and
   quote-like details, often the right MP and topic but blended or invented content. For example, asked about road tolls it
   said that on 2018-06-07 he complained that tolls are collected on roads but not on bridges. Only 2 to 3% of
   MeMo's claims are supported by a speech, and it never says "I don't know".
2. **Remembering training questions is not the same as knowing the speeches.** The adapters passed the gate (58% of
   training questions answered with the right gist and date). New questions phrased differently get confident
   inventions anyway, so a pass on the gate did not predict usefulness.
3. **Distractors hurt RAG a little and MeMo not measurably.** RAG without the MP filter: 82% to 75% faithful, and
   correct or partly correct went from 11 to 10. MeMo was already near zero.
4. **The MP filter is what makes RAG good,** and it is what the app does: 16 of 22 correct or partly correct, against
   10 of 22 without it on the same speeches.
5. **Caveat on scale:** the paper's memory models are larger, trained with full fine-tuning on more data. This is
   "MeMo at Modal-L4 scale with LoRA", as the plan warned (#10, risk 1). With 22 questions, gaps under about 15 points
   are noise; the MeMo vs RAG gap (2% vs 75 to 82% faithful) is not.

## Judge versions

- **v1** (`scores_v1.json`) showed the accuracy judge only the first 5 relevant speeches by date, and some questions
  have up to 26. Correct RAG answers built from later speeches were marked wrong (for example q003 and q004).
- **v2** shows the relevant speeches the answer used first, then the rest, up to 6 at 1,500 characters each. It re-ran
  the accuracy and relevant-speech checks; the citation checks were unaffected and kept.
- RAG correct or partly correct (filtered) went from 8 to 16 of 22; MeMo's numbers barely moved.

## Cost

| Item | US$ |
|---|---|
| QA generation (Haiku) | 5.31 |
| RAG answers (66) and MeMo executive (44 runs, up to 3 Opus calls each) | about 3.5 (not metered separately) |
| Judges (v1 978 calls + v2 re-judge, Batch API) | 6.86 |
| **#11 total** | **about 15.7** (stop-and-ask limit 16) |

GPU, Modal L4: four training runs (2 x 19 min + 2 x 39 and 79 min, plus probes) and the memory server, about 4.5
hours, about US$3.60.
