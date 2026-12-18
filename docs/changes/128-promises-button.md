---
title: Promises as their own button and panel
owner: Joseph Delali Kodzo Etse (asked for the separate button).
issue: "#128"
pr: "#129"
ai-use: Claude Code built the panel to Joseph's request.
---

# Promises as their own button and panel

## What changed

Under the MP card there is now one button, "See {name}'s promises and what happened (n)". It opens a panel with every promise the MP made (not only the first 15), a tally of the latest status on record (reported done, in progress, not done, no later mention), and for each promise the latest status, the quoted sentence, every later mention and the news check. It still shows evidence only and never says whether a promise was kept (decision 0010). Three new strings have Twi rows (`app/twi_ui.csv`).

## Who did it

Joseph Delali Kodzo Etse (asked for the separate button).

## AI use

Claude Code built the panel to Joseph's request.
- What AI did (which parts, which tool): Claude Code (Opus 5.5) wrote the button, panel and Twi rows and checked them locally.
- What I did myself: asked for promises as a separate button with whether each was fulfilled.
- How I checked the AI's part: 205 tests pass; local screenshots `eval/results/a-simple-ui/5-promises-button.png` and `6-promises-panel.png`.

## Produced

- eval/results/a-simple-ui/ (screenshots 5 and 6)
