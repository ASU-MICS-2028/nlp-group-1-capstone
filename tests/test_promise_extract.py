import json

from common.contracts import Utterance
from pipeline.promises.extract import find, parse, request

U = Utterance("corpus:2019-03-05:00007", "2019-03-05", "corpus", "x", "Mr Iddrisu", "mp1", "exact",
              "Mr Speaker, I thank you. I will ensure the Tamale to Yendi road is tarred. It has been long.")


def test_find_gives_each_candidate_its_neighbours():
    [c] = find([U])
    assert c["pledge_id"] == "corpus:2019-03-05:00007#1"
    assert c["sentence"] == "I will ensure the Tamale to Yendi road is tarred."
    assert c["context"] == "Mr Speaker, I thank you. I will ensure the Tamale to Yendi road is tarred. It has been long."
    assert (c["mp_id"], c["date"]) == ("mp1", "2019-03-05")


def test_request_is_one_haiku_call_with_the_schema():
    r = request(find([U])[0])
    assert r["custom_id"] == "corpus_2019-03-05_00007_1"  # batch ids allow only [a-zA-Z0-9_-]
    assert r["params"]["model"].startswith("claude-haiku")
    assert "tarred" in r["params"]["messages"][0]["content"]
    assert r["params"]["output_config"]["format"]["type"] == "json_schema"


def test_parse_keeps_only_real_pledges():
    yes = {"is_pledge": True, "promiser": "mp", "what": "Tar the Tamale-Yendi road", "place": "Tamale; Yendi"}
    assert parse(json.dumps(yes)) == yes
    assert parse(json.dumps({**yes, "is_pledge": False})) is None


def test_request_turns_thinking_off():
    # with thinking on, 489 of 2,569 answers ran out of tokens before the JSON
    assert request(find([U])[0])["params"]["thinking"] == {"type": "disabled"}


def test_sonnet_checks_with_its_own_way_of_turning_thinking_off():
    from pipeline.promises.extract import VERIFY
    p = request(find([U])[0], VERIFY)["params"]
    assert p["model"] == "claude-sonnet-5-5" and p["thinking"] == {"type": "between_tools"}


def test_source_picks_the_table_and_output_folder(monkeypatch):
    import importlib
    import pipeline.promises.extract as ex
    monkeypatch.setenv("PROMISES_SOURCE", "hansard")
    ex = importlib.reload(ex)
    assert ex.OUT.name == "promises_hansard" and ex.TABLE.name == "utterances_hansard.csv"
    monkeypatch.delenv("PROMISES_SOURCE")
    ex = importlib.reload(ex)
    assert ex.OUT.name == "promises" and ex.TABLE.name == "utterances_corpus.csv"
