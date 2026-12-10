---
title: Add the Daily Report PDFs since July 2024, and move the VM to e2-standard-2
status: Accepted
date: 2026-12-10
decided-by: Joseph Etse
ai-use: Claude wrote the PDF parser and measured it; Joseph chose to download the PDFs by hand and resized the VM
---

# 0015. Add the Daily Report PDFs since July 2024, and move the VM to e2-standard-2

## Context

The corpus stops in July 2024, so the app had nothing from the 9th Parliament (January 2025 on), which is who people now ask about (#32). parliament.gh's `robots.txt` disallows `/epanel/`, where the PDFs live (decision 0005), so a script may list them but not download them.

Separately, the app froze on the e2-medium VM (4 GB) once search started loading the MiniLM reranker (decision 0012).

## Options considered

- **PDFs:** download all 214 by hand from a click list; download a sample only; skip and say the records end in July 2024. Joseph chose all 214 by hand.
- **Parser:** poppler's `pdftotext` with heading rules, against a layout-aware PDF library. `pdftotext` already reads the two columns in order; on all 214 files it gives 56,135 speeches with 88.9% of named-member speeches linked (`eval/results/d-hansard/`), so nothing heavier was needed.
- **VM:** stay on e2-medium and drop the reranker; move to e2-standard-2 (2 vCPUs, 8 GB, about twice the cost). Joseph resized it.

## Decision

Parse the 214 hand-downloaded Daily Reports (3 Sep 2024 – 26 Nov 2026) into `data/utterances_hansard.csv` with `pipeline/data/parse_hansard.py`, using the same speaker linker as the corpus. Search and the app read every utterance table that exists. The VM is now e2-standard-2; this updates the machine type in decision 0008, which otherwise stands.

## Consequences

- The app now covers September 2024 to November 2026, including all 275 MPs of the 9th Parliament.
- The server cannot download the PDFs, so the parsed table is copied onto it by hand (`gcloud compute scp`) and must be copied again after a new parse. Without it, the app still runs on the corpus alone.
- Topic charts still cover the corpus only.
- The VM costs about twice as much; still within the course credits.
