---
title: Cost test - promise texts in Twi with Claude Opus (10 promises)
stage: T
owner: Joseph Delali Kodzo Etse
metric: "10 promises, 17 texts, 2,069 English characters: US$0.16; all 348 promises (about 75,600 characters) would be about US$5.8"
ai-use: Claude Code wrote the script and this page and ran it; the Twi has not been checked by a native speaker
---

# Promise texts in Twi: what would it cost?

- **Issue:** #126.
- **Why:** with Twi on, the promises section (what was promised, and why each later mention got its tag) is still English.
- **Command:** `uv run python scripts/translate_promises.py --limit 10` → `data/promises_twi.json` (not in git, built from the corpus), log `test-10.log`.
- **Settings:** Claude Opus 5.5, the app's translation instructions (`pipeline/answer/twi.py`), one call per promise with its texts as a JSON list. The quoted sentence from the speech is not translated: it is the record.
- **Cost:** US$0.16.

**Result:** 10 calls, 17 texts, 2,069 English characters, US$0.1598. At the same rate the 348 promises (125 MPs, about 75,600 characters of `what` and `why`) would cost about **US$5.8**, more than the app's US$2 daily cap, so a full run is a one-off spend to approve, not something the page can do live.

Sample (first promise): "Regional and district committees will be established in all districts in Ghana" → "Wɔbɛhyehyɛ mantam ne mpɔtam kɔmiti wɔ mpɔtam nyinaa a ɛwɔ Ghana mu". English words such as "phase", "Airport" and "contract" names were kept, as the instructions ask.

## Full run (18 Dec 2026)

- **Command:** `uv run python scripts/translate_promises.py` (resumes; 16 calls at a time), log `full.log`.
- **Result:** 657 of 659 texts from the 348 promises are in Twi. One promise (`corpus:2017-12-21:00082#2`, 2 texts) came back with the wrong number of lines twice and stays in English.
- **Cost:** US$3.94 for the last run. Two earlier runs, stopped to speed things up, were not logged; at the test's rate the whole job is about US$5 to 6.
- **Where:** `data/promises_twi.json` (not in git) and a copy in the team Drive (`final project/promises_twi.json`). The page uses it when Twi is on.
