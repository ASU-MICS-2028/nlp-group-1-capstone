import csv

from common.contracts import MP, read_utterances
from pipeline.data import build_corpus as bc

MPS = [MP("haruna-iddrisu", "Haruna Iddrisu", (), "NDC", "Tamale South", "Northern", 8, "2021-01-07", "2025-01-06")]


def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ID", "date", "speaker", "text"])
        w.writerows(rows)


def test_builds_valid_utterances_and_skips_other_countries_and_empty_text(tmp_path):
    src, out = tmp_path / "africa.csv", tmp_path / "utt.csv"
    write(src, [
        ["GhanaParliament_01-03-2022", "01-03-2022", "Speaker", "Order! Order!"],
        ["SouthAfrica_x", "01-03-2022", "Mr Smith", "not Ghana"],
        ["GhanaParliament_01-03-2022", "01-03-2022", "Mr Iddrisu", "Mr Speaker, roads, text with, commas"],
        ["GhanaParliament_01-03-2022", "01-03-2022", "Mr Haruna Iddrisu", "Roads again"],
        ["GhanaParliament_01-03-2022", "01-03-2022", "Mr Haruna Iddrisu", ""],
        ["GhanaParliament_02-03-2022", "02-03-2022", "Mr Nobody", "Hello"],
    ])
    n = bc.build(src, out, MPS)
    utts = read_utterances(out, mps=MPS)
    assert n == len(utts) == 4
    assert [u.utt_id for u in utts] == ["corpus:2022-03-01:00001", "corpus:2022-03-01:00002", "corpus:2022-03-01:00003", "corpus:2022-03-02:00001"]
    assert [(u.mp_id, u.link_method) for u in utts] == [
        (None, "unknown"), ("haruna-iddrisu", "parliament_list"), ("haruna-iddrisu", "exact"), (None, "unknown")]
    assert utts[1].source == "corpus" and utts[1].source_ref == "GhanaParliament_01-03-2022#2"
    assert utts[1].text == "Mr Speaker, roads, text with, commas" and utts[1].speaker_raw == "Mr Iddrisu"
