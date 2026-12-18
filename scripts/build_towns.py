"""Build common/towns.csv (town -> constituency) from GeoNames, for places find_mp does not know by name (issue #43).

Run:

    uv run python scripts/build_towns.py

Reads:
    - GeoNames' Ghana dump (GH.zip) and its district list (admin2Codes.txt), downloaded once (CC BY 4.0,
      ~1 MB) into git-ignored data/raw/geonames/ and reused after that;
    - common/places.csv (from scripts/build_places.py) and common/district_splits.csv.
Writes:
    - common/towns.csv (town, constituency, region): today 16,513 rows for 10,973 towns. A town in a
      district with several seats has one row per seat.

Each populated place has a district; the district gives the seats (common/places.csv). GeoNames still files many towns
under the district they were in before the 2012/2018/2019 splits (Legon under "Accra"), so a parent district in
common/district_splits.csv stands for its whole old area: a longer list to pick from, never a wrong one.

Place in the pipeline: app/find_mp.py falls back to this file when a place is not a seat, capital or
district name (eval/results/a-find-mp-gazetteer/).
"""

import csv
import io
import re
import sys
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.find_mp import key, matching_seats  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "geonames"
DUMP = "https://download.geonames.org/export/dump/"
SUFFIXES = {"municipal", "muncipal", "municipality", "district", "metropolitan", "metro", "assembly"}
CLEAR_WIN = 10  # the biggest place of that name must be 10x the next one in another district


def _strip(district: str) -> str:
    """A district name without words like "Municipal" or "District", so both lists spell it the same way."""
    words = []
    for w in key(district).split():
        if w not in SUFFIXES:  # "Tamale Metropolitan" -> "tamale"
            words.append(w)
    return " ".join(words)


def pick_districts(rows) -> dict[str, str]:
    """(name, district, population) rows -> name: district, dropping names that could be in more than one district.

    Many Ghanaian town names are used in several districts. A name is kept when all its places are in one
    district, or when the biggest one has a known population at least CLEAR_WIN (10) times that of the
    biggest one elsewhere, because a user typing that name almost surely means the big town. Otherwise
    the name is dropped: a wrong seat is worse than none.

    Args:
        rows: (town name, district name, population as text, "" when unknown).

    Returns:
        {town name: its district}.
    """
    by_name = defaultdict(list)
    for name, district, pop in rows:
        by_name[name].append((int(pop or 0), district))
    out = {}
    for name, found in by_name.items():
        found.sort(reverse=True)  # the biggest place first
        others = []  # populations of the places with this name in other districts
        for p, d in found:
            if d != found[0][1]:
                others.append(p)
        if not others or (found[0][0] > 0 and found[0][0] >= CLEAR_WIN * max(others)):
            out[name] = found[0][1]
    return out


def district_seats(district: str, places: list[dict], splits: list[dict]) -> set[str]:
    """The seats in a district, including the districts later split off from it.

    Steps:
      1. Seats whose district in common/places.csv has the same name.
      2. If there are none, try the name as a seat or place name, with app/find_mp.py's matching_seats
         (no close spellings, so a typo never picks a seat).
      3. Add the seats of every child district in common/district_splits.csv, so a town GeoNames still
         files under the old district can be in any part of it.

    Args:
        district: the GeoNames district name.
        places: the rows of common/places.csv.
        splits: the rows of common/district_splits.csv (parent, child).

    Returns:
        Seat names as common/places.csv spells them.
    """
    n = _strip(district)
    seats = set()
    for p in places:
        if p["kind"] == "district" and _strip(p["place"]) == n:
            seats.add(p["constituency"])
    if not seats:  # no district of that name: try it as a seat name
        names = {key(p["constituency"]): p["constituency"] for p in places}
        for s in matching_seats(n, places, close=False):
            if s in names:
                seats.add(names[s])
    for s in splits:
        if _strip(s["parent"]) == n and _strip(s["child"]) != n:
            seats |= district_seats(s["child"], places, splits)
    return seats


def town_rows(districts: dict[str, str], places: list[dict], splits: list[dict]) -> list[dict]:
    """One row per (town, seat), for towns that common/places.csv does not already name.

    Args:
        districts: {town: district} from pick_districts.
        places: the rows of common/places.csv.
        splits: the rows of common/district_splits.csv.

    Returns:
        Dicts with town, constituency and region, sorted by town, then seat.
    """
    known = set()  # names find_mp already knows: every place and every seat
    for p in places:
        known.add(key(p["place"]))
        known.add(key(p["constituency"]))
    region = {p["constituency"]: p["region"] for p in places}
    out = []
    for town, district in sorted(districts.items()):
        if key(town) not in known:
            for s in sorted(district_seats(district, places, splits)):
                out.append({"town": town, "constituency": s, "region": region[s]})
    return out


def _fetch(name: str) -> bytes:
    """A GeoNames file's bytes: downloaded on the first run, read from data/raw/geonames/ after that."""
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / name
    if not path.exists():
        path.write_bytes(urllib.request.urlopen(DUMP + name, timeout=60).read())
    return path.read_bytes()


def main() -> int:
    """Read the GeoNames dump, keep populated places ("P") with a known district, and write common/towns.csv.

    In the dump, column 1 is the name, 6 the feature class, 10 and 11 the region and district codes and
    14 the population.
    """
    admin2 = {}
    for line in _fetch("admin2Codes.txt").decode("utf-8").splitlines():
        code, name, *_ = line.split("\t")
        if code.startswith("GH."):
            admin2[code] = name
    gh = zipfile.ZipFile(io.BytesIO(_fetch("GH.zip"))).read("GH.txt").decode("utf-8")
    rows = []
    for line in gh.splitlines():
        f = line.split("\t")
        if f[6] == "P" and f"GH.{f[10]}.{f[11]}" in admin2:  # populated places with a district
            rows.append((re.sub(r"\s+", " ", f[1]).strip(), admin2[f"GH.{f[10]}.{f[11]}"], f[14]))
    with open(ROOT / "common" / "places.csv", encoding="utf-8", newline="") as f:
        places = list(csv.DictReader(f))
    with open(ROOT / "common" / "district_splits.csv", encoding="utf-8", newline="") as f:
        splits = list(csv.DictReader(f))
    towns = town_rows(pick_districts(rows), places, splits)
    with open(ROOT / "common" / "towns.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ["town", "constituency", "region"])
        w.writeheader()
        w.writerows(towns)
    print(f"{len(rows)} populated places -> {len({t['town'] for t in towns})} towns, {len(towns)} rows in common/towns.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
