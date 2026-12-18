---
title: A smaller, zero-shot stance and topics stage, built by Joseph
status: Accepted
date: 2026-12-10
decided-by: Joseph
ai-use: Claude proposed the smaller version and ran the comparisons; Joseph chose to build it on 9 Dec
---

# 0013. A smaller, zero-shot stance and topics stage

## Context

Slot C (stance and topics over time, #14–#16, Eric) had no work pushed by 9 December, four days before the deadline, and the app and report both need it. The planned version fine-tunes DeBERTa on ~500 person-labelled pairs and runs BERTopic; neither the labels nor the time exist.

## Options considered

- **Wait for the full version:** risks no stance or topics at all in the app and report.
- **Label every speech with an LLM:** 168,289 linked speeches with Haiku is about US$7 and a few hours; good topics, but most of a day's budget headroom for a chart.
- **Zero-shot (chosen):** topics by embedding similarity to the 15 fixed topic descriptions, on a Modal L4 (minutes, under US$1); stance by Haiku zero-shot on the speeches an answer shows, live. Measured in `eval/results/c-topics/` and `eval/results/c-stance/`.

## Decision

- **Stance** is support / oppose / neutral toward the **government's** policy or record on the topic. The app labels each shown speech with Haiku 5.5 zero-shot (macro-F1 0.79 against Opus; zero-shot DeBERTa NLI scored 0.52).
- **Topics**: bge-base embeddings of each speech's first 300 words, nearest of the 15 topics or "procedure"; per-MP counts by year are committed in `common/topic_counts.csv` (numbers only) and shown as a chart. Accuracy is in `c-topics/run.md` and the app says the chart is rough.
- If Eric's fuller work lands, it replaces this behind the same functions (`stance`, `topics`).

## Consequences

- Each answer costs about US$0.001 more (8 Haiku calls), under the US$2 daily cap; a failed call drops only that speech's label.
- The topic chart is a rough picture, not a measurement; the report must say so.
- No person-labelled stance set exists; the numbers are agreement with Opus.

## Later (notes added 18 Dec 2026, #142; the decision above stands as written)

- The shipped stance prompt is v3 (11 Dec: the date, the government, the speaker and their party). On Opus labels made with it, Haiku scores macro-F1 0.818 and zero-shot DeBERTa NLI 0.523 (`eval/results/c-stance/scores.json`); the 0.79 and 0.52 above are the first prompt's.
