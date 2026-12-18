"""find_mp(place) -> list[MP]: the MPs sitting today for a constituency, district or town name (decision 0003).

Tries, in order, stopping at the first that matches: the exact constituency, a district, its capital or an old seat name
or a word inside constituency names ("Tamale" -> three seats), then a town from GeoNames (common/towns.csv), then a close spelling. Several MPs can come
back; the app lets the person choose rather than guessing.

Run: not on its own. The page calls find_mp(place) (app/streamlit_app.py), and scripts/build_towns.py imports key and
matching_seats to file each GeoNames town under its seats.

Reads (once, then kept in memory):
    - common/places.csv: 756 rows of place -> constituency from Wikipedia (276 constituencies, 182 districts,
      213 district capitals, 85 old seat names), built by scripts/build_places.py;
    - common/towns.csv: 16,513 rows of GeoNames town -> constituency, built by scripts/build_towns.py (issue #43);
    - common/mps.csv: one row per MP per Parliament (1,563 rows).
Writes: nothing.

Place in the pipeline: the first step on the page. The person types where they live; the MPs this returns go to
Service.seat_mps and the speech search. When #43 added the towns, the right seat was in the list for 81.2% of 48
sourced places (eval/results/a-find-mp-gazetteer/run.md).
"""

import csv
import difflib
import re
from datetime import date
from functools import cache
from pathlib import Path

from common.contracts import MP, read_mps

ROOT = Path(__file__).resolve().parents[1]


def key(text: str) -> str:
    """A place name as a key for comparing: lowercase, bracketed notes dropped, only letters, digits and single spaces.

    "Ayawaso West-Wuogon" -> "ayawaso west wuogon"; "Tamale (Central)" -> "tamale".

    Args:
        text: any place, constituency or town name.

    Returns:
        The key ("" if nothing is left).
    """
    text = re.sub(r"\(.*?\)", " ", text.lower())  # drop notes in brackets, e.g. "(new seat)"
    text = re.sub(r"[^a-z0-9]+", " ", text)  # anything that is not a letter or digit becomes a space
    return " ".join(text.split())


@cache
def _default_mps():
    """common/mps.csv, read once and kept for the life of the app."""
    return read_mps(ROOT / "common" / "mps.csv")


@cache
def _default_towns():
    """common/towns.csv as a list of row dicts (town, constituency, region), read once."""
    with open(ROOT / "common" / "towns.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


@cache
def _default_places():
    """common/places.csv as a list of row dicts (place, kind, constituency, region), read once."""
    with open(ROOT / "common" / "places.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def matching_seats(place: str, places: list[dict], towns: list[dict] = (), close: bool = True) -> set[str]:
    """The seats a place name points to, from the first step that finds any.

    Steps (stop at the first that gives a seat):
      1. The name is a constituency.
      2. The name is a district, a district capital or an old seat name, together with every seat whose name contains
         all its words ("Tamale" -> Tamale Central, North and South). Both at once, because "Obuasi" is the capital
         of one seat and part of the name of two.
      3. The name is a GeoNames town ("Haatso").
      4. If close is on: up to 3 place names spelt almost the same (difflib ratio 0.85 or more). Towns are left out
         of this step on purpose: with 16k village names, a typo would too often land on some village and give a
         wrong MP.

    Args:
        place: what the person typed.
        places: rows of common/places.csv.
        towns: rows of common/towns.csv; empty to skip step 3.
        close: False to skip step 4 (find_mp turns it off for parts of a sentence, and scripts/build_towns.py too).

    Returns:
        A set of seat keys (see key()); empty when nothing matched or the name is empty.
    """
    q = key(place)
    if not q:
        return set()

    def seats_of(kinds: set[str]) -> set[str]:  # seats with a place of one of these kinds named exactly q
        out = set()
        for p in places:
            if p["kind"] in kinds and key(p["place"]) == q:
                out.add(key(p["constituency"]))
        return out

    words = set(q.split())
    named = set()  # seats whose name contains every word of q ("Tamale" -> Tamale Central, North, South)
    for p in places:
        if words <= set(key(p["constituency"]).split()):
            named.add(key(p["constituency"]))
    seats = seats_of({"constituency"})
    if not seats:  # "Obuasi": capital of one seat, name of two
        seats = seats_of({"capital", "district", "old_name"}) | named
    if not seats:  # a town GeoNames knows ("Haatso"); never for close spelling: 16k village names would turn typos into wrong MPs
        for t in towns:
            if key(t["town"]) == q:
                seats.add(key(t["constituency"]))
    if not seats and close:
        names = set()
        for p in places:
            names.add(key(p["place"]))
        near = set(difflib.get_close_matches(q, names, n=3, cutoff=0.85))  # up to 3 names spelt almost like q
        for p in places:
            if key(p["place"]) in near:
                seats.add(key(p["constituency"]))
    return seats


def find_mp(place: str, day: str | None = None, mps: list[MP] | None = None, places: list[dict] | None = None,
            towns: list[dict] | None = None) -> list[MP]:
    """The MPs sitting on a given day for the seats a place name points to.

    Steps:
      1. matching_seats on the whole text, close spelling included.
      2. If nothing matched, try the last 3, then 2, then 1 words, exact names only, so "I live in Tema" finds Tema.
         Close spelling is off here so that a stray word cannot match some place by accident.
      3. Keep the MPs of those seats whose term covers the day (an empty end_date means still sitting).

    Args:
        place: what the person typed: a constituency, district, town or a short sentence.
        day: an ISO date; today if None.
        mps: the MP rows; common/mps.csv if None (tests pass small tables).
        places: the place rows; common/places.csv if None.
        towns: the town rows; common/towns.csv if None and places is None too.

    Returns:
        The MPs, in common/mps.csv order. More than one when the name covers several seats (the page then asks the
        person to choose); empty when nothing matched.
    """
    day = day or date.today().isoformat()
    if places is None:
        places = _default_places()
        if towns is None:
            towns = _default_towns()
    seats = matching_seats(place, places, towns or ())
    words = key(place).split()
    for n in range(min(len(words) - 1, 3), 0, -1):  # "I live in Tema": try the last 3, 2, 1 words, exact names only
        if seats:
            break
        seats = matching_seats(" ".join(words[-n:]), places, towns or (), close=False)
    if mps is None:
        mps = _default_mps()
    sitting = []  # MPs for those seats on that day; a sitting MP has no end_date yet
    for m in mps:
        if key(m.constituency) in seats and m.start_date <= day <= (m.end_date or "9999"):
            sitting.append(m)
    return sitting
