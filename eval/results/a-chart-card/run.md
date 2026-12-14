---
title: Topic chart card labels
stage: A
owner: Joseph
metric: tooltip field names
---

Issue #107. Tapping a bar on a phone showed "value" and "color". The chart now gets rows of year, topic and speeches.

`uv run python eval/results/a-chart-card/check.py` renders the chart headlessly with made-up counts and reads the tooltip fields from its spec. Output in `check.txt`: `year, speeches, topic`.
