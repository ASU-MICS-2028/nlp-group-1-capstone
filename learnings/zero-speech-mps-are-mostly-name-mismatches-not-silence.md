---
title: Most zero-speech MPs actually spoke in Hansard; married/hyphenated surnames and spelling variants explain 34 of 50 cases, not ministerial titles
tags: [F, D, fairness, linking]
source: "issue #145; eval/results/f-fairness/zero_speech_audit.json"
author: Bernard Marfo
ai-use: Antigravity (Gemini) wrote zero_speech_audit.py, ran the audit on data/utterances_*.csv, and drafted this note under Bernard's direction; every count comes from zero_speech_audit.json
---

# Most zero-speech MPs actually spoke in Hansard; married/hyphenated surnames and spelling variants explain 34 of 50 cases, not ministerial titles

**Question:** Did the 50 MP terms with zero linked speeches stay silent (or speak under ministerial office titles), or did Hansard print their names in forms the linker could not match?

**Options compared and how:** On all 402,308 utterances from the 8th and 9th Parliaments (`data/utterances_corpus.csv` and `data/utterances_hansard.csv`), we counted unlinked utterances containing ministerial titles and audited all 50 zero-speech MP terms (`eval/results/f-fairness/zero_speech_audit.py`) with high-precision name/constituency rules.

| Explanation for zero linked speeches | MP terms (of 50) | Women (of 11) | Men (of 36) | Unlinked speeches found |
|---|---|---|---|---|
| Word order or extra middle name | 19 | 2 | 17 | 303 (e.g. Mahama Tiah Abdul-Kabiru: 159) |
| 1-letter spelling difference | 8 | 2 | 5 (+1 unk) | 253 (e.g. Chiwetey/Chiwitey: 135; Akanvariva/Akanvariba: 54) |
| Married or dropped hyphenated surname | 5 | 5 | 0 | 201 (Ursula Owusu-Ekuful: 91; Cudjoe-Ghansah: 84; Affo-Toffey: 25; Tetteh/Quashie: 1) |
| Heading parse noise (`Q. 803.`, glued title) | 2 | 1 | 1 | 2 |
| No unlinked match found (genuinely absent) | 16 | 1 | 13 (+2 unk) | 0 (includes Linda Ocloo) |

Office-only ministerial headings (`Minister for Finance` without a bracketed name) account for only 51 unlinked rows in the 8th Parliament and 34 in the 9th (under 0.5% of unlinked rows).

**Winner and why:** Name-format mismatch — not silence or office-only ministerial titles — explains 34 of the 50 zero-speech MP terms (759 missed speeches) and 10 of the 11 zero-speech women MP terms (268 speeches). Every single married/hyphenated surname failure (`5 of 5`) affected a woman MP, and the earlier unique-surname `maybe_missed` count missed 4 of those 5 completely.

**Limits:** Does not change `pipeline/data/link_speakers.py` (recall fixes should use verified `name_variants` or the Daily Reports' `(Party — Constituency)` bracket tags rather than fuzzy matching, to preserve Decision 0003's zero-wrong-MP precision).

Related: [[women-and-backbench-mps-have-thinner-records]], [[hansard-vs-wikipedia-name-forms]]
