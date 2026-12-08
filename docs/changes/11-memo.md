---
title: RAG vs MeMo: subset, QA, training, comparison (#11)
owner: Joseph Etse (slot M, decision 0009).
issue: "#11"
pr: "#65"
ai-use: Claude (an agent, then the main session) built and ran the whole experiment.
---

# RAG vs MeMo: subset, QA, training, comparison (#11)

## What changed

RAG vs MeMo, end to end:
- **Subset and synthetic QA:** `pipeline/memo/subset.py` and `make_qa.py` built 24,537 QA pairs with Haiku.
- **Memory model:** `train_kaggle.py` trains it with LoRA on Qwen2.5-1.5B (`--epochs` and `--probe-only` added).
- **MeMo answers:** `answer.py` writes them with an Opus executive.
- **Comparison:** `compare.py` covers RAG answers, MeMo answers, Opus judging and scoring. `modal_memory.py` serves the memory model on a Modal GPU, so the key stays local.

## Who did it

Joseph Etse (slot M, decision 0009).

## AI use

Claude (an agent, then the main session) built and ran the whole experiment.
- What AI did (which parts, which tool): Claude Code wrote the code and tests, generated the QA pairs (Haiku), trained on Modal, ran both systems and the Opus judges, and wrote the `run.md` files.
- What I did myself: approved the plan in #10/#11, approved Modal, and decided not to drop MeMo.
- How I checked the AI's part: 150 tests pass; the training gate is the probe; the judge was corrected once, and v1 and v2 are both saved; the traces were read.

## Produced

- `eval/results/m-memo/` (subset, QA cost, four training runs).
- `eval/results/m-rag-vs-memo/`: MeMo's claims are supported 2–3% of the time vs RAG's 75–82%. MeMo answers the no-answer questions; RAG refuses them.
