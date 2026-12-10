"""Choose the "procedure" margin (#72) on odd-numbered questions, report it on even-numbered ones, so the reported
accuracy is not tuned on its own test speeches. Reads sims_<model>.npy and assign_<model>.csv (same row order).

    uv run python eval/results/c-topics/tune_margin.py data/topics bge-base > eval/results/c-topics/margin.json
"""

import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from pipeline.stance.topics import PROCEDURE, pick, topic_texts  # noqa: E402

folder, model = Path(sys.argv[1]), sys.argv[2]
sims = np.load(folder / f"sims_{model}.npy").astype(np.float32)
row = {r["utt_id"]: i for i, r in enumerate(csv.DictReader(open(folder / f"assign_{model}.csv")))}
names, _ = topic_texts()
half = {"tune": {}, "test": {}}
for r in csv.DictReader(open(ROOT / "eval" / "questions.csv")):
    side = "tune" if int(r["qid"][1:]) % 2 else "test"
    for u in filter(None, r["relevant_utt_ids"].split(";")):
        if u in row:
            half[side].setdefault(u, set()).add(r["topic"])


def score(margin: float, gold: dict) -> float:
    ids = sorted(gold)
    got = pick(sims[[row[u] for u in ids]], names, margin)
    return sum(t in gold[u] for u, (t, _) in zip(ids, got)) / len(ids)


grid = [round(m, 3) for m in np.arange(0, 0.151, 0.01)]
tune = {m: score(m, half["tune"]) for m in grid}
best = max(grid, key=lambda m: (tune[m], -m))
share = sum(t == PROCEDURE for t, _ in pick(sims, names, best)) / len(sims)
print(json.dumps({"model": model, "tune_speeches": len(half["tune"]), "test_speeches": len(half["test"]),
                  "tune_accuracy_by_margin": tune, "chosen_margin": best,
                  "test_accuracy_margin_0": round(score(0.0, half["test"]), 3),
                  "test_accuracy_chosen": round(score(best, half["test"]), 3),
                  "share_of_all_speeches_to_procedure_at_chosen": round(share, 3)}, indent=1))
