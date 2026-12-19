"""BM25 search over the utterance table: `search(query, mp_id=None, k=10) -> list[Hit]` (decision 0003).

    uv run python -m pipeline.retrieval.bm25          # build data/index/bm25/ (stemmed, decision 0012) from data/utterances_*.csv
    uv run python -m pipeline.retrieval.bm25 "roads in Tamale" haruna-iddrisu

The index lives in git-ignored data/ and is rebuilt from the table, never committed.
`build(..., stem=True)` stems with PyStemmer (Snowball English); the index remembers it and stems queries the same way.
#8 compares plain vs stemmed BM25, dense, hybrid and a reranker on eval/questions.csv (eval/results/r-retrieval/).

BM25 (Robertson & Zaragoza, 2009) scores a speech by how often it uses the query's words, giving more weight to
rare words and less to long speeches. It uses the `bm25s` library with its default settings and English stopwords.

Reads:
    - data/utterances_corpus.csv (pipeline/data/build_corpus.py) and, if it exists, data/utterances_hansard.csv
      (pipeline/data/parse_hansard.py).
Writes:
    - data/index/bm25/: bm25s's index files plus rows.json (each indexed speech's utt_id and mp_id, and whether
      the index is stemmed). Both tables index in about 26 s on a laptop (eval/results/d-hansard/run.md).

Place in the pipeline: the app (app/service.py) searches with `search`, then reranks the top 50 with MiniLM
(pipeline/retrieval/hybrid.py, decision 0012). The live server gets a copy of the built index
(decision 0020).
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
    """Split texts into lowercase words without English stopwords, stemmed if asked ("roads" -> "road").

    PyStemmer is imported only when stemming, so an unstemmed index needs no extra library.
    """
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
    """Index every speech of at least MIN_WORDS (5) words and save the index.

    Args:
        table: one utterance table to index; None means every table in TABLES (read_tables).
        out: the index folder; made if needed.
        stem: stem the words. The command line builds a stemmed index, as the app uses (decision 0012).

    Returns:
        The number of speeches indexed.
    """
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
    """A loaded BM25 index that can be searched many times."""

    def __init__(self, index: Path = INDEX):
        """Load the index and rows.json, and list each MP's rows once, so a filtered search is quick.

        Args:
            index: the index folder written by build.
        """
        self.retriever = bm25s.BM25.load(index)
        rows = json.loads((index / "rows.json").read_text())
        self.utt_ids = rows["utt_id"]
        self.stem = rows.get("stem", False)  # indexes built before #8 have no "stem" key
        self.by_mp: dict[str, np.ndarray] = {}
        mp_ids = np.array(rows["mp_id"])
        for mp in set(rows["mp_id"]) - {""}:
            self.by_mp[mp] = np.flatnonzero(mp_ids == mp)

    def search(self, query: str, mp_id: str | None = None, k: int = 10) -> list[Hit]:
        """The k best speeches for a query, best first, optionally only one MP's.

        Steps:
          1. Turn the query into index words the same way the speeches were (stemmed or not), and keep
             only words the index knows. No known word: no hits.
          2. Score every speech, then keep the MP's rows (all rows when mp_id is None) with a score above 0.
          3. Sort by score, high to low. The sort is stable, so ties keep table order and the results are
             the same on every run.

        Args:
            query: the user's question or keywords.
            mp_id: only this MP's speeches; None or "" means everyone's.
            k: how many hits to return.

        Returns:
            Hits (utt_id, score); fewer than k when fewer speeches match.
        """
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
    """Search data/index/bm25/ (decision 0003's search function); the index is loaded on the first call and kept."""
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
