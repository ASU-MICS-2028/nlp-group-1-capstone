---
title: A small stance model trained on Haiku labels reads the speech, but leans on the party when told it
tags: [C, stance, distillation]
source: "issue #83; eval/results/c-distil/"
author: Eric Sunu
ai-use: Claude Code wrote and ran the training and drafted this note; every number comes from scores.json and failures.log
---

# A small stance model trained on Haiku labels reads the speech, but leans on the party when told it

**Question:** does a small model trained on Haiku's labels read the speech, or does it just learn that the governing party supports and the opposition opposes?

**Options compared and how:** DeBERTa-v3-base trained on the same 1,980 labelled speeches with different inputs, three seeds each, scored on the same 120 test pairs against Opus.

| What the model sees | Macro-F1 (mean of 3) |
|---|---|
| Everything: topic, date, government, speaker, party, speech | 0.697 |
| Speech and topic only | 0.677 |
| Everything but the speaker and party | 0.668 |
| Everything but the date and government | 0.585 (one seed failed at 0.386) |
| Everything but the speech | 0.543 |
| For comparison: Haiku | 0.818 |
| For comparison: party-only guess | 0.529 |

**Winner and why:** the full model, but speech only is within chance of it. Taking the speech away drops it to the party-only guess, so the words do nearly all the work. Telling it the party does not raise the score but changes the mistakes: on neutral speeches by opposition MPs the full model is right 18% of the time and the speech-only model 35%.

**Limits:** 120 pairs, so the order of the top three rows is not certain, and only 17 of them are neutral opposition speeches. Run several seeds: one bad seed moved an average by 0.1.

Related: [[party-alone-matches-zero-shot-nli]]
