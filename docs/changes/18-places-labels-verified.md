---
title: Places test set: sourced labels and harder places
owner: Joseph Etse
issue: "#39"
pr: "#40"
ai-use: A Claude research agent checked the labels on the web and suggested places; Claude applied them and ran the score.
---

# Places test set: sourced labels and harder places

## What changed

`eval/places.csv` is now a sourced test set: 48 places, each with a `source`. 26 of the first 29 labels were confirmed on the web and 3 corrected (Kasoa, Kumasi, Ejisu Juaben). Sagnarigu joins Tamale so it follows the same rule as Kumasi, and 19 neighbourhoods were added (Legon, Teshie, Fiapre, …). The unchanged lookup scores 62.5% "right seat in the list" on it, down from 97% on the easy drafted list. That's the honest baseline for the next change. The scorer change is only the label count (it now counts `checked=no`). The test set changes alone, with no method change in this PR (AGENTS.md rule).

## Who did it

Joseph Etse

## AI use

- A Claude research agent checked the labels on the web and suggested places; Claude applied them and ran the score.

- What AI did: web research with sources (Wikipedia, Daily Graphic, GNA, Joy Online, Citi Newsroom), the label edits, the baseline run.
- What I did myself: asked for the web check; Kumasi and Tamale both count their carved-out seats.
- How I checked: every label was checked against the real seat list; the sources are in the file; the score and every row are in `eval/results/a-find-mp-verified/`.

## Produced

- [eval/results/a-find-mp-verified/](eval/results/a-find-mp-verified/run.md)
