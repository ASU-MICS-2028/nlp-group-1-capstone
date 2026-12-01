---
title: Bernard takes data as he proposed; the other slots were drawn at random
status: Accepted
date: 2026-11-30
decided-by: Joseph Etse (lead)
ai-use: Claude ran the random shuffle and recorded its seed
---

# 0002. Bernard takes data as he proposed; the other slots were drawn at random

## Context

Each slot needs one owner. Bernard proposed the project with four roles, the first being data, the scraper, PDF → text and the speaker parser. Joseph asked for the rest to be randomised.

## Options considered

- A poll, as in Prosit 3.
- Assignment by the lead.
- **A random draw for the slots that were not already claimed** (chosen).

## Decision

- **D: Bernard**, matching role A in his own plan.
- The four other slots were drawn with `random.Random(768765).shuffle(["Joseph Etse", "Alice Kara-Acquah", "Michael Boadi", "Eric Sunu"])` against `[R, G, C, A]`: **R Michael, G Alice, C Eric, A Joseph**. Anyone can re-run it to check.
- **M: Michael**, by group choice (2026-11-29), because it was his idea and it uses the same question set as R.
- Joseph also owns the repo setup and the day-1 contract, as lead.

## Consequences

- Michael carries two pieces (R and M). **If M runs late, R comes first**, because the app depends on it.
- Joseph carries setup plus slot A; setup goes first so it does not hold up the others.
