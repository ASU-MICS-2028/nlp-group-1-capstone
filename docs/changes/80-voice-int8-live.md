---
title: V: faster-whisper int8 for voice on the server, 7 s a clip (#80)
owner: Joseph Delali Kodzo Etse asked for a faster voice path and ran the server tests.
issue: "#80"
pr: "#117"
ai-use: Claude Code wrote the comparison and the write-ups.
---

# V: faster-whisper int8 for voice on the server, 7 s a clip (#80)

## What changed

- Server comparison of faster voice setups on the 30 clips (`eval/results/v-voice/speed/server/`): faster-whisper int8 7.0 s a clip (WER 0.245, topic words 16/30) against 16.0 s before (0.228, 18/30); PyTorch int8 11.1 s (0.268, 17/30).
- Decision 0019: run the voice model with faster-whisper int8 on the server.
- `run.md`: a "Making it faster" section; `topics.py` takes a results folder.

## Who did it

Joseph Delali Kodzo Etse asked for a faster voice path and ran the server tests.

## AI use

Claude Code wrote the comparison and the write-ups.
- What AI did (which parts, which tool): Claude Code (Opus 5.5) wrote the server commands, compared the results, and wrote `run.md`, decision 0019 and this PR.
- What I did myself: ran the server tests, chose the faster setup.
- How I checked the AI's part: the numbers in `run.md` and decision 0019 come from `speed/server/scores.json` and `topics.json`.

## Produced

- `eval/results/v-voice/run.md`, `eval/results/v-voice/speed/`
- `docs/decisions/0019-voice-faster-whisper-int8.md`
