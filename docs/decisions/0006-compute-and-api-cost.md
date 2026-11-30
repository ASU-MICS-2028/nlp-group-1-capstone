---
title: Kaggle for GPU work, no laptop training, cost stated before every run
status: Proposed
date: 2026-11-30
decided-by: the group (the spending ceiling is still open)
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

## Consequences

- Kaggle's weekly GPU quota is shared by nobody, but each person's is limited: plan big runs early.
- **Open:** the group's API spending ceiling. This decision becomes Accepted once the group sets it.
