---
title: Corpus loader and speaker → MP linker (2005–2024)
owner: Joseph Etse (standing in for Bernard while he finishes Prosit 3; Bernard owns slot D and can take over the linker)
issue: "#6"
pr: "#33"
ai-use: Claude wrote the download script, linker, builder and tests, ran the build and the measurements; Joseph reviewed the spot check.
---

# Corpus loader and speaker → MP linker (2005–2024)

## What changed

Anyone can now build the 2005–2024 utterance table locally:
`uv run python -m pipeline.data.download_corpus` (601 MB, into `data/raw/`, never committed), then `uv run python -m pipeline.data.build_corpus`. This writes `data/utterances_corpus.csv`: 346,173 speeches in the decision 0003 format, each linked to an MP or `unknown`.

- `pipeline/data/link_speakers.py`: the speaker → MP linker. It uses only MPs sitting on that date, never guesses between two plausible MPs, and resolves shared surnames from a fuller name at the same sitting (`same_day`). R, G, C and the PDF scraper (#32) can reuse it.
- **83.0% of named-member speeches link to an MP.** The presiding Speaker and groups stay `unknown` by design. 60/60 random links were right. One wrong-link pattern ("Mr George") was found by reading every fallback link, then fixed and tested.
- `common/contracts.py`: `read_utterances` no longer crashes on speeches longer than 131,072 characters. Every stage would have hit this on the full data.
- The Hansard PDF scraper moved to its own issue (#32), so this can merge now and unblock R, G and C.

## Who did it

Joseph Etse (standing in for Bernard while he finishes Prosit 3; Bernard owns slot D and can take over the linker)

## AI use

- Claude wrote the download script, linker, builder and tests, ran the build and the measurements; Joseph reviewed the spot check.

- What AI did: Claude Code wrote the code and 13 new tests (each seen failing first), profiled the corpus, and measured coverage after each rule.
- What I did myself: set the rule that a wrong MP is worse than `unknown`, and reviewed the spot check and the fallback links.
- How I checked: 71/71 tests pass; the table loads with `read_utterances(..., mps=read_mps(...))`, which checks every `mp_id`; 60 random links and every fallback link were read by hand (`eval/results/d-corpus-linking/spotcheck.txt`).

## Produced

- [eval/results/d-corpus-linking/](eval/results/d-corpus-linking/run.md)
- [learnings/hansard-vs-wikipedia-name-forms.md](learnings/hansard-vs-wikipedia-name-forms.md)
- New issue #32 (Hansard PDF scraper)
