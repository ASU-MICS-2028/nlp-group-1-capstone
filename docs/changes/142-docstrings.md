---
title: Docstrings and a consistency sweep: every file says how and why, every document matches its results
owner: Joseph Delali Kodzo Etse.
issue: "#142"
pr: "#144"
ai-use: Claude Code wrote the docstrings, ran the consistency sweep with parallel agents and made the fixes; Joseph set the scope and asked for every mismatch to be fixed.
---

# Docstrings and a consistency sweep: every file says how and why, every document matches its results

## What changed

Pass 2 of the end-of-project simplification, plus a sweep that makes every document agree with the saved results. Pass 1 (plain code) was #143.

- **Docstrings:** every module in `app/`, `common/`, `deploy/`, `scripts/`, `pipeline/` and the 49 scripts in `eval/results/` now says how to run it, what it reads and writes, and why it exists. Only docstrings changed: a check that strips docstrings and compares each file with main finds no other change, apart from the four fixes below.
- **Four small code fixes:** `r-bm25-baseline/timing.py` used a name renamed in #32 (`TABLE`, now `TABLES[0]`); the `c-topics/tune_margin.py` command and the `pipeline/stance/topics.py` help string name the real file (`margin_bge-base.json`); `f-fairness/fairness.py` now reads the gazetteer scores (`a-find-mp-gazetteer`). Re-running it unchanged first gave the old scores exactly; after the switch only the find-MP rows changed: Greater Accra 12 of 20 (was 6), elsewhere 27 of 28.
- **Live check** after #143 (`eval/results/a-plain-code-live/`): two places in a real browser, 0 errors.
- **Consistency sweep:** run records, learnings, the README, the report, AGENTS.md, `knowledge/`, two skills, the issue template and `.env.example` now match the saved results and what really happened. The main ones:
  - stance: the run record leads with the shipped v3 (Haiku 0.818, NLI 0.523); the 0.79 to 0.85 lift is labelled as measured on its own labels;
  - promises: 0.54 to 0.75 on Opus labels, 0.875 on person-checked labels (was "0.55 to 0.875");
  - fairness: 12 of 20 Greater Accra places with the gazetteer; 6 not found, 2 given only wrong seats;
  - the small stance model "could be" the offline fallback; it is not wired in;
  - the server was 4 GB when decision 0012 was made, 8 GB since 0015; GPU runs were on Modal (about US$7), not Kaggle;
  - AGENTS.md layout table: owners after decision 0009, `pipeline/promises/`, `deploy/`, `tests/`, all builders in `scripts/`; no `samples/`.
  - "Later" notes added to decisions 0003, 0006, 0007, 0013, 0016 and 0018 (the decisions themselves are unchanged).
  - New change records for #131 and #132, which were "Part of #130" and so had none.
  - README limits: a new bullet on 8th-Parliament by-election winners (Kwabena Boateng won Ejisu in 2024; the app says "MP since 2025"). Fixing it needs relinking, which would move reported numbers, so it is documented, not fixed.
- **README GIFs** re-rendered: fairness (12 of 20), pledges ("made for the government"), Twi (adds NLLB-200 600M at 0.40).
- The deck and report on Drive were updated to match (not in the repo).

## Who did it

Joseph Delali Kodzo Etse.

## AI use

Claude Code wrote the docstrings, ran the consistency sweep with parallel agents and made the fixes; Joseph set the scope and asked for every mismatch to be fixed.
- What AI did: wrote docstrings for 98 files; checked every run record, learning, README line, report sentence, decision and deck slide against the saved results; fixed the mismatches; re-ran `fairness.py`; re-rendered three animations and GIFs; rebuilt the report and deck.
- What I did myself: asked for the pass to match Prosit 3's (#44 there), said there is no viva, asked for the stance figures and every other mismatch to be fixed, and ran the live check deploy.
- How I checked the AI's part: the docstring-stripping AST check against main (only the four intended code changes), `uv run pytest -q` (209 passed), `scripts/check_secrets.py --all`, `scripts/build_indexes.py --check`, the report body still ends on page 7, the deck passes `validate.py` and the changed slides were looked at.

## Produced

- Results: `eval/results/a-plain-code-live/run.md`; `eval/results/f-fairness/run.md` and `scores.json` (regenerated); sweep fixes across `eval/results/*/run.md`
- Changes: `docs/changes/130-khaya-voice.md`, `docs/changes/130-promises-twi-run.md`
- Decisions: "Later" notes on 0003, 0006, 0007, 0013, 0016, 0018
