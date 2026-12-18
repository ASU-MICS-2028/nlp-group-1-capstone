---
title: Testers trusted the summary more than they checked it, and missed the grey small print meant to help them check
tags: [U, user-study, trust, ui]
source: "issues #84, #135; eval/results/u-user-study/"
author: Joseph Delali Kodzo Etse
ai-use: Claude Code scored the form, wrote this note and made the fixes; the numbers are copied from scores.json and the form
---

# Testers trusted the summary more than they checked it

**Question:** Can people use the app, and do they check the summary or simply trust it?

**How:** 6 people (5 forms; two answered together) did four tasks on the live site, then the System Usability Scale and three 1-to-5 trust questions ([protocol](../eval/results/u-user-study/protocol.md)).

| Measure | Result |
|---|---|
| Found their MP and an answer | 5 of 5 forms (2 with help) |
| Usability score (about 68 is average) | 76; 82.5 without one form that agreed with every statement |
| "I trust the summary" | 4.4 of 5 |
| Could tell whether the opened speech backed the summary | 2 of 5 (3 could not tell) |
| Noticed the AI-check line without being shown | 0 of 5 |
| Explained the stance dot | 0 of 5 alone; 1 with help, wrongly |

**What we learned:** the parts of the page that help people check (the line saying a second model checked each point, the note explaining the stance dot) were grey captions, and nobody read them. Trust stayed high anyway. A help line that people need has to look like something to read: we made both into boxes with icons (#135).

One tester typed a full sentence into the place box, which found nothing. `find_mp` now also tries the last one to three words of what was typed, exact names only, so a typo inside a sentence still cannot pick the wrong MP.

**Limits:** 6 people, mostly 18 to 25 and found by the team; the fixes were not retested.
