---
title: M: MeMo reading note (check Table 2) and plan: subset, model size, GPU cost
owner: Joseph Etse
issue: "#10"
pr: "#57"
ai-use: A Claude agent did the work in its own worktree; Joseph reviewed the result.
---

# M: MeMo reading note (check Table 2) and plan: subset, model size, GPU cost

## What changed

Reading note on MeMo (Quek et al.) with Table 2's numbers as printed, and the plan for #11 in issue #10: 5 MPs (~1,000 speeches + distractors), ~50k Haiku-written QA pairs, Qwen2.5-1.5B LoRA on a free Kaggle T4 (~9 h), about US$11 of API. No training or paid calls were run.

## Who did it

Joseph Etse

## AI use

- A Claude agent did the work in its own worktree; Joseph reviewed the result.

- What AI did: read the MeMo paper (Table 2 checked directly) and wrote the #11 plan: 5 MPs, Haiku synthetic QA, Qwen2.5-1.5B LoRA on a Kaggle T4 (~9 h), ~US$11.
- What I did myself: set the goal and the rules (no BM25-only labels; plan before any paid or GPU run).
- How I checked: tests pass; only IDs and short reasons are committed; results in the linked files.

## Produced

- [knowledge/sources/memo-paper.md](knowledge/sources/memo-paper.md)
