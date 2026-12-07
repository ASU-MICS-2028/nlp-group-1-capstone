import csv

import pytest

from common.contracts import Hit
from pipeline.retrieval import bm25

ROWS = [
    ("corpus:2020-01-01:00001", "haruna-iddrisu", "exact", "The roads in Tamale are in a terrible state and need urgent repair"),
    ("corpus:2020-01-01:00002", "anthony-osei", "parliament_list", "The budget deficit and the cedi depreciation worry every business owner"),
    ("corpus:2020-01-01:00003", "", "unknown", "Order! Order!"),
    ("corpus:2020-01-02:00001", "anthony-osei", "parliament_list", "We must fix the roads to the farms so that cocoa reaches the market"),
    ("corpus:2020-01-02:00002", "haruna-iddrisu", "exact", "Teachers in the north deserve better pay and better school buildings"),
]


def _table(tmp_path):
    src = tmp_path / "utt.csv"
    with open(src, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["utt_id", "sitting_date", "source", "source_ref", "speaker_raw", "mp_id", "link_method", "text"])
        for uid, mp, how, text in ROWS:
            w.writerow([uid, uid.split(":")[1], "corpus", "x", "Mr X", mp, how, text])
    return src


@pytest.fixture
def engine(tmp_path):
    src = _table(tmp_path)
    n = bm25.build(src, tmp_path / "index")
    assert n == 4  # "Order! Order!" is under 5 words: kept in the table, not indexed
    return bm25.BM25Search(tmp_path / "index")


def test_search_returns_hits_best_first(engine):
    hits = engine.search("roads repair", k=10)
    assert all(isinstance(h, Hit) for h in hits)
    assert hits[0].utt_id == "corpus:2020-01-01:00001"
    assert {h.utt_id for h in hits} == {"corpus:2020-01-01:00001", "corpus:2020-01-02:00001"}  # only speeches sharing a word
    assert hits[0].score >= hits[-1].score > 0


def test_mp_filter_keeps_only_that_mps_speeches(engine):
    hits = engine.search("roads", mp_id="anthony-osei")
    assert [h.utt_id for h in hits] == ["corpus:2020-01-02:00001"]


def test_mp_with_no_matching_speech_gets_nothing_not_someone_else(engine):
    assert engine.search("budget deficit", mp_id="haruna-iddrisu") == []
    assert engine.search("roads", mp_id="no-such-mp") == []


def test_empty_or_unknown_words_give_nothing(engine):
    assert engine.search("") == []
    assert engine.search("zzzqqq") == []


def test_stemmed_index_matches_other_word_forms(tmp_path):
    pytest.importorskip("Stemmer")  # PyStemmer: uv run --with PyStemmer pytest
    bm25.build(_table(tmp_path), tmp_path / "stem", stem=True)
    stemmed = bm25.BM25Search(tmp_path / "stem")
    assert stemmed.stem
    assert [h.utt_id for h in stemmed.search("repairing", k=10)] == ["corpus:2020-01-01:00001"]  # "repair" in the text


def test_k_limits_results(engine):
    assert len(engine.search("the", k=1)) <= 1  # stopword only: may be empty, never more than k
    assert len(engine.search("roads farms teachers budget", k=2)) == 2
