---
title: Report in IEEE format, typeset with LaTeX
owner: Joseph Delali Kodzo Etse.
issue: "#149"
pr: "#150"
ai-use: Joseph asked for the report in IEEE format with LaTeX. Claude Code wrote `references.bib` from `references.md`, swapped in the citation keys and changed `build.py`. At first it filled in authors' full first names, which were not in the source, and it replaced them with the source's initials before committing. It then checked that every entry is cited, every key resolves and no glyphs are missing, and it looked at the rendered pages. Joseph approved the change.
---

# Report in IEEE format, typeset with LaTeX

## What changed

The report PDF is now in IEEE format: the IEEEtran LaTeX class, two columns, Times, and numbered references ("[1]") in IEEE style. `build.py` uses pandoc to turn the section files into LaTeX and tectonic to typeset them. The Word copy is still built and uses the same numbered references.

- The references moved from `references.md` (APA list) to `references.bib`. All 45 entries were copied across without changing any author initial, title, venue, page range, DOI or URL. Titles are protected so the style keeps their capitals ("Right to Information Act", "Afrobarometer").
- Each "(Author et al., year)" in the text is now a citation key. Every entry is cited at least once, and every key has an entry. The Right to Information Act, which was listed but never cited, now has its own citation where the text names it.
- `ieee.csl` is the IEEE style from the Zotero style repository.
- "2×10⁻⁹" is now written as a pandoc superscript, because Times has no glyphs for ⁻ and ⁹.
- IEEEtran has two columns, where `longtable` can't run, so `build.py` sets each table as a plain `tabular` in place.

In IEEE format the body ends on page 5 and the references run to page 7, inside the brief's 4 to 7 pages. The repo link is still on page 1. The old Drive copies are backed up as `report-before-ieee-2026-12-18.*` in the deck backup folder.

## Who did it

Joseph Delali Kodzo Etse.

## AI use

Joseph asked for the report in IEEE format with LaTeX. Claude Code wrote `references.bib` from `references.md`, swapped in the citation keys and changed `build.py`. At first it filled in authors' full first names, which were not in the source, and it replaced them with the source's initials before committing. It then checked that every entry is cited, every key resolves and no glyphs are missing, and it looked at the rendered pages. Joseph approved the change.

## Produced

- `report/references.bib`, `report/ieee.csl`, `report/build.py`, `report/README.md`, and citation keys in `report/01` to `report/04`

Closes #149
