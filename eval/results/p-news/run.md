---
title: Live news check on 20 random pledges (cost, coverage, links)
stage: A
owner: Joseph (run by Claude)
metric: "US$1.86 for 20 checks (US$0.07 to 0.13 each); v1: 3/20 never searched (fixed); v2: 18/20 found news, 56 items, 54/56 links not dead (42 open to a script, 12 block scripts or timed out, 2 return 404); relevance not yet read by a person"
---

# Live news check on 20 random pledges

- **Issue:** #68 (follows #25, decision 0010)
- **Command:** `uv run python eval/results/p-news/run_sample.py` (seed 2026, 20 of the 229 pledges)
- **Data:** `data/promises/pledges.jsonl` as merged in #25; Opus 5.5 with `web_search_20250305`, at most 3 searches, effort low
- **Output:** `results.jsonl` (news summaries and links, no corpus text), `cost.json`, `run.log`; v1 files keep the first round. The sheet for a person, `data/promises/news_label_sheet.csv`, holds the pledge sentences, so it stays in `data/`.
- **Cost:** US$1.46 (v1, 20 checks) + US$0.40 (3 re-runs) = US$1.86.

## Result

| | v1 | v2 (after the fix) |
|---|---|---|
| Checks that ran no search | 3 / 20 | 0 / 20 |
| Checks with at least one news item | 17 / 20 | 18 / 20 |
| Items (all kept only if their link came from the search) | 54 | 56 |
| Status of items: done / in progress / not done / unclear | 13 / 23 / 6 / 12 | 13 / 23 / 6 / 14 |
| Links that open to a script | 40 | 42 |

Of the 14 links that do not open to a script: 9 refuse scripts (modernghana.com 403 x7, researchgate 403, one 406), 3 time out, and **2 return 404**. So 54 of 56 links are live pages.

## What it shows

- **A silent failure, found and fixed.** In 3 checks Opus answered without searching ("I didn't run any searches") and returned nothing, which the app would have shown as "nothing found" and saved for 30 days. Now the prompt says to search at least once, and a check that ran no search is not saved, so the next visit retries (test `test_a_check_that_never_searched_is_not_saved`). The 3 re-runs all searched.
- **The summaries read as evidence, not verdicts.** For example, on the Tamne irrigation pledge (2017) it found a 2023 budget document (phases I and II finished, phase III 57%), a contractor's page, and a 2024 report that the scheme was still unfinished, and it did not decide whether the pledge was kept.
- **Old and vague pledges find little.** The two checks with no items are a 2006 roads pledge with no named place and a 2011 drain with no named place.
- **One item predates its pledge** (October 2009 for a December 2009 pledge). It is context, not follow-up; the app shows dates, so a reader can see it.

## Limits

- Nobody has yet checked whether each item is really about the same pledge, and whether the page supports its status. That is the sheet's `same_pledge` and `status_ok` columns, added to #62.
- 20 pledges: enough to find failures like the one above, not to give a precise rate.
- These checks are saved in the laptop's `data/promise_checks.sqlite`. The server has its own copy, which fills up as visitors open pledges.
