"""Did the topic words survive? Reads predictions.csv and references.csv (no model run).

In the app the MP is chosen before the question (place box), so the words after "about" are what the search uses.
A topic counts as right when every word of it is in the transcript (score.words: lower case, no punctuation).
    uv run python eval/results/v-voice/topics.py [folder with predictions.csv]   -> topics.json in that folder

Reads: references.csv here (the topic is the text after the first " about ") and the folder's predictions.csv.
Writes: topics.json in that folder (per model: clips, topic right, topic accuracy and the clips it got
wrong) and a short summary to stdout.
"""

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from score import words  # noqa: E402

refs = {r["clip_id"]: r["text"].split(" about ", 1)[1] for r in csv.DictReader(open(HERE / "references.csv"))}
out = {}
DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
for p in csv.DictReader(open(DIR / "predictions.csv")):
    ok = set(words(refs[p["clip_id"]])) <= set(words(p["hypothesis"]))
    m = out.setdefault(p["model"], {"clips": 0, "topic_right": 0, "wrong": []})
    m["clips"] += 1
    m["topic_right"] += ok
    if not ok:
        m["wrong"].append(p["clip_id"])
for m in out.values():
    m["topic_accuracy"] = round(m["topic_right"] / m["clips"], 3)
(DIR / "topics.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps({k: (v["topic_right"], v["topic_accuracy"]) for k, v in out.items()}))
