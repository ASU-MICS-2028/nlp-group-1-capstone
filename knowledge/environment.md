---
title: How to set up your machine for the final project
tags: [setup]
source: README; decisions 0004, 0005, 0006
author: Joseph Etse
ai-use: Claude adapted the Prosit 3 version; Joseph checked it
---

# How to set up your machine for the final project

1. **Clone the repo and turn on the safety hook:** `git config core.hooksPath .githooks`. It blocks keys, `.env`, `data/`, the corpus, Hansard PDFs, models and audio, and stale indexes.
2. **Python:** install [uv](https://docs.astral.sh/uv/), then run `uv sync`. Always run code with `uv run …`. Add a library with `uv add <name>`, plus a decision record.
3. **Secrets:** `cp .env.example .env` and put your keys in it. `.env` is never committed, and assistants are blocked from reading it.
4. **Data:** never by hand into git. The corpus is downloaded by D's script into `data/` (git-ignored), or copied from the team Drive (`NLP-GROUP-1/final project/data/`). Read all data through `common/contracts.py` (decision 0003).
5. **GPU:** Kaggle free T4s or a Modal L4 through `deploy/modal_gpu.py` (every recorded run used Modal), never your laptop (decision 0006). Set up the Kaggle CLI with your own account; the key lives in `~/.kaggle`, not in `.env`. Before a run, write the expected cost in your issue's Plan; after it, write the real cost in the run's `run.md`.
6. **GitHub CLI:** `gh auth login`. The skills use `gh` to read issues and open PRs.

Related: [[team]]
