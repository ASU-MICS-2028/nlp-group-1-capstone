import csv
import importlib.util
import random
import re
from pathlib import Path

from common.contracts import read_topics

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build", ROOT / "eval" / "results" / "r-question-set" / "build.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


def test_snippet_keeps_a_late_keyword_in_view():
    rx = re.compile("galamsey")
    text = "a " * 3000 + "galamsey is killing our rivers"
    s = build.snippet(text, rx, n=500)
    assert "galamsey" in s and len(s) <= 510
    assert build.snippet("short galamsey", rx) == "short galamsey"
    assert build.snippet("b " * 1000, rx, n=100) == ("b " * 1000)[:100]  # no match: plain cut


def test_pool_merges_sources_and_caps_keyword_hits():
    rx = re.compile("toll")
    mp_utts = [(f"u{i}", ("road toll " if i < 100 else "") + "word " * 50) for i in range(200)]
    p = build.pool(["u0", "u150"], mp_utts, rx, random.Random(1))
    assert p["u150"] >= {"bm25"} and "keyword" not in p["u150"]
    assert sum("keyword" in s for s in p.values()) == build.MAX_KEYWORD  # 100 matches, capped
    assert sum("random" in s for s in p.values()) == build.N_RANDOM
    assert all(s <= {"bm25", "keyword", "random"} for s in p.values())


def test_questions_csv_follows_the_contract():
    rows = list(csv.DictReader(open(ROOT / "eval" / "questions.csv", newline="", encoding="utf-8")))
    topics = set(read_topics(ROOT / "common" / "topics.csv"))
    assert list(rows[0]) == ["qid", "question", "mp_id", "topic", "relevant_utt_ids"]
    assert len({r["qid"] for r in rows}) == len(rows) >= 90
    for r in rows:
        assert r["topic"] in topics and r["mp_id"]
        for u in filter(None, r["relevant_utt_ids"].split(";")):
            assert re.fullmatch(r"(corpus|hansard_pdf):\d{4}-\d{2}-\d{2}:\d{5}", u)
