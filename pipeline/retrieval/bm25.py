"""BM25 search over the utterance table: `search(query, mp_id=None, k=10) -> list[Hit]` (decision 0003).

    uv run python -m pipeline.retrieval.bm25          # build data/index/bm25/ (stemmed, decision 0012) from data/utterances_*.csv
    uv run python -m pipeline.retrieval.bm25 "roads in Tamale" haruna-iddrisu

The index lives in git-ignored data/ and is rebuilt from the table, never committed.
`build(..., stem=True)` stems with PyStemmer (Snowball English); the index remembers it and stems queries the same way.
#8 compares plain vs stemmed BM25, dense, hybrid and a reranker on eval/questions.csv (eval/results/r-retrieval/).
"""

import json
import sys
from pathlib import Path

import bm25s
import numpy as np

from common.contracts import Hit, read_utterances

ROOT = Path(__file__).resolve().parents[2]
TABLES = [ROOT / "data" / "utterances_corpus.csv", ROOT / "data" / "utterances_hansard.csv"]  # Hansard (#32) is optional
INDEX = ROOT / "data" / "index" / "bm25"
MIN_WORDS = 5  # "Hear! Hear!" and "Order!" stay in the table but are not searchable


def _tokens(texts: list[str], stem: bool = False) -> list[list[str]]:
    stemmer = None
    if stem:
        import Stemmer  # PyStemmer: only needed for a stemmed index

        stemmer = Stemmer.Stemmer("english").stemWords
    return bm25s.tokenize(texts, stopwords="en", stemmer=stemmer, return_ids=False, show_progress=False)


def read_tables(tables: list[Path] = TABLES) -> list:
    """Every utterance table that exists: the corpus to July 2024, then the Daily Report PDFs if parsed."""
    utts = []
    for t in tables:
        if t.exists():  # the Hansard table is only there once the PDFs are parsed
            utts.extend(read_utterances(t))
    return utts


def build(table: Path | None = None, out: Path = INDEX, stem: bool = False) -> int:
    utts = []
    for u in read_utterances(table) if table else read_tables():
        if len(u.text.split()) >= MIN_WORDS:
            utts.append(u)
    retriever = bm25s.BM25()
    retriever.index(_tokens([u.text for u in utts], stem), show_progress=False)
    out.mkdir(parents=True, exist_ok=True)
    retriever.save(out)
    rows = {"utt_id": [u.utt_id for u in utts], "mp_id": [u.mp_id or "" for u in utts], "stem": stem}
    (out / "rows.json").write_text(json.dumps(rows))
    return len(utts)


class BM25Search:
    def __init__(self, index: Path = INDEX):
        self.retriever = bm25s.BM25.load(index)
        rows = json.loads((index / "rows.json").read_text())
        self.utt_ids = rows["utt_id"]
        self.stem = rows.get("stem", False)  # indexes built before #8 have no "stem" key
        self.by_mp: dict[str, np.ndarray] = {}
        mp_ids = np.array(rows["mp_id"])
        for mp in set(rows["mp_id"]) - {""}:
            self.by_mp[mp] = np.flatnonzero(mp_ids == mp)

    def search(self, query: str, mp_id: str | None = None, k: int = 10) -> list[Hit]:
        words = []
        for w in _tokens([query], self.stem)[0]:
            if w in self.retriever.vocab_dict:  # a word no speech uses cannot score
                words.append(w)
        if not words:
            return []
        scores = self.retriever.get_scores(words)
        # filter before taking the top k, or a quiet MP's speeches would be crowded out by everyone else's
        rows = self.by_mp.get(mp_id, np.array([], dtype=int)) if mp_id else np.arange(len(scores))
        rows = rows[scores[rows] > 0]
        best = rows[np.argsort(-scores[rows], kind="stable")[:k]]
        return [Hit(self.utt_ids[i], float(scores[i])) for i in best]


_engine = None


def search(query: str, mp_id: str | None = None, k: int = 10) -> list[Hit]:
    global _engine
    if _engine is None:
        _engine = BM25Search()
    return _engine.search(query, mp_id, k)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        print(f"indexed {build(stem=True)} speeches into {INDEX.relative_to(ROOT)}")
    else:
        for h in search(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None):
            print(f"{h.score:7.2f}  {h.utt_id}")
