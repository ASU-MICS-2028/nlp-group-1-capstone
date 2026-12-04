---
title: MP lists for the 4th-9th Parliaments
owner: Joseph Etse
issue: "#17"
pr: "#31"
ai-use: Claude wrote the parser changes, the cross-Parliament matching, the tests and the learning note; Joseph reviewed the results.
---

# MP lists for the 4th-9th Parliaments

## What changed

`common/mps.csv` now covers the 4th to 9th Parliaments (2005 onward): 1,563 rows, one per MP per Parliament, for 943 people. Each person keeps one `mp_id` across Parliaments, and no 9th Parliament id changed. `scripts/build_mps.py` reads all six Wikipedia pages (the 2020 page's extra "No." column is handled), sets each row's term dates, and adds the three 9th Parliament by-elections by hand (Akwatia, Tamale Central, Ayawaso East), closing the old MP's row. Decision 0003 is marked Accepted, and its note on the two broken seats is updated.

## Who did it

Joseph Etse

## AI use

- Claude wrote the parser changes, the cross-Parliament matching, the tests and the learning note; Joseph reviewed the results.

- What AI did: Claude Code wrote the code and 7 new tests (written first and seen failing), ran the build, and checked the output.
- What I did myself: set the rule that a wrong MP is worse than a missing one, and reviewed the merged and split people.
- How I checked: 58/58 tests pass; seat counts are 230/230/275/275/275/275 as expected; no 9th Parliament id changed; every cross-seat merge and the one split were checked by hand.

## Produced

- [learnings/mp-ids-across-parliaments.md](learnings/mp-ids-across-parliaments.md)
- [decision 0003](docs/decisions/0003-day-1-contract.md) (now Accepted)
