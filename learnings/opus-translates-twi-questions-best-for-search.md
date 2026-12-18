---
title: Opus turns Twi questions into English that finds the same speeches far more often than Haiku
tags: [T, twi, translation, retrieval]
source: "issue #81; eval/results/t-twi/"
author: Alice Kara-Acquah
ai-use: Claude Code ran the comparison and wrote this note; Alice wrote the Twi questions (corrected from a Google Translate draft) and checked the numbers against scores.json
---

# Opus turns Twi questions into English that finds the same speeches far more often than Haiku

**Question:** If someone asks in Twi and we translate the question to English before searching, do we find the same speeches as the original English question?

**Options compared and how:** 30 questions (2 per topic), each written in English and in Twi. Each Twi question was translated by each option, then searched with the app's search (BM25 + MiniLM reranker, decision 0012) for the same MP. We counted how often the top 3 speeches were exactly the same as for the English question, and the average share of the top 3 that matched.

| Option | Same top 3 | Top-3 overlap |
|---|---|---|
| No translation (search the Twi as typed) | 0.03 | 0.24 |
| Claude Haiku 5.5 | 0.27 | 0.48 |
| **Claude Opus 5.5** | **0.60** | **0.78** |
| GhanaNLP Khaya (web API, 18 Dec) | 0.30 | 0.53 |
| Meta NLLB-200 600M (18 Dec) | 0.40 | 0.59 |
| Meta NLLB-200 3.3B (18 Dec) | 0.37 | 0.53 |

**Winner and why:** Opus. Its English is closest to what the person meant, so the search finds the same speeches 6 times in 10, against under 3 in 10 for Haiku. Searching the Twi without translating almost never works, so translation is needed. Opus led on plain questions, on questions with place names and on questions with English loanwords. Its one full miss turned "rent" into "rent arrears".

**Limits:** 30 questions, Asante Twi only. Matching speeches does not prove they are relevant. Khaya and NLLB-200, measured on 18 Dec, find the same top 3 less often than Opus (0.30 and 0.40 against 0.60). This covers only the question going in; the native-speaker ratings test the answer coming out.

Related: [[hansard-vs-wikipedia-name-forms]]
