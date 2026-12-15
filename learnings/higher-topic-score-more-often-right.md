---
title: A machine-given topic is right more often when its score is higher
tags: [C, topics, sampling]
source: "issue #83; eval/results/c-distil/topic_precision.log"
author: Eric Sunu
ai-use: Claude Code measured it and drafted this note
---

# A machine-given topic is right more often when its score is higher

**Question:** the zero-shot topics are right about 6 times in 10. Can we tell which ones to trust?

**Options compared and how:** 1,187 speeches that `eval/questions.csv` ties to a topic (stance test speeches left out), sorted by bge-base similarity score and cut into four equal parts.

| Quarter by score | Topic right |
|---|---|
| Lowest (0.354 to 0.488) | 49% |
| Second (0.488 to 0.510) | 55% |
| Third (0.510 to 0.536) | 65% |
| Highest (0.536 to 0.652) | 74% |

**Winner and why:** the upper half, right about 70% of the time against 52% for the lower half. So the training speeches for the small stance model are drawn from the better-scored half of each topic and government.

**Limits:** corpus speeches only; the Daily Reports were not measured. The question set was drafted by a machine. Picking high scores favours speeches that name their topic plainly.

Related: [[party-alone-matches-zero-shot-nli]]
