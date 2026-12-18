"""Score stance methods on the 120 test pairs against the Opus labels (c-stance, v3), for #83.

    uv run python eval/results/c-distil/score.py > eval/results/c-distil/scores.json

Next to Haiku and NLI: `party_only` never reads the speech (governing party = support, opposition = oppose), so a
trained model must beat it to show it reads. train.py's preds/pred_<inputs>_s<seed>.csv are scored too, averaged over seeds.

Reads: ../c-stance/pairs.csv, ../c-stance/labels.csv (Opus, the reference, and Haiku), ../c-stance/nli.csv,
data/utterances_corpus.csv and common/mps.csv (for the party guess) and preds/pred_*.csv.
Writes: scores.json (to stdout): per method, macro-F1 averaged over seeds, each seed's macro-F1, accuracy
and the confusion counts over all seeds. run.md's result table comes from it. failures.py and gaps.py
import rows, macro_f1, HERE and STANCE from here.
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
    """Read a CSV file into a list of dicts, one per row."""
    return list(csv.DictReader(open(path)))


def macro_f1(gold: list[str], pred: list[str]) -> float:  # the same formula as c-stance/score.py
    """Macro-F1 over the three stances: F1 per stance, then the plain mean.

    F1 for a stance is 2*TP / (2*TP + FP + FN); a stance with no true positive scores 0. The plain mean
    makes "neutral", the stance the models find hardest, count as much as the other two.

    Args:
        gold: the reference stances.
        pred: the predicted stances, in the same order.

    Returns:
        Macro-F1 between 0 and 1.
    """
    f1s = []
    for c in STANCES:
        tp = sum(g == c and p == c for g, p in zip(gold, pred))
        wrong = sum((g == c) != (p == c) for g, p in zip(gold, pred))  # false positives and false negatives
        f1s.append(2 * tp / (2 * tp + wrong) if tp else 0.0)
    return sum(f1s) / len(f1s)


def guess_from_party(u, mps) -> str:
    """The party-only baseline: "support" if the speaker's party governed on the sitting date, else "oppose".

    Args:
        u: the utterance (needs mp_id and sitting_date).
        mps: the rows of common/mps.csv, to find the party the MP sat for on that date.

    Returns:
        "support" or "oppose"; this baseline never says "neutral".
    """
    party = next(m.party for m in mps if m.mp_id == u.mp_id and m.start_date <= u.sitting_date <= (m.end_date or "9999"))
    return "support" if government(u.sitting_date).startswith(party) else "oppose"


if __name__ == "__main__":
    pairs, labels = rows(STANCE / "pairs.csv"), rows(STANCE / "labels.csv")
    want = {p["utt_id"] for p in pairs}
    utt = {u.utt_id: u for u in read_utterances(ROOT / "data" / "utterances_corpus.csv") if u.utt_id in want}
    mps = read_mps(ROOT / "common" / "mps.csv")
    ids, gold = [r["pair_id"] for r in labels], [r["opus"] for r in labels]
    runs = {"haiku": [{r["pair_id"]: r["haiku"] for r in labels}],
            "deberta_nli": [{r["pair_id"]: r["stance"] for r in rows(STANCE / "nli.csv")}],
            "party_only": [{p["pair_id"]: guess_from_party(utt[p["utt_id"]], mps) for p in pairs}]}
    for f in sorted((HERE / "preds").glob("pred_*.csv")):  # pred_no_date_s2.csv -> trained_no_date
        runs.setdefault("trained_" + f.stem[5:].rsplit("_s", 1)[0], []).append({r["pair_id"]: r["stance"] for r in rows(f)})
    out = {"pairs": len(ids)}
    for name, seeds in runs.items():
        preds = [[by_id[i] for i in ids] for by_id in seeds]
        f1s = [macro_f1(gold, p) for p in preds]
        out[name] = {"macro_f1": round(sum(f1s) / len(f1s), 3), "per_seed": [round(x, 3) for x in f1s],
                     "accuracy": round(sum(g == x for p in preds for g, x in zip(gold, p)) / len(gold) / len(preds), 3),
                     "confusion, all seeds (reference -> predicted)": {
                         g: {c: sum(a == g and b == c for p in preds for a, b in zip(gold, p)) for c in STANCES} for g in STANCES}}
    print(json.dumps(out, indent=1))
