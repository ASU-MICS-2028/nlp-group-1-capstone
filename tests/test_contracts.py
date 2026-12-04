import pytest

from common.contracts import read_mps, read_topics, read_utterances

UTT_HEAD = "utt_id,sitting_date,source,source_ref,speaker_raw,mp_id,link_method,text\n"
OK1 = 'hansard_pdf:2026-11-18:00001,2026-11-18,hansard_pdf,https://www.parliament.gh/x.pdf#p3,"Mr A. B. Mensah (NDC — Ketu South)",abena-mensah,exact,"Mr Speaker, the road is bad."\n'
OK2 = "hansard_pdf:2026-11-18:00002,2026-11-18,hansard_pdf,https://www.parliament.gh/x.pdf#p4,An Hon. Member,,unknown,Hear! Hear!\n"


def write(tmp_path, text, name="u.csv"):
    p = tmp_path / name
    p.write_text(text)
    return p


def test_read_utterances_ok(tmp_path):
    rows = read_utterances(write(tmp_path, UTT_HEAD + OK1 + OK2))
    assert len(rows) == 2
    assert rows[0].mp_id == "abena-mensah" and rows[0].link_method == "exact"
    assert rows[1].mp_id is None and rows[1].link_method == "unknown"


def test_link_mismatch_raises(tmp_path):
    bad = OK1.replace(",exact,", ",unknown,")
    with pytest.raises(ValueError, match="row 2"):
        read_utterances(write(tmp_path, UTT_HEAD + bad))
    bad = OK2.replace(",,unknown,", ",,exact,")
    with pytest.raises(ValueError, match="row 3"):
        read_utterances(write(tmp_path, UTT_HEAD + OK1 + bad))


def test_bad_enum_raises(tmp_path):
    bad = OK1.replace(",hansard_pdf,https", ",pdf,https")
    with pytest.raises(ValueError, match="source"):
        read_utterances(write(tmp_path, UTT_HEAD + bad))


def test_bad_date_raises(tmp_path):
    bad = OK1.replace(",2026-11-18,hansard_pdf", ",18-11-2026,hansard_pdf")
    with pytest.raises(ValueError, match="sitting_date"):
        read_utterances(write(tmp_path, UTT_HEAD + bad))


def test_missing_column_raises(tmp_path):
    head = UTT_HEAD.replace(",text\n", "\n")
    with pytest.raises(ValueError, match="text"):
        read_utterances(write(tmp_path, head + OK1.rsplit(',"Mr Speaker', 1)[0] + "\n"))


def test_read_mps_variants_and_open_term(tmp_path):
    text = (
        "mp_id,name,name_variants,party,constituency,region,parliament,start_date,end_date\n"
        "a-b,A B,A B;A. B.,NDC,Ketu South,Volta,9,2025-01-07,\n"
    )
    [mp] = read_mps(write(tmp_path, text, "mps.csv"))
    assert mp.name_variants == ("A B", "A. B.")
    assert mp.end_date is None
    assert mp.parliament == 9


def test_read_topics(tmp_path):
    text = "topic,description\nroads and transport,Roads.\nhealth,Hospitals.\n"
    assert read_topics(write(tmp_path, text, "t.csv")) == ["roads and transport", "health"]


MPS = "mp_id,name,name_variants,party,constituency,region,parliament,start_date,end_date\nabena-mensah,Abena Mensah,Abena Mensah,NDC,Ketu South,Volta,9,2025-01-07,\n"


def test_unknown_mp_id_raises_when_mps_given(tmp_path):
    mps = read_mps(write(tmp_path, MPS, "mps.csv"))
    bad = OK1.replace(",abena-mensah,", ",abena-mensa,")
    with pytest.raises(ValueError, match="row 2.*abena-mensa"):
        read_utterances(write(tmp_path, UTT_HEAD + bad), mps=mps)
    assert len(read_utterances(write(tmp_path, UTT_HEAD + OK1 + OK2), mps=mps)) == 2


def test_bad_or_duplicate_utt_id_raises(tmp_path):
    with pytest.raises(ValueError, match="utt_id"):
        read_utterances(write(tmp_path, UTT_HEAD + OK1.replace("hansard_pdf:2026-11-18:00001", "x1", 1)))
    with pytest.raises(ValueError, match="row 3.*duplicate"):
        read_utterances(write(tmp_path, UTT_HEAD + OK1 + OK1))


def test_ragged_row_raises(tmp_path):
    bad = OK2.replace("Hear! Hear!", "Hear, hear, hear")
    with pytest.raises(ValueError, match="row 2.*columns"):
        read_utterances(write(tmp_path, UTT_HEAD + bad))


def test_very_long_speech_loads(tmp_path):
    long_text = "word " * 60_000  # 300,000 characters: some corpus speeches pass csv's default 131,072 limit
    p = write(tmp_path, f"{UTT_HEAD}corpus:2022-03-01:00001,2022-03-01,corpus,x#1,Speaker,,unknown,\"{long_text}\"\n")
    assert len(read_utterances(p)[0].text) == len(long_text.strip())
