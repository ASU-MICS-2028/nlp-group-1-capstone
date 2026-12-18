"""What the page needs, as plain functions, so it can be tested without Streamlit (issue #19).

Run: not on its own. app/streamlit_app.py calls load_default() once and then the Service methods;
tests/test_app_service.py builds a Service with fake functions.

Reads (through load_default):
    - common/mps.csv;
    - data/utterances_corpus.csv and data/utterances_hansard.csv, and the BM25 index in data/index/bm25/
      (built by pipeline/retrieval/bm25.py);
    - the pledges and their later mentions in data/promises/ and data/promises_hansard/;
    - the Claude and TypeSafe keys from the environment or .env (never printed).
Writes:
    - data/spend.json: the Claude spend per day (common/llm.py's DailyCapped);
    - a news check is saved in data/promise_checks.sqlite by pipeline/promises/news.py.

Place in the pipeline: the end of it. It joins the search (R, decision 0012), the cited answer (G), the Jev claim
check (decision 0017), stance (C, decision 0013), promises and news (decision 0010) and Twi translation
(decision 0018). Every paid step shares the US$2-a-day cap (decision 0006), and none of them can stop the speeches
from showing.
"""

import json
import logging
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path

from common.contracts import MP, Answer, Hit, Utterance, read_mps
from common.llm import MODEL, DailyCapped, SpendCapReached, client, env
from pipeline.answer.twi import claude as claude_translator, to_english, to_twi

log = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[1]
DAILY_CAP_USD = 2.0  # about 60 answers a day for public visitors (decision 0006: US$100 in total)


def _seat(name: str) -> str:
    """A seat name as a key: lowercase, bracketed notes dropped, letters and digits only ("Ayawaso West-Wuogon" ->
    "ayawasowestwuogon")."""
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\(.*?\)", "", name.lower()))


class Service:
    """Everything the page asks about an MP, with each outside service passed in as a function.

    Passing the functions in lets the tests use fakes, and lets the page run with any of them switched off (None).

    Args:
        mps: rows of common/mps.csv.
        utterances: every speech, by utt_id.
        search_fn: search(question, mp_id=..., k=...) -> list[Hit].
        answer_fn: answer(question, hits) -> Answer, the cited summary; None to switch it off.
        promises: pledges by mp_id, from load_promises.
        news_fn: the news check for one pledge (pipeline/promises/news.py).
        stance_fn: stance(text, question, date=, speaker=, party=) -> (label, probability).
        verify_fn: verify(question, answer) -> (answer, partly-supported claim texts, note), the Jev check.
        translate_fn: translate(text, src, dst) between "en" and "tw"; None means English only.
    """

    def __init__(self, mps: list[MP], utterances: dict[str, Utterance], search_fn, answer_fn=None,
                 promises: dict[str, list[dict]] | None = None, news_fn=None, stance_fn=None, verify_fn=None,
                 translate_fn=None):
        """Keep the tables and functions, count each MP's speeches once, and note the latest sitting date."""
        self.mps = mps
        self.utts = utterances
        self.search_fn = search_fn
        self.answer_fn = answer_fn
        self.promises = promises or {}
        self.news_fn = news_fn
        self.stance_fn = stance_fn
        self.verify_fn = verify_fn
        self.translate_fn = translate_fn  # Twi in and out (#81); None means English only
        self.counts = Counter()  # speeches per MP; unlinked speeches have no mp_id
        for u in utterances.values():
            if u.mp_id:
                self.counts[u.mp_id] += 1
        self.last_date = max((u.sitting_date for u in utterances.values()), default="")

    def seat_mps(self, mp: MP) -> list[MP]:
        """Everyone who has held this seat since 2005, newest first, one row (their latest) per person.

        Args:
            mp: any row for the seat.

        Returns:
            One MP row per person, sorted by start_date, newest first.
        """
        latest: dict[str, MP] = {}
        for m in self.mps:
            if _seat(m.constituency) != _seat(mp.constituency):
                continue
            if m.mp_id not in latest or m.start_date > latest[m.mp_id].start_date:
                latest[m.mp_id] = m  # keep the person's latest term
        return sorted(latest.values(), key=lambda m: m.start_date, reverse=True)

    def since(self, mp: MP) -> str:
        """First start_date of this person on this seat (build_mps.py gives one mp_id per person, issue #103)."""
        starts = []
        for m in self.mps:
            if m.mp_id == mp.mp_id and _seat(m.constituency) == _seat(mp.constituency):
                starts.append(m.start_date)
        return min(starts)

    def speech_count(self, mp_id: str) -> int:
        """How many speeches are linked to this MP (0 if none)."""
        return self.counts.get(mp_id, 0)

    def speeches(self, mp_id: str, question: str, k: int = 10) -> list[tuple[Hit, Utterance]]:
        """The MP's top k speeches for the question, best first, each with its search hit.

        A hit whose speech is not loaded is skipped, so the page never shows an empty speech.
        """
        found = []
        for h in self.search_fn(question, mp_id=mp_id, k=k):
            if h.utt_id in self.utts:  # skip a hit whose speech is not loaded
                found.append((h, self.utts[h.utt_id]))
        return found

    def cited_answer(self, question: str, found: list[tuple[Hit, Utterance]]) -> tuple[Answer | None, str]:
        """(answer, note for the reader). Never raises: the speeches are still worth showing without a summary."""
        if self.answer_fn is None:
            return None, "The written summary is not switched on yet."
        try:
            return self.answer_fn(question, [h for h, _ in found]), ""
        except SpendCapReached:
            return None, "Today's written summaries are used up; they come back tomorrow. The speeches below are the source."
        except Exception as e:  # a bad key, a timeout, a refusal: show the speeches anyway
            log.warning("%s", repr(e))  # in journalctl; the voter sees a plain sentence
            return None, "The summary could not be written this time. The speeches below are the source."

    def check_claims(self, question: str, answer: Answer) -> tuple[Answer, set[str], str]:
        """(answer without unsupported claims, partly-supported claim texts, note). Never raises: verify.check catches."""
        if self.verify_fn is None:
            return answer, set(), ""
        return self.verify_fn(question, answer)

    def from_twi(self, question: str) -> tuple[str | None, str]:
        """(the Twi question in English, note). Never raises: None means it could not be translated."""
        if self.translate_fn is None:
            return None, "Twi is not switched on yet. Please ask in English."
        try:
            return to_english(question, self.translate_fn), ""
        except SpendCapReached:
            return None, "Today's translations are used up; they come back tomorrow. Please ask in English."
        except Exception as e:
            log.warning("%s", repr(e))  # in journalctl; the voter sees a plain sentence
            return None, "Your question could not be translated this time. Please ask in English."

    def to_twi(self, answer: Answer) -> tuple[Answer, str]:
        """(the answer in Twi, note). Never raises: on failure the English answer comes back with a note."""
        try:
            return to_twi(answer, self.translate_fn), ""
        except SpendCapReached:
            return answer, "Today's translations are used up, so the summary is in English."
        except Exception as e:
            log.warning("%s", repr(e))  # in journalctl; the voter sees a plain sentence
            return answer, "The summary could not be translated this time, so it is in English."

    def text_to_twi(self, text: str) -> tuple[str | None, str]:
        """(a speech in Twi, note), on request only. Never raises: None means it could not be translated."""
        if self.translate_fn is None:
            return None, "Twi is not switched on yet. Please ask in English."
        try:
            return self.translate_fn(text, "en", "tw").strip() or None, "The speech could not be translated this time."
        except SpendCapReached:
            return None, "Today's translations are used up; they come back tomorrow."
        except Exception as e:
            log.warning("%s", repr(e))  # in journalctl; the voter sees a plain sentence
            return None, "The speech could not be translated this time."

    def party(self, mp_id: str, date: str) -> str | None:
        """The MP's party on that date (some MPs changed party between parliaments); None if no term covers it."""
        for m in self.mps:
            if m.mp_id == mp_id and m.start_date <= date <= (m.end_date or "9999"):  # no end_date: still sitting
                return m.party
        return None

    def stances(self, question: str, found: list[tuple[Hit, Utterance]]) -> dict[str, tuple[str, float]]:
        """Stance of each speech toward the government on the question (decision 0013); a failed one is left out.

        Each speech is one call to the stance model, so 8 run at a time in threads. The speaker's party on the
        speech's date goes with it, so the model can tell a government MP from one in opposition.

        Args:
            question: what the person asked (the topic of the stance).
            found: the (hit, speech) pairs from speeches().

        Returns:
            {utt_id: (label, probability)} for the speeches that got a label; {} when stance is switched off.
        """
        if self.stance_fn is None:
            return {}

        def one(u):
            """(utt_id, stance) for one speech, or (utt_id, None) if the call failed."""
            try:
                return u.utt_id, self.stance_fn(u.text, question, date=u.sitting_date, speaker=u.speaker_raw,
                                                party=self.party(u.mp_id, u.sitting_date))
            except Exception:  # the cap, a timeout: the speech is still shown, just without a label
                return u.utt_id, None

        speeches = [u for _, u in found]
        labels = {}
        with ThreadPoolExecutor(8) as pool:  # 8 speeches at a time; map gives the results back in order
            for utt_id, label in pool.map(one, speeches):
                if label:  # a failed speech is left out
                    labels[utt_id] = label
        return labels

    def news(self, pledge: dict) -> tuple[dict | None, str]:
        """(saved or fresh news check, note for the reader). Never raises, like cited_answer."""
        if self.news_fn is None:
            return None, "News checks are not switched on yet."
        try:
            return self.news_fn(pledge), ""
        except SpendCapReached:
            return None, "Today's news checks are used up; try again tomorrow."
        except Exception as e:
            log.warning("%s", repr(e))  # in journalctl; the voter sees a plain sentence
            return None, "The news check failed this time."


def load_promises(*folders: Path) -> dict[str, list[dict]]:
    """Pledges by MP, newest first, each with its later mentions in Parliament (issue #25). Each folder is one run
    (the corpus, the Daily Reports, #87); a folder not built yet is skipped.

    Args:
        folders: run folders, each with pledges.jsonl (from pipeline/promises/extract.py) and, if built,
            followups.jsonl (from pipeline/promises/followups.py).

    Returns:
        {mp_id: [pledge, ...]}, each pledge a dict with its "followups" list added in date order.
    """
    out: dict[str, list[dict]] = {}
    for folder in folders:
        if not (folder / "pledges.jsonl").exists():
            continue
        later: dict[str, list[dict]] = {}
        if (folder / "followups.jsonl").exists():
            with open(folder / "followups.jsonl") as lines:
                for line in lines:
                    f = json.loads(line)
                    later.setdefault(f["pledge_id"], []).append(f)
        with open(folder / "pledges.jsonl") as lines:
            for line in lines:
                p = json.loads(line)
                # later mentions in date order (the date is the middle part of the utt_id)
                p["followups"] = sorted(later.get(p["pledge_id"], []), key=lambda f: f["utt_id"].split(":")[1])
                out.setdefault(p["mp_id"], []).append(p)
    return {mp: sorted(ps, key=lambda p: p["date"], reverse=True) for mp, ps in out.items()}


def load_default() -> Service:
    """The real data: the utterance table and BM25 index in data/ (built by the pipeline, never committed).
    Search is stemmed BM25's top 50 reranked by MiniLM on the CPU (decision 0012).

    Loads the speeches and the reranker and builds the clients, but makes no paid call: Claude is only called when a
    visitor asks something, and every Claude call goes through one DailyCapped client, so the answer, stance, news
    and translation share the US$2-a-day cap (DAILY_CAP_USD, decision 0006).

    Returns:
        The Service the page uses.
    """
    from sentence_transformers import CrossEncoder

    from pipeline.retrieval.bm25 import read_tables, search as bm25
    from pipeline.retrieval.hybrid import APP_RERANKER, reranked_search

    from typesafe_sdk import TypeSafeClient

    from pipeline.answer.cited import answer
    from pipeline.answer.verify import MODEL as JEV, check as verify
    from pipeline.promises.news import check
    from pipeline.stance.stance import stance

    mps = read_mps(ROOT / "common" / "mps.csv")
    utts = {u.utt_id: u for u in read_tables()}
    texts = {u: x.text for u, x in utts.items()}
    search = reranked_search(bm25, texts, CrossEncoder(APP_RERANKER, device="cpu").predict)
    capped = DailyCapped(client, DAILY_CAP_USD, ROOT / "data" / "spend.json")
    return Service(mps, utts, search, partial(answer, utterances=utts, client=capped),  # the speeches are already in memory
                   load_promises(ROOT / "data" / "promises", ROOT / "data" / "promises_hansard"), partial(check, client=capped),
                   partial(stance, client=capped), _jev_verify(verify, utts, TypeSafeClient, JEV),
                   claude_translator(MODEL, capped))  # Opus: decision 0018 (#81)


def _jev_verify(verify, utts, TypeSafeClient, model):
    """The claim check, or None (switched off) when no TypeSafe key is set.

    Args:
        verify: pipeline/answer/verify.py's check.
        utts: every speech, by utt_id, so the check can read the cited speeches.
        TypeSafeClient: the client class from typesafe_sdk (load_default imports it only when the app starts).
        model: the Jev model name.

    Returns:
        A function (question, answer) -> (answer, partly-supported claim texts, note), or None.
    """
    key = env("TYPESAFE_API_KEY") or env("TYPESAFE_JEV_API_KEY")
    if not key:
        return None
    jev = TypeSafeClient(model=model, api_key=key, timeout=30.0)

    def verify_fn(question, ans):
        """verify for one answer, with the speeches and the Jev client filled in."""
        return verify(question, ans, utts, jev)

    return verify_fn
