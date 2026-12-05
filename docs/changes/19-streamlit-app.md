---
title: First working app: place → MP → speeches, and the VM setup script
owner: Joseph Etse
issue: "#37"
pr: "#38"
ai-use: Claude wrote the page, the service layer, tests, the smoke run and the deploy script; Joseph chose the hosting approach (as in Prosit 2).
---

# First working app: place → MP → speeches, and the VM setup script

## What changed

A first working app: `uv run streamlit run app/streamlit_app.py` (after the data commands now in the README's "Start here").

- Type a town or constituency, or pick region → constituency. If several seats match, choose yours. You see the MP, party and seat.
- Ask about a topic (or tap one of the 15 topics): the MP's 8 best-matching speeches, each with its sitting date and source record.
- **Corpus speeches stop in July 2024.** For an MP elected in 2024 with no speeches, the page says so and offers the seat's earlier MPs.
- The cited summary slot is wired (`app/service.py` calls G's `answer()` when it exists) and never breaks the page: a bad key or an error shows a plain note, and the speeches stay.
- `deploy/setup_server.sh <host>`: one Google Cloud VM, as in Prosit 2. It builds the data on the server (never in git), runs Streamlit behind Caddy for HTTPS, and restarts it on reboot. **Not run yet**: which VM and project is Joseph's call.

#19 stays open for cited summaries, the shared questions end to end, and going live.

## Who did it

Joseph Etse

## AI use

- Claude wrote the page, the service layer, tests, the smoke run and the deploy script; Joseph chose the hosting approach (as in Prosit 2).

- What AI did: Claude Code wrote `app/service.py`, `app/streamlit_app.py`, 6 tests, the headless smoke run and `deploy/setup_server.sh`.
- What I did myself: the hosting choice (one Google Cloud VM, as in Prosit 2) and the product calls (show a list rather than guess; offer earlier MPs).
- How I checked: 92/92 tests pass; the real page ran 4 journeys on the real data with no errors (`eval/results/a-app-smoke/smoke.txt`), which found and fixed one bug.

## Produced

- [eval/results/a-app-smoke/](eval/results/a-app-smoke/run.md)
