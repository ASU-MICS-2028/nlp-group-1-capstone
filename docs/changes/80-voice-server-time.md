---
title: V: voice timing on the server (#80)
owner: Joseph Delali Kodzo Etse ran the server commands.
issue: "#80"
pr: "#115"
ai-use: Claude Code wrote the server commands and this update.
---

# V: voice timing on the server (#80)

## What changed

- `eval/results/v-voice/server/`: log, transcripts and scores from the e2-standard-2 server (2 shared vCPUs), with the live app running.
- `run.md`: the server gave exactly the same 60 transcripts, so WER and name accuracy are unchanged, but a clip takes a median of 16.0 s with M3 (14.8 to 34.5 s), over the 10 s limit #80 set. The laptop takes 1.6 s.

## Who did it

Joseph Delali Kodzo Etse ran the server commands.

## AI use

Claude Code wrote the server commands and this update.
- What AI did (which parts, which tool): Claude Code (Opus 5.5) wrote the commands, compared the server transcripts with the laptop's and updated `run.md`.
- What I did myself: ran the commands on the server and copied the results back.
- How I checked the AI's part: all 60 server transcripts match the laptop's exactly; the timings in `run.md` come from `server/predictions.csv`.

## Produced

- `eval/results/v-voice/run.md` (speed), `eval/results/v-voice/server/`
