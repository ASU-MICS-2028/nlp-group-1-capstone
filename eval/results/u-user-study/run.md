---
title: User study - six people on the live site, usability, task success and trust
stage: U
owner: Joseph Delali Kodzo Etse (sessions run by Michael Boadi, Alice Kara-Acquah and Bernard Marfo)
metric: "SUS 76 (50 to 92.5); trust in the summary 4.4 of 5; 3 of 5 could not tell if the speech backed the summary; stance dot explained 0 of 5 unaided"
ai-use: Claude Code scored the form with score.py and wrote this page and the fixes; the numbers are copied from scores.json and the form
---

# User study results (#84, #135)

Sessions run on 18 December 2026 (01:41 to 02:37 GMT, form timestamps) on the live site, as it stood after #134. Protocol: [protocol.md](protocol.md). Scorer: [score.py](score.py). Totals: [scores.json](scores.json). The form's answers stay in the team Drive; only these anonymous totals are here.

## Who

6 people in 5 forms. Michael ran P1 and P2, Alice ran P3 and P4, Bernard ran P5, where two people took part together and gave one joint set of answers. The plan was 8 people (decision 0016); P7 and P8 were not run. All gave consent. 4 of the 5 forms were from people aged 18 to 25 and 1 from 26 to 40; 2 never follow news about Parliament and 3 sometimes do.

## Results

| | Done | Done with help | Not done | Time |
|---|---|---|---|---|
| 1. Find your MP from your town | 3 | 2 | 0 | 1 min each |
| 2. Find what they said on a topic you care about | 4 | 1 | 0 | 1 to 5 min (median 2) |
| 3. Open a speech: does it back the summary? | 3 | 0 | 2 | 1 to 2 min when done |
| 4. Say what the coloured label means | 0 | 1 | 4 | 2 min (the one with help) |

- Task 3, in the participant's view: the speech backed the summary for 2; 3 could not tell.
- Task 4: the only answer, given with help, was "filled means done and empty means not", which is wrong (the dot is the speaker's stance on the government).
- The line saying each point was checked by a second AI model: nobody noticed it unprompted; 2 saw it when pointed out, 3 never did.

**System Usability Scale:** mean 76 (range 50 to 92.5); about 68 is average. P2 gave 5 to all ten statements, including "unnecessarily complex", "cumbersome" and "need a technical person", next to 5 for "easy to use", which looks like a misread scale. Without P2 the mean is 82.5 (range 60 to 92.5).

**Trust (1 to 5):** "I trust the summary" 4.4 (4 to 5); "The sources helped me check the summary" 4.2 (3 to 5); "I would use this before an election" 4.4 (4 to 5).

## What we read from it

People found their MP and an answer quickly and said they trusted it (4.4 of 5). But 3 of 5 could not tell whether the speech backed the summary, and nobody noticed the AI-check line on their own. So trust was high while the checking we built for it went mostly unseen: this is the over-trust the report asks about. With 6 people this is a sign, not a measurement.

## The most common problems, and what we changed (#135)

1. **The stance dot meant nothing to people** (Task 4: 4 of 5 not done). The explanation was grey small print. Now a box above the speeches says what each dot means: [3-check-box-and-dots-legend.png](fixes/3-check-box-and-dots-legend.png).
2. **The AI-check line went unseen** (0 of 5 unprompted). It is now a box with an icon at the end of the summary, and it tells people to open the numbered speeches to check: same screenshot.
3. **Finding the place.** One typed a full sentence, which found nothing; one typed Tema and then used the list anyway; one did not know their constituency or MP. `find_mp` now also tries the last one to three words, exact names only ("I stay at Ejisu" finds Ejisu, tested in `tests/test_find_mp.py`), and a line under the box says to type only the town and that you do not need to know your constituency or MP: [2-sentence-finds-ejisu.png](fixes/2-sentence-finds-ejisu.png).
4. **The record button sits next to the play button** (one comment). The voice label now says what to do: "tap the microphone, speak, then tap it again to stop".

Other comments: "This is a nice app and I would recommend it"; "explaining to people clearer on how it works"; "It would encourage accountability in government and politics."

The new Twi strings for these changes were drafted by Claude, like the rest of `app/twi_ui.csv`, and still need a native speaker's check.

## Limits

6 people, mostly 18 to 25, recruited by the team, and one joint form. Times were rounded to whole minutes. The fixes above were not tested with new participants.

## Reproduce

Download the form's Sheet as CSV to `data/user_study.csv` (never commit it), then `uv run python eval/results/u-user-study/score.py > eval/results/u-user-study/scores.json`. The SUS figure without P2 comes from the per-person scores (`score.sus`) with P2 left out.
