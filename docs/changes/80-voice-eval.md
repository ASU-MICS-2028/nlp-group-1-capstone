---
title: V: voice test, fine-tuned vs zero-shot Whisper on 30 recorded questions (#80)
owner: Joseph Delali Kodzo Etse took over the test half of Michael Boadi's #80 on 17 Dec. A team member recorded the 30 questions. Michael built the app side (#111).
issue: "#80"
pr: "#114"
ai-use: Claude Code wrote the question list, the scorers and the write-ups, and ran the scoring.
---

# V: voice test, fine-tuned vs zero-shot Whisper on 30 recorded questions (#80)

## What changed

- `eval/results/v-voice/`: 30 voice questions (`references.csv`), a scorer that runs the fine-tuned Prosit 3 Whisper (M3) and zero-shot Whisper-small through the app's own decoding (`score.py`: WER, MP or seat name exactly right, time a clip), a topic-words check on the saved transcripts (`topics.py`), the outputs and `run.md`.
- Result: M3 WER 0.228 vs zero-shot 0.265; name right 4/30 vs 2/30; topic words right 18/30 vs 15/30; about 1.6 s a clip on a laptop CPU. Names almost never come out right, so the app's choice (MP from the place box, voice only fills an editable question) stands.
- `learnings/voice-gets-the-topic-not-the-name.md`.

## Who did it

Joseph Delali Kodzo Etse took over the test half of Michael Boadi's #80 on 17 Dec. A team member recorded the 30 questions. Michael built the app side (#111).

## AI use

Claude Code wrote the question list, the scorers and the write-ups, and ran the scoring.
- What AI did (which parts, which tool): Claude Code (Opus 5.5) picked the 30 MPs (2 per region, seed 80), wrote `score.py`, `topics.py`, `run.md` and the learning, converted the recordings and ran both models.
- What I did myself: decided to finish #80 ourselves, had the questions recorded, approved the laptop run.
- How I checked the AI's part: the WER and name-match functions have hand-worked asserts (e.g. "Anlo" must not match "Anloga"); every transcript in `predictions.csv` was read, and the examples in `run.md` are copied from it.

## Produced

- `eval/results/v-voice/run.md`, `scores.json`, `topics.json`, `predictions.csv`
- `learnings/voice-gets-the-topic-not-the-name.md`
