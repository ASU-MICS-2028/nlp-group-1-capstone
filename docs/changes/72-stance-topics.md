---
title: #72 Zero-shot stance and topics (smaller C stage)
owner: Joseph (lead), with Claude.
issue: "#72"
pr: "#73"
ai-use: Claude built and evaluated the stage; Joseph chose to build the smaller version on 9 Dec.
---

# #72 Zero-shot stance and topics (smaller C stage)

## What changed

- **Stance** (`pipeline/stance/stance.py`): support / oppose / neutral toward the government on a topic. Haiku 5.5 zero-shot scores macro-F1 0.79 against Opus labels on 120 speeches; zero-shot DeBERTa-v3-large NLI scores 0.52. The app labels each speech it shows.
- **Topics** (`pipeline/stance/topics.py`): every linked speech goes to the nearest of the 15 topics or to "procedure", using bge-base embeddings on a Modal L4. The app shows a chart by year from `common/topic_counts.csv` (counts only).
  - bge-base gets 42.5% of on-topic speeches right (bge-small 27.5%), and a named topic is right 60% of the time.
  - We tested a tuned "procedure" margin and rejected it, because it floods one topic with procedural remarks (c-topics/run.md).
- The daily cap now prices Haiku calls at Haiku rates; it used to charge them at Opus rates, about 40 times too much.
- Decision 0013 explains why Joseph built a smaller C stage; #14–#16 can replace it behind the same functions.
- README results table and report section 3 updated.

## Who did it

Joseph (lead), with Claude.

## AI use

Claude built and evaluated the stage; Joseph chose to build the smaller version on 9 Dec.
- Claude: the code, tests, Modal runs, Opus/Haiku labelling, scoring, run records, decision record.
- Joseph: chose zero-shot on Modal; set the budget.
- Checked: 160 tests pass. Stance and topic numbers are agreement with machine labels (Opus; the question set), not a person's.

## Produced

- eval/results/c-stance/, eval/results/c-topics/, common/topic_counts.csv, docs/decisions/0013-zero-shot-stance-and-topics.md
