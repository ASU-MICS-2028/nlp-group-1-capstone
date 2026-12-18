"""find_mp(place) -> list[MP]: the MPs sitting today for a constituency, district or town name (decision 0003).

Tries, in order, stopping at the first that matches: the exact constituency, a district, its capital or an old seat name
or a word inside constituency names ("Tamale" -> three seats), then a town from GeoNames (common/towns.csv), then a close spelling. Several MPs can come
back; the app lets the person choose rather than guessing.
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
    text = re.sub(r"\(.*?\)", " ", text.lower())  # drop notes in brackets, e.g. "(new seat)"
    text = re.sub(r"[^a-z0-9]+", " ", text)  # anything that is not a letter or digit becomes a space
    return " ".join(text.split())


@cache
def _default_mps():
    return read_mps(ROOT / "common" / "mps.csv")


@cache
def _default_towns():
    with open(ROOT / "common" / "towns.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


@cache
def _default_places():
    with open(ROOT / "common" / "places.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def matching_seats(place: str, places: list[dict], towns: list[dict] = (), close: bool = True) -> set[str]:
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
