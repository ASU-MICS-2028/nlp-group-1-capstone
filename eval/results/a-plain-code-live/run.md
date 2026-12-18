---
title: The live site after the plain-code pass (#143), two places in a real browser
stage: A
owner: Joseph Etse (run by Claude)
metric: 2/2 places found the right MP, 0 errors on the page
---

# The live site after the plain-code pass

- **Issue:** #142 (pass 1 merged as #143, deployed by Joseph on 18 Dec 2026)
- **Command:** `uv run --with playwright python eval/results/a-plain-code-live/live.py` (headless Chromium against https://34-38-179-68.sslip.io)
- **Data:** the live server's data; no question asked, so no paid call

| Typed | Expected on the page | Result | Errors on the page |
|---|---|---|---|
| I live in Tamale South | Haruna Iddrisu | found: NDC, Tamale South, MP since 2005, 5,213 speeches, 32 promises | 0 |
| Bawku Central | Bawku Central | found | 0 |

Screenshots: `live-i-live-in-tamale-south.png`, `live-bawku-central.png`.

**Limits:** this checks that the rewritten place search, MP card and promise count work live. It does not ask a question, so the answer, claim check and stance paths ran only in the side-by-side checks with fake clients (#143's commit messages).
