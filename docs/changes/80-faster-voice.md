---
title: V: faster-whisper option for voice, and speed tests (#80)
owner: Joseph Delali Kodzo Etse.
issue: "#80"
pr: "#116"
ai-use: Claude Code wrote the code, converted the model and ran the laptop comparisons.
---

# V: faster-whisper option for voice, and speed tests (#80)

## What changed

- `app/voice.py`: a model folder holding `model.bin` (a CTranslate2 conversion) now runs with faster-whisper; any other folder runs with transformers as before. Same decoding settings. Nothing changes on the live site until `WHISPER_MODEL_DIR` points to a converted folder.
- New dependency: `faster-whisper` (with `ctranslate2`).
- `eval/results/v-voice/score.py`: scores any list of setups (`name=<folder>[:nofallback|:qint8]`). First laptop runs in `speed/`: retries never fire on these clips; faster-whisper int8 loses accuracy (WER 0.262, names 0/30) and even float32 faster-whisper changes 15 of 30 transcripts; PyTorch int8 keeps accuracy (WER 0.222) but is slower on Apple chips.
- One new test (200 pass).

## Who did it

Joseph Delali Kodzo Etse.

## AI use

Claude Code wrote the code, converted the model and ran the laptop comparisons.
- What AI did (which parts, which tool): Claude Code (Opus 5.5) wrote the faster-whisper path, the scorer options and the test, converted M3 with `ct2-transformers-converter`, and ran the laptop runs.
- What I did myself: asked for a faster voice path and approved trying these options.
- How I checked the AI's part: every run's log and transcripts are saved in `eval/results/v-voice/speed/`; the full suite passes.

## Produced

- `eval/results/v-voice/speed/` (laptop runs; the server runs and the write-up come next)
