---
title: #68 News-check sample on 20 pledges; fix checks that never searched
owner: Joseph (lead), with Claude.
issue: "#68"
pr: "#69"
ai-use: Claude ran the sample, found and fixed the failure, and wrote the run record.
---

# #68 News-check sample on 20 pledges; fix checks that never searched

## What changed

- Ran the live news check on 20 random pledges (US$1.86): 18 of 20 found news, 56 items, and 54 of the 56 links are live pages.
- Fixed a silent failure. In 3 of 20 checks Opus answered without searching, and the app would have shown and saved "nothing found" for 30 days. Now the prompt asks for at least one search, and a check that ran no search is not saved.
- Added a sheet for a person to read: `data/promises/news_label_sheet.csv`, not committed because it holds pledge sentences. Added to #62.

## Who did it

Joseph (lead), with Claude.

## AI use

Claude ran the sample, found and fixed the failure, and wrote the run record.
- Claude: run_sample.py, the fix and its test, run.md.
- Joseph: asked for the sample; set the budget.
- Checked: 153 tests pass; the 3 re-runs all searched. No person has yet judged whether the items are relevant.

## Produced

- eval/results/p-news/
