import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_mps as bm  # noqa: E402
from common.contracts import read_mps  # noqa: E402

FIXTURE = (Path(__file__).parent / "fixtures" / "mps_table.html").read_text()


def test_clean_name():
    assert bm.clean_name("Hon. Dr. Francis Kwaku Owusu-Adjapong[a]") == "Francis Kwaku Owusu-Adjapong"
    assert bm.clean_name("Eric Opoku[12]") == "Eric Opoku"


def test_slug():
    assert bm.slug("Francis Kwaku Owusu-Adjapong") == "francis-kwaku-owusu-adjapong"
    s = bm.slug("Ɛfua Ɔsei")
    assert s and s.isascii() and " " not in s


def test_name_variants():
    v = bm.name_variants("Francis Kwaku Owusu-Adjapong")
    assert "Francis Kwaku Owusu-Adjapong" in v
    assert "F. K. Owusu-Adjapong" in v
    assert "Owusu-Adjapong" in v
    assert len(v) == len(set(v))


def test_duplicate_names_get_unique_ids():
    rows = bm.table_to_mps(FIXTURE, parliament=9, start_date="2025-01-07")
    ids = [r["mp_id"] for r in rows if r["name"] == "Kwame Mensah"]
    assert ids == ["kwame-mensah", "kwame-mensah-2"]


def test_table_to_mps_fixture():
    rows = bm.table_to_mps(FIXTURE, parliament=9, start_date="2025-01-07")
    assert len(rows) == 5
    first = rows[0]
    assert set(first) == {"mp_id", "name", "name_variants", "party", "constituency", "region", "parliament", "start_date", "end_date"}
    assert first["name"] == "Francis Kwaku Owusu-Adjapong"
    assert first["constituency"] == "Ketu South" and first["party"] == "NDC" and first["region"] == "Volta"
    assert all(r["parliament"] == 9 for r in rows)
    assert rows[2]["region"] == "Ashanti" and rows[2]["party"] == "NPP"


def test_written_csv_loads(tmp_path):
    rows = bm.table_to_mps(FIXTURE, parliament=9, start_date="2025-01-07")
    path = tmp_path / "mps.csv"
    bm.write_csv(rows, path)
    mps = read_mps(path)
    assert len(mps) == 5 and mps[0].end_date is None and "F. K. Owusu-Adjapong" in mps[0].name_variants


def test_footnotes_stripped_from_every_cell():
    rows = bm.table_to_mps(FIXTURE, parliament=9, start_date="2025-01-07")
    guan = next(r for r in rows if r["name"] == "Fred Kwesi Agbenyo")
    assert guan["constituency"] == "Guan" and guan["party"] == "NPP"


def test_seat_without_mp_is_skipped():
    rows = bm.table_to_mps(FIXTURE, parliament=9, start_date="2025-01-07")
    assert all(r["name"] and r["mp_id"] for r in rows)
    assert "Akwatia" not in [r["constituency"] for r in rows]


def test_clean_name_drops_role_in_brackets():
    assert bm.clean_name("Mahama Ayariga(Majority Leader)") == "Mahama Ayariga"
    assert bm.clean_name("Andrew Asiamah Amoako (Second Deputy Speaker)") == "Andrew Asiamah Amoako"


NUMBERED = """<table class="wikitable">
<tr><th></th><th colspan="6">Ahafo Region - 2 seats[edit]</th></tr>
<tr><th>No.</th><th>Constituency</th><th>Elected MP[3]</th><th>Elected Party</th><th>Majority</th><th>Previous MP</th><th>Previous Party</th></tr>
<tr><td>1</td><td>Asunafo North</td><td>Evans Bobie Opoku</td><td>NPP</td><td>3,394</td><td>Evans Bobie Opoku</td><td>NPP</td></tr>
<tr><td>2</td><td>Asunafo South</td><td>Eric Opoku</td><td>NDC</td><td>1,395</td><td>Eric Opoku</td><td>NDC</td></tr>
</table>"""


def test_table_with_number_column():
    rows = bm.table_to_mps(NUMBERED, parliament=8, start_date="2021-01-07")
    assert [(r["constituency"], r["name"], r["party"], r["region"]) for r in rows] == [
        ("Asunafo North", "Evans Bobie Opoku", "NPP", "Ahafo"),
        ("Asunafo South", "Eric Opoku", "NDC", "Ahafo"),
    ]


def _row(name, seat, party, parl):
    return {"mp_id": bm.slug(name), "name": name, "name_variants": [name], "party": party, "constituency": seat,
            "region": "Ashanti", "parliament": parl, "start_date": "", "end_date": None}


def test_same_person_keeps_id_across_parliaments():
    out = bm.link_people({9: [_row("Kobina Tahir Hammond", "Adansi-Asokwa", "NPP", 9)],
                          4: [_row("Kobina Tahir Hammond", "Adansi Asokwa", "NPP", 4)]})
    assert {r["mp_id"] for r in out} == {"kobina-tahir-hammond"} and len(out) == 2


def test_same_name_other_seat_and_party_is_another_person():
    out = bm.link_people({9: [_row("Kwame Mensah", "Ho Central", "NDC", 9)],
                          5: [_row("Kwame Mensah", "Bekwai", "NPP", 5)]})
    assert {r["parliament"]: r["mp_id"] for r in out} == {9: "kwame-mensah", 5: "kwame-mensah-2"}


def test_same_name_twice_in_one_parliament_gets_two_ids_that_carry_back():
    out = bm.link_people({9: [_row("Kwame Mensah", "Ho Central", "NDC", 9), _row("Kwame Mensah", "Bekwai", "NPP", 9)],
                          8: [_row("Kwame Mensah", "Bekwai", "NPP", 8)]})
    assert [r["mp_id"] for r in out] == ["kwame-mensah", "kwame-mensah-2", "kwame-mensah-2"]


def test_dates_follow_parliament_terms():
    out = bm.link_people({9: [_row("A B", "X", "NDC", 9)], 8: [_row("A B", "X", "NDC", 8)]})
    by = {r["parliament"]: r for r in out}
    assert by[8]["start_date"] == "2021-01-07" and by[8]["end_date"] == "2025-01-06"
    assert by[9]["start_date"] == "2025-01-07" and by[9]["end_date"] is None


def test_by_election_closes_old_row_and_adds_new():
    rows = [_row("Ibrahim Murtala Muhammed", "Tamale Central", "NDC", 9) | {"start_date": "2025-01-07"}]
    out = bm.apply_by_elections(rows, [("Tamale Central", "Alidu Mahama Seidu", "NDC", "2025-09-30")])
    old, new = out
    assert old["end_date"] == "2025-09-29"
    assert (new["name"], new["constituency"], new["region"], new["start_date"], new["end_date"]) == (
        "Alidu Mahama Seidu", "Tamale Central", "Ashanti", "2025-09-30", None)


def test_by_election_for_seat_missing_from_table_needs_region():
    out = bm.apply_by_elections([], [("Akwatia", "Bernard Baidoo", "NDC", "2025-09-02", "Eastern")])
    assert out[0]["region"] == "Eastern" and out[0]["mp_id"] == "bernard-baidoo"


def _named(name, seat, party="NDC"):
    return {"name": name, "name_variants": bm.name_variants(name), "party": party, "constituency": seat, "region": "Northern", "end_date": None}


def test_same_name_words_on_same_seat_are_one_person():
    # Wikipedia lists the 4th Parliament with the surname first ("Iddrisu Haruna"); issue #103
    out = bm.link_people({4: [_named("Iddrisu Haruna", "Tamale South")], 5: [_named("Haruna Iddrisu", "Tamale South")]})
    assert {r["mp_id"] for r in out} == {"haruna-iddrisu"}  # the newest Parliament's word order is the id


def test_same_name_words_on_another_seat_stay_two_people():
    out = bm.link_people({4: [_named("Iddrisu Haruna", "Bolga Central")], 5: [_named("Haruna Iddrisu", "Tamale South")]})
    assert len({r["mp_id"] for r in out}) == 2  # reordered words alone are not enough across seats


def test_older_word_order_still_follows_a_renamed_seat():
    # Jabaah: 8th "John Bennam Jabaah", Zabzugu; 6th "Jabaah John Bennam", Zabzugu; 5th same words, seat then "Zabzugu-Tatale"
    out = bm.link_people({8: [_named("John Bennam Jabaah", "Zabzugu", "NPP")], 6: [_named("Jabaah John Bennam", "Zabzugu(Formerly Zabzugu-Tatale)", "NPP")],
                          5: [_named("Jabaah John Bennam", "Zabzugu-Tatale", "NPP")]})
    assert {r["mp_id"] for r in out} == {"john-bennam-jabaah"}
