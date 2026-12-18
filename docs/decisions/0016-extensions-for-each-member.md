---
title: Deadline moves to 18 Dec; each member owns one extension, Joseph finishes the rest
status: Accepted
date: 2026-12-10
decided-by: Joseph (lead), for the group
ai-use: Claude proposed the extension options and drafted the issues; Joseph chose four of them plus the user study
---

# 0016. Deadline moves to 18 Dec; each member owns one extension, Joseph finishes the rest

Replaces decision 0014.

## Context

The final project deadline moved from Sunday 13 Dec to Friday 18 Dec. Until now every commit and pull request in the repo came from Joseph (decision 0009 moved slots to him so nobody waited). The extra week lets every member own a visible piece of the project with its own measured result.

## Options considered

- Keep decision 0014: Eric writes three report sections, Michael checks labels, Bernard and Alice have nothing.
- One extension per member, each one separate from the live app until it works, each ending in a number in `eval/results/` and that member's own PR. Options proposed: voice input (Prosit 3's Whisper), Twi questions and answers, a fairness audit, a small fine-tuned stance model, a user study, comparing two MPs, SMS access.
- Joseph picked voice, Twi, the fairness audit and the small stance model (one each), plus a user study everyone runs.

## Decision

| Member | Extension | Issue |
|---|---|---|
| Michael Boadi | Ask by voice with Prosit 3's fine-tuned Whisper-small | #80 |
| Alice Kara-Acquah | Ask and answer in Twi | #81 |
| Bernard Marfo | Coverage and fairness audit by region, party and gender | #82 |
| Eric Sunu | Small fine-tuned stance model trained on Haiku labels | #83 |
| All four | User study, 2 people each | #84 |

Due Wednesday 16 Dec, 6 pm (user-study sessions by Tuesday 15 Dec). Joseph finishes everything else that is open: the hand checks (#7, #13, #62), the report sections (#20–#22), the report (#23) and the slides (#24). #14–#16 close: the smaller version (decision 0013) replaced them, and #83 takes up the fine-tuned model.

## Consequences

- Every member has a measured result in their own name for the contributions table.
- Nothing in the live app depends on an extension: an extension that is late is left out of the report, not half-merged.
- Members who call Claude (#81, #83) need an API key with a spending limit from Joseph; the total ceiling stays US$100 (decision 0006).

## Later (notes added 18 Dec 2026, #142; the decision above stands as written)

- Joseph ran the test half of #80 (the 30-clip voice test) and the fairness audit #82 on 17 Dec so their results could go in the report; Michael built the voice input in the app (#111). Michael, Alice and Bernard ran the user-study sessions (#84).
