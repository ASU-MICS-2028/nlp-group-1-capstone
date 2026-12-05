from common.contracts import MP
from pipeline.data import link_speakers as ls


def mp(mp_id, name, start="2021-01-07", end="2025-01-06", parl=8):
    return MP(mp_id, name, (), "NDC", "X", "Y", parl, start, end)


MPS = [
    mp("haruna-iddrisu", "Haruna Iddrisu"),
    mp("habib-iddrisu", "Habib Iddrisu"),
    mp("anthony-akoto-osei", "Anthony Akoto Osei"),
    mp("inusah-abdulai-bawa-fuseini", "Inusah Abdulai Bawa Fuseini"),
    mp("osei-kyei-mensah-bonsu", "Osei Kyei-Mensah-Bonsu"),
    mp("old-member", "Kofi Old", start="2005-01-07", end="2009-01-06", parl=4),
]
L = ls.Linker(MPS)


def test_tokens_drop_titles_roles_and_split_initials():
    assert ls.speaker_tokens("Alhaji I.A.B. Fuseini") == ["I", "A", "B", "Fuseini"]
    assert ls.speaker_tokens("Mr. Kyei-Mensah-Bonsu (Majority Leader)") == ["Kyei-Mensah-Bonsu"]
    assert ls.speaker_tokens("Dr A. A. Osei") == ["A", "A", "Osei"]


def test_non_member_labels_give_no_tokens():
    for s in ["Speaker", "Mr Speaker", "Other", "Some Hon Members", "Hon Members", "Mr First Deputy Speaker", ""]:
        assert ls.speaker_tokens(s) == [], s


def test_name_matches_initials_and_given_names_in_order():
    assert ls.name_matches(["A", "A", "Osei"], "Anthony Akoto Osei")
    assert ls.name_matches(["Anthony", "Osei"], "Anthony Akoto Osei")
    assert ls.name_matches(["Osei"], "Anthony Akoto Osei")
    assert not ls.name_matches(["K", "Osei"], "Anthony Akoto Osei")
    assert not ls.name_matches(["Akoto", "Anthony", "Osei"], "Anthony Akoto Osei")  # wrong order
    assert ls.name_matches(["Kyei-Mensah-Bonsu"], "Osei Kyei-Mensah-Bonsu")
    assert ls.name_matches(["kyei", "mensah", "bonsu"], "Osei Kyei-Mensah-Bonsu") is False  # surname is one word


def test_full_name_is_exact_partial_is_parliament_list():
    got = L.link_sitting("2022-03-01", ["Mr Haruna Iddrisu", "Dr A. A. Osei", "Alhaji I.A.B. Fuseini"])
    assert got == [("haruna-iddrisu", "exact"), ("anthony-akoto-osei", "parliament_list"),
                   ("inusah-abdulai-bawa-fuseini", "parliament_list")]


def test_shared_surname_resolved_by_same_sitting_else_unknown():
    assert L.link_sitting("2022-03-01", ["Mr Iddrisu"]) == [(None, "unknown")]
    got = L.link_sitting("2022-03-01", ["Mr Iddrisu", "Mr H. Iddrisu"])  # "H." also fits both: still unknown
    assert got == [(None, "unknown"), (None, "unknown")]
    got = L.link_sitting("2022-03-01", ["Mr Iddrisu", "Mr Haruna Iddrisu"])  # fuller name later the same day
    assert got == [("haruna-iddrisu", "same_day"), ("haruna-iddrisu", "exact")]


def test_both_namesakes_named_the_same_day_stays_unknown():
    got = L.link_sitting("2022-03-01", ["Mr Iddrisu", "Mr Haruna Iddrisu", "Mr Habib Iddrisu"])
    assert got[0] == (None, "unknown")


def test_only_mps_sitting_on_that_date():
    assert L.link_sitting("2022-03-01", ["Mr Old"]) == [(None, "unknown")]
    assert L.link_sitting("2006-03-01", ["Mr Old"]) == [("old-member", "parliament_list")]


def test_minister_who_is_not_an_mp_and_presiding_speaker_are_unknown():
    assert L.link_sitting("2022-03-01", ["Mr Ofori-Atta", "Speaker"]) == [(None, "unknown"), (None, "unknown")]


def test_hyphenated_surname_matches_spaced_or_spaced_hyphen_forms():
    assert ls.name_matches(["Kyei-Mensah-Bonsu"], "Osei Kyei Mensah Bonsu")
    assert ls.name_matches(["Osei", "Kyei-Mensah-Bonsu"], "Osei Kyei Mensah Bonsu")
    assert ls.name_matches(["Anyimadu-Antwi"], "Kwame Anyimadu - Antwi")
    assert ls.name_matches(["Mensah-Bonsu"], "Osei Kyei Mensah Bonsu")  # the last two words joined also fit


def test_surname_first_on_wikipedia_is_a_fallback_only():
    mps = [mp("muntaka", "Muntaka Mohammed Mubarak"), mp("someone-muntaka", "Ali Muntaka", start="2005-01-07", end="2009-01-06", parl=4)]
    link = ls.Linker(mps)
    assert link.link_sitting("2022-03-01", ["Alhaji Muntaka"]) == [("muntaka", "parliament_list")]
    assert link.link_sitting("2006-03-01", ["Alhaji Muntaka"]) == [("someone-muntaka", "parliament_list")]
    both = ls.Linker(mps[:1] + [mp("ali-muntaka", "Ali Muntaka")])  # a last-name match wins over a first-word one
    assert both.link_sitting("2022-03-01", ["Alhaji Muntaka"]) == [("ali-muntaka", "parliament_list")]


def test_fallback_gives_up_when_the_word_is_someone_elses_middle_name():
    link = ls.Linker([mp("george-andah", "George Nenyi Kojo Andah"), mp("sam-george", "Samuel George Nartey")])
    assert link.link_sitting("2022-03-01", ["Mr George"]) == [(None, "unknown")]
