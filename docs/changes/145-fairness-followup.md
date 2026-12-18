---
title: F: fairness audit follow-up — resolve unknown genders, verify Garu mismatch, and audit zero-speech MPs (#145)
owner: Bernard Marfo (fairness audit follow-up to #82).
issue: "#145"
pr: "#146"
ai-use: Antigravity (Gemini) wrote the updated gender lookup, zero-speech audit script, unit tests, and write-ups under Bernard's direction; every number comes from saved output files.
---

# F: fairness audit follow-up — resolve unknown genders, verify Garu mismatch, and audit zero-speech MPs (#145)

## What changed

- **Guarded 3-stage gender lookup (`eval/results/f-fairness/gender.py`, `common/mps.csv`, `gender_evidence.csv`, `gender_check.txt`):** replaced the single-line constituency regex with a multi-line MediaWiki cell parser (handling numbered columns, footnote templates, and extra text outside links) guarded by a name-word overlap check so by-election MPs (`Alidu Mahama Seidu`, `Baba Jamal`, `Bernard Baidoo`) cite their own Wikidata QIDs rather than their deceased predecessors', plus guarded direct English Wikipedia title and Wikidata exact-label fallbacks (requiring "Ghana" confirmation so homonyms are never linked). Unknown genders drop from **28 → 8** (8th Parliament: **0 unknown**, 40 female / 235 male; 9th Parliament: **8 unknown**, 41 female / 229 male). Also replaced hardcoded `/tmp` cache path with `tempfile.gettempdir()`.
- **Verified the 8th-Parliament women-list mismatch (`gender_check.txt`, `run.md`):** confirmed that `akuka-albert-alalzuuga` is MP for **Garu** (not Talensi, as `#82`'s `run.md` wrote) and is mistakenly listed at row 38 of Wikipedia's own women-MPs article; Wikidata (`male`) is right.
- **Zero-speech & ministerial-title audit (`eval/results/f-fairness/zero_speech_audit.py`, `zero_speech_audit.json`, `run.md`):** audited all 402,308 utterances and all 50 zero-speech MP terms across the 8th and 9th Parliaments. Office-only ministerial headings are rare (51 unlinked rows in the 8th, 34 in the 9th), whereas **34 of 50 zero-speech MP terms (68%, 759 speeches)** and **10 of 11 zero-speech women MP terms (91%, 268 speeches)** actually spoke in Hansard under unmatched name forms — including all 5 married/hyphenated surname failures (`5` women, `0` men: `Ursula G Owusu` → `Owusu-Ekuful`, `Comfort Doyoe Cudjoe-Ghansah` → `Cudjoe`, `Dorcas Affo-Toffey` → `Toffey`, `Joycelyn Tetteh` → `Quashie`).
- **Tests and learning note:** added `tests/test_fairness_audit.py` (5 unit tests covering table parsing, by-election predecessor blocking, edit-distance matching, and false-positive guards) and `learnings/zero-speech-mps-are-mostly-name-mismatches-not-silence.md`. Re-ran `fairness.py` to refresh `eval/results/f-fairness/scores.json`.

## Who did it

Bernard Marfo (fairness audit follow-up to #82).

## AI use

Antigravity (Gemini) wrote the updated gender lookup, zero-speech audit script, unit tests, and write-ups under Bernard's direction; every number comes from saved output files.
- What AI did (which parts, which tool): Antigravity (Gemini) inspected the 28 unknown gender rows and 50 zero-speech MP terms against `data/utterances_*.csv`, updated `eval/results/f-fairness/gender.py`, wrote `eval/results/f-fairness/zero_speech_audit.py` and `tests/test_fairness_audit.py`, re-ran `fairness.py`, updated `eval/results/f-fairness/run.md`, and drafted `learnings/zero-speech-mps-are-mostly-name-mismatches-not-silence.md`.
- What I did myself: directed the follow-up scope, supplied the Google Drive data access, and reviewed the viva guide and findings.
- How I checked the AI's part: cross-checked `gender.py` against Wikipedia's 8th-Parliament women list (`gender_check.txt`), inspected the by-election QIDs and all 50 zero-speech rows in `zero_speech_audit.json` (catching and fixing two false-positive/misclassification edge cases), and verified with `tests/test_fairness_audit.py`, `scripts/build_indexes.py --check`, and `scripts/check_secrets.py --all`.

## Produced

- `eval/results/f-fairness/run.md`, `scores.json`, `gender_evidence.csv`, `gender_check.txt`, `zero_speech_audit.json`
- `learnings/zero-speech-mps-are-mostly-name-mismatches-not-silence.md`
- `tests/test_fairness_audit.py`
