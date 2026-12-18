---
title: Report: one row per run in the RAG vs MeMo table
owner: Joseph Delali Kodzo Etse.
issue: "#147"
pr: "#148"
ai-use: Claude Code made the edit after Joseph found the table hard to read. It rebuilt the report and checked the numbers against the run record and the page count. Joseph asked for the change and approved it.
---

# Report: one row per run in the RAG vs MeMo table

## What changed

The RAG vs MeMo table in Section 3.3 put two runs in one cell ("5 / 4", "2% / 3%"), which reads like a fraction. It now has one row per system and speech pool, with a "Speeches" column for 0xN or 1xN. The numbers are unchanged and match `eval/results/m-rag-vs-memo/run.md`.

The two extra rows pushed the body onto page 8, so five phrases were shortened with no change of fact:
- "goes to its constituency" became "goes to its seat";
- "reranked by a MiniLM cross-encoder on the server's CPU" became "reranked on CPU by a MiniLM cross-encoder";
- "(the app)" became "(app)" in the table;
- "never chooses the MP" became "never picks the MP";
- "at the cost of answers pausing" became "though answers then pause".

The body ends on page 7 again. The report PDF and Word copies on Drive are rebuilt.

## Who did it

Joseph Delali Kodzo Etse.

## AI use

Claude Code made the edit after Joseph found the table hard to read. It rebuilt the report and checked the numbers against the run record and the page count. Joseph asked for the change and approved it.

## Produced

- `report/03-solution-and-evaluation.md`, `report/04-ethics.md`

Closes #147
