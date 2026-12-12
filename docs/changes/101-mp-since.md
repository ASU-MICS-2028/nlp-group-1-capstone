---
title: A: 'MP since' shows the first year on the seat
owner: Joseph Etse (slot A); Claude Code found the cause and wrote the fix and test.
issue: "#101"
pr: "#102"
ai-use: Claude Code traced the wrong year to the per-Parliament rows and the surname-first ids, and wrote the test and the fix.
---

# A: 'MP since' shows the first year on the seat

## What changed

- The header said "MP since 2025" for Haruna Iddrisu (Tamale South) because `common/mps.csv` has one row per Parliament and the app printed the current (9th) Parliament row's start date.
- New `Service.since(mp)` in `app/service.py`: the earliest start_date for that person on that seat. The 4th Parliament rows put the surname first (`iddrisu-haruna` vs `haruna-iddrisu`; 20 such pairs in mps.csv), so the same set of name words on the same seat also counts as the same person.
- `app/streamlit_app.py` uses `svc.since(mp)` in the header.
- Test: `tests/test_app_service.py::test_since_is_first_term_on_this_seat_even_under_a_surname_first_id` (written first; it failed before the fix).

## Who did it

Joseph Etse (slot A); Claude Code found the cause and wrote the fix and test.

## AI use

Claude Code traced the wrong year to the per-Parliament rows and the surname-first ids, and wrote the test and the fix.
- What AI did (which parts, which tool): Claude Code wrote `Service.since`, the header change and the test.
- What I did myself: reported the bug and checked the header.
- How I checked the AI's part: the test failed before the fix and passes after; full suite 178 passed; on the real mps.csv, Tamale South gives 2005, Tolon (Habib Iddrisu) 2021, Asunafo North (Mohammed Haruna) 2025.

## Produced

none
