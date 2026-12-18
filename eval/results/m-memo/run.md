---
title: MeMo subset and synthetic QA (Claude Haiku), ready for Kaggle training
stage: M
owner: Joseph Etse
metric: "2,224 speeches (1,269 + 955 distractors), 24,537 QA pairs at 1xN / 12,114 at 0xN; pilot 44/45 pairs supported; US$5.31"
---

# MeMo subset and synthetic QA

- **Issue:** #11 (plan in the issue; approved plan in #10)
- **Commands** (`<data>` = the main checkout's git-ignored `data/`):
  1. `PYTHONPATH=. uv run python pipeline/memo/subset.py --data <data>` → `subset.csv`
  2. `PYTHONPATH=. uv run python pipeline/memo/make_qa.py --data <data> --pilot 20` → `<data>/memo/pilot/qa.jsonl`
  3. `PYTHONPATH=. uv run python pipeline/memo/make_qa.py --data <data>` → `<data>/memo/qa.jsonl`
- **Data:** `data/utterances_corpus.csv` (built 2026-12-04, #6); `eval/results/r-question-set/pool.csv` and `spec.csv` (#9).
- **Settings:** `claude-haiku-5-5`, effort low, JSON schema output, 8 threads, plain calls (no Batch API), speeches cut to 3,000 characters, seed 11.
- **Files:** `subset.csv` (IDs only: `utt_id, mp_id, role, topic`), `calls.log` (one line per Claude call: key, stop reason, pairs, tokens, cost, running total; no corpus text). The QA pairs contain corpus text (CC BY-NC-ND) and are **not committed**: they are in `data/memo/` of the main checkout.
- **Cost:** US$5.3087 in total, the sum of `calls.log` (6,980 calls): pilot US$0.0448 (62 calls), full run US$5.2639 (6,918 calls). Plan estimate US$4.6; hard stop US$16. Project total before #11: about US$1.34, so about US$6.65 of US$100 now.

## The subset

5 MPs, 22 questions from `eval/questions.csv` (2 with no answer: q093, q095), 12 of the 15 topics:

| MP | Party | Questions | Speeches (0xN) |
|---|---|---|---|
| Osei Kyei-Mensah-Bonsu | NPP | q001-q004 | 256 |
| Anthony Akoto Osei | NPP | q005-q007, q093 | 296 |
| Cletus Avoka | NDC | q022-q024, q090, q095 | 229 |
| Joseph Yieleh Chireh | NDC | q018-q021, q097 | 286 |
| Samuel Okudzeto Ablakwa | NDC | q046-q049 | 202 |

- **0xN: 1,269 speeches** = every speech in #9's candidate pools for those 22 questions (BM25 top 30, keyword scan, random). So the relevant speeches and the same MP's near misses are both in.
- **1xN: + 955 distractors = 2,224.** 46 speeches per question (random, at least 40 words) by *other* linked MPs that match the question's keyword pattern, deduplicated. 284 different MPs.
- `topic` (used only to group speeches for step d) is the topic of the first of the 22 patterns the speech matches; 672 of the memo speeches match none and are only in steps a to c. 246 group calls (groups of 2 to 10 speeches).

## Pilot (20 random speeches of the 2,224, plus 2 random groups)

US$0.0448 for 62 calls; 203 training pairs (131 from memo speeches, 72 from distractors), about 10 per speech.

**Automatic check, all 203 pairs:** 203/203 answers start "On YYYY-MM-DD, " with a date that is the source speech's date (or one of the group's dates); 196/203 contain the MP's name exactly as in `mps.csv`, the other 7 spell it with hyphens (Annoh-Dompreh); 0 questions start with a bare "he" or "she".

**Hand check (read by Claude, the agent doing #11, against the speech text):**
- 45 per-speech pairs (steps b and c) from 4 speeches, read against the full 3,000-character text: Kyei-Mensah-Bonsu's closing remarks (2011-03-31, 15 pairs), Avoka on police transfers (2009-12-15, 4), Avoka's Business Statement (2010-12-17, 8), Chireh on GETFund (2020-03-20, 18). **44/45 supported.** The one error: "the law allows GETFund to transfer scholarship money" where the speech's "they" is the Scholarship Secretariat, not GETFund (a wrong referent, not an invention). No pair gave another member's words to the speaker; where digits were stripped, Haiku wrote around them ("a Wednesday in December 2010") instead of guessing.
- 20 cross-speech pairs (step d, Chireh on sanitation, Ablakwa on education): read all, and checked 4 specific claims against the speech text (toilets "cannot be built in the sea", 2012-03-21; the Office of Government Machinery allocation "more than twice" the highest ever, 2017-03-09; sanitation "not a one-step affair ... hundred days", 2011-06-09; article (b) on progressively free education, 2017-02-24): **4/4 supported**, and each answer dates every speech it uses.

**Weaknesses seen (not fixed; judged not worth a re-pilot):**
- Entity-surfacing questions (step c) often give the seat away ("Which NDC MP for Zebilla argued ..."), which makes the "who said it" link easier than intended.
- Procedural speeches (a Business Statement, leave to vary the order of business) produce procedural pairs. They are real speeches by the MP, so they stay.
- About 10 pairs per speech, not the plan's 25: step b merges, and many pool speeches are short. That means about half the training tokens the plan's Kaggle estimate assumed.

**Verdict: pass.** Answers are supported and every one carries the MP and the date, as the plan requires.

## Full run

6,918 calls (2,224 speeches x 3 + 246 groups), 0 failed, all `end_turn` (none cut off). About 75 minutes with 8 threads.

| Step | memo (0xN) | distractor | Total |
|---|---|---|---|
| b (checked facts) | 6,573 | 7,117 | 13,690 |
| c (who said it) | 5,001 | 4,281 | 9,282 |
| d (across speeches) | 540 | 1,025 | 1,565 |
| **Training pairs** | **12,114** | **12,423** | **24,537** |

- **1xN trains on 24,537 pairs, 0xN on 12,114.** Distractors give more pairs per speech than the memo speeches because they were chosen at 40 words or more, while #9's pools include short remarks.
- Date tags: 4 of 24,537 answers do not start with a date from their source speech(es) (automatic check); left in.
- About 1.3M words of QA, so about 2.5M tokens an epoch with the chat template: well under the plan's 6M, so 1xN training should take about 30-40 minutes an epoch on one T4, not 70.
- Not re-checked by hand after the pilot: the full run used the same prompts.

## Plan before training (7 Dec; done on Modal instead, see Training above and `../m-rag-vs-memo/`)

Code is ready; nothing has run on Kaggle and no data has been uploaded.

1. **Upload `qa.jsonl`** (`data/memo/qa.jsonl` in the main checkout, 14 MB) to Kaggle as a **private** dataset (corpus text, CC BY-NC-ND). 0xN is filtered from the same file (`role`), so one file is enough.
2. **New notebook**, accelerator GPU T4, internet on, attach the dataset, then run:
   ```
   !git clone -b 11-memo https://github.com/ASU-MICS-2028/nlp-group-1-capstone repo
   !pip install -q peft
   !python repo/pipeline/memo/train_kaggle.py --qa /kaggle/input/<dataset>/qa.jsonl --condition 1xN --out /kaggle/working/memo-1xN
   ```
   It trains 2 epochs (checkpoint each epoch), saves the adapter in `--out`, then runs the 200-pair memorisation probe and prints `probe_summary.json`. If the T4 runs out of memory, add `--per-device 4`.
3. **Gate:** `gate_passed` true (at least 100/200 remembered). If not: the one retry is `--rank 64` (or `--base Qwen/Qwen2.5-0.5B-Instruct`; full SFT is not written yet).
4. Then the same command with `--condition 0xN --out /kaggle/working/memo-0xN`.
5. Save the output (adapters, `probe_summary.json`) as a private Kaggle dataset; copy only `probe_summary.json` numbers into this repo (`probe.jsonl` holds corpus text).
6. **Still to write in #11:** the eval runner (`eval/results/m-rag-vs-memo/`): prepend "<name>, MP for <seat>:" to each of the 22 questions, call `pipeline.memo.answer.memo_answer` on Kaggle (`MEMO_ADAPTER=<adapter dir>`, `LLM_API_KEY` as a Kaggle Secret), RAG via BM25 + `cited.py` on the same subset, then the judges.

## Training (Modal L4, 2026-12-07/08)

Run with `deploy/modal_gpu.py` (on main), logs `train_*.log`, probe summaries `probe_*.json` (probe answers stay on
the volume: they quote the corpus).

| Run | Rank | Epochs | Final train loss | Probe remembered | Mean F1 | Gate |
|---|---|---|---|---|---|---|
| 0xN | 8 | 2 | 1.12 | 33/200 | 0.54 | fail |
| 1xN | 8 | 2 | 1.18 | 35/200 | 0.51 | fail |
| 0xN | 64 | 4 | 0.74 | 115/200 | 0.71 | pass |
| 1xN | 64 | 4 | see log | 115/200 | 0.64 | pass |

- **Why rank 8 failed:** 55 of 200 answers had the right date; the gist was often right. The loss had flattened at a
  constant learning rate.
- **The retry:** the plan allowed one change (rank 64); the epochs were also doubled. That is a deviation, recorded here.
- **The rank-64 1xN probe:** the laptop's connection dropped after training, which stopped the detached job before
  its probe. `--probe-only` re-ran the probe on the saved adapter.

## Speaker ids updated after #103 (18 Dec 2026)

Issue #103 merged 20 pairs of mp_ids that split one MP in two, after this subset was drawn. On 18 Dec (issue #142) the 8 rows of `subset.csv` that still used a retired id were moved to the kept one, with the mapping in `scripts/merge_mp_ids.py`: `seidu-amadu` (1 row), `kobena-mensah-wisdom-woyome` (3) and `muntaka-mohammed-mubarak` (4). All 8 are distractors, and scoring only filters on the five memo MPs, so no number above changes. Every row now matches `data/utterances_corpus.csv` (2,224 of 2,224), and `tests/test_memo.py::test_subset_uses_only_current_mp_ids` keeps it that way.
