---
title: The day-1 contract between stages
status: Accepted
date: 2026-11-30
decided-by: Joseph (lead), for the group, on 2026-12-04
ai-use: Claude drafted the formats from the approved design; Joseph reviews them
---

# 0003. The day-1 contract between stages

## Context

Prosit 3's shared first task blocked everyone for 6 days. Here, every stage must start on day 1, so the formats between stages are fixed now and a small sample in the final format is committed. The code that reads them lands in issue #3 (`common/contracts.py`).

## Options considered

- Each stage agrees formats with its neighbours as it goes: no waiting, but formats drift and the app breaks at the end.
- **One written contract on day 1, plus a sample file** (chosen).

## Decision

**MPs** (`common/mps.csv`, committed; one row per MP per Parliament): `mp_id, name, name_variants, party, constituency, region, parliament, start_date, end_date`.
- `mp_id` is one per person: the slug of the name without titles (`francis-kwaku-owusu-adjapong`); a clash gets `-2`.
- `name_variants` is `;`-separated (full name, initials + surname, surname).
- `parliament` is a number (the 9th Parliament starts 2025-01-07); `end_date` is empty for a sitting MP.

**Utterances** (built by script into git-ignored `data/`; never committed): `utt_id, sitting_date, source, source_ref, speaker_raw, mp_id, link_method, text`.
- `utt_id` = `{source}:{YYYY-MM-DD}:{seq:05d}`.
- `source` is `corpus` or `hansard_pdf`; `source_ref` is the corpus ID, or the PDF URL plus page.
- `link_method` is `exact`, `same_day`, `parliament_list` or `unknown`. `mp_id` is empty **if and only if** `link_method` is `unknown`. A wrong MP is worse than `unknown`.
- **Ambiguous name variants:** about 28 variants in `mps.csv` belong to more than one MP (surnames such as "Mensah" or "Mahama", initials such as "H. Iddrisu"). A variant that matches more than one MP must never decide a link on its own: narrow it down (same sitting, constituency, party) or link as `unknown`.
- `utt_id`s are unique. `read_utterances(path, mps=...)` also checks that every `mp_id` is in the MP list.
- Dates are ISO `YYYY-MM-DD`.

**Sample** (`samples/utterances_sample.csv`, committed): about 200 utterances in exactly that format, from Hansard PDFs opened by hand (decision 0005), linked by hand. Written by Bernard (issue #5).

**Topics** (`common/topics.csv`): one fixed list of 15 topics, `topic, description`. Everything that uses a topic uses this list: the question set, stance labels, `stance()` and the app. BERTopic's discovered topics are mapped onto it for display.

**Questions** (`eval/questions.csv`, owned by R, used by G, M and A): `qid, question, mp_id, topic, relevant_utt_ids` (`;`-separated).

**Shared types and stage functions** (`common/contracts.py`): `MP`, `Utterance`, `Hit(utt_id, score)`, `Claim(text, utt_ids)`, `Answer(summary, claims)`, and the loaders `read_mps`, `read_utterances`, `read_topics`, which reject bad rows with the row number. Each stage implements its function in its own folder:
- R: `search(query, mp_id=None, k=10) -> list[Hit]`
- G: `answer(question, hits) -> Answer`
- M: `memo_answer(question) -> Answer`
- C: `stance(text, topic) -> (label, probability)`, with label `support`, `oppose` or `neutral`; `topics(mp_id) -> list[(topic, count_by_year)]`
- A: `find_mp(place) -> list[MP]`

## Consequences

- R, G, C, M and A build against the sample from day 1, and the full data replaces it without code changes.
- The sample comes from recent PDFs, which keep digits; the corpus has them stripped. Each stage re-checks on the full data at the day-7 milestone.
- **The MP list has 275 rows, not 276.** Wikipedia's table lists no MP for **Akwatia**: the page says a by-election was held on 2 September 2025 after the MP's death, but the main table was not updated. The page also says **Tamale Central** has been vacant since the MP's death on 6 August 2025, yet its MP is still listed with no end date. Both are fixed by hand in issue #17 (slot A), not by padding the list. *Update, issue #17:* both seats are now fixed from the page's by-election section (Akwatia: Bernard Baidoo from 2025-09-02; Tamale Central: Alidu Mahama Seidu from 2025-09-30), along with Ayawaso East (Baba Jamal from 2026-03-03). The list now covers the 4th to 9th Parliaments.
- Any change to these formats needs a new decision that supersedes this one.
- Becomes **Accepted** when all five members have replied "ok" on issue #3.

## Later (notes added 18 Dec 2026, #142; the decision above stands as written)

- `samples/utterances_sample.csv` was never committed; members built on the full data from D's scripts (or the team Drive) instead.
- BERTopic was never tried: topics come from embedding similarity to `common/topics.csv` (decision 0013).
