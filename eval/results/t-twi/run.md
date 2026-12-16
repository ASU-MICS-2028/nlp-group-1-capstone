---
title: Twi questions and answers - search agreement and native-speaker ratings of three translators
stage: T
owner: Alice Kara-Acquah
metric: "same top 3 (search) and mean meaning / fluency 1-5 (ratings): to come"
ai-use: Claude Code wrote the scripts and this page's method and copied Google Translate's Twi drafts into questions.csv unchanged; Alice corrected the Twi and rates the answers
---

# Twi questions and answers: which translator keeps the meaning?

- **Issue:** #81
- **Commands:**
  - `uv run python eval/results/t-twi/run_eval.py` → `translations.csv`, `scores.json` (search agreement)
  - `uv run python eval/results/t-twi/ratings.py make` → `sheet.csv` (blind) and `key.csv`
  - after rating: `uv run python eval/results/t-twi/ratings.py score` → `ratings.json`
- **Data:** `questions.csv`: 30 questions from `eval/questions.csv`, 2 per topic in `common/topics.csv`, 21 MPs. The English is the team's. The Twi was drafted with Google Translate (not one of the translators tested; Claude and Khaya were kept out so neither writes its own test), then read line by line by a native speaker (Alice), who put the names people say in English back in English: 3 of 30 lines changed (Lands Commission, Auditor-General, malaria). Google's raw draft is kept in the `twi_google` column. 7 name a place, 9 use an English loanword (IMF, ECOWAS, free SHS, dumsor...). Speeches: the full corpus (`data/`, 326,637 speeches, built 2026-12-14).
- **Settings:** the app's search (stemmed BM25 top 50 reranked by MiniLM, decision 0012). Translators: `none` (search the Twi as it is, the baseline), Claude Haiku 5.5, Claude Opus 5.5, GhanaNLP Khaya. Answers for rating: Opus cited answer from the top 8 speeches, not passed through the Jev check (the check does not change the translation being rated). Sheet shuffle seed 81.
- **Files:** `questions.csv`, `translations.csv`, `scores.json`, `sheet.csv`, `key.csv`, `ratings.json`.
- **Cost:** to come (expected under US$2 of Claude; Khaya is free).

**Result:** to come.

**Limits:** 30 questions and two raters is small: a one-point gap between translators on ratings may be noise. Search agreement says the translated question finds the same speeches, not that those speeches are relevant (that is `r-retrieval`'s job). Only Asante Twi was tested.
