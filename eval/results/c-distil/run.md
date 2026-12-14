---
title: Training labels for the small stance model, and the baselines it must beat
stage: C
owner: Eric Sunu (run by Claude)
metric: "1,980 speeches labelled by Haiku 5.5 for US$0.22: 677 support, 628 oppose, 675 neutral; on the 120 test pairs a guess from the speaker's party alone scores macro-F1 0.529, zero-shot NLI 0.523, Haiku 0.818"
---

# Training labels for the small stance model

- **Issue:** #83 (decision 0016). The model itself is not trained yet; its scores will be added here.
- **Commands:** `uv run python eval/results/c-distil/sample.py` → `uv run python eval/results/c-distil/label.py 100` (pilot) → `uv run python eval/results/c-distil/label.py` (the rest) → `uv run python eval/results/c-distil/score.py > eval/results/c-distil/scores.json`
- **Data:** the corpus table (2005 to July 2024, remapped 13 Dec 2026) and the Daily Reports table (September 2024 to November 2026). Corpus topics come from `data/topics/assign_bge-base.csv` (#72); the Daily Reports got theirs in `sample.py` with the same code.
- **Sample (seed 83):** 33 speeches for each of the 15 topics under each of the four governments since 2005, 1,980 in all: 1,483 from the corpus, 497 from the Daily Reports, 455 MPs. Only speeches linked to an MP, of 40 words or more. Every sitting day in the stance test set is left out, not only the 120 test pairs.
- **Labels:** Haiku 5.5 with the app's stance prompt (`pipeline/stance/stance.py`, v3: date, government, speaker, party), first 4,000 characters of each speech.
- **Files:** `train_pairs.csv` (the sample), `train_labels.csv` (the labels), `calls.log` (one line per call, with its cost), `scores.json`, `topic_precision.log`, the scripts. IDs and labels only, no speech text.
- **Cost:** 1,980 calls, US$0.223. The limit in `label.py` was US$0.50. No call failed.

## Result

| Labels | Speeches | support | oppose | neutral |
|---|---|---|---|---|
| **All** | 1,980 | 34% | 32% | 34% |
| Speaker's party governs | 1,100 | 58% | 6% | 35% |
| Speaker in opposition | 880 | 4% | 63% | 32% |
| Corpus | 1,483 | 35% | 32% | 33% |
| Daily Reports | 497 | 32% | 30% | 38% |

The rule for going on after the pilot was set before it ran: neutral under about 50%, support and oppose 15% or more each. The pilot gave 34 / 36 / 30, so the other 1,880 were labelled.

**What the model must beat** (120 test pairs, Opus v3 labels, `scores.json`):

| Method | Macro-F1 | Accuracy |
|---|---|---|
| Haiku 5.5, zero-shot | 0.818 | 0.825 |
| **Party only: governing party = support, opposition = oppose** | **0.529** | **0.675** |
| DeBERTa-v3-large NLI, zero-shot | 0.523 | 0.533 |

## What it shows

- **The labels are balanced** without any correction, and close to the test set's own mix (41 support, 43 oppose, 36 neutral).
- **The party alone does as well as zero-shot NLI** without reading a word. A model that is given the party can look good for the wrong reason, so the ablation must show what the speech adds over 0.529.
- **Drawing from the better-scored half of each group** gives more speeches that are on their topic (`topic_precision.log`: right 49%, 55%, 65%, 74% from the lowest quarter of scores to the highest).

## Limits

- The teacher is Haiku, which agrees with Opus at 0.818 on the test set; the model can learn its mistakes.
- The topic precision was measured on corpus speeches only. The Daily Reports topics are unmeasured.
- 210 of the 1,980 speeches are longer than the 4,000 characters Haiku reads.
- The test set has no speech from 2025 or 2026, so no score here says anything about those years.
