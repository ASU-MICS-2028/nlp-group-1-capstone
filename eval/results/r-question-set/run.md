---
title: The labelled question set (eval/questions.csv), machine-drafted
stage: R
owner: Joseph Etse
metric: "103 questions (93 with an answer, 10 with none), 26 MPs, 15/15 topics, 1,906 relevant speeches; Haiku vs Opus agree on 54/58 spot-checked verdicts; US$0.76"
---

# The labelled question set, machine-drafted

- **Issue:** #9
- **Commands:** (data from the main checkout; `--data` points at the folder holding `utterances_corpus.csv` and `index/bm25/`)
  1. `PYTHONPATH=. uv run python eval/results/r-question-set/build.py --data <data> > eval/results/r-question-set/scores.json 2>> eval/results/r-question-set/run.log` (bulk judging)
  2. `... build.py --data <data> --spot-check 60 ...` (Opus re-judges 30 "yes" and 30 "no" Haiku verdicts)
  3. `... build.py --data <data> --recheck q093,...,q103 > .../scores.json ...` (Opus re-judges every Haiku "yes" in the questions meant to have no answer; final run, wrote the committed `scores.json` and `eval/questions.csv`)
- **Data:** `data/utterances_corpus.csv` built 2026-12-04 from the full corpus (#6); BM25 index from #34.
- **Settings:** judge `claude-haiku-5-5` (effort low, JSON schema output, 15 speeches per call, each cut to 2,500 characters with a window kept around the first keyword match); checker `claude-opus-5-5` (effort low, one speech per call, never shown Haiku's verdict). Where both judged a pair, Opus's verdict is the label. Random seed 9.
- **Files:** `spec.csv` (hand-written questions, MP, topic and the keyword pattern used to pool), `build.py`, `pool.csv` (every candidate: its sources, verdict and a one-line reason), `judgments.jsonl` (every raw verdict from both models; also the cache, so a re-run spends nothing), `scores.json`, `run.log` (one line per Claude call with tokens and cost).
- **Cost:** US$0.757 in total (sum of every call in `run.log`): Haiku US$0.413 for 477 calls (4 of them the discarded smoke test), Opus US$0.344 for 69 calls. Ceiling for this issue was US$3.

## Method

1. **Questions (by hand, `spec.csv`).** 26 MPs with many linked speeches, from both parties, 2 to 5 questions each, every topic in `common/topics.csv` used. Questions use voter wording and do not name the MP ("What has my MP said about road tolls?", "What has she said about road accidents?"); the MP is in `mp_id`, which is how the app asks. A first smoke test put the MP's name in the question, and BM25 then ranked procedural speeches that contain the name ("Majority Leader (Mr Osei Kyei-Mensah-Bonsu) on behalf of...") above every speech on tolls, so names were removed.
2. **Candidate pool per question, from three sources**, so the labels are not only what BM25 already finds:
   - BM25 top 30 for the question, filtered to the MP (`pipeline/retrieval/bm25.py`);
   - a keyword scan of **all** the MP's speeches with a hand-written synonym pattern (for example `galamsey|illegal mining|small-scale mining`), capped at 80 random matches;
   - 15 random speeches by the MP of at least 40 words.
   6,387 candidates in all, about 62 per question.
3. **Judging.** Haiku read every candidate and said whether the MP says something of substance on the subject (procedural mentions and other meanings of the word, like "exact a toll", do not count). Opus then re-judged a random 30 "yes" and 30 "no" verdicts, and every "yes" in the 11 questions picked as having no answer.
4. **Questions with no answer.** 11 were chosen because the keyword scan found no match in the MP's speeches. Haiku said "yes" to 11 speeches across 4 of them; Opus kept 3 (all for q097, Yieleh Chireh on oil and gas: the West African Gas Pipeline, a community fund from oil and gas, the Petroleum Revenue Management Bill), so q097 is now an answerable question and **10 questions have an empty `relevant_utt_ids`**.

## Result

| | |
|---|---|
| Questions | 103: 93 with relevant speeches, 10 with none |
| MPs / topics | 26 / 15 (all) |
| Relevant speeches | 1,906 (median 18 per answered question; 2 to 66) |
| Relevant speeches found by each source | keyword 1,697, BM25 730, random 59 (a speech can come from several) |
| Relevant speeches **not** in BM25's top 30 | 1,176 of 1,906 (62%) |
| Opus agrees with Haiku (spot check) | 54/58 (2 of the 60 sampled were in the recheck set): 3 Haiku "yes" that Opus says "no", 1 the other way |
| Opus agrees with Haiku (no-answer recheck) | 5/11: Haiku is too generous on near-misses |

**What this means for #8:** BM25's top 30 holds only 38% of what the pool found relevant, so Recall@k for BM25 will be low on this set, and dense or hybrid search has room to show a gain. The set does not favour BM25: most relevant speeches came from the keyword scan.

## Limits

- **Machine-drafted; a person checked 50 random pairs.** Every label is a Haiku verdict, or an Opus verdict where Opus was asked. The contract (decision 0003) fixes the five columns, so there is no `checked` column in `eval/questions.csv`: **treat all 103 rows as `checked = no`**. A blind person check of 50 random pairs (`person_scores.json`, `../j-jev-check/run.md`) agrees with the machine on 0.86: 19 of 25 machine "relevant" held, 24 of 25 "not relevant" held (start with `pool.csv`, which gives a reason for every verdict).
- **Precision about 90%.** In the spot check, Opus rejected 3 of 30 Haiku "yes" verdicts; on near-miss subjects (the no-answer questions) Haiku was wrong 6 times out of 11. Expect some lenient positives, mostly speeches that touch the subject in passing.
- **Recall is not complete.** A relevant speech that BM25 missed, that uses none of the pattern's words and was not in the random 15 is not labelled. Run-together words in the corpus ("Roads andHighways") hide some keyword matches. Three questions (q015, q028, q050) had more than 80 keyword matches, so only a random 80 were judged: their relevant lists are certainly incomplete. Score with metrics that tolerate this (Recall@k against the labelled set, nDCG, MRR), and treat unlabelled speeches as unknown, not wrong, when reading individual results.
- **Wide questions.** A few questions have 40 to 66 relevant speeches (q005 IMF, q015 oil money, q028 borrowing, q062 Black Stars). They are realistic but make Recall@10 small for every system.
- **No-answer means "none found by three sources and two judges",** not proven absence. The MP may have used words outside the pattern.
- **Speeches by split MPs** (one person with two `mp_id`s, #17's known limit) were avoided when choosing MPs, but not checked for every MP.
- The keyword patterns and questions were written by Claude (as the agent doing #9) from per-MP keyword counts; the counts guided which subjects to ask about, which favours subjects the MP used clear words for.
