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
    return " ".join(re.sub(r"[^a-z0-9]+", " ", re.sub(r"\(.*?\)", " ", text.lower())).split())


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
    by = lambda kinds: {key(p["constituency"]) for p in places if p["kind"] in kinds and key(p["place"]) == q}
    words = set(q.split())
    named = {key(p["constituency"]) for p in places if words <= set(key(p["constituency"]).split())}
    seats = by({"constituency"}) or (by({"capital", "district", "old_name"}) | named)  # "Obuasi": capital of one seat, name of two
    if not seats:  # a town GeoNames knows ("Haatso"); never for close spelling: 16k village names would turn typos into wrong MPs
        seats = {key(t["constituency"]) for t in towns if key(t["town"]) == q}
    if not seats and close:
        names = {key(p["place"]) for p in places}
        close = set(difflib.get_close_matches(q, names, n=3, cutoff=0.85))
        seats = {key(p["constituency"]) for p in places if key(p["place"]) in close}
    return seats


def find_mp(place: str, day: str | None = None, mps: list[MP] | None = None, places: list[dict] | None = None,
            towns: list[dict] | None = None) -> list[MP]:
    day = day or date.today().isoformat()
    if places is None:
        places, towns = _default_places(), _default_towns() if towns is None else towns
    seats = matching_seats(place, places, towns or ())
    words = key(place).split()
    for n in range(min(len(words) - 1, 3), 0, -1):  # "I live in Tema": try the last 3, 2, 1 words, exact names only
        seats = seats or matching_seats(" ".join(words[-n:]), places, towns or (), close=False)
    mps = _default_mps() if mps is None else mps
    return [m for m in mps if key(m.constituency) in seats and m.start_date <= day <= (m.end_date or "9999")]
