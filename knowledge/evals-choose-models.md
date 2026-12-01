---
title: An eval is a fixed set of prompts with a definition of good output, used to compare models
tags: [evaluation, lecture-10]
source: knowledge/sources/lecture-10.md
author: NLP Group 1
ai-use: Claude extracted this from the lecture summary; the team checks it before citing
---

# An eval is a fixed set of prompts with a definition of good output, used to compare models

To choose a model, build an **eval**: a set of prompts plus a definition of what a good output looks like. Run each candidate on it, compare scores, and rerun when a new model comes out. Later it answers cost questions: "can a $5 model do this $10 job?"

Gamma reportedly makes about 200 LLM calls across 30 to 40 models per deck, picking the best or cheapest model for each subtask.

**Example (Lecture 10):** a student group ran the same tasks on Opus, Sonnet and Haiku. Opus scored about 96%, Haiku lowest in the 80s. The instructor agreed this is essentially an eval.

**For the final project:** each stage has its own fixed test set in `eval/` (linking, questions, stance pairs, town list). Every variant of a stage is scored on the same set with the same scorer, or the comparison means nothing.

Related: [[model-plus-harness]], [[ablation-study]], [[save-every-result-to-a-file]]
