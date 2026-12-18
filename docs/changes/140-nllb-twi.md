---
title: T: NLLB-200 in the Twi test; linking note; real spend
owner: Joseph Delali Kodzo Etse.
issue: "#140"
pr: "#141"
ai-use: Claude Code wrote and ran the NLLB script and updated the write-ups; Joseph gave the spend figures and approved the run.
---

# T: NLLB-200 in the Twi test; linking note; real spend

## What changed

- NLLB-200 added to the 30-question Twi search test, run on a Modal L4: the distilled 600M model gets 0.40 same top 3 (overlap 0.59), the 3.3B model 0.37 (0.53). Both beat Khaya (0.30) and Haiku (0.27), and both fall short of Opus (0.60; sign test p = 0.02 and 0.01). So Opus stays; NLLB-600M is the best free, offline option we tested. `khaya_web.py` now scores any `<name>_raw.tsv`.
- Report and README: the NLLB result, a limits line on linking speakers who share a surname (Fellegi–Sunter), and the Claude spend corrected to about US$43 (US$25 and US$18.27 across two accounts).
- The contributions table's columns are widened, which freed room on page 7 for the cut details to come back. The body still ends on page 7 and the report is 10 pages.

## Who did it

Joseph Delali Kodzo Etse.

## AI use

Claude Code wrote and ran the NLLB script and updated the write-ups; Joseph gave the spend figures and approved the run.
- What AI did (which parts, which tool): Claude Code (Opus 5.5) wrote nllb_modal.py, ran it on Modal, scored it with the existing scorer, and edited run.md, the report and the README.
- What I did myself: approved the run and read the spend off both Anthropic accounts.
- How I checked the AI's part: the Khaya, Opus and Haiku rows in translations.csv are unchanged (the diff only adds rows); the quoted mistranslations were checked against questions.csv; the report was rebuilt and its page breaks checked.

## Produced

- eval/results/t-twi/run.md (NLLB section), nllb_modal.py, nllb_modal.log, nllb-600m_raw.tsv, nllb-3.3b_raw.tsv, scores.json
