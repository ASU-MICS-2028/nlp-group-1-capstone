---
title: Kaggle for GPU work, no laptop training, cost stated before every run
status: Accepted
date: 2026-11-30
decided-by: the group; ceiling set by Joseph (lead) on 2026-12-06
ai-use: Claude drafted from the approved design and Prosit 3's decision 0012
---

# 0006. Kaggle for GPU work, no laptop training, cost stated before every run

## Context

Stance fine-tuning (C), embedding the corpus (R) and the MeMo memory model (M) need a GPU. The answer writer (G) and MeMo's synthetic QA may use a paid LLM API. In Prosit 3 a laptop crashed during a local run.

## Options considered

- Members' laptops: free, but slow and it has crashed before.
- A paid GPU account: fast, but costs money and needs a key shared safely.
- **Kaggle free T4s, as in Prosit 3** (chosen).

## Decision

- GPU work runs on Kaggle free T4s. **No training or speed runs on a member's laptop.**
- Before any GPU run or paid API evaluation, the owner writes the expected cost (hours, USD) in the issue's Plan. After it, the real cost goes in the run's `run.md`.
- The LLM provider is chosen by G and recorded in its own decision; the key name in `.env.example` follows it.
- **API spending ceiling: US$100 in total for the whole project, for now** (set 2026-12-06). Every paid run adds its real cost to its `run.md`; stop and ask the group before a run that would take the total past it.

## Consequences

- Each member has their own weekly Kaggle GPU quota, so plan big runs early.
- The $100 ceiling covers development, evaluation and the live app together. The live app is capped at **US$2 a day** (set 2026-12-06; `DAILY_CAP_USD` in `app/service.py`, spend kept in `data/spend.json` on the server). After that it still shows the speeches, without summaries, until the next day.

## Later (notes added 18 Dec 2026, #142; the decision above stands as written)

- Every recorded GPU run used a Modal L4 through `deploy/modal_gpu.py` (retrieval, MeMo, topics, stance NLI, the small stance model, NLLB), because Kaggle runs stayed queued (`eval/results/r-retrieval/run.md`). The budget rule did not change: about US$7 of Modal in all, outside the US$100 Claude budget.
