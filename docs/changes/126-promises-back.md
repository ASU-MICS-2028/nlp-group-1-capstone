---
title: Promises back under the MP card; voice marked English only; promise Twi cost test
owner: Joseph Delali Kodzo Etse (found the missing promises and the Twi voice problem on the live site).
issue: "#126"
pr: "#127"
ai-use: Claude Code made the fixes and ran the cost test after Joseph found the problems on the live site.
---

# Promises back under the MP card; voice marked English only; promise Twi cost test

## What changed

- The topic chart and the promises are back under the MP card, so they show as soon as you pick your MP. Since #119 they only appeared after a question was answered (`app/streamlit_app.py`).
- The voice box now says it takes English only, in both languages: the Whisper model is forced to English and does not understand Twi (`app/voice.py`, `app/twi_ui.csv`).
- `scripts/translate_promises.py` translates the promise texts into Twi once, into `data/promises_twi.json` (not in git). A 10-promise test cost US$0.16, so all 348 would be about US$5.8 (`eval/results/t-promises-twi/run.md`). The page does not read the file yet.

## Who did it

Joseph Delali Kodzo Etse (found the missing promises and the Twi voice problem on the live site).

## AI use

Claude Code made the fixes and ran the cost test after Joseph found the problems on the live site.
- What AI did (which parts, which tool): Claude Code (Opus 5.5) moved the section, changed the voice label, wrote and ran the translation script.
- What I did myself: found both problems on the live site and approved the 10-promise test.
- How I checked the AI's part: 205 tests pass; a local run shows the promises before any question (`eval/results/a-simple-ui/4-promises-before-question.png`).

## Produced

- eval/results/t-promises-twi/run.md
