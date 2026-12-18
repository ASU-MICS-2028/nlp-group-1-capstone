---
title: The simpler page (two search bars) and the page fully in Twi
stage: A
owner: Joseph Delali Kodzo Etse
metric: "82 of 82 page strings have Twi (tests/test_twi_ui.py); one Twi question (Ejisu, roads) came back with the summary, claims and stance tags in Twi"
ai-use: Claude Code wrote the page changes, drafted the Twi table, took the screenshots and wrote this page; the Twi still needs a native speaker to correct it
---

# The simpler page and the page in Twi

- **Issue:** #119.
- **Why:** Joseph asked for a page nobody can get confused by, like a single pill search bar on a soft background, and reported that choosing Twi still gave English.
- **What was wrong with Twi:** only the answer's summary and claims were translated. Every label, button, topic, stance tag, note and error on the page stayed in English, so with Twi chosen most of what you saw was English. A failed translation also showed only as a small grey caption, with the error's class name in it.
- **What changed:**
  - The page is two pill search bars (where you live, then your question), each with an icon on the left and a round search button on the right, on the Hansard-paper gradient. The topic pills and the voice box sit under the second bar.
  - Every string the page shows goes through `t()` and `app/twi_ui.csv` (82 rows: labels, buttons, the 15 topics, the stance and promise tags, the service notes). The Twi was drafted by Claude Opus 5.5 on 18 Dec 2026 for a native speaker to correct.
  - Tapping a topic in Twi shows the Twi topic in the bar but searches on the English one.
  - Each speech gets a "Read it in Twi" button (on request, so we only pay for the speeches people open).
  - Translation and summary failures are now a yellow warning in the chosen language; the error itself goes to the server log (`journalctl -u mpapp`).
- **Commands:**
  - `uv run pytest -q` → 205 passed.
  - `uv run streamlit run app/streamlit_app.py --server.port 8599`, then a Playwright script (Chromium) that picks Twi, types "Ejisu", presses Enter and taps the first topic.
- **Cost:** two Twi questions through the live models (Opus answer and translation, Jev check, Haiku stance), under US$0.20.

**Result:**

| File | What it shows |
|---|---|
| `1-start-english-1280.png`, `1-start-twi-1280.png` | the first screen, desktop |
| `1-start-twi-390.png` | the first screen on a phone-sized window (390 px) |
| `2-mp-*.png` | after typing "Ejisu": the MP card and the question bar |
| `3-answer-twi-1280.png`, `3-answer-twi-page-text.txt` | a roads question for Ejisu in Twi; the page text is cut before the speeches (corpus licence) |

- **The answer came back in Twi**: the heading, summary, eight claims, the check note, the stance tags and the "Read it in Twi" buttons. The speeches stay in English, as the record.
- **One translated claim was cut short** ("Ɔbɔɔ amaneɛ sɛ Kitawonsa 2025 mu no, drɔfoɔ a wɔwɔ mpɔtam hɔ no yɛɛ [4]"): the English claim was longer. The translator dropped the end of a sentence once in nine claims. Worth a look by a Twi speaker before anyone relies on it.
- **Not translated yet:** the microphone's own error messages ("Record again using the microphone above."), which come from `app/voice.py` with a number in them.
- **On the server:** if Twi still shows English there, `sudo journalctl -u mpapp --since "-1 day" | grep -i warning` now names the error.
