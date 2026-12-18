"""Draw the speeches Haiku will label to train the small stance model (#83). Free: no Claude calls. IDs only.

    uv run python eval/results/c-distil/sample.py

33 speeches for each topic under each of the four governments (2005 to 2026), so the model cannot learn "NPP means
support". The corpus already has topics (data/topics, #72); the Daily Reports get theirs here, from the same code.

Steps: keep speeches by a known MP, of 40 words or more, from days not in the c-stance test set; give each
a topic (data/topics/assign_bge-base.csv for the corpus, pipeline.stance.topics.assign with bge-base for
the Daily Reports); drop "procedure"; group by (topic, government); in each group keep the better-scored
half (see topic_precision.py) and draw 33 with seed 83; shuffle, so the first 100 rows are a fair pilot.

Reads: data/utterances_corpus.csv, data/utterances_hansard.csv, common/mps.csv,
data/topics/assign_bge-base.csv and eval/results/c-stance/pairs.csv.
Writes: train_pairs.csv (utt_id, topic) and one count line per group to stdout. Next step: label.py.
"""

import csv
import random
import sys
from collections import defaultdict
from pathlib import Path

from sentence_transformers import SentenceTransformer

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from common.contracts import read_mps, read_utterances  # noqa: E402
from pipeline.stance.stance import government  # noqa: E402
from pipeline.stance.topics import MODELS, PROCEDURE, assign, topic_texts  # noqa: E402

SEED, PER_CELL, MIN_WORDS = 83, 33, 40  # the test speeches are long: 9 in 10 have 47 words or more

mps = read_mps(ROOT / "common" / "mps.csv")
# Whole test days are left out, not only the test speeches: the same debate must not be in both
test_days = {p["utt_id"].split(":")[1] for p in csv.DictReader(open(ROOT / "eval/results/c-stance/pairs.csv"))}


def usable(table: str) -> dict:
    """Speeches in data/<table> by a known MP, of MIN_WORDS words or more, not from a test day, keyed by utt_id."""
    return {u.utt_id: u for u in read_utterances(ROOT / "data" / table, mps)
            if u.mp_id and u.sitting_date not in test_days and len(u.text.split()) >= MIN_WORDS}


corpus, reports = usable("utterances_corpus.csv"), usable("utterances_hansard.csv")
topic = {r["utt_id"]: (r["topic"], float(r["score"]))
         for r in csv.DictReader(open(ROOT / "data/topics/assign_bge-base.csv")) if r["utt_id"] in corpus}
topic |= zip(reports, assign([u.text for u in reports.values()], SentenceTransformer(MODELS["bge-base"]).encode,
                             *topic_texts()))

cells = defaultdict(list)
for utt_id, (name, score) in topic.items():
    if name != PROCEDURE:
        cells[name, government(utt_id.split(":")[1])].append((score, utt_id))

rng = random.Random(SEED)
rows = []
for (name, gov), cell in sorted(cells.items()):
    # The better-scored half of a cell: its topic is right about 70% of the time, against 52% for the other half
    best = sorted(cell, reverse=True)[:max(PER_CELL, len(cell) // 2)]
    picked = rng.sample(best, min(PER_CELL, len(best)))
    rows += [(utt_id, name) for _, utt_id in picked]
    print(f"{len(picked):3d} of {len(cell):5d}  {name}, {gov}")
rng.shuffle(rows)  # so the first N rows are a fair pilot
with open(HERE / "train_pairs.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["utt_id", "topic"])
    w.writerows(rows)
print(len(rows), "pairs")
