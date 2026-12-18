"""Score the zero-shot topic assignments (#72) on the speeches eval/questions.csv marks relevant to a question:
each such speech is labelled with that question's topic (several if several questions). Correct = the assigned topic
is one of them. Also: how often each topic is assigned overall, and how many speeches go to "procedure".

    uv run python eval/results/c-topics/score.py data/topics > eval/results/c-topics/scores.json

Reads: eval/questions.csv and every data/topics/assign_<model>.csv, written by pipeline/stance/topics.py
in the Modal job (run.md step 1). data/topics is not committed.
Writes: scores.json (to stdout), one block per model: labelled speeches, accuracy, how many labelled
speeches went to procedure, the share of all speeches sent to procedure, accuracy per topic and the
count of each topic assigned. The labels are machine-drafted (r-question-set), so this is agreement
with those labels.
"""

import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
gold = {}
for r in csv.DictReader(open(ROOT / "eval" / "questions.csv")):
    for u in filter(None, r["relevant_utt_ids"].split(";")):
        gold.setdefault(u, set()).add(r["topic"])

out = {}
for path in sorted(Path(sys.argv[1]).glob("assign_*.csv")):
    got = {r["utt_id"]: r["topic"] for r in csv.DictReader(open(path))}
    labelled = [u for u in gold if u in got]
    right = [u for u in labelled if got[u] in gold[u]]
    per_topic = {}
    for t in sorted({t for ts in gold.values() for t in ts}):
        us = [u for u in labelled if t in gold[u]]
        per_topic[t] = {"n": len(us), "accuracy": round(sum(got[u] == t for u in us) / len(us), 3)}
    overall = Counter(got.values())
    out[path.stem.removeprefix("assign_")] = {
        "labelled_speeches": len(labelled), "accuracy": round(len(right) / len(labelled), 3),
        "labelled_sent_to_procedure": sum(got[u] == "procedure" for u in labelled),
        "all_speeches": len(got), "share_procedure": round(overall["procedure"] / len(got), 3),
        "per_topic": per_topic, "assigned_overall": dict(overall.most_common())}
print(json.dumps(out, indent=1))
