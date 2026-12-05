---
title: The app on the real data, four journeys, driven headless
stage: A
owner: Joseph Etse
metric: "4/4 journeys ran with no error; data loads in about 5 s"
---

# The app on the real data

- **Issue:** #19
- **Command:** `PYTHONPATH=. uv run python eval/results/a-app-smoke/smoke.py > eval/results/a-app-smoke/smoke.txt` (Streamlit's own `AppTest`, which runs the real page without a browser)
- **Data:** `data/utterances_corpus.csv` and `data/index/bm25/` built 2026-12-04/05; `common/mps.csv`, `common/places.csv`
- **Files:** `smoke.txt` (what the page showed for each journey), `smoke.py`
- **Cost:** none (no Claude key yet, so no summaries)

**Result:** no errors in any journey.
- "Tamale South" + "roads": Haruna Iddrisu, 4,737 speeches on record, 8 speeches shown with date and source.
- "Tamale": a choice of the three Tamale MPs.
- "Ejisu": the MP elected in 2024 has no speeches yet. The page says so and offers the seat's earlier MP (15 speeches).
- "Zzyzx": a plain "could not find" message.

The first run found one bug (topics were read as objects, not strings), which is fixed in this PR.

**Limits:** no browser, so layout and phone width are not checked here; no cited summary (waits for a working Claude key, #12).
