---
title: Zero-shot stance toward the government, Haiku vs DeBERTa NLI
stage: C
owner: Joseph (run by Claude)
metric: "macro-F1 vs Opus labels on 120 speeches, both told the date, the government, the speaker and their party (v3): Haiku 5.5 zero-shot 0.818, DeBERTa-v3-large zero-shot NLI 0.523"
---

# Zero-shot stance toward the government

- **Issue:** #72 (the smaller version of #14/#15, decision 0013)
- **Commands:** `uv run python eval/results/c-stance/sample.py` (seed 72) → `uv run python eval/results/c-stance/label.py` (v2 passes each speech's date; v3 also the speaker and their party) → on Modal, `nli_modal.py` (in the `c-run` job, see `../c-topics/run.md`) → `uv run python eval/results/c-stance/score.py > scores.json`
- **Data:** `pairs.csv`: 8 speeches per topic, 120 in all, each one the question set (`eval/questions.csv`) marks relevant to a question on that topic, so every speech is on its topic. IDs only.
- **Task:** support / oppose / neutral toward the **government's** policy, actions or record on the topic, as the speaker's own position (`pipeline/stance/stance.py`, `DEFINITION`). "Stance toward a topic" alone has no meaning for a topic like health; in Ghana's Parliament the real divide is backing or criticising the government.
- **Reference:** Opus 5.5 with the same prompt (low effort). A `person` column in `labels.csv` overrides it where filled; none filled yet.
- **Methods:** Haiku 5.5, same prompt, thinking off. `MoritzLaurer/deberta-v3-large-zeroshot-v2.0` with three hypotheses ("The speaker supports / criticises / takes no side on the government's policy or record on {topic}"), first 350 words, on a Modal L4.
- **Files:** `pairs.csv`, `labels.csv`, `nli.csv`, `calls.log` (one line per Claude call with cost), `scores.json`, the scripts.
- **Cost:** about US$2.0 in all: v1 US$0.62 (Opus US$0.60, Haiku US$0.015), the v2 re-run US$0.64, the v3 re-run US$0.68 and the v3 Haiku variants about US$0.05 (`calls_v1.log`, `calls_v2.log`, `calls.log`, `variants_v3.log`); DeBERTa ran inside the c-topics GPU job. A first attempt failed before any call: Opus refuses `thinking: disabled`, so Opus now thinks at low effort and Haiku keeps thinking off.

## Result

**Shipped (v3, 11 Dec, `scores.json`):** scored against the v3 Opus labels (41 support, 43 oppose, 36 neutral). v3 is described below, after v2.

| Method | Macro-F1 | Accuracy |
|---|---|---|
| **Haiku 5.5, zero-shot (shipped)** | **0.818** | **0.825** |
| DeBERTa-v3-large NLI, zero-shot | 0.523 | 0.533 |
| Always "neutral" | 0.154 | 0.300 |

**v2 (10 Dec; replaced by v3 on 11 Dec, below):** the prompt now gives the speech's date and the party in government then, and says that attacking an earlier government while defending this one is support. Without it, Haiku read Finance Minister Ato Forson defending the new NDC government on galamsey (28 Mar 2025) as opposing the government (`date_check.log`: oppose without the date, support with it). Opus and Haiku were both re-run on the same 120 pairs (US$0.64); the dates changed 11 of Opus's labels and 15 of Haiku's. v1 files are kept as `labels_v1.csv`, `calls_v1.log`, `scores_v1.json`.

Reference labels (v2): 41 support, 43 oppose, 36 neutral.

| Method | Macro-F1 v2 (with date) | Accuracy v2 | Macro-F1 v1 (no date) |
|---|---|---|---|
| Haiku 5.5, zero-shot | 0.849 | 0.850 | 0.792 |
| DeBERTa-v3-large NLI, zero-shot (never sees the date) | 0.538 | 0.550 | 0.522 |
| Always "neutral" | 0.154 | 0.300 | 0.170 |

Haiku's errors, v2 (rows: reference, columns: Haiku):

| | support | oppose | neutral |
|---|---|---|---|
| support | 36 | 2 | 3 |
| oppose | 1 | 36 | 6 |
| neutral | 2 | 4 | 30 |

## What it shows

- **Haiku is the app's stance method** (decision 0013): 0.818 macro-F1 with the shipped v3 prompt, for about US$0.0001 a speech, fast enough to label the 8 speeches of an answer live.
- **"The government" has to be pinned to a date.** Power changed hands in 2009, 2017 and 2025, so the same words ("this government failed on galamsey") back or attack the government depending on when they were said. Giving the date lifted agreement from 0.79 to 0.85.
- **Support and oppose are rarely swapped** (3 of 120); most errors are between a side and neutral. In v1 the main error was reading criticism into neutral speeches (11 of 41); in v2 it is 4 of 36.
- **Zero-shot NLI is far weaker** (0.54 in v2, 0.52 in v3) and mixes support with oppose both ways (10 and 9). Parliamentary speech is long and indirect; an NLI model trained on short premises loses the speaker's position.

## v3: the speaker and their party (2026-12-11)

On the live site, Finance Minister Ato Forson's 2025 Mid-Year Review (NDC, in government) was labelled "criticises the government": the first 4,000 characters are all about the previous administration's debts, and the model was never told who was speaking. Two changes in `pipeline/stance/stance.py`: the prompt now gives the speaker and whether their party governs, and the definition says the government is the one in office on the date and that a governing-party speaker blaming the previous administration is support. On that speech: oppose, oppose, neutral before; support three times out of three after.

Re-run on the same 120 pairs, Opus (the reference) and Haiku both with the v3 prompt (US$0.68, `calls.log`; v2 files kept as `*_v2`):

| Haiku version, scored against the v3 Opus labels | Macro-F1 |
|---|---|
| v2 prompt (date and government only) | 0.807 |
| v3 new definition, no speaker | 0.768 |
| v3 speaker, no party | 0.813 |
| v3 speaker, party only when it governs | 0.822 |
| **v3 speaker and party (shipped)** | **0.818** |

Against its own (v2) reference v2 Haiku scored 0.849; the reference changed with the prompt (Opus changed 7 of 120 labels), so compare within the table. The speaker variants are within one or two speeches of each other; the shipped one is kept. Telling Haiku a speaker is in opposition makes it call more neutral speeches "oppose" (11 of 36, from 4). None of the 120 pairs is from 2025 (the latest is 20 Mar 2024), so this set cannot show the Forson case itself. `variants_v3.log` has the Haiku-only runs (about US$0.05).

## Limits

- The reference is a stronger model from the same family, not a person: these numbers are agreement with Opus. A person's check of a sample is still to do.
- 120 speeches: a difference of about 0.1 macro-F1 is clear; smaller ones would not be.
- No fine-tuned model in this run: the plan's fine-tuned DeBERTa (#14) needed ~500 person-labelled pairs (#15), which do not exist. Eric's DeBERTa-v3-base trained on 1,980 Haiku labels instead (#83) is in [`../c-distil/run.md`](../c-distil/run.md): macro-F1 0.697 on these 120 speeches.
