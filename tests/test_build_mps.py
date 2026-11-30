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
