"""Is a machine-given topic right more often when its score is higher? (#83: which speeches to draw for training)

    uv run python eval/results/c-distil/topic_precision.py > eval/results/c-distil/topic_precision.log

Speeches eval/questions.csv marks relevant to a question, test speeches left out; right = the topic of that question.

Reads: eval/questions.csv, eval/results/c-stance/pairs.csv and data/topics/assign_bge-base.csv.
Writes: to stdout (saved as topic_precision.log): for each quarter of the speeches by topic score, the
score range and the share whose topic is right. sample.py's rule "keep the better-scored half of each
group" rests on this log.
"""

import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
truth = defaultdict(set)
for q in csv.DictReader(open(ROOT / "eval" / "questions.csv")):
    for utt_id in filter(None, q["relevant_utt_ids"].split(";")):
        truth[utt_id].add(q["topic"])
test = {p["utt_id"] for p in csv.DictReader(open(ROOT / "eval/results/c-stance/pairs.csv"))}
got = sorted((float(r["score"]), r["topic"] in truth[r["utt_id"]])
             for r in csv.DictReader(open(ROOT / "data/topics/assign_bge-base.csv"))
             if r["topic"] != "procedure" and r["utt_id"] in truth and r["utt_id"] not in test)
for i in range(4):
    part = got[i * len(got) // 4:(i + 1) * len(got) // 4]
    print(f"quarter {i + 1}: score {part[0][0]:.3f} to {part[-1][0]:.3f}, topic right {sum(ok for _, ok in part) / len(part):.2f} of {len(part)}")
