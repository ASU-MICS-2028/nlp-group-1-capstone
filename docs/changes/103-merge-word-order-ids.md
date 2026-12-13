---
title: A: merge the 20 mp_id pairs that split one MP in two (name word order)
owner: Joseph Etse (slot A); Claude Code wrote the fix, tests and remap script. The remap of slot D's links waits on Bernard Marfo's OK.
issue: "#103"
pr: "#104"
ai-use: Claude Code found the 20 pairs, wrote the matching change, the tests and the one-off remap, and ran the rebuild.
---

# A: merge the 20 mp_id pairs that split one MP in two (name word order)

## What changed

`scripts/build_mps.py` now treats the same name words on the same seat as one person, whatever their order. The 4th Parliament page often puts the surname first ("Iddrisu Haruna"), which gave 20 MPs two ids. It also remembers every name form a person had, so Jabaah's older word order still follows his renamed seat (Zabzugu-Tatale). `common/mps.csv` is rebuilt: 943 people become 923, and only `mp_id` changes, on 23 rows. `scripts/merge_mp_ids.py` (one-off) moves the speeches linked to the 20 old ids in `data/` and checks both tables with `read_utterances(..., mps)`. `common/topic_counts.csv` is rebuilt. `Service.since` no longer needs the name-word match from #101.

**Do not merge before Bernard's OK.** The speaker links in `data/` are slot D. Once he agrees, the remapped `data/utterances_corpus.csv`, the two promise files and the rebuilt `data/index/bm25/` go to the Drive at the same time as the merge, and Joseph updates the server. Until then, main would not match the Drive's data.

## Who did it

Joseph Etse (slot A); Claude Code wrote the fix, tests and remap script. The remap of slot D's links waits on Bernard Marfo's OK.

## AI use

Claude Code found the 20 pairs, wrote the matching change, the tests and the one-off remap, and ran the rebuild.
- What AI did (which parts, which tool): Claude Code wrote the `link_people` change, three tests, `scripts/merge_mp_ids.py`, the `Service.since` simplification and the run record.
- What I did myself: opened the issue and set the plan, chose to keep the newest Parliament's word order as the id, and asked for Bernard's OK on the data.
- How I checked the AI's part: each test failed before its fix and passes after; full suite 181 passed; every pair was checked for the same seat, same party and terms that follow on; the rebuilt mps.csv differs from the old one only in mp_id; speech counts add up (Haruna Iddrisu 5,211 + 2 = 5,213); topic counts total 50,795 before and after.

## Produced

- Results: [eval/results/a-merge-mp-ids](eval/results/a-merge-mp-ids/run.md)
- Learnings: [mp-ids-across-parliaments](learnings/mp-ids-across-parliaments.md) (limits updated)
