from types import SimpleNamespace

from common.contracts import Answer, Claim, Utterance
from pipeline.answer import verify

UTTS = {f"u{i}": Utterance(f"u{i}", "2020-01-01", "corpus", f"x#{i}", "Mr A", "a", "exact", t)
        for i, t in enumerate(["The Tamale road must be tarred.", "Teachers deserve better pay."])}


class FakeJev:
    """Answers by claim text; records every state it was sent."""
    def __init__(self, by_claim: dict[str, str]):
        self.by_claim, self.sent = by_claim, []

    def system_one(self, state, questions):
        self.sent.append(state)
        choice = self.by_claim[state["claim"]]
        if choice == "boom":
            raise TimeoutError
        return SimpleNamespace(choices={"support": SimpleNamespace(choice=choice)})


ANSWER = Answer("Roads and pay.", (Claim("He wants the road tarred.", ("u0",)), Claim("He wants pay cut.", ("u1",)),
                                    Claim("He wants the 2019 road tarred.", ("u0",)), Claim("He praised nurses.", ("u1",))))


def test_unsupported_claims_are_dropped_and_partly_ones_marked():
    jev = FakeJev({"He wants the road tarred.": "supports", "He wants pay cut.": "contradicts",
                   "He wants the 2019 road tarred.": "partly_supports", "He praised nurses.": "says_nothing"})
    a, partly, note = verify.check("roads", ANSWER, UTTS, jev)
    assert [c.text for c in a.claims] == ["He wants the road tarred.", "He wants the 2019 road tarred."]
    assert partly == {"He wants the 2019 road tarred."} and note == ""


def test_jev_reads_the_cited_speech_text():
    jev = FakeJev({c.text: "supports" for c in ANSWER.claims})
    verify.check("roads", ANSWER, UTTS, jev)
    assert {s["claim"]: s["speech"] for s in jev.sent}["He wants the road tarred."].endswith("The Tamale road must be tarred.")


def test_a_failed_check_keeps_the_claims_and_says_so():
    jev = FakeJev({c.text: "boom" for c in ANSWER.claims})
    a, partly, note = verify.check("roads", ANSWER, UTTS, jev)
    assert a == ANSWER and partly == set() and "not checked" in note


def test_no_claim_left_is_a_refusal():
    jev = FakeJev({c.text: "says_nothing" for c in ANSWER.claims})
    a, _, _ = verify.check("roads", ANSWER, UTTS, jev)
    assert a.claims == () and a.summary == verify.REFUSAL
