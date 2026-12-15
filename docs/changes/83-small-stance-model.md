---
title: C: small stance model trained on Haiku labels
owner: Eric Elikplim Sunu. Joseph approved the API key and the US$0.50 limit for the labelling.
issue: "#83"
pr: "#109"
ai-use: Claude Code wrote the scripts, ran the labelling and the training and drafted the notes; Eric set the task, arranged the key, data and Modal account, and approved each spend.
---

# C: small stance model trained on Haiku labels

## What changed

A small stance model now does the app's support / oppose / neutral job without an API. It is DeBERTa-v3-base, trained on 1,980 speeches that Haiku labelled.

| Method | Macro-F1 (120 test pairs, against Opus) | Cost per 1,000 speeches | Speed |
|---|---|---|---|
| Haiku 5.5 | 0.818 | US$0.11 | about 1 s a call (rough) |
| **Small model** | **0.697** (three seeds: 0.699, 0.699, 0.693) | no API cost | 0.66 s on a CPU |
| Guess from the party, speech not read | 0.529 | none | none |
| Zero-shot NLI | 0.523 | no API cost | not measured |

- **It reads the speech.** With the speech alone it scores 0.677. With the date, speaker and party but no speech, 0.543.
- **The date, speaker and party add little to its score**, unlike Haiku. Told the party, it leans on it: neutral speeches by opposition MPs are its weak spot (18% right, 35% when it sees only the speech).
- **The app should keep Haiku.** The small model is a fallback with no key or no network. Nothing in the app changes here.

Files: `eval/results/c-distil/` (scripts, labels, every model's answers, Modal logs, `run.md`), `tests/test_distil.py` (no test-set day in the training data), four learnings.

For Joseph to know:
- Labels cost US$0.22 on the API key (1,980 calls, limit US$0.50). Training cost US$2.21 on Eric's Modal account, a little over the US$2 in the issue.
- The training job installs `sentencepiece` and a newer `protobuf` on Modal only. They are not project dependencies, so there is no decision record; say if you want one.
- The model file (738 MB) is not in the repo. It is in the team Drive folder, in `models/stance-deberta-v3-base/`.

## Who did it

Eric Elikplim Sunu. Joseph approved the API key and the US$0.50 limit for the labelling.

## AI use

Claude Code wrote the scripts, ran the labelling and the training and drafted the notes; Eric set the task, arranged the key, data and Modal account, and approved each spend.
- What AI did (which parts, which tool): Claude Code (Opus) wrote the sampling, labelling, training and scoring scripts and the test, ran them, and drafted `run.md` and the learnings. Haiku 5.5 made the training labels.
- What I did myself: got the key and the data folder from Joseph, set up the key, set the limits on spending and pushing, and approved the labelling, each training run and the higher Modal limit.
- How I checked the AI's part: through checks Claude Code ran. The labelling script was first run against a fake Claude, and a pilot of 100 had to pass a rule set beforehand. The scorer reproduces the published Haiku and NLI scores. Each model was trained three times. The gaps were tested by redrawing the test pairs 2,000 times. I have not yet read the code line by line.

## Produced

- `eval/results/c-distil/run.md`
- `learnings/small-stance-model-reads-the-speech.md`
- `learnings/party-alone-matches-zero-shot-nli.md`
- `learnings/higher-topic-score-more-often-right.md`
- `learnings/deberta-v3-tokenizer-needs-matching-protobuf.md`
