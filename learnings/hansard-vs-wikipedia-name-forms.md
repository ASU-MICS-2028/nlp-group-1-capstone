---
title: Hansard and Wikipedia write MP names differently; three safe rules lift links from 68% to 83% without guessing
tags: [D, linking]
source: "issue #6; eval/results/d-corpus-linking/"
author: Joseph Etse
ai-use: Claude wrote the linker and tests and ran the measurements; Joseph reviewed the spot check
---

# Hansard and Wikipedia write MP names differently; three safe rules lift links from 68% to 83% without guessing

**Question:** how many corpus speeches by named members can we link to the right MP, without ever guessing?

**Options compared and how:** the full corpus (208,384 named-member speeches), same MP list, the share linked and a hand spot check.

| Option | Named-member speeches linked |
|---|---|
| Surname must equal the last word of the Wikipedia name; other words must be given names or initials, in order | 67.8% |
| + hyphens and spaces ignored ("Kyei-Mensah-Bonsu" = "Osei Kyei Mensah Bonsu", "Anyimadu - Antwi") + surname-first names as a fallback ("Muntaka Mohammed Mubarak") | 83.9%, but 398 wrong links ("Mr George" → George Andah instead of "Samuel George Nartey") |
| **+ skip the fallback when a sitting MP has the word as a middle name** | **83.0%**, 60/60 random links right, the George case `unknown` |
| Fuzzy spelling ("Aidooh" ≈ "Aidoo") | Not tried: more coverage, but wrong MPs, and a wrong MP is worse than `unknown` (decision 0003) |

**Winner and why:** the last row. Each rule fixes a pattern we saw in the data, and none of them can pick between two plausible MPs.

**Limits:** coverage only; accuracy comes from #7. Reading the fallback links one by one is what caught the George bug: check new fallbacks the same way.

Related: [[mp-ids-across-parliaments]]
