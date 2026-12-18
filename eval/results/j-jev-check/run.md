---
title: Person check of the machine labels (links, cited claims, question pairs, promises)
stage: D
owner: Joseph Etse
metric: "links 97/97 right; claims 61 of 63 supported, 2 partly; relevance 0.86 agreement; promises pledge precision 0.875, status label accuracy 0.80"
---

# Person check of the machine labels (#7, #13, #62)

**Date:** 2026-12-10 to 2026-12-11 · **Who:** Joseph (every final decision), with Claude · **Cost:** Jev a few cents; Opus pre-fill already counted in the earlier runs

## How the labels were made

Two models from different companies labelled every row; a person settled all disagreements.

1. **Claude** (Opus 5.5 for links, claims and promises; Haiku 5.5 for question pairs) pre-filled the label column of each sheet, with a one-line reason.
2. **Jev** (TypeSafe, `jev-latest` = jev-1.14.0) answered the same question on every row, blind to Claude's label. `jev_check.py` holds all the questions in one place. Jev gives probabilities; code turns them into labels (above 0.7 yes, below 0.3 no, between = unsure).
3. Where the two agreed, the label stands. Joseph skimmed the sheets and found them mostly right, but did not re-read every agreeing row.
4. Where they disagreed, Joseph decided each row himself, shown the evidence and both labels. Exception: 20 promise-detection rows where Jev only said "unsure" (not a disagreement); there Joseph chose to keep Opus's label.

`person_decisions.csv` lists every decision Joseph made (sheet, row id, label): 55 rows. `summary.json` has Jev's agree / to-review counts; `*.jsonl` hold Jev's raw answers (ids and probabilities, no speech text).

| Sheet | Rows | Claude and Jev agree | Joseph decided | Joseph changed Claude's label |
|---|---|---|---|---|
| Speaker links (#7) | 100 | 87 | 13 | 0 |
| Cited claims (#13) | 63 | 56 | 7 | 5 |
| Question pairs (#62) | 50 | 37 | 13 | 7 |
| Promises (#62) | 200 | 158 | 22 (+20 kept as Opus) | 10 |

## Results

- **Speaker links (#7):** 97 of 97 checked links name the right MP (3 left unsure). Same on Daily Reports (48/48) and the corpus (49/49). Jev's 13 flags were all right links: Jev was cautious on a bare surname ("Mr Darko") or a party mismatch in our MP list (Worlase Kpeli is IND in the list, NDC in Hansard). `d-link-check/scores.json`.
- **Cited claims (#13):** a person finds 61 of 63 claims supported and 2 partly; the Opus judge had said 58. Joseph accepted details implied by the sitting date ("the 2009 budget" in a March 2009 debate) that Opus had marked unsupported. Agreement person vs judge 0.952. `g-cited-answers/person_scores.json`.
- **Question relevance (#62):** person agrees with the machine on 43 of 50 (0.86). Machine "relevant" held on 19 of 25; machine "not relevant" held on 24 of 25. The machine is lenient: it calls speeches relevant that only touch the topic. `r-question-set/person_scores.json`.
- **Promises (#62):** with the person's labels, pledge precision 0.875 (Opus alone said 0.75), recall within candidates 0.778 (was 0.857), same-pledge link precision 0.889 (was 0.778), status label accuracy 0.80 (was 0.92). `p-promises/scores.json`.

## Limits

- Agreeing rows were not each re-read by a person. Two models from different companies agreeing is strong evidence, not proof.
- One person decided; no second person to measure agreement between people.
- Some calls are judgement: whether a sitting date makes "the 2009 budget" supported, whether "any mention" of ECOWAS counts as an answer (Joseph said yes for r05 and r50, no for most passing mentions).
- The speech text in the sheets is corpus text (CC BY-NC-ND): the sheets under `data/checks/` stay out of git; only ids and labels are committed.

## The same check, live in the app (decision 0017)

`pipeline/answer/verify.py` asks Jev the claim question above on each claim the app writes, against the speeches it cites; "says_nothing" or "contradicts" drops the claim, "partly_supports" marks it. `verify_eval.py` tests it on the 63 person-checked claims (`verify_eval.json`, `verify_eval.jsonl`, ids and verdicts only):

| Speech shown with the claim | Cases | Dropped | Kept, marked partly |
|---|---|---|---|
| The speech it really cites | 63 | 0 | 4 |
| A speech cited for a different question | 63 | 62 | 1 |
| A different speech cited for the same question | 63 | 60 | 1 |

Of the three same-question speeches it kept, two are the same MP on the same topic (procurement) and may well back the claim; not checked by a person. The negatives are made by swapping speeches, so they are cleaner than a real writer's mistake: real unsupported claims are usually a small added detail, which Jev marks "partly" rather than drops.
