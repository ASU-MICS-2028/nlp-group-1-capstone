---
title: Cited answers (slot G) with Claude
owner: Joseph Etse
issue: "#12"
pr: "#51"
ai-use: Claude wrote the client, the answer writer, its tests and the eval; Joseph chose Claude and set the US$100 ceiling.
---

# Cited answers (slot G) with Claude

## What changed

The app now writes a short cited answer above the speeches. `pipeline/answer/cited.py` sends the question and the 8 retrieved speeches to Claude (`claude-opus-5-5`, through `common/llm.py`) and gets JSON back: a summary and claims, each citing speech numbers that map to `utt_id`s. A claim citing no speech it was given is dropped, and no hits or no claims gives a refusal. The app passes the speeches it already holds, so the server does not load them twice. In a live eval of 13 questions, all 63 claims cite a retrieved speech, a Claude judge found 58 (92%) supported, and all 3 off-topic questions were refused. It cost US$0.58, about US$0.03 per answer.

## Who did it

Joseph Etse

## AI use

- Claude wrote the client, the answer writer, its tests and the eval; Joseph chose Claude and set the US$100 ceiling.

- What AI did: `common/llm.py`, `pipeline/answer/cited.py`, 5 offline tests (seen failing first), the app wiring, the eval questions and judge.
- What I did myself: chose the provider, set the spending ceiling, supplied the key.
- How I checked: 109 tests pass; smoke test and eval saved in `eval/results/`; the 5 unsupported claims and 2 refusals were read one by one (in `run.md`).

## Produced

- [eval/results/g-cited-answers/](eval/results/g-cited-answers/run.md)
- [eval/results/llm-smoke-test/](eval/results/llm-smoke-test/run.md)
