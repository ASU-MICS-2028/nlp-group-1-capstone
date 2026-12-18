---
title: README to the master prompt (#121)
owner: Joseph Delali Kodzo Etse.
issue: "#121"
pr: "#122"
ai-use: Claude Code wrote the README, made the GIFs and recorded the app; Joseph set the brief in his master prompt.
---

# README to the master prompt (#121)

## What changed

`README.md` is now the project's front page, written to Joseph's README master prompt: hero, the problem and status, why it matters, at a glance, a Mermaid pipeline diagram and a Mermaid team diagram (Hansard-paper palette), the team table with avatars, trust in the data, results, the real-world check, fairness and harm, the app recording, how to reproduce and run it, a folder map, limits and the AI-use declaration. Every number comes from the report or a saved run in `eval/results/`, linked in the text. The status line says plainly that no presentation was held (#24) and that the user study (#84) was not run.

`docs/media/`: 13 GIFs from the deck animations and one recording of the app (English question for Ejisu, then the page in Twi; the speeches are blurred because of the corpus licence), about 11 MB in total. The "maths" section is left out: the course did not ask for derivations.

## Who did it

Joseph Delali Kodzo Etse.

## AI use

Claude Code wrote the README, made the GIFs and recorded the app; Joseph set the brief in his master prompt.
- What AI did (which parts, which tool): Claude Code (Opus 5.5) drafted every section from the report, the run records and the change records, converted the deck MP4s to GIFs with ffmpeg, recorded the local app with Playwright (one question through the live models, under US$0.20), and checked the Mermaid diagrams with mermaid.js.
- What I did myself: wrote the master prompt and the inputs (members, palette, what stays private) and chose to merge.
- How I checked the AI's part: each number checked against `report/` and its `run.md`; every relative link and avatar checked; the last frame of every GIF viewed against its alt text; 205 tests pass.

## Produced

- `docs/media/*.gif`
- none in `learnings/`, `docs/decisions/` or `eval/results/`
