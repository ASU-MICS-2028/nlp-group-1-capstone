from common.contracts import MP, Answer, Claim, Hit, Utterance
from app.service import Service


def mp(i, seat, parl, start, end=None):
    return MP(i, i.title(), (), "NDC", seat, "Northern", parl, start, end)


MPS = [mp("new", "Tamale Central", 9, "2025-09-30"), mp("murtala", "Tamale Central", 9, "2025-01-07", "2025-09-29"),
       mp("murtala", "Tamale Central", 8, "2021-01-07", "2025-01-06"), mp("inusah", "Tamale Central", 6, "2013-01-07", "2017-01-06"),
       mp("other", "Tamale South", 9, "2025-01-07")]
UTTS = {u.utt_id: u for u in [
    Utterance("corpus:2022-01-01:00001", "2022-01-01", "corpus", "x#1", "Mr Murtala", "murtala", "exact", "The roads in Tamale are bad."),
    Utterance("corpus:2014-01-01:00001", "2014-01-01", "corpus", "x#1", "Mr Inusah Fuseini", "inusah", "exact", "Roads again."),
]}


def fake_search(query, mp_id=None, k=10):
    return [Hit(u.utt_id, 1.0) for u in UTTS.values() if u.mp_id == mp_id and "road" in query.lower()][:k]


def svc(answer_fn=None):
    return Service(MPS, UTTS, fake_search, answer_fn)


def test_seat_history_newest_first_one_row_per_person():
    assert [m.mp_id for m in svc().seat_mps(MPS[0])] == ["new", "murtala", "inusah"]


def test_speeches_joined_to_their_text_newest_first():
    got = svc().speeches("murtala", "roads")
    assert [(h.utt_id, u.text) for h, u in got] == [("corpus:2022-01-01:00001", "The roads in Tamale are bad.")]


def test_mp_with_no_speeches_has_zero_count():
    s = svc()
    assert s.speech_count("new") == 0 and s.speech_count("murtala") == 1
    assert s.speeches("new", "roads") == []


def test_no_answer_writer_means_no_summary():
    hits = svc().speeches("murtala", "roads")
    assert svc().cited_answer("roads?", hits) == (None, "The written summary is not switched on yet.")


def test_answer_writer_failure_is_reported_not_raised():
    def broken(q, hits):
        raise RuntimeError("401 invalid x-api-key")
    ans, note = svc(broken).cited_answer("roads?", svc().speeches("murtala", "roads"))
    assert ans is None and "could not be written" in note


def test_answer_writer_used_when_present():
    ok = lambda q, hits: Answer("He raised roads.", (Claim("He raised roads.", (hits[0].utt_id,)),))
    ans, note = svc(ok).cited_answer("roads?", svc().speeches("murtala", "roads"))
    assert ans.summary == "He raised roads." and note == ""


def test_spent_daily_cap_gets_a_plain_note():
    from common.llm import SpendCapReached

    def capped(q, hits):
        raise SpendCapReached()
    answer, note = svc(capped).cited_answer("roads", svc().speeches("a", "roads"))
    assert answer is None and "tomorrow" in note


def test_promises_grouped_by_mp_with_their_followups_in_date_order(tmp_path):
    import json
    from app.service import load_promises
    p = {"pledge_id": "corpus:2019-03-05:00007#1", "utt_id": "corpus:2019-03-05:00007", "mp_id": "murtala",
         "date": "2019-03-05", "what": "Tar the road", "place": "Tamale", "promiser": "mp", "sentence": "I will..."}
    (tmp_path / "pledges.jsonl").write_text(json.dumps(p) + "\n")
    (tmp_path / "followups.jsonl").write_text("".join(json.dumps(f) + "\n" for f in [
        {"pledge_id": p["pledge_id"], "utt_id": "corpus:2023-01-01:00002", "label": "done", "why": "finished"},
        {"pledge_id": p["pledge_id"], "utt_id": "corpus:2021-01-01:00002", "label": "in_progress", "why": "half"}]))
    got = load_promises(tmp_path)
    assert list(got) == ["murtala"]
    assert [f["utt_id"] for f in got["murtala"][0]["followups"]] == ["corpus:2021-01-01:00002", "corpus:2023-01-01:00002"]
    assert load_promises(tmp_path / "missing") == {}


def test_news_check_out_of_budget_says_so():
    from common.llm import SpendCapReached

    def broke(pledge):
        raise SpendCapReached()
    s = Service(MPS, UTTS, fake_search, news_fn=broke)
    result, note = s.news({"pledge_id": "x"})
    assert result is None and "tomorrow" in note


def test_stances_label_each_speech_and_failures_are_left_out():
    def stance_fn(text, topic, date=None, **kw):
        if "again" in text:
            raise RuntimeError("timeout")
        return ("oppose", 0.9) if "bad" in text else ("neutral", 0.5)

    s = Service(MPS, UTTS, fake_search, stance_fn=stance_fn)
    found = s.speeches("murtala", "roads") + s.speeches("inusah", "roads")
    assert s.stances("roads", found) == {"corpus:2022-01-01:00001": ("oppose", 0.9)}
    assert Service(MPS, UTTS, fake_search).stances("roads", found) == {}


def test_last_date_is_the_newest_sitting_we_have():
    assert svc().last_date == "2022-01-01"


def test_promises_from_corpus_and_daily_reports_merge_newest_first(tmp_path):
    import json
    from app.service import load_promises
    for folder, date in (("promises", "2019-03-05"), ("promises_hansard", "2025-06-01")):
        (tmp_path / folder).mkdir()
        (tmp_path / folder / "pledges.jsonl").write_text(json.dumps(
            {"pledge_id": f"x:{date}:00001#1", "utt_id": f"x:{date}:00001", "mp_id": "murtala", "date": date}) + "\n")
    got = load_promises(tmp_path / "promises", tmp_path / "promises_hansard", tmp_path / "missing")
    assert [p["date"] for p in got["murtala"]] == ["2025-06-01", "2019-03-05"]


def test_claim_check_is_optional_and_passes_its_result_through():
    a = Answer("Roads.", (Claim("Bad roads.", ("corpus:2022-01-01:00001",)),))
    assert svc().check_claims("roads", a) == (a, set(), "")
    s = Service(MPS, UTTS, fake_search, verify_fn=lambda q, ans: (Answer("x", ()), {"y"}, "n"))
    assert s.check_claims("roads", a) == (Answer("x", ()), {"y"}, "n")


def test_since_is_first_term_on_this_seat_even_under_a_surname_first_id():
    rows = [MP("haruna-iddrisu", "Haruna Iddrisu", (), "NDC", "Tamale South", "Northern", 9, "2025-01-07", None),
            MP("haruna-iddrisu", "Haruna Iddrisu", (), "NDC", "Tamale South", "Northern", 5, "2009-01-07", "2013-01-06"),
            MP("iddrisu-haruna", "Iddrisu Haruna", (), "NDC", "Tamale South", "Northern", 4, "2005-01-07", "2009-01-06"),
            MP("other", "Other", (), "NPP", "Tamale South", "Northern", 3, "2001-01-07", "2005-01-06")]
    assert Service(rows, {}, fake_search).since(rows[0]) == "2005-01-07"
    assert svc().since(MPS[1]) == "2021-01-07"  # murtala's 8th Parliament row, not inusah's
