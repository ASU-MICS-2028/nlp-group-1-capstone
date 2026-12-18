"""Dense search: `search(query, mp_id=None, k=10) -> list[Hit]` (decision 0003) over sentence embeddings.

Embedding needs a GPU, so `build` runs on Kaggle (decision 0006; see pipeline/retrieval/dense_kaggle.py), never on a
laptop. The saved index is two files: `emb.npy` (one normalised float16 row per chunk) and `rows.json` (each chunk's
utt_id and mp_id). Searching it only encodes the query, which is cheap on a CPU.

A speech longer than CHUNK_WORDS is cut into windows, each embedded on its own; a speech scores as its best window,
so a long speech is not judged by its first 512 tokens only.
Needs `sentence-transformers` (preinstalled on Kaggle; not a dependency of this repo until dense search is adopted).

Sentence embeddings (Reimers & Gurevych, 2019) turn a speech and a question into vectors that are close when they
mean similar things, even with different words. The models are BAAI's bge-small and bge-base (Xiao et al., 2024).

Place in the pipeline: only the #8 comparison uses it (pipeline/retrieval/dense_kaggle.py, results in
eval/results/r-retrieval/). The app does not: decision 0012 chose stemmed BM25 and a reranker, because a
0.5 to 1 GB vector index on what was then a 4 GB server (8 GB since decision 0015), and embedding the corpus again on every rebuild, were not worth
0.04 nDCG@10.
"""

import json
from pathlib import Path

import numpy as np

from common.contracts import Hit

MODEL = "BAAI/bge-base-en-v1.5"
QUERY_PREFIX = {"BAAI/bge-base-en-v1.5": "Represent this sentence for searching relevant passages: ",
                "BAAI/bge-small-en-v1.5": "Represent this sentence for searching relevant passages: "}
CHUNK_WORDS = 300  # about 400 tokens, under the 512-token limit of BERT-sized models


def chunks(text: str, n: int = CHUNK_WORDS) -> list[str]:
    """Cut a text into windows of at most n words; an empty text gives one empty window."""
    words = text.split()
    return [" ".join(words[i:i + n]) for i in range(0, max(len(words), 1), n)]


def build(utts: list[tuple[str, str, str]], out: Path, model_name: str = MODEL, batch_size: int = 128) -> int:
    """Embed (utt_id, mp_id, text) rows into out/emb.npy and out/rows.json; returns the number of chunks."""
    from sentence_transformers import SentenceTransformer

    ids, mps, texts = [], [], []
    for utt_id, mp_id, text in utts:
        for c in chunks(text):
            ids.append(utt_id)
            mps.append(mp_id)
            texts.append(c)
    model = SentenceTransformer(model_name, device="cuda")
    model.half()
    model.max_seq_length = 512
    emb = model.encode(texts, batch_size=batch_size, normalize_embeddings=True, show_progress_bar=True)
    out.mkdir(parents=True, exist_ok=True)
    np.save(out / "emb.npy", emb.astype(np.float16))
    (out / "rows.json").write_text(json.dumps({"utt_id": ids, "mp_id": mps, "model": model_name}))
    return len(ids)


class DenseSearch:
    """A loaded dense index that can be searched many times."""

    def __init__(self, index: Path, encode=None):
        """`encode(list[str]) -> array` turns queries into normalised vectors; by default the index's own model."""
        rows = json.loads((index / "rows.json").read_text())
        self.emb = np.load(index / "emb.npy").astype(np.float32)
        self.utt_ids = np.array(rows["utt_id"])
        mp_ids = np.array(rows["mp_id"])
        self.by_mp = {mp: np.flatnonzero(mp_ids == mp) for mp in set(rows["mp_id"]) - {""}}
        if encode is None:
            from sentence_transformers import SentenceTransformer

            model = SentenceTransformer(rows["model"])
            prefix = QUERY_PREFIX.get(rows["model"], "")

            def encode(qs):
                """Embed queries with the index's model and its query prefix."""
                return model.encode([prefix + q for q in qs], normalize_embeddings=True)

        self.encode = encode

    def search(self, query: str, mp_id: str | None = None, k: int = 10) -> list[Hit]:
        """The k best speeches for a query by cosine similarity, best first, optionally only one MP's.

        The vectors are normalised, so a dot product is the cosine. Windows are ranked best first and
        each speech is kept at its first (best) window, until k speeches are found.

        Args:
            query: the question; a blank one gives no hits.
            mp_id: only this MP's speeches; None or "" means everyone's.
            k: how many hits to return.

        Returns:
            Hits (utt_id, score of the speech's best window).
        """
        if not query.strip():
            return []
        # filter to the MP before ranking, as in bm25.py
        rows = self.by_mp.get(mp_id, np.array([], dtype=int)) if mp_id else np.arange(len(self.utt_ids))
        scores = self.emb[rows] @ np.asarray(self.encode([query]), dtype=np.float32)[0]
        best: dict[str, float] = {}  # a speech scores as its best chunk
        for i in np.argsort(-scores, kind="stable"):
            best.setdefault(self.utt_ids[rows[i]], float(scores[i]))
            if len(best) == k:
                break
        return [Hit(u, s) for u, s in best.items()]
