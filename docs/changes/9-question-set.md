---
title: R eval set: ~100 labelled questions in eval/questions.csv
owner: Joseph Etse
issue: "#9"
pr: "#56"
ai-use: A Claude agent did the work in its own worktree; Joseph reviewed the result.
---

# R eval set: ~100 labelled questions in eval/questions.csv

## What changed

`eval/questions.csv`: 103 questions in plain voter wording (26 MPs, all 15 topics), 93 with relevant speeches (1,906 in all) and 10 the MP never spoke about. Labels are machine-drafted (Haiku judged, Opus spot-checked: 54/58 agree) and not yet checked by a person. 62% of relevant speeches are outside BM25's top 30, so the set does not favour BM25. US$0.76.

## Who did it

Joseph Etse

## AI use

- A Claude agent did the work in its own worktree; Joseph reviewed the result.

- What AI did: drafted 103 questions (26 MPs, 15 topics, 10 never-spoke), pooled candidates from BM25 top 30 + keyword scan + random, judged with Haiku 5.5 and spot-checked with Opus 5.5 (54/58 agree); US$0.76.
- What I did myself: set the goal and the rules (no BM25-only labels; plan before any paid or GPU run).
- How I checked: tests pass; only IDs and short reasons are committed; results in the linked files.

## Produced

- [eval/results/r-question-set/](eval/results/r-question-set/run.md)
