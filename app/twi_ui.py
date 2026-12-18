"""The page's own words in Twi (#119): labels, buttons, notes, topics and stance tags.

app/twi_ui.csv holds one row per English string (en, tw). The Twi was drafted by Claude Opus 5.5 on 18 Dec 2026 and
is there for a native speaker to correct: edit the tw column, nothing else. A string with no row, or an empty tw, is
shown in English. {name}-style slots must be kept as they are.
"""

import csv
from functools import cache
from pathlib import Path

FILE = Path(__file__).with_name("twi_ui.csv")


@cache
def table() -> dict[str, str]:
    if not FILE.exists():
        return {}
    twi = {}
    with open(FILE, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["tw"].strip():  # an empty tw cell: the page shows the English
                twi[r["en"]] = r["tw"]
    return twi


def translator(twi: bool):
    """t(text): the Twi for the page's own English words when twi is on, else the text unchanged."""
    def t(text: str) -> str:
        if twi:
            return table().get(text, text)  # a string with no Twi row stays English
        return text

    return t
