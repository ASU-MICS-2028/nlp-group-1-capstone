"""Draw the stance test set (#72): 8 (speech, topic) pairs per topic from the speeches eval/questions.csv marks
relevant to a question on that topic, so each speech is on its topic. IDs only, so pairs.csv can be committed.

    uv run python eval/results/c-stance/sample.py

Reads: eval/questions.csv (relevant_utt_ids per question, from r-question-set).
Writes: pairs.csv (pair_id s001..., qid, utt_id, topic): up to 8 speeches per topic drawn with seed 72,
120 in all. label.py and nli_modal.py label it; ../c-distil leaves these speeches' sitting days out of training.
"""

import csv
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SEED, PER_TOPIC = 72, 8

rows = list(csv.DictReader(open(ROOT / "eval" / "questions.csv")))
by_topic = {}
for r in rows:
    for u in filter(None, r["relevant_utt_ids"].split(";")):
        by_topic.setdefault(r["topic"], {})[u] = r["qid"]
rng = random.Random(SEED)
with open(HERE / "pairs.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["pair_id", "qid", "utt_id", "topic"])
    n = 0
    for topic in sorted(by_topic):
        for u in rng.sample(sorted(by_topic[topic]), min(PER_TOPIC, len(by_topic[topic]))):
            n += 1
            w.writerow([f"s{n:03d}", by_topic[topic][u], u, topic])
print(n, "pairs")
