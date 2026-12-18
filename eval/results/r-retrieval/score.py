"""Score every ranking in rankings/*.csv against eval/questions.csv (#8).

    uv run python eval/results/r-retrieval/score.py > eval/results/r-retrieval/scores.json

A ranking file is `qid, rank, utt_id, score`, one row per hit, best first, searched with the question's MP as the
filter (as the app searches). The labels are incomplete (eval/results/r-question-set/run.md): an unlabelled hit
counts as not relevant here, which makes every number a lower bound, the same for every method.

Answered questions (non-empty relevant_utt_ids):
- Recall@10: share of the labelled speeches found in the top 10 (small for wide questions by design).
- nDCG@10: binary gain, ideal = min(#relevant, 10) relevant speeches at the top.
- MRR@10: 1 / rank of the first relevant speech in the top 10, 0 if none.
No-answer questions (empty relevant_utt_ids), for refusing to answer:
- no_hits: how many get zero hits (the app can only refuse those without a threshold).
- top1_auc: probability that an answered question's top-1 score beats a no-answer question's (0.5 = a score
  threshold cannot tell them apart, 1.0 = it separates them perfectly). Ties count half.

Writes: scores.json (to stdout): per ranking file, the means, counts and per-question numbers; a short
table to stderr (saved as score.log). f-fairness/fairness.py loads ndcg_at_k from this file, and
tests/test_retrieval_eval.py tests the metric functions.
"""

import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
QUESTIONS = HERE.parents[1] / "questions.csv"
K = 10


def recall_at_k(ranked: list[str], relevant: set[str], k: int = K) -> float:
    """Share of the relevant speeches that are in the top k."""
    return len(set(ranked[:k]) & relevant) / len(relevant)


def ndcg_at_k(ranked: list[str], relevant: set[str], k: int = K) -> float:
    """nDCG@k with binary gain: the discounted count of relevant hits over the best possible for this question.

    The ideal puts min(#relevant, k) relevant speeches at the top, so a question with 3 relevant speeches
    can still reach 1.0.

    Args:
        ranked: utt_ids, best first.
        relevant: the labelled relevant utt_ids (not empty).
        k: the cut-off.

    Returns:
        A number between 0 and 1.
    """
    dcg = sum(1 / math.log2(i + 2) for i, u in enumerate(ranked[:k]) if u in relevant)
    ideal = sum(1 / math.log2(i + 2) for i in range(min(len(relevant), k)))
    return dcg / ideal


def mrr_at_k(ranked: list[str], relevant: set[str], k: int = K) -> float:
    """1 / rank of the first relevant speech in the top k, or 0 if there is none."""
    return next((1 / (i + 1) for i, u in enumerate(ranked[:k]) if u in relevant), 0.0)


def auc(pos: list[float], neg: list[float]) -> float:
    """Mann-Whitney: P(a random pos score > a random neg score), ties half."""
    wins = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return wins / (len(pos) * len(neg))


def read_ranking(path: Path) -> dict[str, list[tuple[str, float]]]:
    """Read a ranking file into {qid: [(utt_id, score), ...]}, sorted by rank whatever the file's row order."""
    out = defaultdict(list)
    for r in sorted(csv.DictReader(open(path, newline="")), key=lambda r: (r["qid"], int(r["rank"]))):
        out[r["qid"]].append((r["utt_id"], float(r["score"])))
    return out


def score(questions: list[dict], ranking: dict[str, list[tuple[str, float]]]) -> dict:
    """Score one ranking: mean Recall@10, nDCG@10 and MRR@10 on answered questions, and the no-answer numbers.

    A question with no hits gets a top-1 score of minus infinity, so it always counts as the most
    refusable in the AUC.

    Args:
        questions: rows of eval/questions.csv.
        ranking: read_ranking's output.

    Returns:
        The means (rounded to 4 places), the counts, top1_auc (None if there are no no-answer questions)
        and the per-question numbers.
    """
    per_q, top1_pos, top1_neg = {}, [], []
    for q in questions:
        relevant = set(filter(None, q["relevant_utt_ids"].split(";")))
        hits = ranking.get(q["qid"], [])
        ranked = [u for u, _ in hits]
        top1 = hits[0][1] if hits else float("-inf")  # no hits = the lowest possible score
        if relevant:
            top1_pos.append(top1)
            per_q[q["qid"]] = {"recall@10": recall_at_k(ranked, relevant), "ndcg@10": ndcg_at_k(ranked, relevant),
                               "mrr@10": mrr_at_k(ranked, relevant)}
        else:
            top1_neg.append(top1)
    mean = {m: round(sum(v[m] for v in per_q.values()) / len(per_q), 4) for m in ("recall@10", "ndcg@10", "mrr@10")}
    return {**mean, "answered": len(per_q), "no_answer": len(top1_neg),
            "no_answer_no_hits": sum(s == float("-inf") for s in top1_neg),
            "top1_auc": round(auc(top1_pos, top1_neg), 4) if top1_neg else None,
            "per_question": {k: {m: round(x, 4) for m, x in v.items()} for k, v in per_q.items()}}


if __name__ == "__main__":
    questions = list(csv.DictReader(open(QUESTIONS, newline="", encoding="utf-8")))
    results = {p.stem: score(questions, read_ranking(p)) for p in sorted((HERE / "rankings").glob("*.csv"))}
    print(json.dumps(results, indent=1))
    print(f"\n{'method':<28}{'R@10':>8}{'nDCG@10':>9}{'MRR@10':>8}{'AUC':>7}", file=sys.stderr)
    for name, r in results.items():
        print(f"{name:<28}{r['recall@10']:>8.3f}{r['ndcg@10']:>9.3f}{r['mrr@10']:>8.3f}{r['top1_auc'] or 0:>7.3f}",
              file=sys.stderr)
