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
