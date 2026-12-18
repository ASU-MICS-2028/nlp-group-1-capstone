---
title: Twi questions and answers - search agreement and search agreement of five translators and native-speaker ratings of two
stage: T
owner: Alice Kara-Acquah
metric: "same top 3 / top-3 overlap (search): Opus 0.60 / 0.78, Haiku 0.27 / 0.48, Khaya 0.30 / 0.53, NLLB-200 600M 0.40 / 0.59, NLLB-200 3.3B 0.37 / 0.53, no translation 0.03 / 0.24; ratings meaning / fluency: both 5.0 / 5.0"
ai-use: Claude Code wrote the scripts and this page's method and copied Google Translate's Twi drafts into questions.csv unchanged; Alice corrected the Twi and rated the answers
---

# Twi questions and answers: which translator keeps the meaning?

- **Issue:** #81
- **Commands:**
  - `uv run python eval/results/t-twi/run_eval.py` → `translations.csv`, `scores.json` (search agreement)
  - `uv run python eval/results/t-twi/ratings.py make` → `sheet.csv` (blind) and `key.csv`
  - after rating: `uv run python eval/results/t-twi/ratings.py score` → `ratings.json`
- **Data:** `questions.csv`: 30 questions from `eval/questions.csv`, 2 per topic in `common/topics.csv`, 21 MPs. The English is the team's. The Twi was drafted with Google Translate (not one of the translators tested; Claude and Khaya were kept out so neither writes its own test), then read line by line by a native speaker (Alice), who put the names people say in English back in English: 3 of 30 lines changed (Lands Commission, Auditor-General, malaria). Google's raw draft is kept in the `twi_google` column. 7 name a place, 9 use an English loanword (IMF, ECOWAS, free SHS, dumsor...). Speeches: the full corpus (`data/`, 326,637 speeches, built 2026-12-14).
- **Settings:** the app's search (stemmed BM25 top 50 reranked by MiniLM, decision 0012). Translators: `none` (search the Twi as it is, the baseline), Claude Haiku 5.5, Claude Opus 5.5, GhanaNLP Khaya, and Meta NLLB-200 600M and 3.3B (18 Dec, on Modal). Answers for rating: Opus cited answer from the top 8 speeches, not passed through the Jev check (the check does not change the translation being rated). Sheet shuffle seed 81.
- **Files:** `questions.csv`, `translations.csv`, `scores.json`, `sheet.csv`, `key.csv`, `ratings.json`, `prefs.csv` (dropped A/B picks).
- **Cost:** search US$0.09; the ratings needed no extra Claude calls; NLLB under US$0.10 of Modal GPU.

**Result (search agreement, 30 questions, `scores.json`):**

| Translator | Same top 3 | Top-3 overlap | Errors |
|---|---|---|---|
| none (Twi searched as typed) | 0.03 | 0.24 | 0 |
| Claude Haiku 5.5 | 0.27 | 0.48 | 0 |
| **Claude Opus 5.5** | **0.60** | **0.78** | 0 |
| GhanaNLP Khaya (re-run 18 Dec, web API) | 0.30 | 0.53 | 0 |
| Meta NLLB-200 distilled 600M (18 Dec, Modal) | 0.40 | 0.59 | 0 |
| Meta NLLB-200 3.3B (18 Dec, Modal) | 0.37 | 0.53 | 0 |

- Translating is needed: the Twi as typed almost never finds the English question's speeches.
- Opus keeps the meaning best on every kind of question (overlap: plain 0.79, place name 0.67, loanword 0.85; Haiku 0.33, 0.57, 0.63).
- Opus's only full miss, q090, turned "rent" into "rent arrears", which finds other speeches.
- **Khaya, measured on 18 Dec 2026:** the 16 Dec key was refused (HTTP 401), so Joseph ran the same 30 Twi questions through Khaya's web API (`api.khaya.ai`, his free account) with `khaya_curl.sh`; the replies are in `khaya_raw.tsv` and were searched and scored by `khaya_web.py` (log `khaya_web.log`) without re-running Claude, so the other rows did not change. **Khaya gets 0.30 same top 3, half of Opus's 0.60** and about level with Haiku (0.27). Question by question, Opus found more of the right speeches 13 times and Khaya 3 times. Khaya's English is fluent but loses the subject or the topic word: "What have I said about unemployed youth?", "What has been said about the visit?", "What has my MP said about the drummer?". Khaya is still left out of the ratings.
- **NLLB-200, measured on 18 Dec 2026 (#140):** Meta's open translation model, which lists Twi among its 200 languages and runs without the internet. `nllb_modal.py` translated the same 30 Twi questions (`twi_Latn` to `eng_Latn`, beam 4) on a Modal L4 GPU (log `nllb_modal.log`, raw replies `nllb-600m_raw.tsv`, `nllb-3.3b_raw.tsv`), and `khaya_web.py nllb-600m` / `nllb-3.3b` searched and scored them like Khaya (logs `nllb-600m.log`, `nllb-3.3b.log`). **The distilled 600M model gets 0.40 same top 3 and the 3.3B model 0.37**, both above Khaya (0.30) and Haiku (0.27) and below Opus (0.60). Question by question, Opus found more of the right speeches than NLLB-600M 11 times and less 2 times (17 ties, sign test p = 0.02); against NLLB-3.3B, 14 and 3 (p = 0.01). The larger model is no better on 30 questions. NLLB also loses local words: the 3.3B model turned "galamsey" into "pollution" and Bawku into "Bozrah", and the 600M model turned the fighting in Bawku into "the Battle of the Bulge". So Opus stays; NLLB-600M is the best free option we tested, small enough for a CPU, if the app ever needs to run without a paid API. GPU cost under US$0.10.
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
