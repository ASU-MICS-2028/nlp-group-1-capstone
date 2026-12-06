"""What the page needs, as plain functions, so it can be tested without Streamlit (issue #19)."""

import re
from collections import Counter
from functools import partial
from pathlib import Path

from common.contracts import MP, Answer, Hit, Utterance, read_mps, read_utterances
from common.llm import DailyCapped, SpendCapReached, client

ROOT = Path(__file__).resolve().parents[1]
DAILY_CAP_USD = 2.0  # about 60 answers a day for public visitors (decision 0006: US$100 in total)


def _seat(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\(.*?\)", "", name.lower()))


class Service:
    def __init__(self, mps: list[MP], utterances: dict[str, Utterance], search_fn, answer_fn=None):
        self.mps, self.utts, self.search_fn, self.answer_fn = mps, utterances, search_fn, answer_fn
        self.counts = Counter(u.mp_id for u in utterances.values() if u.mp_id)

    def seat_mps(self, mp: MP) -> list[MP]:
        """Everyone who has held this seat since 2005, newest first, one row (their latest) per person."""
        latest: dict[str, MP] = {}
        for m in self.mps:
            if _seat(m.constituency) == _seat(mp.constituency) and (m.mp_id not in latest or m.start_date > latest[m.mp_id].start_date):
                latest[m.mp_id] = m
        return sorted(latest.values(), key=lambda m: m.start_date, reverse=True)

    def speech_count(self, mp_id: str) -> int:
        return self.counts.get(mp_id, 0)

    def speeches(self, mp_id: str, question: str, k: int = 10) -> list[tuple[Hit, Utterance]]:
        return [(h, self.utts[h.utt_id]) for h in self.search_fn(question, mp_id=mp_id, k=k) if h.utt_id in self.utts]

    def cited_answer(self, question: str, found: list[tuple[Hit, Utterance]]) -> tuple[Answer | None, str]:
        """(answer, note for the reader). Never raises: the speeches are still worth showing without a summary."""
        if self.answer_fn is None:
            return None, "The written summary is not switched on yet."
        try:
            return self.answer_fn(question, [h for h, _ in found]), ""
        except SpendCapReached:
            return None, "Today's written summaries are used up; they come back tomorrow. The speeches below are the source."
        except Exception as e:  # a bad key, a timeout, a refusal: show the speeches anyway
            return None, f"The summary could not be written this time ({type(e).__name__}). The speeches below are the source."


def load_default() -> Service:
    """The real data: the utterance table and BM25 index in data/ (built by the pipeline, never committed)."""
    from pipeline.retrieval.bm25 import search

    from pipeline.answer.cited import answer

    mps = read_mps(ROOT / "common" / "mps.csv")
    utts = {u.utt_id: u for u in read_utterances(ROOT / "data" / "utterances_corpus.csv")}
    capped = DailyCapped(client, DAILY_CAP_USD, ROOT / "data" / "spend.json")
    return Service(mps, utts, search, partial(answer, utterances=utts, client=capped))  # the speeches are already in memory
