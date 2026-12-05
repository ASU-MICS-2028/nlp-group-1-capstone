import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_towns as bt  # noqa: E402
from app import find_mp as fm  # noqa: E402

PLACES = [
    {"place": "Accra", "kind": "capital", "constituency": "Odododiodio", "region": "Greater Accra"},
    {"place": "Korle Klottey Municipal", "kind": "district", "constituency": "Korle Klottey", "region": "Greater Accra"},
    {"place": "Ga East Municipal", "kind": "district", "constituency": "Dome-Kwabenya", "region": "Greater Accra"},
    {"place": "Dome-Kwabenya", "kind": "constituency", "constituency": "Dome-Kwabenya", "region": "Greater Accra"},
    {"place": "Odododiodio", "kind": "constituency", "constituency": "Odododiodio", "region": "Greater Accra"},
    {"place": "Korle Klottey", "kind": "constituency", "constituency": "Korle Klottey", "region": "Greater Accra"},
]
SPLITS = [{"parent": "Accra Metropolitan", "child": "Korle Klottey Municipal"}]


def test_a_name_in_several_districts_needs_one_clear_winner():
    rows = [("Bantama", "Kumasi", 0), ("Bantama", "Sene", 0), ("Wa", "Wa", 78107), ("Wa", "North Dayi", 0),
            ("Haatso", "Ga East", 0)]
    assert bt.pick_districts(rows) == {"Wa": "Wa", "Haatso": "Ga East"}


def test_district_suffixes_do_not_matter():
    assert bt.district_seats("Ga East", PLACES, []) == {"Dome-Kwabenya"}
    assert bt.district_seats("Ayawaso Central Muncipal", PLACES, []) == set()  # unknown district: no answer


def test_a_split_parent_gives_the_whole_old_area():
    # GeoNames still files Adabraka under "Accra"; since 2018 part of it is Korle Klottey
    assert bt.district_seats("Accra", PLACES, SPLITS) == {"Odododiodio", "Korle Klottey"}


def test_towns_rows_skip_names_already_in_places():
    towns = bt.town_rows({"Haatso": "Ga East", "Accra": "Accra"}, PLACES, [])
    assert towns == [{"town": "Haatso", "constituency": "Dome-Kwabenya", "region": "Greater Accra"}]


TOWNS = [{"town": "Haatso", "constituency": "Dome-Kwabenya", "region": "Greater Accra"}]


def test_find_mp_falls_back_to_towns():
    assert fm.matching_seats("haatso", PLACES, TOWNS) == {"dome kwabenya"}


def test_towns_are_not_used_for_close_spelling():
    assert fm.matching_seats("Haatsu", PLACES, TOWNS) == set()
