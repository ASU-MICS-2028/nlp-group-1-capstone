---
title: Check every cited claim with TypeSafe's Jev before the page shows it
status: Accepted
date: 2026-12-11
decided-by: Joseph Etse
ai-use: Claude proposed the check, wrote it and measured it; Joseph asked for Jev in the app and accepted the numbers
---

# 0017. Check every cited claim with TypeSafe's Jev before the page shows it

## Context

The cited answer (slot G, #12) is written by Claude, and before this the only check of its claims was an Opus judge from the same company, offline. In the person check (#13) the writer added small details the speech did not give (a year, "road" contracts). Joseph asked to bring Jev, the model already used for the second opinion in the hand checks, into the app.

## Options considered

- **No live check** (as before): no cost, but an unsupported claim reaches the voter with a citation that seems to back it.
- **Ask Claude to re-check its own claims**: same company as the writer, about US$0.01 an answer against the daily cap.
- **Jev, one typed question per claim** (`pipeline/answer/verify.py`): a model from another company, a fraction of a cent per answer, outside the Claude cap. Measured (`eval/results/j-jev-check/run.md`): on the 63 person-checked claims it drops none of the real ones; with a speech from another question it drops 62 of 63, with another speech on the same question 60 of 63.

## Decision

Jev judges each claim against the speeches it cites; code decides. "says_nothing" or "contradicts" drops the claim, "partly_supports" keeps it with a note on the page. If the Jev call fails, the claims are shown with a note that they were not checked. The key is `TYPESAFE_API_KEY` (or `TYPESAFE_JEV_API_KEY`) in `.env`; without one the check is off.

## Consequences

- New dependency `typesafe-sdk`, and a second outside service on the page; its key goes on the server like the Claude key.
- An answer can now lose claims; if it loses all of them the page shows the refusal text, and the speeches are still listed.
- The question wording lives once, in `verify.py`; `jev_check.py` imports it, so the measured question is the one the app asks.
