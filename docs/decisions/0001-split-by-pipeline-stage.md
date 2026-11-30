---
title: Split the work by pipeline stage, plus a RAG-vs-MeMo experiment
status: Accepted
date: 2026-11-30
decided-by: the group (WhatsApp, 2026-11-28/29)
ai-use: Claude listed the three options and their trade-offs; Joseph chose for the group
---

# 0001. Split the work by pipeline stage, plus a RAG-vs-MeMo experiment

## Context

Five people, about two weeks, one app made of a pipeline: data → retrieval → cited answers, with stance and topics beside it. Prosit 3 split by model because its report compared models. This project is a pipeline, so the split has to follow it.

## Options considered

- **By pipeline stage, with a day-1 sample file.** One deep owner per stage, each owning one evaluation. Risk: the day-1 data format must be right first time.
- **By question type, end to end.** Good for the viva, but five people would each build their own retrieval and data handling.
- **A core team and an extras team.** Simpler to coordinate, but three people on one path get in each other's way.

On 2026-11-29 Michael asked whether to build a QA dataset and fine-tune instead of RAG, and Joseph pointed at MeMo ("Memory as a Model", Quek et al., arXiv 2605.15156). Three ways to use it were considered: RAG only, MeMo instead of RAG (loses citations, which the app promises), or RAG in the app plus a RAG-vs-MeMo experiment. mem0 (a memory layer that remembers users across sessions) was considered and left out: it is not graded NLP work.

## Decision

Split by pipeline stage: **D** data and speaker linking, **R** retrieval, **G** cited answer writer, **C** stance and topics, **A** MP lists, location → MP and the app. Add **M**: an experiment comparing RAG with MeMo on a subset. The app answers with RAG only.

## Consequences

- Every stage owns one results table in the report.
- Everyone builds on the day-1 contract (decision 0003) and sample, so nobody waits for D.
- MeMo is a sixth piece of work; it must not delay the app (see decision 0002).
