---
title: T: Twi ratings and dialect follow-up (#81)
owner: Alice Kara-Acquah rated the answers and noticed the dialect drift and the untranslated "Minister". Her mother read the answers through.
issue: "#81"
pr: "#112"
ai-use: Claude Code set up the rating sheet and scorer and wrote the write-ups; Alice did all the rating.
---

# T: Twi ratings and dialect follow-up (#81)

## What changed

- `eval/results/t-twi/`: the 60 Twi answers rated for meaning and fluency (`sheet.csv`, `ratings.json`), the translator key (`key.csv`), and `run.md` with the ratings section. Both Claude Haiku and Opus scored 5.0 / 5.0, so the ratings do not separate them and decision 0018 (Opus, chosen on search agreement) stands. `run.md` says plainly that the two rater columns were not independent: Alice scored, her mother read the answers through, and Alice entered both columns.
- `prefs.csv` / `prefs.json`: a dropped first try at A/B picks (3 questions). The rater picked her own dialect (Akuapem), not the better translation, so they are kept only as a record.
- `pipeline/answer/twi.py`: the translator is told "Asante Twi, not Akuapem" and to write Minister as ɔsoafoɔ (`TWI_WORDS`, a word list to grow). Added after the measurements.
- `learnings/twi-translations-drift-to-akuapem.md`: both translators drift to Akuapem forms although asked for Asante, and a rater's own dialect can decide an A/B pick.

## Who did it

Alice Kara-Acquah rated the answers and noticed the dialect drift and the untranslated "Minister". Her mother read the answers through.

## AI use

Claude Code set up the rating sheet and scorer and wrote the write-ups; Alice did all the rating.
- What AI did (which parts, which tool): Claude Code (Opus 5.5) built the Google Sheet for rating, copied the scores into `sheet.csv`, ran the scorer, made the translator instruction change, and wrote `run.md`, the learning and this PR.
- What I did myself: rated all 60 answers, chose the fluency rule (meaning ignores dialect), spotted the Akuapem drift and the "Minister" problem, and chose ɔsoafoɔ.
- How I checked the AI's part: the scores in `sheet.csv` match the Google Sheet; `ratings.py score` gives 5.0 / 5.0 for both; 199 tests pass.

## Produced

- `eval/results/t-twi/run.md` (ratings section), `eval/results/t-twi/ratings.json`
- `learnings/twi-translations-drift-to-akuapem.md`
- No new decision: `docs/decisions/0018-twi-translator-opus.md` stands.
