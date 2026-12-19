---
title: The app on the class Coolify server against the Google Cloud VM, and its memory
stage: A
owner: Joseph Delali Kodzo Etse (run by Claude Code)
metric: same 8 speeches in the same order on 2 of 2 questions; typed answers 46.1 s and 16.0 s (VM 33.1 s and 13.9 s); voice 16.5 s (VM 14.5 s); memory peak 2,679 MB in a 3 GB container
---

# The app on the class Coolify server against the Google Cloud VM

- **Issue:** #151, decision 0020
- **Data:** the full tables (402,308 speeches). The speech tables, pledges and Twi file on both servers have the same MD5; the BM25 index was built separately on each, with the same rows
- **Cost:** two questions on each site, from each server's own daily cap (the spend was not read off)

## Same answers on both servers

Command, once per site, on 19 December 2026:

```sh
uv run --with playwright python eval/results/a-coolify/compare.py google https://34-38-179-68.sslip.io q.wav
uv run --with playwright python eval/results/a-coolify/compare.py coolify https://nlp1-mp.asumics.online q.wav
```

| | Google VM (e2-standard-2) | Coolify (asumics-apps) |
|---|---|---|
| Page open with the MP card, first visit | 7.1 s (already running) | 61.2 s (first visit after a start) |
| Page open, second visit | 4.6 s | 5.1 s |
| Tamale South, "school feeding" | 33.1 s | 46.1 s (first search after a start) |
| Bawku Central, "roads" | 13.9 s | 16.0 s |
| Speeches shown | 8 and 8 | the same 8 and 8, in the same order |
| Cited summary, errors on the page | yes, 0 | yes, 0 |
| Voice, "What has he said about school feeding?" | heard exactly, 14.5 s | heard exactly, 16.5 s |

The clip is 2.2 s of a computer voice (macOS `say -o q.wav --data-format=LEI16@16000 "What has he said about school feeding?"`), played into a browser recording about 5 s long.

## Memory

Command, in the app's image on a laptop, limited to 3 GB and 2 CPUs (`<whisper>` is the int8 voice model's folder; no paid call):

```sh
docker build -t mpsay .
docker run --rm --memory 3g --memory-swap 3g --cpus 2 -e LLM_API_KEY=none -v "$PWD/data:/app/data:ro" \
  -v "$PWD/eval/results/a-coolify:/check:ro" -v <whisper>:/whisper:ro mpsay python /check/memory.py
```

| Version | After loading | Peak, searches | Peak, with voice |
|---|---|---|---|
| As it is (`memory-before.log`), used | 1,122 MB | 1,825 MB | 2,679 MB |
| `MALLOC_ARENA_MAX=2` (`memory-arenas.log`) | 1,122 MB | 1,840 MB | 2,650 MB |
| The same, plus `slots` and interned strings in `Utterance` (`memory-arenas-slots-intern.log`) | 1,012 MB | 1,730 MB | 2,539 MB |

The cuts save about 5% of the peak, too little to change the day-1 contract's code for, so the app stays as it was, with a 3 GB limit.

**Limits:** one run per question, one visitor at a time, and a computer voice. The first Coolify question includes loading the index, and the VM's did not, so compare the second row of questions. The answers' time is mostly the Claude calls. Memory was measured on a laptop (ARM), not on the server. `compare.py`'s voice step was fixed after the first Google run read the wrong box (the empty "heard" line in `site-google.log`).
