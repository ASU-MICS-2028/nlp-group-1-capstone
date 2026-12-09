import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import pytest

from common.contracts import Hit
from pipeline.retrieval.dense import DenseSearch, chunks
from pipeline.retrieval.hybrid import RRF_K, rerank, rrf

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("score", ROOT / "eval" / "results" / "r-retrieval" / "score.py")
score = importlib.util.module_from_spec(spec)
spec.loader.exec_module(score)


def test_recall_ndcg_mrr_by_hand():
    ranked = ["x", "a", "y", "b"]
    rel = {"a", "b", "c"}
    assert score.recall_at_k(ranked, rel) == pytest.approx(2 / 3)
    assert score.recall_at_k(ranked, rel, k=2) == pytest.approx(1 / 3)
    dcg = 1 / math.log2(3) + 1 / math.log2(5)
    ideal = 1 + 1 / math.log2(3) + 1 / math.log2(4)
    assert score.ndcg_at_k(ranked, rel) == pytest.approx(dcg / ideal)
    assert score.mrr_at_k(ranked, rel) == 0.5


def test_metrics_at_the_edges():
    assert score.ndcg_at_k(["a", "b"], {"a", "b"}) == 1.0  # perfect, even with fewer than 10 relevant
    assert score.ndcg_at_k([], {"a"}) == score.mrr_at_k([], {"a"}) == score.recall_at_k([], {"a"}) == 0.0
    assert score.mrr_at_k(["x"] * 10 + ["a"], {"a"}) == 0.0  # rank 11 is past the cut
    assert score.ndcg_at_k([str(i) for i in range(10)], {str(i) for i in range(20)}) == 1.0  # ideal capped at 10


def test_auc_counts_ties_half():
    assert score.auc([3, 4], [1, 2]) == 1.0
    assert score.auc([1], [1]) == 0.5
    assert score.auc([1, 3], [2]) == 0.5


def test_score_splits_answered_and_no_answer():
    questions = [{"qid": "q1", "relevant_utt_ids": "a;b"}, {"qid": "q2", "relevant_utt_ids": ""},
                 {"qid": "q3", "relevant_utt_ids": ""}]
    r = score.score(questions, {"q1": [("a", 9.0), ("x", 5.0)], "q2": [("y", 2.0)]})  # q3: no hits at all
    assert (r["answered"], r["no_answer"], r["no_answer_no_hits"], r["top1_auc"]) == (1, 2, 1, 1.0)
    assert r["mrr@10"] == 1.0 and r["recall@10"] == 0.5


def test_chunks_cut_long_speeches():
    assert chunks("a b c", n=2) == ["a b", "c"]
    assert chunks("") == [""]


def test_rrf_rewards_agreement_and_uses_ranks_only():
    bm25 = [Hit("a", 30.0), Hit("b", 20.0)]
    dense = [Hit("b", 0.9), Hit("c", 0.8)]
    fused = rrf([bm25, dense], k=10)
    assert [h.utt_id for h in fused] == ["b", "a", "c"]
    assert fused[0].score == pytest.approx(1 / (RRF_K + 2) + 1 / (RRF_K + 1))
    assert len(rrf([bm25, dense], k=1)) == 1


def test_rerank_scores_a_speech_by_its_best_window():
    texts = {"a": "x " * 300 + "roads roads", "b": "roads"}  # "a" only matches in its second window
    fake = lambda pairs: [float(p.count("roads")) for _, p in pairs]  # noqa: E731
    hits = rerank("roads", [Hit("b", 9.0), Hit("a", 1.0)], texts, fake)
    assert [(h.utt_id, h.score) for h in hits] == [("a", 2.0), ("b", 1.0)]
    assert len(rerank("roads", [Hit("b", 9.0), Hit("a", 1.0)], texts, fake, k=1)) == 1
    assert rerank("roads", [], texts, fake) == []


def test_dense_search_filters_by_mp_and_dedupes_chunks(tmp_path):
    vecs = {"roads": [1, 0], "budget": [0, 1]}
    emb = np.array([[1, 0], [0.9, 0.1], [0.8, 0.2], [0, 1]], dtype=np.float16)  # u1 has two chunks
    (tmp_path / "rows.json").write_text(json.dumps({"utt_id": ["u1", "u1", "u2", "u3"], "mp_id": ["m1", "m1", "m2", "m1"],
                                                    "model": "fake"}))
    np.save(tmp_path / "emb.npy", emb)
    engine = DenseSearch(tmp_path, encode=lambda qs: np.array([vecs[q] for q in qs], dtype=np.float32))
    assert [h.utt_id for h in engine.search("roads", k=10)] == ["u1", "u2", "u3"]  # u1 once, at its best chunk
    assert [h.utt_id for h in engine.search("roads", mp_id="m1", k=10)] == ["u1", "u3"]
    assert [h.utt_id for h in engine.search("budget", mp_id="m1", k=1)] == ["u3"]
    assert engine.search("roads", mp_id="no-such-mp") == []
    assert engine.search("  ") == []


def test_reranked_search_pulls_a_deep_pool_then_reorders_it():
    from pipeline.retrieval.hybrid import reranked_search

    asked = {}

    def bm25(query, mp_id=None, k=10):
        asked.update(query=query, mp_id=mp_id, k=k)
        return [Hit("a", 9.0), Hit("b", 5.0), Hit("c", 1.0)]

    texts = {"a": "roads", "b": "schools in Tamale", "c": "hospitals"}
    search = reranked_search(bm25, texts, lambda pairs: [len(p) for _, p in pairs], depth=50)
    hits = search("schools", mp_id="mp-1", k=2)
    assert asked == {"query": "schools", "mp_id": "mp-1", "k": 50}
    assert [h.utt_id for h in hits] == ["b", "c"]
