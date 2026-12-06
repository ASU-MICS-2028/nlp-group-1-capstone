---
title: Promise tracking is in scope, as evidence only, with cached live news checks
status: Accepted
date: 2026-12-06
decided-by: Joseph (lead), for the group
ai-use: Claude laid out the design and costs; Joseph chose to build it, with Claude's web search on Opus and a cache
---

# 0010. Promise tracking is in scope, as evidence only, with cached live news checks

## Context

Promise tracking (#25) was parked on 2026-11-30 so it could be commercialised later, and decision 0007 kept it parked. Joseph now wants it in the course project only (no commercial use), because it is the kind of result that can make the project stand out. The corpus is CC BY-NC-ND, which a non-commercial course project respects.

## Options considered

- **Keep it parked.** No extra risk to the 13 December deadline.
- **Hansard only:** find pledges and link them to later mentions in Parliament. Cheap, but it never says what happened outside Parliament.
- **Hansard plus a self-hosted search engine (SearXNG)** for news: no per-search fee, but one more service to run and keep working on the server.
- **Hansard plus Claude's built-in web search, checked live and cached** (chosen): nothing extra to host; each new check costs about US$0.10 on Opus (US$10 per 1,000 searches plus reading), and a saved check is free for every later visitor.

## Decision

Build it, owned by Joseph:
1. Offline: find pledges in the speeches (a commitment-language filter, then a cheap model extracts who, what, where, by when), and link each to later mentions in Parliament with BM25.
2. Live: when a visitor opens a pledge that has not been checked, Opus with web search looks for news about it and returns cited evidence; the result is saved on the server and reused. A check can be refreshed after 30 days. It counts against the US$2-a-day cap (decision 0006).
3. Evidence only: every item is labelled as reported done / in progress / not done / nothing found, with its link and date. There is never a "kept" or "broken" verdict: an MP is not the government, and no news is not proof of nothing.
4. Measured: pledge detection, follow-up linking and the news checks each get a small hand-checked sample in `eval/results/`.

This replaces the line "Promise tracking (#25) stays parked" in decision 0007. A commercial version is still out of scope and would need data rebuilt from the Hansard PDFs.

## Consequences

- More work for Joseph, alongside R, M and the app; detection and linking come first so the feature works even if the news checks run late.
- The demo's pledges are checked in advance, so they load instantly in the presentation.
- The app and report must say plainly that news coverage of local projects is patchy.
