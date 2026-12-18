"""The day-1 contract between stages (decision 0003). Every stage imports these types.

Stage functions, each implemented in its own folder:

    R  pipeline/retrieval/  search(query: str, mp_id: str | None = None, k: int = 10) -> list[Hit]
    G  pipeline/answer/     answer(question: str, hits: list[Hit]) -> Answer
    M  pipeline/memo/       memo_answer(question: str) -> Answer   (claims may have empty utt_ids: that is the finding)
    C  pipeline/stance/     stance(text: str, topic: str) -> tuple[str, float]   (label in STANCES, probability)
                            topics(mp_id: str) -> list[tuple[str, dict[int, int]]]   (topic, count by year)
    A  app/                 find_mp(place: str) -> list[MP]

Conventions:
- utt_id = "{source}:{YYYY-MM-DD}:{seq:05d}", e.g. "hansard_pdf:2026-11-18:00042"
- dates are ISO YYYY-MM-DD
- an empty CSV cell means None
- name_variants is ";"-separated in CSV
- mp_id is empty if and only if link_method is "unknown": a wrong MP is worse than "unknown"
- a name variant in mps.csv can belong to more than one MP (surnames like "Mensah", initials like "H. Iddrisu").
  A variant that matches more than one MP must never decide a link on its own: narrow it down (same sitting,
  constituency, party) or link as "unknown"

Run: not on its own; every stage imports it. tests/test_contracts.py checks the readers on good and broken files.
Reads: the CSV path each reader is given (common/mps.csv, common/topics.csv, the utterance tables in data/).
Writes: nothing. A reader stops with a ValueError naming the file and row as soon as a row breaks the contract, so a
bad table fails at load time and not later as a wrong MP on the page.
"""

import csv
import sys
import re
from dataclasses import dataclass, fields
from pathlib import Path

SOURCES = ("corpus", "hansard_pdf")
LINK_METHODS = ("exact", "same_day", "parliament_list", "unknown")
STANCES = ("support", "oppose", "neutral")
ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
UTT_ID = re.compile(r"(corpus|hansard_pdf):\d{4}-\d{2}-\d{2}:\d{5}")


@dataclass(frozen=True)
class MP:
    """One MP in one Parliament: a row of common/mps.csv. end_date is None while the MP is sitting."""

    mp_id: str
    name: str
    name_variants: tuple[str, ...]
    party: str
    constituency: str
    region: str
    parliament: int
    start_date: str
    end_date: str | None


@dataclass(frozen=True)
class Utterance:
    """One speech: a row of an utterance table. mp_id is None if and only if link_method is "unknown"."""

    utt_id: str
    sitting_date: str
    source: str
    source_ref: str
    speaker_raw: str
    mp_id: str | None
    link_method: str
    text: str


@dataclass(frozen=True)
class Hit:
    """One search result: the speech's utt_id and its search score (higher is better)."""

    utt_id: str
    score: float


@dataclass(frozen=True)
class Claim:
    """One point of a summary, with the utt_ids of the speeches it cites."""

    text: str
    utt_ids: tuple[str, ...]


@dataclass(frozen=True)
class Answer:
    """A cited answer: the short summary and its claims."""

    summary: str
    claims: tuple[Claim, ...]


def _rows(path, columns):
    """Yield (row number, row dict) for each data row; the header is row 1."""
    csv.field_size_limit(sys.maxsize)  # some speeches are longer than csv's default 131,072 characters
    with open(Path(path), newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames or []  # None for an empty file
        missing = []
        for c in columns:
            if c not in header:
                missing.append(c)
        if missing:
            raise ValueError(f"{path}: missing column(s) {', '.join(missing)}")
        for n, row in enumerate(reader, start=2):
            if None in row:  # more cells than columns: an unquoted comma would silently cut the text
                raise ValueError(f"{path}: row {n}: more cells than columns; quote any text that contains a comma")
            yield n, {c: (row[c] or "").strip() for c in columns}


def _check(path, n, ok, message):
    """Raise ValueError("<path>: row <n>: <message>") unless ok."""
    if not ok:
        raise ValueError(f"{path}: row {n}: {message}")


def read_mps(path) -> list[MP]:
    """Read an MP table, checking every row against the contract.

    Checks: the dates are YYYY-MM-DD (end_date may be empty) and parliament is a whole number. name_variants is
    split on ";" with empty parts dropped, and an empty end_date becomes None.

    Args:
        path: the CSV, usually common/mps.csv.

    Returns:
        The MPs, in file order.

    Raises:
        ValueError: a column is missing, a row has too many cells, or a check fails.
    """
    out = []
    for n, r in _rows(path, [f.name for f in fields(MP)]):
        for d in ("start_date", "end_date"):
            _check(path, n, not r[d] or ISO_DATE.fullmatch(r[d]), f"{d} must be YYYY-MM-DD, got {r[d]!r}")
        _check(path, n, r["parliament"].isdigit(), f"parliament must be a number, got {r['parliament']!r}")
        variants = []  # "Mohammed Haruna;M. Haruna;Haruna" -> three names; empty parts dropped
        for v in r["name_variants"].split(";"):
            if v.strip():
                variants.append(v.strip())
        out.append(MP(mp_id=r["mp_id"], name=r["name"], name_variants=tuple(variants), party=r["party"],
                      constituency=r["constituency"], region=r["region"], parliament=int(r["parliament"]),
                      start_date=r["start_date"], end_date=r["end_date"] or None))  # an empty end_date: still sitting
    return out


def read_utterances(path, mps: list[MP] | None = None) -> list[Utterance]:
    """Read an utterance table, checking every row against the contract (decision 0003).

    Checks: utt_id has the form source:YYYY-MM-DD:00000 and is not repeated; source and link_method are known
    values; sitting_date is YYYY-MM-DD; mp_id is empty if and only if link_method is "unknown". Pass mps (from
    read_mps) to also check that every mp_id exists in the MP list. An empty mp_id becomes None.

    Args:
        path: the CSV, e.g. data/utterances_corpus.csv.
        mps: the MP list, or None to skip that last check.

    Returns:
        The speeches, in file order.

    Raises:
        ValueError: a column is missing, a row has too many cells, or a check fails.
    """
    known = {m.mp_id for m in mps} if mps is not None else None
    out, seen = [], set()
    for n, r in _rows(path, [f.name for f in fields(Utterance)]):
        _check(path, n, UTT_ID.fullmatch(r["utt_id"]), f"utt_id must look like hansard_pdf:2026-11-18:00042, got {r['utt_id']!r}")
        _check(path, n, r["utt_id"] not in seen, f"duplicate utt_id {r['utt_id']!r}")
        seen.add(r["utt_id"])
        _check(path, n, r["source"] in SOURCES, f"source must be one of {SOURCES}, got {r['source']!r}")
        _check(path, n, r["link_method"] in LINK_METHODS, f"link_method must be one of {LINK_METHODS}, got {r['link_method']!r}")
        _check(path, n, ISO_DATE.fullmatch(r["sitting_date"]), f"sitting_date must be YYYY-MM-DD, got {r['sitting_date']!r}")
        _check(path, n, bool(r["mp_id"]) != (r["link_method"] == "unknown"),
               f"mp_id {r['mp_id']!r} does not match link_method {r['link_method']!r} (empty mp_id if and only if 'unknown')")
        _check(path, n, known is None or not r["mp_id"] or r["mp_id"] in known, f"mp_id {r['mp_id']!r} is not in the MP list")
        out.append(Utterance(utt_id=r["utt_id"], sitting_date=r["sitting_date"], source=r["source"],
                             source_ref=r["source_ref"], speaker_raw=r["speaker_raw"], mp_id=r["mp_id"] or None,
                             link_method=r["link_method"], text=r["text"]))
    return out


def read_topics(path) -> list[str]:
    """The topic names in a topics CSV (common/topics.csv), in file order."""
    return [r["topic"] for _, r in _rows(path, ["topic"])]
