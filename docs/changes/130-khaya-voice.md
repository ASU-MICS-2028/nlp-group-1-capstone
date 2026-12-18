---
title: Twi voice through Khaya; promise texts in Twi
owner: Joseph Delali Kodzo Etse (found the Twi voice failure on the live site, set up the Khaya API key).
issue: "#130 (part of; added 18 Dec, #142)"
pr: "#131"
ai-use: Claude Code wrote the Khaya hook and the promise translation wiring from Khaya's docs.
---

# Twi voice through Khaya; promise texts in Twi

## What changed

- In Twi mode the voice box sends the recording to GhanaNLP's Khaya speech recognition (`khaya_asr` in `app/voice.py`, `POST api.khaya.ai/asr/v1/transcribe?language=twi`, key `KHAYA_API_KEY`). The Twi it writes down fills the bar, and on search it is translated to English like a typed Twi question. English mode still uses our Whisper. Without the key, Twi mode falls back to the English-only voice box.
- With Twi on, promise texts come from `data/promises_twi.json` (made once by `scripts/translate_promises.py`, now 6 calls at a time); anything missing stays English.

## Who did it

Joseph Delali Kodzo Etse (found the Twi voice failure on the live site, set up the Khaya API key).

## AI use

Claude Code wrote the Khaya hook and the promise translation wiring from Khaya's docs.
- What AI did (which parts, which tool): Claude Code (Opus 5.5) wrote khaya_asr, the Twi-voice path, the tests and the parallel translation run.
- What I did myself: reported the bug, chose Khaya, created the API key and added it to the server.
- How I checked the AI's part: 207 tests pass (two new); one live Khaya call with the key returned HTTP 200 and a transcript.

## Produced

- none yet (the Twi recordings check comes next)
