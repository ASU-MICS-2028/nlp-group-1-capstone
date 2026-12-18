"""Hybrid search and reranking on top of BM25 and dense search (#8).

- `rrf`: reciprocal rank fusion. Each list gives a speech 1 / (RRF_K + rank); the sums are the new scores. It uses
  ranks only, so BM25 scores (0 to 30+) and cosine scores (0 to 1) never need to be put on one scale.
- `rerank`: a cross-encoder reads the question and each candidate together and scores them again. A long speech is
  cut into the same windows as dense search and scores as its best window.
- `reranked_search`: the app's search (decision 0012): stemmed BM25's top 50, reranked by APP_RERANKER
  (MiniLM, cross-encoder/ms-marco-MiniLM-L-6-v2) on the CPU.

Reranking the top results with a cross-encoder follows Nogueira & Cho (2019). On the 93 answered questions of
eval/questions.csv, MiniLM over stemmed BM25 scores nDCG@10 0.597 against 0.446 for stemmed BM25 alone
(eval/results/r-retrieval/run.md).

Reads and writes no files. app/service.py builds its search with reranked_search; dense_kaggle.py uses rrf and
rerank for the #8 comparison.
"""

from common.contracts import Hit
from pipeline.retrieval.dense import chunks

RRF_K = 60  # the constant from Cormack et al. (2009); larger flattens the difference between ranks
APP_RERANKER = "cross-encoder/ms-marco-MiniLM-L-6-v2"  # the #8 winner on CPU (decision 0012)


def rrf(rankings: list[list[Hit]], k: int = 10) -> list[Hit]:
    """Fuse several rankings into one by reciprocal rank fusion.

    Args:
        rankings: hit lists, each best first.
        k: how many fused hits to return.

    Returns:
        Hits with their summed 1 / (RRF_K + rank) as the score, best first.
    """
    scores: dict[str, float] = {}
    for hits in rankings:
        for rank, h in enumerate(hits, 1):
            scores[h.utt_id] = scores.get(h.utt_id, 0.0) + 1 / (RRF_K + rank)
    best = sorted(scores.items(), key=lambda x: -x[1])[:k]  # sorted is stable: ties keep first-list order
    return [Hit(u, s) for u, s in best]


def rerank(query: str, hits: list[Hit], texts: dict[str, str], score_pairs, k: int = 10) -> list[Hit]:
    """Score each candidate speech again with a cross-encoder and return the k best.

    All windows of all candidates go to the model in one call, which is faster than one call per speech.
    The old scores are not used: the new order is the cross-encoder's alone.

    Args:
        query: the question.
        hits: the candidates, e.g. BM25's top 50.
        texts: utt_id -> speech text.
        score_pairs: `score_pairs(list[(query, passage)]) -> list[float]`, e.g. a sentence-transformers
            CrossEncoder's predict. It is not called when there are no candidates.
        k: how many hits to return.

    Returns:
        Hits with the speech's best window score, best first.
    """
    pairs, owner = [], []
    for h in hits:
        for c in chunks(texts[h.utt_id]):
            pairs.append((query, c))
            owner.append(h.utt_id)
    scores = score_pairs(pairs) if pairs else []  # no call to the model when there is nothing to score
    best: dict[str, float] = {}  # a speech scores as its best window
    for u, s in zip(owner, scores):
        best[u] = max(best.get(u, float("-inf")), float(s))
    top = sorted(best.items(), key=lambda x: -x[1])[:k]  # sorted is stable: ties keep the input order
    return [Hit(u, s) for u, s in top]


def reranked_search(search, texts: dict[str, str], score_pairs, depth: int = 50):
    """The app's search (decision 0012): take `search`'s top `depth`, then let the cross-encoder pick the top k."""
    def run(query: str, mp_id: str | None = None, k: int = 10) -> list[Hit]:
        """Search like `search`, but rerank its top `depth` and return the top k."""
        return rerank(query, search(query, mp_id=mp_id, k=depth), texts, score_pairs, k)
    return run
