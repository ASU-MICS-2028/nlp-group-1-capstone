import io
import json
from types import SimpleNamespace

import pytest

from common.contracts import Answer, Claim
from pipeline.answer import twi

ANSWER = Answer("He spoke about roads.", (Claim("He wants the Tamale road tarred.", ("u0", "u2")), Claim("Tolls are too high.", ("u1",))))


def fake(text, src, dst):
    return f"<{src}>{dst}:{text}"


def test_to_twi_translates_summary_and_claims_and_keeps_citations():
    out = twi.to_twi(ANSWER, fake)
    assert out.summary == "<en>tw:He spoke about roads."
    assert [c.text for c in out.claims] == ["<en>tw:He wants the Tamale road tarred.", "<en>tw:Tolls are too high."]
    assert [c.utt_ids for c in out.claims] == [("u0", "u2"), ("u1",)]


def test_to_english_goes_from_twi():
    assert twi.to_english("Me MP no aka sɛn fa kwan ho?", fake) == "<tw>en:Me MP no aka sɛn fa kwan ho?"


def test_empty_translation_raises_so_the_page_can_fall_back():
    with pytest.raises(ValueError):
        twi.to_twi(ANSWER, lambda text, src, dst: "  ")


def test_a_refusal_with_no_claims_still_translates():
    assert twi.to_twi(Answer("None of the speeches is about that.", ()), fake).claims == ()


def test_claude_sends_the_languages_and_returns_the_text():
    sent = {}

    def create(**kw):
        sent.update(kw)
        return SimpleNamespace(content=[SimpleNamespace(type="text", text="Kwan")])

    translate = twi.claude("m", client=SimpleNamespace(messages=SimpleNamespace(create=create)))
    assert translate("road", "en", "tw") == "Kwan"
    assert sent["model"] == "m" and "from English to Twi" in sent["system"] and sent["messages"][0]["content"] == "road"


def test_khaya_posts_the_language_pair_with_the_key():
    seen = {}

    def urlopen(req, timeout):
        seen["body"], seen["key"] = json.loads(req.data), req.get_header("Ocp-apim-subscription-key")
        return io.BytesIO(json.dumps("Kwan").encode())

    assert twi.khaya("k", urlopen=urlopen)("road", "en", "tw") == "Kwan"
    assert seen == {"body": {"in": "road", "lang": "en-tw"}, "key": "k"}


# The page's Twi path (app/service.py): never raises, always leaves something readable.
from app.service import Service  # noqa: E402
from common.llm import SpendCapReached  # noqa: E402


def service(translate=None):
    return Service([], {}, lambda q, mp_id=None, k=10: [], translate_fn=translate)


def test_english_only_by_default():
    q, note = service().from_twi("Me MP no aka sɛn?")
    assert q is None and "English" in note


def test_twi_question_and_answer_through_the_service():
    s = service(fake)
    assert s.from_twi("kwan") == ("<tw>en:kwan", "")
    out, note = s.to_twi(ANSWER)
    assert out.summary.startswith("<en>tw:") and note == ""


def test_failed_translation_keeps_the_english_answer_with_a_note(caplog):
    def broke(text, src, dst):
        raise TimeoutError

    s = service(broke)
    assert s.from_twi("kwan")[0] is None
    out, note = s.to_twi(ANSWER)
    assert out == ANSWER and "in English" in note and "TimeoutError" not in note
    assert "TimeoutError" in caplog.text  # the reason goes to the server log (journalctl), not to the voter


def test_spend_cap_says_so():
    def capped(text, src, dst):
        raise SpendCapReached

    out, note = service(capped).to_twi(ANSWER)
    assert out == ANSWER and "used up" in note
