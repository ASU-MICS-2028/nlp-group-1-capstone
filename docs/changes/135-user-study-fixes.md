---
title: U: fix what the user study found, and write it up
owner: Joseph Delali Kodzo Etse. Michael Boadi (P1, P2), Alice Kara-Acquah (P3, P4) and Bernard Marfo (P5) ran the sessions.
issue: "#135"
pr: "#136"
ai-use: Claude Code scored the form, made the fixes and drafted the write-up; Joseph chose to go ahead with six people.
---

# U: fix what the user study found, and write it up

## What changed

Scored the user study (6 people, 5 forms) and fixed what testers hit:
- a box above the speeches now says what the stance dots mean;
- the "checked by a second AI model" line is now a box that tells people to open the numbered speeches;
- the place box reads a full sentence ("I stay at Ejisu" finds Ejisu), with a line saying you only need your town;
- the voice recorder label says to tap the microphone, speak, then tap again to stop.

Report 3.3, 3.5 and 4.5, deck slide 14 (Drive) and the README now give the study's numbers instead of "not run". The report is still 10 pages.

## Who did it

Joseph Delali Kodzo Etse. Michael Boadi (P1, P2), Alice Kara-Acquah (P3, P4) and Bernard Marfo (P5) ran the sessions.

## AI use

Claude Code scored the form, made the fixes and drafted the write-up; Joseph chose to go ahead with six people.
- What AI did (which parts, which tool): Claude Code (Opus 5.5) ran score.py on the form's CSV, wrote run.md and the learnings note, the find_mp change and its test, the page changes and their Twi strings, and the report, README and slide 14 text; re-rendered the Jury animation.
- What I did myself: organised the sessions with the team, exported the form, and decided not to wait for the two missing sessions.
- How I checked the AI's part: 208 tests pass; the new sentence test failed before the change; the fixed page was checked on a local run (screenshots in eval/results/u-user-study/fixes/); slide 14 checked in a render.

## Produced

- eval/results/u-user-study/run.md, scores.json, fixes/
- learnings/testers-trusted-more-than-they-checked.md
