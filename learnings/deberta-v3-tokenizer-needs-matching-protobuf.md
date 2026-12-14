---
title: DeBERTa-v3's tokenizer asks for tiktoken when the real problem is protobuf
tags: [C, tools, modal]
source: "issue #83; eval/results/c-distil/"
author: Eric Sunu
ai-use: Claude Code hit, reproduced and fixed the error, and drafted this note
---

# DeBERTa-v3's tokenizer asks for tiktoken when the real problem is protobuf

**Question:** why does loading `microsoft/deberta-v3-base` fail with "`tiktoken` is required" on Modal and not on a laptop?

**Options compared and how:** the same three lines of Python with transformers 5.27.1, changing one library at a time.

| Installed | Result |
|---|---|
| no sentencepiece | fails, asks for tiktoken |
| sentencepiece, protobuf 6.31.1 (what Modal had) | fails, asks for tiktoken |
| sentencepiece, protobuf 7.36.2 | works |

**Winner and why:** `pip install sentencepiece protobuf==7.36.2`, with `PYTHONPATH=` emptied so Modal's own older copy is not picked up. The message names the fallback that failed, not the cause, which is one line higher in the log.

Two more traps from the same job: gradient accumulation doubled DeBERTa's printed loss (2.197 instead of 1.099), and a model trained on the GPU crashes when moved to the CPU, so time it in a new process with `CUDA_VISIBLE_DEVICES=`.

**Limits:** seen with these versions only.

Related: [[small-stance-model-reads-the-speech]]
