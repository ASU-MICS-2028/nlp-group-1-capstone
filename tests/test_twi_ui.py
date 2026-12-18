"""Every English string the page shows through t() has a Twi row with the same {slots} (#119)."""

import csv
import re
from pathlib import Path

from app import twi_ui

ROOT = Path(__file__).resolve().parents[1]
CALL = re.compile(r'''\bt\((["'])((?:\\.|(?!\1).)*?)\1\)''')
SLOTS = re.compile(r"\{\w+\}")


def page_strings() -> set[str]:
    src = (ROOT / "app/streamlit_app.py").read_text() + (ROOT / "app/voice.py").read_text()
    found = {m[2].replace('\\"', '"') for m in CALL.finditer(src)}
    with open(ROOT / "common/topics.csv", encoding="utf-8") as f:
        found |= {r["topic"] for r in csv.DictReader(f)}
    service = (ROOT / "app/service.py").read_text() + (ROOT / "pipeline/answer/verify.py").read_text()
    return found | set(re.findall(r'return [\w ,()]*?"([A-Z][^"]{20,})"$', service, re.M))


def test_every_page_string_has_twi():
    missing = sorted(page_strings() - twi_ui.table().keys())
    assert not missing, missing


def test_slots_survive_translation():
    for en, tw in twi_ui.table().items():
        assert sorted(SLOTS.findall(en)) == sorted(SLOTS.findall(tw)), en


def test_english_stays_english():
    assert twi_ui.translator(False)("Search") == "Search"
    assert twi_ui.translator(True)("Search") == "Hwehwɛ"
    assert twi_ui.translator(True)("not in the table") == "not in the table"
