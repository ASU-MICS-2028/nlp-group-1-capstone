import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


gender = _load("fairness_gender", "eval/results/f-fairness/gender.py")
zsa = _load("fairness_zero_speech", "eval/results/f-fairness/zero_speech_audit.py")


def test_elected_parses_single_line_multiline_footnote_and_extra_text(monkeypatch):
    sample_wikitext = """{| class="wikitable"
|-
| 1
| [[Asunafo North (Ghana parliament constituency)|Asunafo North]] || [[Evans Bobie Opoku]]
|-
| [[Afigya Kwabre North (Ghana parliament constituency)|Afigya Kwabre North]]
| [[Collins Adomako-Mensah]]
|-
| [[Fomena (Ghana parliament constituency)|Fomena]] (Adansi North) || [[Andrew Asiamah Amoako]]
|-
| [[Kumawu (Ghana parliament constituency)|Kumawu]] || {{efn|name=fn6}}[[Philip Basoah]]<ref>died</ref> || NPP
|-
| [[Assin South (Ghana parliament constituency)|Assin South]] || |[[John Ntim Fordjour]] || NPP
|}"""
    monkeypatch.setattr(gender, "wikitext", lambda _title: sample_wikitext)
    got = gender.elected("dummy")
    assert got[gender.key("Asunafo North")] == "Evans Bobie Opoku"
    assert got[gender.key("Afigya Kwabre North")] == "Collins Adomako-Mensah"
    assert got[gender.key("Fomena (Adansi North)")] == "Andrew Asiamah Amoako"
    assert got[gender.key("Kumawu")] == "Philip Basoah"
    assert got[gender.key("Assin South")] == "John Ntim Fordjour"


def test_edit_distance_le_1_handles_spelling_variants():
    assert zsa.edit_distance_le_1("akanvariva", "akanvariba")
    assert zsa.edit_distance_le_1("dapilaah", "dapilah")
    assert zsa.edit_distance_le_1("tobin", "tobbin")
    assert zsa.edit_distance_le_1("chiwetey", "chiwitey")
    assert not zsa.edit_distance_le_1("mensah", "mahama")


def test_zero_speech_matcher_classifies_married_spelling_and_word_order():
    rows = [
        {"mp_id": "ursula", "name": "Ursula G Owusu", "parliament": "8", "constituency": "Ablekuma West"},
        {"mp_id": "comfort", "name": "Comfort Doyoe Cudjoe-Ghansah", "parliament": "9", "constituency": "Ada"},
        {"mp_id": "lydia", "name": "Akanvariva Lydia Lamisi", "parliament": "8", "constituency": "Tempane"},
        {"mp_id": "sam", "name": "Samuel George Nartey", "parliament": "9", "constituency": "Ningo-Prampram"},
        {"mp_id": "joycelyn", "name": "Joycelyn Tetteh", "parliament": "9", "constituency": "North Dayi"},
    ]
    unique = zsa.build_unique_tokens(rows)
    assert zsa.match_speaker_to_zero_mp("Mrs Ursula Owusu-Ekuful", rows[0], unique) == "married_or_hyphen_surname"
    assert zsa.match_speaker_to_zero_mp("Ms Comfort Doyoe Cudjoe", rows[1], unique) == "married_or_hyphen_surname"
    assert zsa.match_speaker_to_zero_mp("Ms Lydia Lamisi Akanvariba", rows[2], unique) == "spelling_difference"
    assert zsa.match_speaker_to_zero_mp("Mr Samuel Nartey George", rows[3], unique) == "word_order_or_extra_name"
    assert zsa.match_speaker_to_zero_mp("Mrs Joycelyn Quashie (NDC — North Dayi)", rows[4], unique) == "married_or_hyphen_surname"
    assert zsa.match_speaker_to_zero_mp("Dr Abdul Kabiru Tiah Mahama", rows[3], unique) is None


def test_shares_name_word_blocks_by_election_predecessor():
    assert not gender.shares_name_word("Alidu Mahama Seidu", "Ibrahim Murtala Muhammed")
    assert not gender.shares_name_word("Baba Jamal", "Naser Toure Mahama")
    assert gender.shares_name_word("Helen Adjoa Ntoso", "Helen Ntoso")
    assert gender.shares_name_word("Eric Opoku", "Eric Opoku (politician)")


def test_middle_name_near_match_does_not_steal_another_mp():
    rows = [{"mp_id": "ididi", "name": "Alhassan Abdallah Ididi", "parliament": "8", "constituency": "Salaga North"}]
    unique = zsa.build_unique_tokens(rows)
    assert zsa.match_speaker_to_zero_mp("Mr Samuel Abdullah Jinapor)(MP", rows[0], unique) is None
    assert zsa.match_speaker_to_zero_mp("Mr Alhassan Abdallah Iddi", rows[0], unique) == "spelling_difference"
