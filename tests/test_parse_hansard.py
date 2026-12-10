from common.contracts import MP, read_utterances
from pipeline.data import parse_hansard as ph

MPS = [MP("cassiel-ato-forson", "Cassiel Ato Baah Forson", (), "NDC", "Ajumako", "Central", 9, "2025-01-07", None)]

# The shape pdftotext gives a two-column Daily Report: front matter, page furniture, and headings that wrap.
PAGE = """FOURTH SERIES
CONTENTS
STATEMENTS — [Col. 81]

15th October, 2025
Business of the House

7
1.55 p.m.
The Speaker: Hon Members, we
will now move on.
Minority Leader (Dr Cassiel Ato
Baah Forson): Mr Speaker, as always, I
am grateful.
16th October, 2025
Statements

8
STATEMENTS
I beg to move:
That this House approves the Afenyo-
Markin report.
Mr Speaker, I read: the rule of law.
Some Hon Members: Hear! Hear!
Dr Forson: Thank you.
"""


def test_splits_speeches_and_drops_page_furniture():
    assert ph.speeches(PAGE) == [
        ("The Speaker", "Hon Members, we will now move on."),
        ("Minority Leader (Dr Cassiel Ato Baah Forson)",
         "Mr Speaker, as always, I am grateful. I beg to move: That this House approves the Afenyo-Markin report. "
         "Mr Speaker, I read: the rule of law."),
        ("Some Hon Members", "Hear! Hear!"),
        ("Dr Forson", "Thank you."),
    ]


def test_role_headings_link_by_the_name_in_brackets_but_the_chair_does_not():
    assert ph.who("Minority Leader (Dr Cassiel Ato Baah Forson)") == "Dr Cassiel Ato Baah Forson"
    assert ph.who("Mr First Deputy Speaker (Mr Bernard Ahiafor)") == "Mr First Deputy Speaker (Mr Bernard Ahiafor)"
    assert ph.who("Dr Forson") == "Dr Forson"
    assert ph.who("Minority Leader (Osahen Alexander Kwamena Afenyo-Markin)") == "Osahen Alexander Kwamena Afenyo-Markin"
    assert ph.who("Dr Abdul Kabiru Tiah Mahama (NPP — Walewale)") == "Dr Abdul Kabiru Tiah Mahama (NPP — Walewale)"
    assert ph.who("Minister for the Interior (Alhaji Muntaka) (MP)") == "Alhaji Muntaka"


def test_build_writes_valid_linked_utterances(tmp_path):
    out = tmp_path / "utt.csv"
    n = ph.build({"2025-10-15": PAGE}, out, MPS)
    utts = read_utterances(out, mps=MPS)
    assert n == len(utts) == 4
    assert utts[0].utt_id == "hansard_pdf:2025-10-15:00001" and utts[0].source == "hansard_pdf"
    assert utts[1].source_ref == "2025-10-15.pdf#2"
    assert [(u.mp_id, u.link_method) for u in utts] == [
        (None, "unknown"), ("cassiel-ato-forson", "exact"), (None, "unknown"), ("cassiel-ato-forson", "parliament_list")]
