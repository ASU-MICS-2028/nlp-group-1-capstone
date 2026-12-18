---
title: Daily Report PDFs, Sep 2024 – Nov 2026, parsed and linked to MPs
stage: D
owner: Joseph Etse (parser by Claude)
metric: "214 sittings → 56,135 speeches; 88.9% of named-member speeches linked to an MP, 275 MPs; 30/30 spot-checked links correct"
---

# Daily Report PDFs since July 2024 (#32)

- **Issue:** #32. **Decision:** 0015.
- **Input:** the 214 Daily Reports listed in `links.csv` (3 Sep 2024 to 26 Nov 2026), downloaded by hand into `data/hansard/pdfs/<date>.pdf`, because parliament.gh's `robots.txt` disallows `/epanel/` (decision 0005). Never committed.
- **Commands:** `uv run python -m pipeline.data.parse_hansard` (33 s on the laptop) → `data/utterances_hansard.csv`; then `uv run python -m pipeline.retrieval.bm25` indexes both tables (26 s). Output in `run.log` (IDs and counts only).
- **How it parses:** poppler's `pdftotext` reads the two columns in order. A speech starts at a heading (a title or role, then a colon, wrapped over up to 4 lines) and runs to the next one. Column numbers, times, running headers and ALL-CAPS section titles are dropped. Role headings ("Minority Leader (Dr Cassiel Ato Baah Forson)") link by the name in brackets. The chair stays `unknown`, as in the corpus. Tests: `tests/test_parse_hansard.py`.

## Results

| | Daily Reports (this run) | Corpus 2005–Jul 2024 (`../d-corpus-linking/`) |
|---|---|---|
| Speeches | 56,135 from 214 sittings (median 242.5 a sitting in the table as rebuilt today; 244 was recorded at the time) | 346,173 |
| Words | 7.0 million | |
| Named-member speeches linked | 88.9% (of 26,409) | 83.0% |
| Linked by: exact / parliament list / same day | 13.9% / 25.4% / 2.6% of all speeches | 7.9% / 41.0% / 1.1% |
| MPs with at least one speech | 275 | |

- **Spot check:** 30 random linked speeches, each speaker heading against the MP's name (`link_sample.txt`): 30 correct.
- **Search:** "24-hour economy" (a 2025 policy) now returns Daily Report speeches first, and a per-MP search ("galamsey", Cassiel Ato Baah Forson) returns his 2025 speeches (`run.log`).
- **Not linked:** mostly the chair (the Speaker and deputies, about 29,000 speeches), groups ("Some Hon Members"), and names written differently from the MP list ("Osahen Alexander Kwamena Afenyo-Markin", "Ing Surv Lukutor").

## Limits

- Topic charts (`common/topic_counts.csv`) still cover the corpus only; the Daily Reports are not in them.
- Front-page letters that are images (e.g. "Communication from the President") have no text and are skipped.
- A speech may carry a stray line of page furniture the filters miss; none appeared in the tests or the spot check.
