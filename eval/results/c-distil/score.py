"""Score stance methods on the 120 test pairs against the Opus labels (c-stance, v3), for #83.

    uv run python eval/results/c-distil/score.py > eval/results/c-distil/scores.json

Next to Haiku and NLI: `party_only` never reads the speech (governing party = support, opposition = oppose), so a
trained model must beat it to show it reads. Every pred_<name>.csv here (pair_id, stance) is scored too.
"""

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT, STANCE = HERE.parents[2], HERE.parent / "c-stance"
sys.path.insert(0, str(ROOT))
from common.contracts import STANCES, read_mps, read_utterances  # noqa: E402
from pipeline.stance.stance import government  # noqa: E402


def rows(path: Path) -> list[dict]:
    return list(csv.DictReader(open(path)))


def macro_f1(gold: list[str], pred: list[str]) -> float:  # the same formula as c-stance/score.py
    f1s = []
    for c in STANCES:
        tp = sum(g == c and p == c for g, p in zip(gold, pred))
        wrong = sum((g == c) != (p == c) for g, p in zip(gold, pred))  # false positives and false negatives
        f1s.append(2 * tp / (2 * tp + wrong) if tp else 0.0)
    return sum(f1s) / len(f1s)


def guess_from_party(u, mps) -> str:
    party = next(m.party for m in mps if m.mp_id == u.mp_id and m.start_date <= u.sitting_date <= (m.end_date or "9999"))
    return "support" if government(u.sitting_date).startswith(party) else "oppose"


if __name__ == "__main__":
    pairs, labels = rows(STANCE / "pairs.csv"), rows(STANCE / "labels.csv")
    want = {p["utt_id"] for p in pairs}
    utt = {u.utt_id: u for u in read_utterances(ROOT / "data" / "utterances_corpus.csv") if u.utt_id in want}
    mps = read_mps(ROOT / "common" / "mps.csv")
    ids, gold = [r["pair_id"] for r in labels], [r["opus"] for r in labels]
    methods = {"haiku": {r["pair_id"]: r["haiku"] for r in labels},
               "deberta_nli": {r["pair_id"]: r["stance"] for r in rows(STANCE / "nli.csv")},
               "party_only": {p["pair_id"]: guess_from_party(utt[p["utt_id"]], mps) for p in pairs}}
    methods |= {f.stem[5:]: {r["pair_id"]: r["stance"] for r in rows(f)} for f in sorted(HERE.glob("pred_*.csv"))}
    out = {"pairs": len(ids)}
    for name, by_id in methods.items():
        pred = [by_id[i] for i in ids]
        out[name] = {"macro_f1": round(macro_f1(gold, pred), 3),
                     "accuracy": round(sum(g == p for g, p in zip(gold, pred)) / len(gold), 3),
                     "confusion (reference -> predicted)": {g: {p: sum(a == g and b == p for a, b in zip(gold, pred))
                                                                for p in STANCES} for g in STANCES}}
    print(json.dumps(out, indent=1))
