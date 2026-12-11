# User study protocol (#84)

Each session takes about 20 minutes, on the participant's own phone or your laptop, at https://34-38-179-68.sslip.io.

## Consent (read aloud, before anything else)

> We are students at Ashesi University testing a website that shows what Members of Parliament have said in Parliament. We are testing the website, not you. It takes about 20 minutes. We will not write down your name, phone number or anything that identifies you, and we will not record your voice or screen. You can stop at any time, and skip any question. Your answers are used only in our class report. Are you happy to take part?

Go on only after a clear yes. Note the participant as `P1` to `P8` (Michael P1–P2, Alice P3–P4, Bernard P5–P6, Eric P7–P8).

## Tasks

Say each task, then stay quiet; help only if they are stuck for 2 minutes (and note it).

1. "Find out who your MP is, starting from the town where you live or vote."
2. "Find what your MP has said about something you care about."
3. "Open one of the speeches it shows. Does the speech back up what the summary says?"
4. "There is a coloured label next to each speech. What do you think it means?"

For each task, note: done / done with help / not done, the time in minutes, and one line on where they got stuck.

## Questionnaire (in the Google Form)

- The 10 System Usability Scale statements (1 = strongly disagree, 5 = strongly agree).
- "I trust the summary." "The sources helped me check the summary." "I would use this before an election." (1–5)
- Age range (18–25, 26–40, 41–60, 60+), and how often they follow Parliament news (never / sometimes / often). Nothing else about them.

## After

Only anonymous totals go into this folder: SUS score (mean and range), task success, the trust answers, and the three most common problems. The form's answers stay in the team Drive.

To score: download the form's Sheet as CSV to `data/user_study.csv` (never commit it) and run `uv run python eval/results/u-user-study/score.py > eval/results/u-user-study/scores.json`. It gives the SUS score (0–100; about 68 is average), each task's done / with help / not done and median minutes, and the trust answers. The three most common problems come from reading the "where they got stuck" lines.
