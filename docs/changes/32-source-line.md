---
title: App: name Daily Report sources as such
owner: Joseph Etse (asked for the live check). Claude spotted it on the live site and fixed it.
issue: "#32"
pr: "#78"
ai-use: Claude Code spotted the wrong source label on the live site and changed one line.
---

# App: name Daily Report sources as such

## What changed

Under a speech from the Daily Reports, the source line now says "Daily Report 2025-03-28.pdf#338" instead of "corpus record ...". Corpus speeches are unchanged. One line in `app/streamlit_app.py`.

## Who did it

Joseph Etse (asked for the live check). Claude spotted it on the live site and fixed it.

## AI use

Claude Code spotted the wrong source label on the live site and changed one line.
- What AI did (which parts, which tool): Claude Code made the one-line change.
- What I did myself: asked for the live check.
- How I checked the AI's part: 166 tests pass; checked on the live site after deploy.

## Produced

none
