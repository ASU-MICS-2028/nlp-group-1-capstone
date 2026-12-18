"""Score stance methods against the reference labels in labels.csv (#72): Opus 5.5. Where a person filled the
`person` column, `vs_person` also scores Opus, Haiku and NLI against the person. Macro-F1 over support / oppose / neutral, plus accuracy and the confusion matrix.

    uv run python eval/results/c-stance/score.py > eval/results/c-stance/scores.json

Reads: labels.csv (label.py) and nli.csv (nli_modal.py).
Writes: scores.json (to stdout): the reference counts, then macro-F1, accuracy and the confusion counts for
Haiku, NLI and an "always neutral" baseline. The v1 and v2 results are kept as scores_v1.json and scores_v2.json.
"""

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABELS = ("support", "oppose", "neutral")


def macro_f1(gold: list[str], pred: list[str]) -> float:
    """Macro-F1 over support / oppose / neutral: F1 per stance, 2*TP / (2*TP + FP + FN), then the plain mean.

    The plain mean makes each stance count the same, so a method cannot score well by getting only the
    common stances right. A stance with no true positive scores 0.

    Args:
        gold: the reference stances.
        pred: the predicted stances, in the same order.

    Returns:
        Macro-F1 between 0 and 1.
    """
    f1s = []
    for c in LABELS:
        tp = sum(g == c and p == c for g, p in zip(gold, pred))
        fp = sum(g != c and p == c for g, p in zip(gold, pred))
        fn = sum(g == c and p != c for g, p in zip(gold, pred))
        f1s.append(2 * tp / (2 * tp + fp + fn) if tp else 0.0)
    return sum(f1s) / len(f1s)


rows = list(csv.DictReader(open(HERE / "labels.csv")))
nli = {r["pair_id"]: r["stance"] for r in csv.DictReader(open(HERE / "nli.csv"))}
gold = [r["opus"] for r in rows]
out = {"pairs": len(rows), "reference": {c: gold.count(c) for c in LABELS},
       "person_labels": sum(bool(r["person"]) for r in rows)}
for name, pred in {"haiku": [r["haiku"] for r in rows], "deberta_nli": [nli[r["pair_id"]] for r in rows],
                   "always_neutral": ["neutral"] * len(rows)}.items():
    out[name] = {"macro_f1": round(macro_f1(gold, pred), 3),
                 "accuracy": round(sum(g == p for g, p in zip(gold, pred)) / len(gold), 3),
                 "confusion (reference -> predicted)": {g: {p: sum(a == g and b == p for a, b in zip(gold, pred))
                                                            for p in LABELS} for g in LABELS}}
# A person's labels (the `person` column) check the machines, Opus included, on the rows they filled
had = [r for r in rows if r["person"]]
if had:
    person = [r["person"] for r in had]
    out["vs_person"] = {name: {"macro_f1": round(macro_f1(person, [f(r) for r in had]), 3),
                               "accuracy": round(sum(p == f(r) for p, r in zip(person, had)) / len(had), 3)}
                        for name, f in {"opus": lambda r: r["opus"], "haiku": lambda r: r["haiku"],
                                        "deberta_nli": lambda r: nli[r["pair_id"]]}.items()}
print(json.dumps(out, indent=1))
