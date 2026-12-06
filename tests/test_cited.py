import json
from types import SimpleNamespace

from common.contracts import Hit, Utterance
from pipeline.answer import cited

UTTS = {f"u{i}": Utterance(f"u{i}", "2020-01-01", "corpus", f"x#{i}", "Mr A", "a", "exact", t)
        for i, t in enumerate(["The Tamale road must be tarred.", "Teachers deserve better pay.", "x" * 10_000])}
HITS = [Hit("u0", 3.0), Hit("u1", 2.0), Hit("u2", 1.0)]


class FakeClient:
    def __init__(self, reply: dict):
        self.reply, self.sent = reply, None
        self.messages = self

    def create(self, **kw):
        self.sent = kw
        return SimpleNamespace(content=[SimpleNamespace(type="text", text=json.dumps(self.reply))],
                               usage=SimpleNamespace(input_tokens=10, output_tokens=5))


def test_claims_cite_the_speeches_by_utt_id():
    fake = FakeClient({"summary": "Roads.", "claims": [{"text": "He wants the road tarred.", "sources": [1]}]})
    a = cited.answer("roads", HITS, UTTS, client=fake)
    assert a.claims[0].utt_ids == ("u0",)


def test_claims_citing_no_real_speech_are_dropped():
    fake = FakeClient({"summary": "x", "claims": [{"text": "made up", "sources": [9]}, {"text": "none", "sources": []},
                                                  {"text": "pay", "sources": [2, 7]}]})
    a = cited.answer("pay", HITS, UTTS, client=fake)
    assert [(c.text, c.utt_ids) for c in a.claims] == [("pay", ("u1",))]


def test_no_hits_refuses_without_calling_claude():
    fake = FakeClient({})
    a = cited.answer("roads", [], UTTS, client=fake)
    assert a.claims == () and fake.sent is None


def test_no_supported_claim_is_a_refusal():
    fake = FakeClient({"summary": "Nothing here is about crypto.", "claims": []})
    a = cited.answer("crypto", HITS, UTTS, client=fake)
    assert a.claims == () and "crypto" in a.summary


def test_long_speeches_are_cut():
    fake = FakeClient({"summary": "", "claims": []})
    cited.answer("x", HITS, UTTS, client=fake)
    assert len(fake.sent["messages"][0]["content"]) < 4000 + 500
