---
title: Whisper gets the topic of a voice question more often than the MP's or seat's name, so voice should only fill the question
tags: [V, voice, whisper, asr]
source: "issue #80; eval/results/v-voice/"
author: Joseph Delali Kodzo Etse
ai-use: Claude Code ran the comparison and wrote this note; a team member recorded the questions
---

# Whisper gets the topic of a voice question more often than the name

**Question:** Can people ask by voice, naming their MP or seat, with Prosit 3's fine-tuned Whisper-small?

**Options compared and how:** 30 recorded questions ("What has the MP for Asutifi North said about road tolls?"), each through the fine-tuned M3 and zero-shot Whisper-small with the app's decoding. We counted word errors, whether the MP or seat name came out exactly, and whether the topic words did.

| Option | WER | Name right | Topic right |
|---|---|---|---|
| Zero-shot Whisper-small | 0.265 | 2 / 30 | 15 / 30 |
| Fine-tuned M3 | 0.228 | 4 / 30 | 18 / 30 |

**Winner and why:** M3, by a little. But neither gets Ghanaian names right ("Jaman North" → "German Nord", "Lawra" → "Laura"), so the app picks the MP from the place box and uses voice only for the question, which the person can edit before searching.

**Limits:** one speaker, 30 clips, a quiet room. The gap between the models is small for this many clips.
