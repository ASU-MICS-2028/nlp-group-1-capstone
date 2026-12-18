---
title: Coverage and fairness audit by region, party and gender (8th and 9th Parliaments)
stage: F
owner: Joseph Delali Kodzo Etse (#82) and Bernard Marfo (#145 follow-up)
metric: "median linked speeches per MP, 9th Parliament: women 12, men 20; 8th unknowns 0 (was 5), 9th unknowns 8 (was 23); 34 of 50 zero-speech MP terms (10 of 11 women, 268 speeches) actually spoke under unmatched name forms"
ai-use: Claude Code wrote the initial #82 scripts under Joseph; Antigravity (Gemini) wrote the #145 gender lookup improvements, zero_speech_audit.py, tests, and updated write-up under Bernard's direction; every number comes from scores.json, gender_check.txt, and zero_speech_audit.json
---

# Coverage and fairness audit by region, party and gender

- **Issues:** #82 (decision 0016), follow-up #145
- **Commands:**
  1. `uv run python eval/results/f-fairness/gender.py` (needs the internet) → `gender` and `gender_source` columns in `common/mps.csv`, `gender_evidence.csv`, `gender_check.txt`
  2. `uv run python eval/results/f-fairness/fairness.py > eval/results/f-fairness/scores.json`
  3. `uv run python eval/results/f-fairness/zero_speech_audit.py > eval/results/f-fairness/zero_speech_audit.json`
- **Data:** `common/mps.csv` (8th Parliament 275 seats, 9th 278 rows), `data/utterances_corpus.csv` and `data/utterances_hansard.csv` (402,308 speeches, built 2026-12-14, not in git). The corpus ends 2024-07-30 and the Daily Reports start 2024-09-03, so the 8th Parliament's last months are missing for everyone. Search: the saved app ranking `r-retrieval/rankings/rerank_minilm_bm25_stem.csv` on the 71 of the 93 answered questions in `eval/questions.csv` whose MP sat in the 8th or 9th Parliament. Find-MP: the saved `a-find-mp-gazetteer/scores.json` (48 places; the app's lookup since #43). Nothing was re-run; no model was loaded.
- **Gender source (`#145` improvement):** Wikidata's "sex or gender" (P21) tried in three guarded stages so no homonym or by-election predecessor is ever linked:
  1. Multi-line MediaWiki table parse of Wikipedia's 2020 and 2024 "List of MPs elected" pages (handling numbered columns, multi-line rows, footnote templates, and extra text outside links), guarded by a name-word overlap check so by-election MPs (`Alidu Mahama Seidu`, `Baba Jamal`, `Bernard Baidoo`) never inherit their predecessor's Wikipedia article.
  2. Direct English Wikipedia title lookup on the MP's exact name, kept only when the intro mentions "Ghana".
  3. Wikidata exact-label search (`wbsearchentities`), kept only when the English description mentions "Ghana" or citizenship `P27 = Q117` (Ghana).

| Lookup version | 8th Parliament (F / M / unk) | 9th Parliament (F / M / unk) | Total unknown | Notes |
|---|---|---|---|---|
| #82 baseline (single-line table regex) | 40 / 230 / 5 | 41 / 214 / 23 | 28 | Missed multi-line rows, footnotes, and linked 2 by-election MPs to predecessors |
| **#145 guarded 3-stage lookup (kept)** | **40 / 235 / 0** | **41 / 229 / 8** | **8** | 20 more MPs resolved with Wikidata P21; all 3 by-election MPs cite their own QIDs |

  The 8 remaining `unknown` rows in the 9th Parliament (`kwadwo-damoah`, `nurien-shaibu-migyimah`, `rudolf-amoako-gyampah`, `duke-ofori-atta`, `emmanuel-drah`, `kweku-addo`, `emmanuel-tobin`, `alfred-nii-kotei-ashie`) lack a Ghana-verified Wikidata P21 item under their `mps.csv` name and stay `unknown` rather than being guessed. Earlier parliaments stay `unknown`.
- **Check of the gender source** (`gender_check.txt`): Wikipedia's list of the 40 women in the 8th Parliament. 35 of its rows matched a seat in `mps.csv` (the other 5 are spelt differently); Wikidata says female for 34 of them and male for 1 (`akuka-albert-alalzuuga`, **Garu**, not Talensi as the earlier draft wrote). Direct inspection of row #38 of Wikipedia's women-MPs article confirmed that Wikipedia's list itself mistakenly lists Akuka Albert Alalzuuga (Garu, male); Wikidata is right. The 8th Parliament total of 40 women matches the 40 reported by the list and its news sources.
- **Settings:** per MP term, only sittings inside the term count. "Maybe missed" = unlinked speeches whose printed speaker contains the MP's surname, where no other MP of that parliament has that word anywhere in their name (so Mensah, Owusu or Alhassan are skipped). It is rough: it can count a non-MP with the same surname, and it cannot see MPs with common or misspelled/hyphenated surnames at all.
- **Files:** `gender.py`, `gender_evidence.csv`, `gender_check.txt`, `fairness.py`, `scores.json`, `zero_speech_audit.py`, `zero_speech_audit.json`.
- **Charts:** none. matplotlib is not installed and #82/#145 did not justify a new dependency, so the numbers are in tables.
- **Cost:** none (CPU; free Wikipedia and Wikidata APIs).

## Results

**1. Women MPs have fewer speeches on record.**

| Parliament | Group | MPs | Median speeches | Mean | No speech at all |
|---|---|---|---|---|---|
| 8th | women | 40 | 16.5 | 31.6 | 5 (13%) |
| 8th | men | 235 | 22 | 76.9 | 13 (6%) |
| 9th | women | 41 | 12 | 31.9 | 6 (15%) |
| 9th | men | 229 | 20 | 93.9 | 23 (10%) |
| 9th | unknown | 8 | 10.0 | 13.1 | 3 (38%) |

What it means for a user: if your MP is a woman, the app usually has fewer of her speeches to search, so more answers will say she has not spoken on the topic. Part of this is how often each MP speaks in the House, which the app cannot change; sections 2 and 7 below show the part that is the linker's.

**2. The linker loses a few more of women's speeches, in the 8th Parliament.** Share of speeches linked, out of linked plus "maybe missed":

| Parliament | Women | Men |
|---|---|---|
| 8th | 0.858 (1,265 linked, 209 maybe missed) | 0.933 (18,075 / 1,292) |
| 9th | 0.971 (1,309 / 39) | 0.952 (21,511 / 1,095) |

Most of the 8th Parliament gap seen by `maybe_missed` is one MP: Dzifa Gomashie (96 linked, 106 maybe missed, because Hansard prints her extra given name `Abla`). However, section 7 shows that `maybe_missed` itself misses several women MPs whose surnames are hyphenated, married, or spelt differently by one letter.

**3. Party: the opposition and returning MPs show up more in the 9th Parliament.**

| Parliament | Party | MPs | Median speeches | No speech at all | Linked share |
|---|---|---|---|---|---|
| 8th | NDC | 137 | 35 | 7 (5%) | 0.898 |
| 8th | NPP | 137 | 14 | 11 (8%) | 0.966 |
| 9th | NDC | 187 | 11 | 28 (15%) | 0.929 |
| 9th | NPP | 87 | 42 | 4 (5%) | 0.980 |

In both parliaments the opposition (NDC in the 8th, NPP in the 9th) has the higher median. In the 9th, 140 MPs are in their first term (median 16, against 25 for the 138 returning MPs).

**4. Region: linking is weakest in the north in the 8th Parliament.** Linked share 0.827 North East, 0.834 Upper East, 0.854 Upper West, against 0.93 to 0.99 for most southern regions; in the 9th all regions are 0.87 or higher except Ahafo (0.823, 6 MPs). Greater Accra has 10 of its 35 9th-Parliament MPs with no linked speech. Full table in `scores.json`.

**5. Search quality by group is too thin to judge.** nDCG@10 of the app's search on the 71 answered questions: NDC MPs 0.631 (47 questions), NPP 0.541 (24); men 0.594 (68), women 0.769 (3). By region the counts are 3 to 17 questions each. The question set was not built to compare groups, and 3 questions about women MPs say nothing.

**6. Find-MP still misses some Accra neighbourhoods.** Of the 48 verified places, Greater Accra has 20. With the town gazetteer (#43) 12 are found, often as a list of up to 15 old-Accra seats to pick from; 6 return nothing (East Legon, Labadi, Old Fadama, Maamobi, Frafraha, Sakumono) and 2 give only wrong seats (Lashibi gets Ashaiman; Ablekuma gets the three Ablekuma seats, none the expected one). Elsewhere 27 of 28 are found; the miss is Fiapre. Before the gazetteer it was 6 of 20 and 24 of 28. What it means for a user: someone in Accra who types their neighbourhood often gets a long list, and for some neighbourhoods nothing, and has to know their constituency.

**7. Zero-speech MPs and ministerial titles (#145 audit, `zero_speech_audit.json`).** The earlier `#82` draft guessed that zero-speech MPs such as Ursula Owusu-Ekuful and Linda Ocloo might have been printed under ministerial office titles instead of names. Checking all 402,308 utterances and all 50 zero-speech MP terms disproves that for most cases:

- **Office-only minister titles are rare:** Out of 21,549 unlinked utterances in the 8th Parliament and 31,834 in the 9th, only **54** (8th) and **153** (9th) contain "minister" or "attorney" — and in the 9th Parliament, 119 of those 153 actually print the MP's name in brackets (leaving only 51 office-only minister lines in the 8th and 34 in the 9th).
- **34 of the 50 "zero-speech" MP terms (68%) actually spoke in Hansard** (**759 unlinked speeches** found), and **10 of 11 zero-speech women MP terms (91%, 268 speeches)** actually spoke:

| Root cause for zero linked speeches | All 50 MP terms | Women (11) | Men (36) | Unknown (3) | Examples from `zero_speech_audit.json` |
|---|---|---|---|---|---|
| Word order or extra middle name | 19 | 2 | 17 | 0 | Mahama Tiah Abdul-Kabiru (159 under `Dr Abdul Kabiru Tiah Mahama`), Suhuyini Alhassan Sayibu (41), Samuel George Nartey (16), Ophelia Hayford (11 under `Ophelia Mensah Hayford`) |
| Spelling difference (1 letter) | 8 | 2 | 5 | 1 | Andrew Dari Chiwetey (135 under `Chiwitey`), Akanvariva Lydia Lamisi (40 in 8th + 14 in 9th under `Akanvariba`), Cletus Seidu Dapilaah (30+13 under `Dapilah`), Emmanuel Tobin (6 under `Tobbin`) |
| Married or dropped hyphenated surname | 5 | 5 | 0 | 0 | Ursula G Owusu (91 under `Mrs Owusu-Ekuful`), Comfort Doyoe Cudjoe-Ghansah (84 under `Ms Comfort Doyoe Cudjoe`), Dorcas Affo-Toffey (17+8 under `Toffey`), Joycelyn Tetteh (1 under `Mrs Joycelyn Quashie (NDC — North Dayi)`) |
| Heading parse noise | 2 | 1 | 1 | 0 | Naana Eyiah Quansah (1 under `Q. 803. Ms Naana Eyiah`), Geoffrey Kini (1 under `The Renewed Conflict in Nkwanta South Mr Geoffrey Kini`) |
| No unlinked match found | 16 | 1 | 13 | 2 | Linda Obenewaa Akweley Ocloo (0), plus 13 men and 2 unknown-gender MPs |

What it means for fairness: **all 5** married/hyphenated surname zero-speech failures affect **women MPs** (`5` vs `0` men), and 4 of those 5 (`Ursula G Owusu`, `Comfort Doyoe Cudjoe-Ghansah`, `Dorcas Affo-Toffey` in both parliaments, `Joycelyn Tetteh`) also showed `maybe_missed = 0` in `fairness.py`. The `#82` metric therefore understated how much name-format bias affects women MPs' visibility in the app.

## Limits

- Gender comes from Wikidata, not from Parliament; 8 9th-Parliament MP terms remain `unknown` (no Ghana-verified Wikidata P21 entry under their `mps.csv` name).
- "Maybe missed" is a rough upper bound and cannot see MPs with common, married/hyphenated, or differently spelt surnames, as section 7 demonstrates.
- Speeches per MP mixes how much an MP speaks with how well the app captures it; only the linked-share and zero-speech audit isolate the app.
- The questions and places were not sampled to be balanced across groups.
- Failure cases from the plan: MPs in both parliaments are counted per term; by-election MPs are now matched to their own Wikidata QIDs rather than their predecessors'; party changes are not handled separately.
