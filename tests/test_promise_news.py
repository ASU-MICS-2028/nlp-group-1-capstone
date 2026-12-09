import json
from types import SimpleNamespace as NS

from pipeline.promises.news import check

PLEDGE = {"pledge_id": "corpus:2019-03-05:00007#1", "date": "2019-03-05", "speaker": "Mr Iddrisu",
          "what": "Tar the Tamale-Yendi road", "place": "Tamale; Yendi", "sentence": "I will ensure ..."}
FOUND = "https://news.example/tamale-yendi-sod-cutting"


class Fake:
    def __init__(self):
        self.calls, self.messages = 0, self

    def create(self, **kw):
        self.calls += 1
        out = {"summary": "Sod was cut in 2022.", "items": [
            {"status": "in_progress", "what": "Sod cut", "url": FOUND, "date": "2022-06-13"},
            {"status": "done", "what": "Invented", "url": "https://made.up/page", "date": "2024"}]}
        return NS(stop_reason="end_turn", content=[
            NS(type="web_search_tool_result", content=[NS(url=FOUND)]),
            NS(type="text", text=json.dumps(out))])


def test_keeps_only_items_from_pages_it_searched(tmp_path):
    r = check(PLEDGE, Fake(), db=tmp_path / "c.sqlite", today=lambda: "2026-12-06")
    assert [i["url"] for i in r["items"]] == [FOUND]
    assert r["checked_on"] == "2026-12-06"


def test_second_visitor_gets_the_saved_check(tmp_path):
    api = Fake()
    check(PLEDGE, api, db=tmp_path / "c.sqlite", today=lambda: "2026-12-06")
    again = check(PLEDGE, api, db=tmp_path / "c.sqlite", today=lambda: "2026-12-20")
    assert api.calls == 1 and again["checked_on"] == "2026-12-06"


def test_check_older_than_30_days_is_redone(tmp_path):
    api = Fake()
    check(PLEDGE, api, db=tmp_path / "c.sqlite", today=lambda: "2026-10-01")
    assert check(PLEDGE, api, db=tmp_path / "c.sqlite", today=lambda: "2026-12-06")["checked_on"] == "2026-12-06"
    assert api.calls == 2


class NoSearch(Fake):
    def create(self, **kw):
        self.calls += 1
        out = {"summary": "I didn't run any searches.", "items": []}
        return NS(stop_reason="end_turn", content=[NS(type="text", text=json.dumps(out))])


def test_a_check_that_never_searched_is_not_saved(tmp_path):
    api = NoSearch()
    r = check(PLEDGE, api, db=tmp_path / "c.sqlite", today=lambda: "2026-12-09")
    assert r["items"] == [] and "try again" in r["summary"]
    check(PLEDGE, api, db=tmp_path / "c.sqlite", today=lambda: "2026-12-09")
    assert api.calls == 2
