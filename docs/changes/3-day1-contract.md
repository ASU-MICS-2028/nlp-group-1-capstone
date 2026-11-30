---
title: Day-1 contract: contracts.py, 9th Parliament MP list, topics, question file
owner: Joseph Etse (lead), with Claude Code
issue: "#3"
pr: "#28"
ai-use: Claude Code wrote the contract module, the MP-list builder and their tests from the approved design; Joseph reviews the PR and the topic list
---

# Day-1 contract: contracts.py, 9th Parliament MP list, topics, question file

## What changed

The day-1 contract every stage builds on (decision 0003):
- `common/contracts.py`: the shared types `MP`, `Utterance`, `Hit`, `Claim` and `Answer`, and loaders that reject bad rows with the row number. Among other things, they reject an MP id whose link method doesn't match.
- `common/mps.csv`: 275 MPs of the 9th Parliament, built from Wikipedia by `scripts/build_mps.py`.
- `common/topics.csv`: the 15 fixed topics.
- `eval/questions.csv`: header only.
- `eval/README.md`.

## Who did it

Joseph Etse (lead), with Claude Code

## AI use

Claude Code wrote the contract module, the MP-list builder and their tests from the approved design; Joseph reviews the PR and the topic list
- What AI did: Claude Code wrote `contracts.py`, `build_mps.py`, 15 tests and the topic descriptions. It then ran the builder once against Wikipedia and fixed three real-data problems it found: footnote marks, leadership roles in brackets, and an empty seat.
- What I did myself: the contract design, approved before building.
- How I checked the AI's part: 41 passing tests, and the real list loads with `read_mps` (275 unique ids, 16 regions matching the page's seat counts).

## Produced

- Decision 0003 now records why there are 275 MPs, not 276 (Akwatia, Tamale Central).
