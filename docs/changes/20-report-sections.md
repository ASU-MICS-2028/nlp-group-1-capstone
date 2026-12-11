---
title: Report: problem, literature review and ethics drafts
owner: Joseph Etse (sections moved to him by decision 0016). Claude drafted and verified the sources.
issue: "#20"
pr: "#88"
ai-use: Claude Code drafted the three sections and a subagent verified every reference on the web.
---

# Report: problem, literature review and ethics drafts

## What changed

Drafts of report sections 1 (problem identification), 2 (literature review) and 4 (ethical analysis) in `report/`, and `report/references.md` with 36 references. Every reference was checked against its publisher, the ACL Anthology, arXiv, PMLR or the organisation's own site; the Ghana figures (Afrobarometer 2022 and 2026, Mandelbaum 2011, the RTI Act) were read in the source documents. The drafts are longer than their targets (741, 811, 844 words) and will be trimmed when the report is assembled (#23).

## Who did it

Joseph Etse (sections moved to him by decision 0016). Claude drafted and verified the sources.

## AI use

Claude Code drafted the three sections and a subagent verified every reference on the web.
- What AI did (which parts, which tool): Claude Code wrote the drafts from the repo's decisions and results; a Claude subagent checked each reference and the Ghana statistics in their sources, correcting five details (e.g. C-Pack is SIGIR 2024).
- What I did myself: chose the scope; review and trimming at assembly.
- How I checked the AI's part: every in-text citation has an entry in references.md (script check); page counts and other facts about our data were checked against the files (one claim corrected: a median of 79 pages, not 100–200).

## Produced

- `report/01-problem.md`, `report/02-literature.md`, `report/04-ethics.md`, `report/references.md`
