---
title: Keep "What Did My MP Say?" at full scope; final project due Sunday 13 December
status: Accepted
date: 2026-12-04
decided-by: Joseph (lead), for the group
ai-use: Claude found the instructor's answer in the Lecture 15 recording and drafted this record; Joseph made the choice
---

# 0007. Keep "What Did My MP Say?" at full scope; final project due Sunday 13 December

## Context

Issue #4 asked for faculty approval. The instructor answered in class ([Lecture 15](../../knowledge/sources/lecture-15.md)). He liked our idea but thought a fully independent project was unrealistic in the time left, so the default final project is now an extension of Prosit 3. A separate idea is allowed if it is submitted before exams start: the final project is due **Sunday 13 December**. The Prosit 3 code is due Sunday 6 December, and its presentation and quiz are on Tuesday 8 December, so the two overlap. This replaces the "about two weeks" in the design.

## Options considered

- **Extend Prosit 3** as the final project. What the instructor expects, and the least risk; the MP app would be dropped.
- **Keep the MP app with a cut scope:** the corpus only, BM25, cited answers, location → MP and a basic app; drop the scraper, MeMo and stance.
- **Keep the MP app at full scope:** every slot in decision 0001, including the Hansard scraper (D), the RAG-vs-MeMo experiment (M) and stance and topics (C).

## Decision

Keep the MP app at **full scope**, every slot and owner unchanged, and submit by **Sunday 13 December**.

## Consequences

- The working window is short and overlaps Prosit 3, so Prosit 3 comes first until 8 December and the slots must run in parallel from day one; no slot may wait on another longer than it has to. Start with the corpus, not the scraper, so every downstream slot has real data early (`samples/` first, issue #5).
- GPU runs (MeMo fine-tuning) must be queued on Kaggle early; there is no slack for a failed 10-hour run.
- The instructor named the code and the presentation as the deliverables (Lecture 15, 74:46); the brief also asks for a report on Canvas. Plan for all three unless he says otherwise.
- Promise tracking (#25) stays parked.

## Later (notes added 18 Dec 2026, #142; the decision above stands as written)

- The deadline moved to Friday 18 December (decision 0016). Promise tracking was later brought into scope (decision 0010).
