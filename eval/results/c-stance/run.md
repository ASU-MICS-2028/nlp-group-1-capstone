---
title: Zero-shot stance toward the government, Haiku vs DeBERTa NLI
stage: C
owner: Joseph (run by Claude)
metric: "macro-F1 vs Opus labels on 120 speeches: Haiku 5.5 zero-shot 0.792, DeBERTa-v3-large zero-shot NLI 0.522, always-neutral 0.170"
---

# Zero-shot stance toward the government

- **Issue:** #72 (the smaller version of #14/#15, decision 0013)
- **Commands:** `uv run python eval/results/c-stance/sample.py` (seed 72) → `uv run python eval/results/c-stance/label.py` → on Modal, `nli_modal.py` (in the `c-run` job, see `../c-topics/run.md`) → `uv run python eval/results/c-stance/score.py > scores.json`
- **Data:** `pairs.csv`: 8 speeches per topic, 120 in all, each one the question set (`eval/questions.csv`) marks relevant to a question on that topic, so every speech is on its topic. IDs only.
- **Task:** support / oppose / neutral toward the **government's** policy, actions or record on the topic, as the speaker's own position (`pipeline/stance/stance.py`, `DEFINITION`). "Stance toward a topic" alone has no meaning for a topic like health; in Ghana's Parliament the real divide is backing or criticising the government.
- **Reference:** Opus 5.5 with the same prompt (low effort). A `person` column in `labels.csv` overrides it where filled; none filled yet.
- **Methods:** Haiku 5.5, same prompt, thinking off. `MoritzLaurer/deberta-v3-large-zeroshot-v2.0` with three hypotheses ("The speaker supports / criticises / takes no side on the government's policy or record on {topic}"), first 350 words, on a Modal L4.
- **Files:** `pairs.csv`, `labels.csv`, `nli.csv`, `calls.log` (one line per Claude call with cost), `scores.json`, the scripts.
- **Cost:** US$0.62 (Opus US$0.60, Haiku US$0.015); DeBERTa ran inside the c-topics GPU job. A first attempt failed before any call: Opus refuses `thinking: disabled`, so Opus now thinks at low effort and Haiku keeps thinking off.

## Result

Reference labels: 38 support, 41 oppose, 41 neutral.

| Method | Macro-F1 | Accuracy |
|---|---|---|
| **Haiku 5.5, zero-shot** | **0.792** | **0.792** |
| DeBERTa-v3-large NLI, zero-shot | 0.522 | 0.533 |
| Always "neutral" | 0.170 | 0.342 |

Haiku's errors (rows: reference, columns: Haiku):

| | support | oppose | neutral |
|---|---|---|---|
| support | 31 | 3 | 4 |
| oppose | 0 | 37 | 4 |
| neutral | 3 | 11 | 27 |

## What it shows

- **Haiku is the app's stance method** (decision 0013): 0.79 macro-F1 for about US$0.0001 a speech, fast enough to label the 8 speeches of an answer live.
- **Haiku's main error is reading criticism into neutral speeches** (11 of 41). It never confuses oppose with support. For the reader that means "criticises" is sometimes too strong; "backs" is reliable (31 of 34 Haiku "support" labels are right).
- **Zero-shot NLI is far weaker** (0.52) and mixes support with oppose both ways (8 each way). Parliamentary speech is long and indirect; an NLI model trained on short premises loses the speaker's position.

## Limits

- The reference is a stronger model from the same family, not a person: these numbers are agreement with Opus. A person's check of a sample is still to do.
- 120 speeches: a difference of about 0.1 macro-F1 is clear; smaller ones would not be.
- No fine-tuned model: the plan's fine-tuned DeBERTa (#14) needed ~500 person-labelled pairs (#15), which do not exist.
