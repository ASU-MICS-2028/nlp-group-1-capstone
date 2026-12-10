import json
from types import SimpleNamespace as NS

import numpy as np

from pipeline.stance.topics import PROCEDURE, assign, count_by_year, topics
from pipeline.stance.stance import stance


def test_assign_picks_the_nearest_topic_and_procedure_counts_as_a_topic():
    names = ["roads", "health", PROCEDURE]

    def encode(texts, **kw):  # 3-d one-hot: roads, health, procedure
        vec = {"roads": [1, 0, 0], "health": [0, 1, 0], PROCEDURE: [0, 0, 1]}
        out = [vec.get(t.split(":")[0], [0.2, 0.9, 0.1]) for t in texts]
        return np.array(out, dtype=float)

    got = assign(["a clinic speech", "another"], encode, names, [f"{n}: d" for n in names])
    assert [t for t, _ in got] == ["health", "health"]


def test_count_by_year_skips_procedure_and_unlinked():
    rows = [("u1", "mp-a", "2010-01-02", "roads"), ("u2", "mp-a", "2010-05-02", "roads"),
            ("u3", "mp-a", "2012-01-02", "health"), ("u4", "mp-a", "2012-01-02", PROCEDURE),
            ("u5", "", "2012-01-02", "health")]
    assert count_by_year(rows) == {"mp-a": {"roads": {2010: 2}, "health": {2012: 1}}}


def test_topics_orders_by_total(tmp_path):
    p = tmp_path / "c.csv"
    p.write_text("mp_id,topic,year,count\nmp-a,health,2012,1\nmp-a,roads,2010,2\nmp-a,roads,2011,1\n")
    assert topics("mp-a", p) == [("roads", {2010: 2, 2011: 1}), ("health", {2012: 1})]
    assert topics("nobody", p) == []


class FakeClaude:
    def __init__(self, out):
        self.out, self.messages, self.kw = out, self, None

    def create(self, **kw):
        self.kw = kw
        return NS(stop_reason="end_turn", content=[NS(type="text", text=json.dumps(self.out))])


def test_stance_returns_label_and_confidence():
    api = FakeClaude({"stance": "oppose", "confidence": 0.8})
    assert stance("The roads are a disgrace.", "roads and transport", client=api) == ("oppose", 0.8)
    assert "roads and transport" in api.kw["messages"][0]["content"]


def test_pick_sends_to_procedure_only_when_it_wins_by_the_margin():
    from pipeline.stance.topics import pick

    names = ["roads", "health", PROCEDURE]
    sims = np.array([[0.50, 0.40, 0.55],   # procedure wins by 0.05
                     [0.50, 0.40, 0.70]])  # procedure wins by 0.20
    assert [t for t, _ in pick(sims, names, margin=0.0)] == [PROCEDURE, PROCEDURE]
    assert [t for t, _ in pick(sims, names, margin=0.1)] == ["roads", PROCEDURE]


def test_stance_prompt_names_the_party_in_government_on_the_speech_date():
    from pipeline.stance.stance import request

    said = lambda d: request("text", "galamsey", date=d)["messages"][0]["content"]
    assert "NDC" in said("2025-03-28") and "NPP" in said("2024-06-01") and "NDC" in said("2010-01-01")
    assert "government" not in said(None).split("Speech:")[0].lower()


def test_app_passes_each_speech_date_to_stance():
    from app.service import Service
    from common.contracts import Hit, Utterance

    seen = []
    u = Utterance("hansard_pdf:2025-03-28:00001", "2025-03-28", "hansard_pdf", "x#1", "Dr Forson", None, "unknown", "t")
    svc = Service([], {u.utt_id: u}, None, stance_fn=lambda text, topic, date=None: seen.append(date) or ("oppose", 0.9))
    svc.stances("galamsey", [(Hit(u.utt_id, 1.0), u)])
    assert seen == ["2025-03-28"]
