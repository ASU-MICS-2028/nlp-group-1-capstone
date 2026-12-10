---
title: Daily Report PDFs since July 2024 (#32)
owner: Joseph Etse: chose to download all 214 PDFs by hand (robots.txt disallows automated download) and did the download; resized the VM. Claude wrote the parser and measured it.
issue: "#32"
pr: "#76"
ai-use: Claude Code wrote the Daily Report parser, its tests, the run record and decision 0015.
---

# Daily Report PDFs since July 2024 (#32)

## What changed

The app now covers Parliament from September 2024 to November 2026, including the 9th Parliament. `pipeline/data/parse_hansard.py` turns the 214 hand-downloaded Daily Report PDFs into `data/utterances_hansard.csv` (56,135 speeches), linked to MPs with the corpus's speaker linker. BM25 and the app read every utterance table that exists (`read_tables()` in `pipeline/retrieval/bm25.py`), so a server without the Hansard table still runs on the corpus. The app's "records end in July 2024" text now shows the newest sitting date. Decision 0015 records this and the VM resize to e2-standard-2.

## Who did it

Joseph Etse: chose to download all 214 PDFs by hand (robots.txt disallows automated download) and did the download; resized the VM. Claude wrote the parser and measured it.

## AI use

Claude Code wrote the Daily Report parser, its tests, the run record and decision 0015.
- What AI did (which parts, which tool): Claude Code wrote `parse_hansard.py`, `tests/test_parse_hansard.py`, the `read_tables()` change, `Service.last_date`, ran the parse and the spot check.
- What I did myself: chose the hand download over a sample, downloaded the 214 PDFs, resized the VM.
- How I checked the AI's part: tests written before the code (4 new); 30 random links checked against the MP's name (30/30); 2025 queries return Daily Report speeches.

## Produced

- `eval/results/d-hansard/` (run.md, run.log, link_sample.txt, links.csv)
- `docs/decisions/0015-daily-reports-and-bigger-vm.md`
