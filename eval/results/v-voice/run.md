---
title: Voice questions - fine-tuned Whisper-small (Prosit 3, M3) against zero-shot Whisper-small on 30 recorded questions
stage: V
owner: Joseph Delali Kodzo Etse (taken over from Michael Boadi's #80)
metric: "WER M3 0.228 vs zero-shot 0.265; MP or seat name exactly right 4/30 vs 2/30; topic words right 18/30 vs 15/30; median 1.6 s a clip on a laptop CPU, 16 s on the server; faster-whisper int8 7.0 s on the server, WER 0.245, topic words 16/30 (now live)"
ai-use: Claude Code wrote the questions list, the scorers and this page and ran them; a team member recorded the 30 questions
---

# Voice questions: does the Prosit 3 Whisper help?

- **Issue:** #80 (the app side was merged in #111).
- **Commands:**
  - `uv run python eval/results/v-voice/score.py "<Drive>/final project/voice clips/wav" "<Drive>/final project/models/whisper-small-afrispeech-m3"` → `predictions.csv`, `scores.json`, `score.log`
  - `uv run python eval/results/v-voice/topics.py` → `topics.json` (reads the saved transcripts, no model run)
- **Data:** `references.csv`: 30 questions, one per topic pair (2 per topic), each about a 9th Parliament MP, 2 per region except Western North (dropped to keep 30). Odd clips name the seat ("What has the MP for Asutifi North said about road tolls?"), even clips name the MP ("What has Collins Dauda said about bad roads?"). One team member recorded them on 17 Dec 2026 (phone memos, 3.4 to 8.0 s each), converted to 16 kHz mono WAV with `afconvert`. The audio is in the team Drive (`final project/voice clips/`), not in git.
- **Settings:** both models through the app's own reading and decoding (`app/voice.py`: forced English, temperature fallback, Prosit 3's thresholds), on CPU. M3 = `whisper-small-afrispeech-m3` from Prosit 3 (team Drive `final project/models/`); zero-shot = `openai/whisper-small`.
- **Machines:** Apple M3 laptop, CPU only (`score.log`); and the app's server, GCP e2-standard-2 (2 shared vCPUs, 8 GB), CPU only, with the live app running (`server/`), on 17 Dec 2026.
- **Cost:** none.

**Result (30 clips, `scores.json`, `topics.json`):**

| Model | WER | MP or seat name exactly right | Topic words right | Median time a clip |
|---|---|---|---|---|
| Zero-shot Whisper-small | 0.265 | 2 / 30 | 15 / 30 | 1.5 s |
| **Fine-tuned M3 (Prosit 3)** | **0.228** | **4 / 30** | **18 / 30** | 1.6 s |

- **M3 is a little better on everything, but 30 clips from one speaker cannot show the gap is real.**
- **Names almost never come out right.** "Asutifi North" became "Asutifinod" and "SOTF not"; "Jaman North" became "German Nord"; "Lawra" became "Laura"; "Dade Kotopon" became "Dadikotupong". This is why the app does not search on the spoken name: the MP is chosen first from the place box, and the voice only fills the question. A voice question naming an MP would go to the wrong MP or none.
- **The topic is what the search uses, and it comes through 6 times in 10 with M3.** Misses include "road tolls" → "road tools", "the falling cedi" → "the falling city", "dumsor" → "the doom so", "boreholes" → "bohuls", "ECOWAS" → "Ekoas". Ghanaian words and the cedi are where it fails. The check is strict: a spelling change ("program" for "programme", "fertilizer") also counts as a miss.
- **This is why the app shows the transcript in an editable box and waits for Search**: the person can fix "the falling city" before it is searched.
- **Speed: fine on a laptop, too slow on the server.** About 1.6 s a clip on the laptop after loading (the first clip, 4.3 s, includes warm-up). On the server the same clips take a median of 16.0 s with M3 (14.8 to 34.5 s; zero-shot 15.6 s), over the 10 s the issue set as a limit. The server gave exactly the same 60 transcripts (`server/predictions.csv`), so the accuracy numbers hold for both. A visitor who speaks a question waits about 16 s while the page says it is transcribing. Not tried: fewer temperature-fallback steps, int8 quantisation, or a smaller Whisper.

**Limits:** one speaker, 30 clips, quiet room; no background noise, code-switching or Twi place names beyond those in the list. The names were written down as `mps.csv` spells them; a few have other common spellings (New Edubiase), which this exact-match check counts as wrong.

## Making it faster (18 Dec)

16 s is too long to wait. We tried three things on the same 30 clips (`speed/`; `score.py <clips> --out <folder> name=<model>[:nofallback|:qint8]`, then `topics.py <folder>`):

| Setup, on the server (2 vCPUs) | Median time a clip | WER | Name right | Topic words right |
|---|---|---|---|---|
| M3 with transformers (before) | 16.0 s | 0.228 | 4 / 30 | 18 / 30 |
| M3, PyTorch dynamic int8 | 11.1 s | 0.268 | 2 / 30 | 17 / 30 |
| **M3 converted to CTranslate2 int8, run with faster-whisper (now live)** | **7.0 s** | 0.245 | 2 / 30 | 16 / 30 |

- **Turning off the retries does nothing here:** on the laptop the results and times were the same with and without them (`speed/laptop`), so the retries never fired on these clips.
- **faster-whisper changes the words, not only the speed.** Even at full precision (float32, laptop) it gave a different transcript for 15 of 30 clips (WER 0.245), some better ("Chieftaincy conflict") and some worse. The int8 model is 241 MB against 967 MB.
- **The int8 rounding behaves differently by chip:** faster-whisper int8 had WER 0.262 on the laptop and 0.245 on the server; PyTorch int8 0.222 on the laptop (slower there, 2.3 s) and 0.268 on the server.
- **Chosen: faster-whisper int8** (decision 0019): 2.3x faster for 2 fewer topic words right in 30, which the person can fix in the box before searching. Worst clip 16.3 s (the first, while the model loads).
- **Why it is still about 7 s:** Whisper always encodes 30 s of audio, even for a 5 s question, so most of the work is on padding. The next steps are a faster machine (a compute-optimised VM with 4 vCPUs should about halve it, at more cost a month) or a smaller Whisper fine-tuned the same way.
