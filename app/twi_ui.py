"""The page's own words in Twi (#119): labels, buttons, notes, topics and stance tags.

app/twi_ui.csv holds one row per English string (en, tw). The Twi was drafted by Claude Opus 5.5 on 18 Dec 2026 and
is there for a native speaker to correct: edit the tw column, nothing else. A string with no row, or an empty tw, is
shown in English. {name}-style slots must be kept as they are.

Run: not on its own. app/streamlit_app.py builds t = translator(twi) and passes it to app/voice.py.
tests/test_twi_ui.py checks that every t("...") string on the page has a row, with the same slots.
Reads: app/twi_ui.csv. Writes: nothing.
"""

import csv
from functools import cache
from pathlib import Path

FILE = Path(__file__).with_name("twi_ui.csv")


@cache
def table() -> dict[str, str]:
    """The Twi for each English string, from app/twi_ui.csv, read once.

    Returns:
        {english: twi}. A row with an empty tw cell is left out, and a missing file gives {}, so the page shows
        English.
    """
    if not FILE.exists():
        return {}
    twi = {}
    with open(FILE, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["tw"].strip():  # an empty tw cell: the page shows the English
                twi[r["en"]] = r["tw"]
    return twi


def translator(twi: bool):
    """t(text): the Twi for the page's own English words when twi is on, else the text unchanged.

    Args:
        twi: True when the person picked Twi.

    Returns:
        The function t.
    """
    def t(text: str) -> str:
        """One of the page's strings in the page's language."""
        if twi:
            return table().get(text, text)  # a string with no Twi row stays English
        return text

    return t
