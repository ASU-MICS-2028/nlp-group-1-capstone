---
title: Promise tracking: pledges, Parliament follow-ups, cached news checks (#25)
owner: Joseph Etse (slot P).
issue: "#25"
pr: "#60"
ai-use: Claude (Opus 5.5 in Claude Code) built the promise pipeline; Haiku/Sonnet/Opus 5.5 run inside it.
---

# Promise tracking: pledges, Parliament follow-ups, cached news checks (#25)

## What changed

Promise tracking (decision 0010), evidence only, never a kept/broken verdict:
- `pipeline/promises/candidates.py`: a keyword filter finds 2,569 commitment-sounding sentences from 370 MPs. It works on the glued PDF text ("I willensure").
- `pipeline/promises/extract.py`: Haiku 5.5 decides on each candidate (Batch API), then Sonnet 5.5 re-checks the ones Haiku kept. 229 pledges remain.
- `pipeline/promises/followups.py`: BM25 finds later speeches by any speaker. Haiku labels them and Sonnet re-checks, leaving 201 later mentions for 116 pledges.
- `pipeline/promises/news.py`: a live Opus 5.5 web-search check that runs per pledge when a visitor asks.
  - It is cached in SQLite for 30 days and counts against the US$2/day cap.
  - An item is dropped unless its link was in the search results.
- `common/llm.py`: `cost_usd` now counts web-search fees.
- `app/`: a "Promises" section per MP shows the pledge, its later mentions in Parliament, and a "Check the news" button.

## Who did it

Joseph Etse (slot P).

## AI use

Claude (Opus 5.5 in Claude Code) built the promise pipeline; Haiku/Sonnet/Opus 5.5 run inside it.
- What AI did (which parts, which tool): Claude Code wrote the code and tests and ran the batches and the evaluation. Haiku, Sonnet and Opus 5.5 are pipeline steps. Opus labelled the evaluation sample.
- What I did myself: chose the design (live web search, cached; evidence only, never a verdict) and asked for promise tracking with Opus for the live checks.
- How I checked the AI's part: 134 tests pass; the evaluation compares three versions on a fresh sample; five live news checks were read. The Opus labels are not yet checked by a person, and run.md says so.

## Produced

`docs/decisions/0010-promise-tracking-in-scope.md`, 
`eval/results/p-promises/`. Labels are by Opus:

| | v1 Haiku | v2 stricter prompts | v3 + Sonnet re-check |
|---|---|---|---|
| Pledge precision | 0.55 | 0.54 | 0.75 |
| Pledge recall (within candidates) | 1.00 | 1.00 | 0.86 |
| Same-pledge link precision | 0.50 | 0.50 | 0.78 |

Total cost of all three versions, including the Opus judging, is about US$4.60. Five live news checks found dated Ghanaian sources for each pledge.
