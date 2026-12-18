---
title: Simpler page (two search bars) and a page fully in Twi
owner: Joseph Delali Kodzo Etse.
issue: "#119"
pr: "#120"
ai-use: Claude Code built the new page and the Twi table; the Twi needs a native speaker's check.
---

# Simpler page (two search bars) and a page fully in Twi

## What changed

The page is now two pill search bars: where you live, then your question. Each bar has an icon on the left and a round search button on the right, on the Hansard-paper background. Topic pills and the voice box sit under the second bar (`app/theme.py`, `app/voice.py`, `app/streamlit_app.py`).

Choosing Twi now puts the whole page in Twi, not only the answer. Every label, button, topic, stance tag and note goes through `app/twi_ui.csv` (82 rows, `app/twi_ui.py`). Each speech has a "Read it in Twi" button. A failed translation shows as a warning in the chosen language, and the error goes to the server log instead of the voter's screen (`app/service.py`, `pipeline/answer/verify.py`).

## Who did it

Joseph Delali Kodzo Etse.

## AI use

Claude Code built the new page and the Twi table; the Twi needs a native speaker's check.
- What AI did (which parts, which tool): Claude Code (Opus 5.5) wrote the page, CSS and tests, drafted the 82 Twi strings, ran the app and took the screenshots.
- What I did myself: asked for the design (a single pill search bar like a reference picture) and reported that Twi gave English answers.
- How I checked the AI's part: 205 tests pass, including one that every page string has a Twi row with the same `{slots}`; screenshots in English and Twi, desktop and phone; one real Twi question for Ejisu came back in Twi.

## Produced

- `eval/results/a-simple-ui/run.md` with the screenshots
