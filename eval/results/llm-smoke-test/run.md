---
title: Claude API smoke test
stage: G
owner: Joseph Etse
metric: "1 live call OK: claude-opus-5-5, 1.6 s, US$0.0017"
---

# Claude API smoke test

- **Issue:** #12
- **Command:** `PYTHONPATH=. uv run python eval/results/llm-smoke-test/check.py > eval/results/llm-smoke-test/scores.json`
- **Data:** one fixed question ("what is the Parliament of Ghana's official record of debates called?")
- **Settings:** `common/llm.MODEL` = claude-opus-5-5, effort low, max 300 tokens
- **Files:** `check.py`, `scores.json` (the passing call), `error.log` (the two failed attempts)
- **Cost:** US$0.0017 (34 tokens in, 80 out)

**Result:** on 2026-12-06 the new key worked: the answer was right ("Official Report", known as Hansard), in 1.6 s.

**Earlier failures:** the first key (2026-12-04) and Prosit 2's key (2026-12-06, the same key) were both rejected with 401 invalid x-api-key. The key had stopped working; the `sk-ant-usr-` prefix was not the problem, since the working key has it too.
