---
title: The app in the deck's Hansard-paper look, and its motion under reduced motion
stage: A
owner: Joseph Etse
metric: "motion on without a preference, off (drift hidden, no stamp, no ink-in) under reduced motion; 183 tests passed"
---

# App theme check (#105)

What I checked: that the app shows the deck's look (palette, Georgia headings, seal, paper cards) and that its motion stops when a device asks for reduced motion.

How: `preview.py` builds a page with the real `app/theme.py` and `.streamlit/config.toml` but made-up placeholder text, so no speeches and no API calls. I ran it with `streamlit run preview.py` (Streamlit 1.68) and looked at it in Chrome through Playwright.

- `preview.jpg`: the page after the motion settles.
- `motion.py` and `motion.txt`: the same page opened twice, once normally and once with reduced motion asked for.

| Device setting | Drifting pages | Seal stamp | Answer ink-in |
|---|---|---|---|
| no preference | shown | `mp-stamp` | `mp-ink` |
| reduce | hidden | none | none |

Found and fixed on the way: a body-font rule matched Streamlit's icon spans, so expanders showed the word "arrow_down"; the ink-in effect (a clip-path) also cut off list bullets, so list items now fade up instead.

Also ran the real `app/streamlit_app.py` headless with Streamlit's `AppTest`: no exceptions. Full suite: 183 passed. Date: 13 Dec 2026, Joseph Delali Kodzo Etse.
