# Learnings

What we found while building: one finding per file, with numbers, and the options that lost. From [`TEMPLATE.md`](TEMPLATE.md), written with the `log-learning` skill. The table below is generated.

<!-- index -->

| Title | tags | author |
|---|---|---|
| [DeBERTa-v3's tokenizer asks for tiktoken when the real problem is protobuf](deberta-v3-tokenizer-needs-matching-protobuf.md) | [C, tools, modal] | Eric Sunu |
| [Hansard and Wikipedia write MP names differently; three safe rules lift links from 68% to 83% without guessing](hansard-vs-wikipedia-name-forms.md) | [D, linking] | Joseph Etse |
| [A machine-given topic is right more often when its score is higher](higher-topic-score-more-often-right.md) | [C, topics, sampling] | Eric Sunu |
| [Matching MPs across Parliaments by name plus seat or party gives one id per person without wrong merges](mp-ids-across-parliaments.md) | [A, D, mps, linking] | Joseph Etse |
| [Opus turns Twi questions into English that finds the same speeches far more often than Haiku](opus-translates-twi-questions-best-for-search.md) | [T, twi, translation, retrieval] | Alice Kara-Acquah |
| [Guessing stance from the speaker's party alone does as well as zero-shot NLI](party-alone-matches-zero-shot-nli.md) | [C, stance, baseline] | Eric Sunu |
| [A small stance model trained on Haiku labels reads the speech, but leans on the party when told it](small-stance-model-reads-the-speech.md) | [C, stance, distillation] | Eric Sunu |
| [Testers trusted the summary more than they checked it, and missed the grey small print meant to help them check](testers-trusted-more-than-they-checked.md) | [U, user-study, trust, ui] | Joseph Delali Kodzo Etse |
| [Asked for Asante Twi, the translators still wrote some answers in Akuapem forms, and the rater's own dialect steered their A/B picks](twi-translations-drift-to-akuapem.md) | [T, twi, translation, evaluation] | Alice Kara-Acquah |
| [Whisper gets the topic of a voice question more often than the MP's or seat's name, so voice should only fill the question](voice-gets-the-topic-not-the-name.md) | [V, voice, whisper, asr] | Joseph Delali Kodzo Etse |
| [Women MPs and governing-party MPs have thinner records in the app, mostly because they speak less, not because the linker drops them](women-and-backbench-mps-have-thinner-records.md) | [F, fairness, linking, coverage] | Joseph Delali Kodzo Etse |
| [Most zero-speech MPs actually spoke in Hansard; married/hyphenated surnames and spelling variants explain 34 of 50 cases, not ministerial titles](zero-speech-mps-are-mostly-name-mismatches-not-silence.md) | [F, D, fairness, linking] | Bernard Marfo |
