---
title: Twi questions and answers - search agreement and native-speaker ratings of three translators
stage: T
owner: Alice Kara-Acquah
metric: "same top 3 / top-3 overlap (search): Opus 0.60 / 0.78, Haiku 0.27 / 0.48, no translation 0.03 / 0.24; ratings meaning / fluency: both 5.0 / 5.0"
ai-use: Claude Code wrote the scripts and this page's method and copied Google Translate's Twi drafts into questions.csv unchanged; Alice corrected the Twi and rated the answers
---

# Twi questions and answers: which translator keeps the meaning?

- **Issue:** #81
- **Commands:**
  - `uv run python eval/results/t-twi/run_eval.py` → `translations.csv`, `scores.json` (search agreement)
  - `uv run python eval/results/t-twi/ratings.py make` → `sheet.csv` (blind) and `key.csv`
  - after rating: `uv run python eval/results/t-twi/ratings.py score` → `ratings.json`
- **Data:** `questions.csv`: 30 questions from `eval/questions.csv`, 2 per topic in `common/topics.csv`, 21 MPs. The English is the team's. The Twi was drafted with Google Translate (not one of the translators tested; Claude and Khaya were kept out so neither writes its own test), then read line by line by a native speaker (Alice), who put the names people say in English back in English: 3 of 30 lines changed (Lands Commission, Auditor-General, malaria). Google's raw draft is kept in the `twi_google` column. 7 name a place, 9 use an English loanword (IMF, ECOWAS, free SHS, dumsor...). Speeches: the full corpus (`data/`, 326,637 speeches, built 2026-12-14).
- **Settings:** the app's search (stemmed BM25 top 50 reranked by MiniLM, decision 0012). Translators: `none` (search the Twi as it is, the baseline), Claude Haiku 5.5, Claude Opus 5.5, GhanaNLP Khaya. Answers for rating: Opus cited answer from the top 8 speeches, not passed through the Jev check (the check does not change the translation being rated). Sheet shuffle seed 81.
- **Files:** `questions.csv`, `translations.csv`, `scores.json`, `sheet.csv`, `key.csv`, `ratings.json`, `prefs.csv` (dropped A/B picks).
- **Cost:** search US$0.09; ratings to come (expected about US$1).

**Result (search agreement, 30 questions, `scores.json`):**

| Translator | Same top 3 | Top-3 overlap | Errors |
|---|---|---|---|
| none (Twi searched as typed) | 0.03 | 0.24 | 0 |
| Claude Haiku 5.5 | 0.27 | 0.48 | 0 |
| **Claude Opus 5.5** | **0.60** | **0.78** | 0 |
| GhanaNLP Khaya | - | - | 30 (HTTP 401) |

- Translating is needed: the Twi as typed almost never finds the English question's speeches.
- Opus keeps the meaning best on every kind of question (overlap: plain 0.79, place name 0.67, loanword 0.85; Haiku 0.33, 0.57, 0.63).
- Opus's only full miss, q090, turned "rent" into "rent arrears", which finds other speeches.
- **Khaya was not measured:** every call was refused with HTTP 401 ("invalid subscription key") on 2026-12-16, and the key could not be fixed before the deadline. Its row is a failed run, not a score of zero quality, and it is left out of the ratings.
- Cost: US$0.09 of Claude (this run; an earlier run stopped before any call because no Claude key was set).

**Result (native-speaker ratings, 60 answers, `ratings.json`):**

| Translator | Answers | Meaning (1–5) | Fluency (1–5) |
|---|---|---|---|
| Claude Haiku 5.5 | 30 | 5.0 | 5.0 |
| Claude Opus 5.5 | 30 | 5.0 | 5.0 |

- Rater agreement: exact 1.0, within 1 point 1.0 (meaning and fluency).
- **How the ratings were made:** Alice (an Akuapem Twi speaker) scored every answer. Her mother, also a Twi speaker, read the answers through, and Alice entered the scores in the second rater's columns. So the two raters were **not independent**, and the agreement of 1.0 should not be read as two separate judgements agreeing. Rule used: meaning ignores dialect; fluency = natural Twi in the dialect it is written in.
- **Every answer got 5**, so the ratings do not tell the translators apart, and the search result decides (decision 0018 already chose Opus on search; the ratings do not change it). While reading, Alice noticed that "Minister" was sometimes left in English and that some answers lean to Akuapem forms although Asante was asked for (`learnings/twi-translations-drift-to-akuapem.md`). Neither was marked down.
- **Dropped:** a first try at side-by-side A/B picks (`prefer.py`, `prefs.csv`, 3 questions) was stopped. The rater picked the Akuapem-leaning answer each time because it is her own dialect, not because it translated better.
- After these measurements, the app's translator was told "not Akuapem" and to write Minister as ɔsoafoɔ (`TWI_WORDS`). The saved answers were made without these changes.
- Cost: no extra Claude calls for the ratings (the answers were made earlier, for under US$1).

**Limits:** 30 questions and two raters is small: a one-point gap between translators on ratings may be noise. Search agreement says the translated question finds the same speeches, not that those speeches are relevant (that is `r-retrieval`'s job). Only Asante Twi was tested.
