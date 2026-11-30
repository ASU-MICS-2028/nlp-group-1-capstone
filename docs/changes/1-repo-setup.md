---
title: Repo setup: guards, indexes, workflow, skills, decisions 0001-0006
owner: Joseph Etse (lead), with Claude Code
issue: "#1"
pr: "#26"
ai-use: Claude Code ported the Prosit 3 scaffold and wrote the new scripts, templates and decisions from Joseph's approved design; Joseph reviews the PR
---

# Repo setup: guards, indexes, workflow, skills, decisions 0001-0006

## What changed

The empty repo is now a working team repo:
- A pre-commit hook and CI check (`scripts/check_secrets.py`) block `.env`, keys, `data/`, the corpus (`africa.csv`), Hansard PDFs, models and audio.
- Generated indexes (`scripts/build_indexes.py`) require `title` and `ai-use` on every note.
- `scripts/pr_to_change.py` writes each PR's change record from its own text.
- Added the issue form (the plan goes in the issue), the PR template, the five skills, `AGENTS.md`, the README, and decisions 0001–0006.

## Who did it

Joseph Etse (lead), with Claude Code

## AI use

Claude Code ported the Prosit 3 scaffold and wrote the new scripts, templates and decisions from Joseph's approved design; Joseph reviews the PR
- What AI did: Claude Code copied and adapted the Prosit 3 files, wrote `pr_to_change.py` and the new tests, and drafted the decisions, AGENTS.md and the README.
- What I did myself: the design choices (split by stage, owners, a lighter workflow, the data rules), and approving the design and plan.
- How I checked the AI's part: the tests (24 passing) and CI, plus reading the decisions and skills before merging.

## Produced

- Decisions: `docs/decisions/0001`–`0006`
- Design and plan: `docs/superpowers/specs/2026-11-29-capstone-setup-design.md`, `docs/superpowers/plans/2026-11-30-capstone-setup.md`
