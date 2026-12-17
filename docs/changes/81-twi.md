---
title: T: ask and answer in Twi (#81)
owner: Alice Kara-Acquah. Alice wrote the 30 Twi questions (corrected from a Google Translate draft). Joseph switched the app to Opus and wrote decision 0018. Still to come: the native-speaker ratings.
issue: "#81"
pr: "#110"
ai-use: Claude Code wrote the code, tests and eval scripts; Alice reviews them and does the Twi work by hand.
---

# T: ask and answer in Twi (#81)

## What changed

- The app has an **English / Twi** choice at the top (English is the default and unchanged). A Twi question is translated to English for the search (the page shows what was searched), and the checked answer is translated back to Twi **after** the Jev claim check, so dropped claims are never translated. Speeches stay in English. A failed or capped translation falls back to English with a note, never a blank page. (`app/streamlit_app.py`, `app/service.py`)
- `pipeline/answer/twi.py`: three translators with one shape, `translate(text, src, dst)`: Claude Haiku 5.5, Claude Opus 5.5, and GhanaNLP's Khaya (standard-library `urllib`, no new dependency). Opus is wired in, as the comparison picked (decision 0018).
- `eval/results/t-twi/`: 30 test questions (2 per topic, from `eval/questions.csv`), `run_eval.py` (do the translations find the same top 3 speeches as the English question?), `ratings.py` (blind rating sheet and its scorer).
- `tests/test_twi.py`: 10 tests, including English unchanged and every failure path.

## Who did it

Alice Kara-Acquah. Alice wrote the 30 Twi questions (corrected from a Google Translate draft). Joseph switched the app to Opus and wrote decision 0018. Still to come: the native-speaker ratings.

## AI use

Claude Code wrote the code, tests and eval scripts; Alice reviews them and does the Twi work by hand.
- What AI did (which parts, which tool): Claude Code (Opus 5.5) picked the 30 source questions, wrote `twi.py`, the app changes, the tests and the eval scripts.
- What I did myself: set the scope (Twi via native speakers, Claude must not write the Twi test questions); wrote the Twi questions; will rate the answers.
- How I checked the AI's part: all 199 tests pass; the rating scorer was checked by hand on a made-up sheet. Khaya was called live: every call was refused (HTTP 401, bad key), so it is not measured.

## Produced

- `eval/results/t-twi/run.md`: search agreement, Opus 0.60 same top 3 against Haiku 0.27 (ratings to come)
- `learnings/opus-translates-twi-questions-best-for-search.md`
- `docs/decisions/0018-twi-translator-opus.md`
