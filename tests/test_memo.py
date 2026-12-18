import json
from types import SimpleNamespace

from pipeline.memo import answer
from pipeline.memo.train_kaggle import remembered


class FakeClaude:
    """Replies in order: sub-questions, follow-ups, the final answer."""

    def __init__(self, *replies):
        self.replies, self.prompts, self.messages = list(replies), [], self

    def create(self, **kw):
        self.prompts.append(kw["messages"][0]["content"])
        return SimpleNamespace(content=[SimpleNamespace(type="text", text=json.dumps(self.replies.pop(0)))],
                               usage=SimpleNamespace(input_tokens=1, output_tokens=1))


def test_claims_are_traced_to_the_mp_and_date_the_memory_gave():
    asked = []

    def memory(q):
        asked.append(q)
        return "On 2011-03-31, Osei Kyei-Mensah-Bonsu said the House passed the Petroleum Revenue Management Bill."

    claude = FakeClaude({"questions": ["What did Osei Kyei-Mensah-Bonsu say about oil money?"] * 6},
                        {"questions": []},
                        {"summary": "He welcomed the oil bills.", "claims": [
                            {"text": "He said the oil revenue bill passed.", "speaker": "Osei Kyei Mensah Bonsu",
                             "date": "2011-03-31"},
                            {"text": "He said something on a day with no speech.", "speaker": "Osei Kyei Mensah Bonsu",
                             "date": "1999-01-01"},
                            {"text": "Someone not in the subset.", "speaker": "Nobody Atall", "date": "2011-03-31"}]})
    a = answer.memo_answer("Osei Kyei-Mensah-Bonsu, MP for Suame: what did he say about oil money?",
                           memory=memory, client=claude)
    assert len(asked) == 4  # at most 4 sub-questions
    assert "corpus:2011-03-31:00146" in a.claims[0].utt_ids
    assert a.claims[1].utt_ids == () and a.claims[2].utt_ids == ()
    assert "Petroleum Revenue" in claude.prompts[-1]  # the final call sees what the memory model said


def test_probe_needs_the_same_date_and_most_of_the_words():
    gold = "On 2011-03-31, Osei Kyei Mensah Bonsu said the House passed the Petroleum Revenue Management Bill."
    assert remembered(gold.replace("passed", "approved"), gold)
    assert not remembered(gold.replace("2011-03-31", "2012-03-31"), gold)
    assert not remembered("On 2011-03-31, he spoke.", gold)


def test_subset_uses_only_current_mp_ids():
    """Every speaker in the MeMo subset is an MP in common/mps.csv (none of the ids #103 merged away)."""
    import csv
    from pathlib import Path

    from common.contracts import read_mps

    root = Path(__file__).resolve().parents[1]
    current = {m.mp_id for m in read_mps(root / "common" / "mps.csv")}
    rows = csv.DictReader(open(root / "eval" / "results" / "m-memo" / "subset.csv", encoding="utf-8"))
    unknown = sorted({r["mp_id"] for r in rows} - current)
    assert unknown == []
