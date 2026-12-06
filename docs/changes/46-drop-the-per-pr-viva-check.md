---
title: Drop the per-PR viva check
owner: Joseph Etse
issue: "#46"
pr: "#45"
ai-use: Claude removed the two lines at Joseph's request.
---

# Drop the per-PR viva check

## What changed

The per-PR viva check is gone from `finish-task` and `log-learning`. Viva prep happens once, after the code is minimized at the end, so asking on every PR only slowed merges.

## Who did it

Joseph Etse

## AI use

- Claude removed the two lines at Joseph's request.

- What AI did: removed the viva question from the two skills.
- What I did myself: decided to drop it.
- How I checked: grep shows no viva check left in `.claude/skills/`.

## Produced

none
