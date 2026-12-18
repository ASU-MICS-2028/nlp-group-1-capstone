---
title: Coverage and fairness audit by region, party and gender (8th and 9th Parliaments)
stage: F
owner: Joseph Delali Kodzo Etse (run by Claude Code; #82 was Bernard's, taken over on 17 Dec)
metric: "median linked speeches per MP, 9th Parliament: women 12, men 20; NPP 42, NDC 11. MPs with no linked speech: NDC 28 of 187, NPP 4 of 87. Find-MP for Greater Accra places: 12 of 20 found, 2 wrong, 6 neighbourhood names missed (with the town gazetteer; 6 of 20 before it)"
ai-use: Claude Code wrote both scripts, ran them and wrote this page; Joseph set the scope
---

# Coverage and fairness audit by region, party and gender

- **Issue:** #82 (decision 0016)
- **Commands:**
  1. `uv run python eval/results/f-fairness/gender.py` (needs the internet) → `gender` and `gender_source` columns in `common/mps.csv`, `gender_evidence.csv`, `gender_check.txt`
  2. `uv run python eval/results/f-fairness/fairness.py > eval/results/f-fairness/scores.json`
- **Data:** `common/mps.csv` (8th Parliament 275 seats, 9th 278 rows), `data/utterances_corpus.csv` and `data/utterances_hansard.csv` (402,308 speeches, built 2026-12-14, not in git). The corpus ends 2024-07-30 and the Daily Reports start 2024-09-03, so the 8th Parliament's last months are missing for everyone. Search: the saved app ranking `r-retrieval/rankings/rerank_minilm_bm25_stem.csv` on the 71 of the 93 answered questions in `eval/questions.csv` whose MP sat in the 8th or 9th Parliament. Find-MP: the saved `a-find-mp-gazetteer/scores.json` (48 places; the app's lookup since #43). Until 18 Dec this audit read the older `a-find-mp-verified/scores.json`, from before the gazetteer; the re-run (#142) changed only the find-MP table. Nothing was re-run; no model was loaded.
- **Gender source:** Wikidata's "sex or gender" (P21) for each MP's English Wikipedia article, reached from the 2020 and 2024 "List of MPs elected" pages by constituency. `unknown` when there is no article, no Wikidata item or no P21. 8th Parliament: 40 women, 230 men, 5 unknown. 9th: 41 women, 214 men, 23 unknown. Earlier parliaments stay `unknown`.
- **Check of the gender source** (`gender_check.txt`): Wikipedia's list of the 40 women in the 8th Parliament. 35 of its rows matched a seat in `mps.csv` (the other 5 are spelt differently); Wikidata says female for 34 of them and male for 1 (Talensi, Akuka Albert Alalzuuga, so the list row or the seat match is wrong there, not checked further). The 8th Parliament total of 40 women matches the 40 that the list and its four news sources report.
- **Settings:** per MP term, only sittings inside the term count. "Maybe missed" = unlinked speeches whose printed speaker contains the MP's surname, where no other MP of that parliament has that word anywhere in their name (so Mensah, Owusu or Alhassan are skipped). It is rough: it can count a non-MP with the same surname, and it cannot see MPs with common names at all.
- **Files:** `gender.py`, `gender_evidence.csv`, `gender_check.txt`, `fairness.py`, `scores.json` (all tables, and the 50 MP terms with no linked speech).
- **Charts:** none. matplotlib is not installed and #82 did not justify a new dependency, so the numbers are in tables.
- **Cost:** none (CPU; free Wikipedia and Wikidata APIs).

## Results

**1. Women MPs have fewer speeches on record.**

| Parliament | Group | MPs | Median speeches | Mean | No speech at all |
|---|---|---|---|---|---|
| 8th | women | 40 | 16.5 | 31.6 | 5 (13%) |
| 8th | men | 230 | 22 | 77.8 | 13 (6%) |
| 9th | women | 41 | 12 | 31.9 | 6 (15%) |
| 9th | men | 214 | 20 | 98.8 | 21 (10%) |

What it means for a user: if your MP is a woman, the app usually has fewer of her speeches to search, so more answers will say she has not spoken on the topic. Part of this is how often each MP speaks in the House, which the app cannot change; the next table shows the part that is the linker's.

**2. The linker loses a few more of women's speeches, in the 8th Parliament.** Share of speeches linked, out of linked plus "maybe missed":

| Parliament | Women | Men |
|---|---|---|
| 8th | 0.858 (1,265 linked, 209 maybe missed) | 0.933 (17,891 / 1,288) |
| 9th | 0.971 (1,309 / 39) | 0.951 (21,152 / 1,088) |

Most of the 8th Parliament gap is one MP: Dzifa Gomashie (96 linked, 106 maybe missed). Lydia Lamisi Akanvariva has no linked speech in either parliament but 25 and 5 maybe missed, likely because `mps.csv` has her name surname first. What it means for a user: for most women MPs the linker is as good as for men; for a few, half their record is missing, and the app will not say so.

**3. Party: the opposition and first-term MPs show up more in the 9th Parliament.**

| Parliament | Party | MPs | Median speeches | No speech at all | Linked share |
|---|---|---|---|---|---|
| 8th | NDC | 137 | 35 | 7 (5%) | 0.898 |
| 8th | NPP | 137 | 14 | 11 (8%) | 0.966 |
| 9th | NDC | 187 | 11 | 28 (15%) | 0.929 |
| 9th | NPP | 87 | 42 | 4 (5%) | 0.980 |

In both parliaments the opposition (NDC in the 8th, NPP in the 9th) has the higher median. In the 9th, 140 MPs are in their first term (median 16, against 25 for the 138 returning MPs). Some zero-speech MPs are ministers (for example Ursula Owusu-Ekuful, Communications Minister in the 8th, and Linda Ocloo, Greater Accra Regional Minister in the 9th), whose speeches may be printed under the office rather than the name; this was not checked one by one. What it means for a user: asking about a governing-party backbencher or a minister will often find little, even when they did speak.

**4. Region: linking is weakest in the north in the 8th Parliament.** Linked share 0.827 North East, 0.834 Upper East, 0.854 Upper West, against 0.93 to 0.99 for most southern regions; in the 9th all regions are 0.87 or higher except Ahafo (0.823, 6 MPs). Greater Accra has 10 of its 35 9th-Parliament MPs with no linked speech. Full table in `scores.json`.

**5. Search quality by group is too thin to judge.** nDCG@10 of the app's search on the 71 answered questions: NDC MPs 0.631 (47 questions), NPP 0.541 (24); men 0.594 (68), women 0.769 (3). By region the counts are 3 to 17 questions each. The question set was not built to compare groups, and 3 questions about women MPs say nothing.

**6. Find-MP still misses some Accra neighbourhoods.** Of the 48 verified places, Greater Accra has 20. With the town gazetteer (#43) 12 are found, often as a list of up to 15 old-Accra seats to pick from; 6 return nothing (East Legon, Labadi, Old Fadama, Maamobi, Frafraha, Sakumono) and 2 give only wrong seats (Lashibi gets Ashaiman; Ablekuma gets the three Ablekuma seats, none the expected one). Elsewhere 27 of 28 are found; the miss is Fiapre. Before the gazetteer it was 6 of 20 and 24 of 28. What it means for a user: someone in Accra who types their neighbourhood often gets a long list, and for some neighbourhoods nothing, and has to know their constituency.

## Limits

- Gender comes from Wikidata, not from Parliament; 28 MP terms are `unknown` (mostly MPs with no linked Wikipedia article).
- "Maybe missed" is a rough upper bound and cannot see MPs with common names, so the linked shares are too high for them.
- Speeches per MP mixes how much an MP speaks with how well the app captures it; only the linked-share column isolates the app.
- The questions and places were not sampled to be balanced across groups.
- Failure cases from the plan: MPs in both parliaments are counted per term; by-elections and party changes are not handled separately; women whose names changed are only caught where Wikipedia has the new name.
