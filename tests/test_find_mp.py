import sys
from pathlib import Path

from common.contracts import MP

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_places as bp  # noqa: E402
from app import find_mp as fm  # noqa: E402

TABLE = """<table class="wikitable">
<tr><th>District</th><th>Capital</th><th>Constituency</th></tr>
<tr><td>Asunafo North Municipal</td><td>Goaso</td><td>Asunafo North</td></tr>
<tr><td rowspan="3">Tamale Metropolitan</td><td rowspan="3">Tamale</td><td>Tamale Central</td></tr>
<tr><td>Tamale North</td></tr>
<tr><td>Tamale South[a]</td></tr>
</table>"""


def test_rows_expand_merged_cells_and_strip_footnotes():
    rows = bp.table_rows(TABLE, region="Northern")
    assert ("Tamale Metropolitan", "Tamale", "Tamale South", "Northern") in rows
    assert len(rows) == 4


def test_places_list_names_each_way_in():
    places = bp.to_places(bp.table_rows(TABLE, region="Northern"))
    assert {"place": "Goaso", "kind": "capital", "constituency": "Asunafo North", "region": "Northern"} in places
    assert {"place": "Tamale South", "kind": "constituency", "constituency": "Tamale South", "region": "Northern"} in places
    assert sum(p["place"] == "Tamale" for p in places) == 3


def mp(i, seat, start="2025-01-07", end=None):
    return MP(i, i.replace("-", " ").title(), (), "NDC", seat, "Northern", 9, start, end)


MPS = [mp("haruna-iddrisu", "Tamale South"), mp("a", "Tamale North"), mp("old", "Tamale Central", end="2025-09-29"),
       mp("new", "Tamale Central", start="2025-09-30"), mp("g", "Asunafo North"), mp("prev", "Asunafo North", "2021-01-07", "2025-01-06")]
PLACES = bp.to_places(bp.table_rows(TABLE, region="Northern"))


def ids(place, day="2026-01-01"):
    return sorted(m.mp_id for m in fm.find_mp(place, day=day, mps=MPS, places=PLACES))


def test_exact_constituency_any_case():
    assert ids("  tamale south ") == ["haruna-iddrisu"]


def test_capital_town():
    assert ids("Goaso") == ["g"]


def test_town_with_several_seats_returns_all():
    assert ids("Tamale") == ["a", "haruna-iddrisu", "new"]


def test_misspelling():
    assert ids("Tamle South") == ["haruna-iddrisu"]


def test_nonsense_gives_nothing():
    assert ids("Zzyzx") == [] and ids("") == []


def test_by_election_seat_depends_on_date():
    assert ids("Tamale Central", day="2025-03-01") == ["old"]
    assert ids("Tamale Central", day="2026-01-01") == ["new"]


def test_seat_spelled_differently_uses_mp_list_name_and_country_suffix_dropped():
    places = bp.to_places([("Nzema East Municipal", "Tease, Ghana", "Evalue Gwira", "Western")])
    assert {p["constituency"] for p in places} == {"Evalue-Ajomoro-Gwira"}
    assert "Tease" in {p["place"] for p in places}


def test_capital_match_also_includes_seats_named_after_the_town():
    places = bp.to_places([("Obuasi Municipal", "Obuasi", "Obuasi West", "Ashanti"),
                           ("Obuasi East", "Tutuka", "Obuasi East", "Ashanti")])
    mps = [mp("w", "Obuasi West"), mp("e", "Obuasi East")]
    assert sorted(m.mp_id for m in fm.find_mp("Obuasi", day="2026-01-01", mps=mps, places=places)) == ["e", "w"]


def test_old_seat_name_finds_its_successors():
    places = bp.to_places([("Ejisu Municipal", "Ejisu", "Ejisu", "Ashanti"), ("Juaben Municipal", "Juaben", "Juaben", "Ashanti")])
    places += bp.old_name_places([{"old_name": "Ejisu-Juaben", "current": "Ejisu;Juaben"}], places)
    mps = [mp("e", "Ejisu"), mp("j", "Juaben")]
    assert sorted(m.mp_id for m in fm.find_mp("Ejisu Juaben", day="2026-01-01", mps=mps, places=places)) == ["e", "j"]
    assert [m.mp_id for m in fm.find_mp("Ejisu", day="2026-01-01", mps=mps, places=places)] == ["e"]  # today's name wins


def test_a_full_sentence_finds_the_place_at_its_end():
    # #135: a user-study participant typed a sentence, not a place name
    assert ids("I live in Tamale South") == ["haruna-iddrisu"]
    assert ids("my town is Goaso") == ["g"]
    assert ids("I live in Zzyzx") == []
