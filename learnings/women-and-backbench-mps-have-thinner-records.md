---
title: Women MPs and governing-party MPs have thinner records in the app, mostly because they speak less, not because the linker drops them
tags: [F, fairness, linking, coverage]
source: "issue #82; eval/results/f-fairness/"
author: Joseph Delali Kodzo Etse
ai-use: Claude Code wrote the scripts and this note; the numbers are copied from scores.json and gender_check.txt
---

# Women MPs and governing-party MPs have thinner records in the app, mostly because they speak less

**Question:** Does the app hold fewer speeches for some groups of MPs, and is that the linker's fault?

**Options compared and how:** linked speeches per MP term in the 8th and 9th Parliaments, grouped by gender (Wikidata P21), party and region, against a rough count of unlinked speeches carrying the MP's unique surname ("maybe missed").

| Group (9th Parliament) | Median speeches | No speech at all | Linked share |
|---|---|---|---|
| Women (41) | 12 | 6 | 0.971 |
| Men (214) | 20 | 21 | 0.951 |
| NDC, governing (187) | 11 | 28 | 0.929 |
| NPP, opposition (87) | 42 | 4 | 0.980 |

**Winner and why:** the gaps come mostly from how much each MP speaks: the linker's share is close for every group in the 9th Parliament. In the 8th the linker did lose more of women's speeches (0.858 against 0.933), mostly one MP (Dzifa Gomashie, 106 maybe missed). Find-MP is the clearer unfairness: before the town gazetteer (#43) it found 6 of 20 Greater Accra places; with it, 12 of 20, often as a long list, and 6 neighbourhood names still return nothing (f-fairness re-run 18 Dec).

**Limits:** "maybe missed" is rough and blind to common surnames. 3 search questions are about women MPs, too few to compare search quality.
