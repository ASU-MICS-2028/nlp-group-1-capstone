---
title: Matching MPs across Parliaments by name plus seat or party gives one id per person without wrong merges
tags: [A, D, mps, linking]
source: "issue #17; scripts/build_mps.py; common/mps.csv"
author: Joseph Etse
ai-use: Claude wrote the matching code and tests and ran the checks below; Joseph reviewed the merged and split cases
---

# Matching MPs across Parliaments by name plus seat or party gives one id per person without wrong merges

**Question:** how do we give the same person the same `mp_id` in every Parliament from 2005 to today, when Wikipedia spells seats differently from page to page?

**Options compared and how:** the six Wikipedia pages (4th–9th Parliaments, 1,563 rows), checked by hand on every merged or split case.

| Option | Result |
|---|---|
| Exact name only | Merges different people who share a name (one `George Kwame Aboagye` sat for Ahanta West, another for Asene-Akroso-Manso) |
| Exact name + exact seat | Splits real people: seats are renamed or split ("Akrofuom" → "Adansi-Akrofuom"), and pages have typos ("Suamee", "Pru Westf") |
| **Exact name + seat with spelling ignored, or same party with one candidate** | 943 people (923 after #103 merged 20 word-order duplicates), 394 in two or more Parliaments; the 15 cross-seat merges checked were all the same person; 1 name correctly split |
| Fuzzy name matching | Not tried: it would merge different people, and a wrong MP is worse than a missing one (decision 0003) |

**Winner and why:** the third option. Seat spelling is ignored (dashes, spaces, "(formerly …)"), and someone who moved seats is still matched if they kept their party and nobody else shares the name.

**Limits:** a name spelled differently on two pages becomes two ids. Word order alone no longer splits a person on the same seat: the 4th Parliament page often puts the surname first ("Iddrisu Haruna"), which gave 20 MPs two ids until #103 ([a-merge-mp-ids](../eval/results/a-merge-mp-ids/run.md)). By-elections before the 9th Parliament are missing, so those MPs need `same_day` or `unknown` linking. The pages list who was *elected*, not every change mid-term.

Related: [[0003-day-1-contract]]
