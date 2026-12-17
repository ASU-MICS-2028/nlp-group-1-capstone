---
title: Run the voice model with faster-whisper in int8 on the server
status: Accepted
date: 2026-12-18
decided-by: Joseph Delali Kodzo Etse
ai-use: Claude Code ran the comparisons and wrote this record; Joseph asked for a faster voice path and chose
---

# 0019. Run the voice model with faster-whisper in int8 on the server

## Context

The Prosit 3 Whisper-small (M3) took a median of 16 s to transcribe a 5 s question on the server (2 vCPUs, decision 0015), too long for a visitor to wait (`eval/results/v-voice/run.md`).

## Options considered

Measured on the server on the same 30 recorded questions:

- M3 with transformers, as before: 16.0 s, WER 0.228, topic words right 18/30.
- M3 with PyTorch dynamic int8: 11.1 s, WER 0.268, 17/30.
- M3 converted to CTranslate2 int8, with faster-whisper: 7.0 s, WER 0.245, 16/30.
- Turning off the temperature retries: no change, they never fired.
- A bigger VM or a smaller model: not tried (cost; retraining).

## Decision

Convert M3 to CTranslate2 int8 (`ct2-transformers-converter --quantization int8`) and point `WHISPER_MODEL_DIR` on the server at that folder. `app/voice.py` runs any folder with `model.bin` through faster-whisper.

## Consequences

Voice answers in about 7 s instead of 16 s, with slightly more word errors; the transcript stays editable before search. Adds the `faster-whisper` dependency. Still above what a visitor should wait; the next lever is a compute-optimised VM.
