---
title: Topic chart card says year, topic, speeches
owner: Joseph Delali Kodzo Etse. Bernard Adjei Marfo spotted the problem.
issue: "#107"
pr: "#108"
ai-use: Claude Code wrote the one-line change and the check; Joseph asked for it and approved it.
---

# Topic chart card says year, topic, speeches

## What changed

Tapping a bar in the "spoke about most" chart now shows year, topic and speeches instead of "value" and "color". `app/streamlit_app.py` passes the counts as rows of year, topic and speeches. Bernard found it on his Android phone.

## Who did it

Joseph Delali Kodzo Etse. Bernard Adjei Marfo spotted the problem.

## AI use

Claude Code wrote the one-line change and the check; Joseph asked for it and approved it.
- What AI did (which parts, which tool): Claude Code (Opus 5.5) changed the chart call and wrote `eval/results/a-chart-card/check.py`.
- What I did myself: reported the problem from Bernard's screenshot and approved the change.
- How I checked the AI's part: the check renders the chart and reads the tooltip fields from its spec (`year, speeches, topic`); the full test suite passes (183).

## Produced

- `eval/results/a-chart-card/run.md`
