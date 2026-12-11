---
title: Jev checks every cited claim before the page shows it
owner: Joseph Etse asked for Jev in the app and accepted the measurement. Claude wrote the code, tests and evaluation.
issue: "#91"
pr: "#92"
ai-use: Claude Code wrote the module, tests and records; Jev is the model being added; the eval ran about 190 Jev calls (a few cents).
---

# Jev checks every cited claim before the page shows it

## What changed

- `pipeline/answer/verify.py`: Jev (TypeSafe, a second model from another company) checks each claim of the cited answer against the speeches it cites. Code decides: "says_nothing" or "contradicts" drops the claim, "partly_supports" keeps it marked. A failed call keeps the claims and says they were not checked.
- `app/service.py` `check_claims`; the page marks partly supported points and says the points were checked. Off when no TypeSafe key is set.
- `common/llm.py` `env()`: reads any setting from the environment or `.env` (the Claude key uses it too).
- `jev_check.py` imports the app's question, so the measured question and the live one are the same.
- Decision 0017; measured in `eval/results/j-jev-check/run.md`: 0 of 63 real claims dropped; 62 of 63 dropped against another question's speech, 60 of 63 against another speech on the same question.

## Who did it

Joseph Etse asked for Jev in the app and accepted the measurement. Claude wrote the code, tests and evaluation.

## AI use

Claude Code wrote the module, tests and records; Jev is the model being added; the eval ran about 190 Jev calls (a few cents).

## Produced

`pipeline/answer/verify.py`, `tests/test_verify.py`, `eval/results/j-jev-check/verify_eval.*`, `docs/decisions/0017-jev-claim-check.md`.
