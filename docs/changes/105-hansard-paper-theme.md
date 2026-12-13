---
title: The app in the deck's Hansard-paper look
owner: Joseph Delali Kodzo Etse.
issue: "#105"
pr: "#106"
ai-use: Claude Code wrote the theme, the CSS motion and the tests from the deck's palette; Joseph set the goal and checked the look.
---

# The app in the deck's Hansard-paper look

## What changed

The live app now looks like the final presentation. It uses the parchment, ink and seal-red colours, Georgia headings, the Kontire ne akwamu seal next to the title, and paper cards for the speeches. Faint Hansard pages drift behind the page, the checked summary inks in and the seal stamps it, and citation numbers are seal red. All motion stops when a device asks for reduced motion.

Files: `.streamlit/config.toml` (colours, fonts, chart palette), `app/theme.py` (the CSS and seal), `app/seal.png`, `app/streamlit_app.py` (uses them; the footer credits the seal drawing), `tests/test_theme.py`.

## Who did it

Joseph Delali Kodzo Etse.

## AI use

Claude Code wrote the theme, the CSS motion and the tests from the deck's palette; Joseph set the goal and checked the look.
- What AI did (which parts, which tool): Claude Code (Opus) wrote `app/theme.py`, the config, the test and the app changes, built a preview page with placeholder text and screenshotted it in Chrome.
- What I did myself: asked for the app to follow the deck's theme with some animation, and reviewed the screenshots.
- How I checked the AI's part: tests (183 passed), a headless run of the real app with no exceptions, and a browser check that the motion runs normally and stops under reduced motion (`eval/results/a-app-theme/`).

## Produced

- `eval/results/a-app-theme/run.md`
