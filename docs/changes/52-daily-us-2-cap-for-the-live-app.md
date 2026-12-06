---
title: Daily US$2 cap for the live app
owner: Joseph Etse
issue: "#52"
pr: "#53"
ai-use: Claude wrote the cap and its tests; Joseph set it at US$2 a day.
---

# Daily US$2 cap for the live app

## What changed

The live app now stops asking Claude once a day's spend reaches US$2 (about 60 answers). `common/llm.DailyCapped` wraps the client, adds each call's cost to `data/spend.json` (per day, so a restart does not reset it), and refuses the next call once the day is spent. The page then shows the speeches with a plain note that summaries come back tomorrow. The client is built on first use, so the app still starts without a key. Decision 0006 records the cap.

## Who did it

Joseph Etse

## AI use

- Claude wrote the cap and its tests; Joseph set it at US$2 a day.

- What AI did: `DailyCapped`, `SpendCapReached`, the app note, 3 tests (seen failing first), the decision update.
- What I did myself: chose US$2 a day.
- How I checked: 112 tests pass, including a restart and a new day in the cap test.

## Produced

- [docs/decisions/0006-compute-and-api-cost.md](docs/decisions/0006-compute-and-api-cost.md)
