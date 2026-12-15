"""Are the gaps between methods bigger than the luck of which 120 speeches are in the test set? (#83)

    uv run python eval/results/c-distil/gaps.py > eval/results/c-distil/gaps.log

Bootstrap: draw 120 test pairs with replacement 2,000 times and recompute the gap in macro-F1 (seed-averaged) each
time. If the middle 95% of gaps is all above 0, the gap is unlikely to be luck.
"""

import random

from score import HERE, STANCE, macro_f1, rows

labels = rows(STANCE / "labels.csv")
gold = [r["opus"] for r in labels]


def trained(inputs: str) -> list[list[str]]:
    by_id = [{r["pair_id"]: r["stance"] for r in rows(f)} for f in sorted((HERE / "preds").glob(f"pred_{inputs}_s*.csv"))]
    return [[p[r["pair_id"]] for r in labels] for p in by_id]


def mean_f1(preds: list[list[str]], pick: list[int]) -> float:
    return sum(macro_f1([gold[i] for i in pick], [p[i] for i in pick]) for p in preds) / len(preds)


nli = {r["pair_id"]: r["stance"] for r in rows(STANCE / "nli.csv")}
full = trained("all")
others = {"Haiku": [[r["haiku"] for r in labels]], "zero-shot NLI": [[nli[r["pair_id"]] for r in labels]]}
others |= {i: trained(i) for i in ("speech_only", "no_date", "no_party", "no_speech")}
rng = random.Random(83)
draws = [[rng.randrange(len(gold)) for _ in gold] for _ in range(2000)]
print("full model minus ...    gap    95% of draws")
for name, preds in others.items():
    if preds:
        gaps = sorted(mean_f1(full, d) - mean_f1(preds, d) for d in draws)
        print(f"{name:20s} {mean_f1(full, range(len(gold))) - mean_f1(preds, range(len(gold))):+.3f}   {gaps[50]:+.3f} to {gaps[1949]:+.3f}")
