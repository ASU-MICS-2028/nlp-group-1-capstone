import json

from common.contracts import Hit
from pipeline.promises.followups import later, parse, request

P = {"pledge_id": "corpus:2019-03-05:00007#1", "utt_id": "corpus:2019-03-05:00007", "date": "2019-03-05",
     "what": "Tar the Tamale-Yendi road", "place": "Tamale; Yendi", "sentence": "I will ensure ..."}


def test_later_keeps_only_speeches_after_the_pledge():
    hits = [Hit("corpus:2018-01-01:00001", 9), Hit("corpus:2019-03-05:00007", 8),  # before; the pledge itself
            Hit("corpus:2021-07-02:00003", 7), Hit("corpus:2019-03-05:00009", 6), Hit("corpus:2022-01-01:00001", 5)]
    seen = []
    out = later(P, lambda q, k: seen.append(q) or hits, k=2)
    assert out == ["corpus:2021-07-02:00003", "corpus:2019-03-05:00009"]
    assert "Tamale-Yendi" in seen[0] and "Yendi" in seen[0]


def test_request_and_parse_label_one_pair():
    r = request(P, "corpus:2021-07-02:00003", "The Tamale-Yendi road is now 40 per cent done.")
    assert r["custom_id"] == "corpus_2019-03-05_00007_1__corpus_2021-07-02_00003"
    assert "40 per cent" in r["params"]["messages"][0]["content"]
    assert parse('{"label": "in_progress", "why": "40% done"}') == {"label": "in_progress", "why": "40% done"}
    assert parse('{"label": "unrelated", "why": ""}') is None


def test_request_turns_thinking_off():
    assert request(P, "corpus:2021-07-02:00003", "x")["params"]["thinking"] == {"type": "disabled"}


def test_link_request_can_use_the_checker_model():
    from pipeline.promises.extract import VERIFY
    assert request(P, "corpus:2021-07-02:00003", "x", VERIFY)["params"]["model"] == VERIFY
