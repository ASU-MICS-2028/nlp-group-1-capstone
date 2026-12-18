"""Build common/mps.csv for the 4th to 9th Parliaments (2005 onward) from Wikipedia (decision 0003).

    uv run python scripts/build_mps.py

Six HTTP requests, one page per election. The pages are CC BY-SA 4.0; common/README.md carries the attribution.
One row per MP per Parliament; one mp_id per person across Parliaments.
"""

import csv
import re
from datetime import date, timedelta
import sys
import time
import unicodedata
import urllib.request
from pathlib import Path

from lxml import html as lxml_html

URL = "https://en.wikipedia.org/wiki/List_of_MPs_elected_in_the_{}"
PAGES = {  # Parliament -> the election that filled it
    4: "2004_Ghanaian_parliamentary_election", 5: "2008_Ghanaian_parliamentary_election",
    6: "2012_Ghanaian_parliamentary_election", 7: "2016_Ghanaian_parliamentary_election",
    8: "2020_Ghanaian_general_election", 9: "2024_Ghanaian_general_election",
}
TERMS = {4: "2005-01-07", 5: "2009-01-07", 6: "2013-01-07", 7: "2017-01-07", 8: "2021-01-07", 9: "2025-01-07"}  # first sitting
# 9th Parliament by-elections, from the 2024 page's "By-elections" section: (seat, winner, party, date[, region if the seat is not in the table])
# ponytail: by-elections in the 4th-8th Parliaments are not listed; add them here if speaker linking needs them.
BY_ELECTIONS = [
    ("Akwatia", "Bernard Baidoo", "NDC", "2025-09-02", "Eastern"),  # Ernest Kumi won in 2024 but was never sworn in
    ("Tamale Central", "Alidu Mahama Seidu", "NDC", "2025-09-30"),
    ("Ayawaso East", "Baba Jamal", "NDC", "2026-03-03"),
]
COLUMNS = ["mp_id", "name", "name_variants", "party", "constituency", "region", "parliament", "start_date", "end_date"]
TITLES = {"hon", "dr", "prof", "mr", "mrs", "ms", "rev", "alhaji", "hajia", "nana", "ing", "esq"}
GHANAIAN_LETTERS = str.maketrans({"Ɛ": "E", "ɛ": "e", "Ɔ": "O", "ɔ": "o", "Ŋ": "Ng", "ŋ": "ng"})


def clean_name(name: str) -> str:
    name = re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", str(name))  # footnote marks like [a], and roles like (Majority Leader)
    words = [w for w in name.split() if w.lower().rstrip(".,") not in TITLES]
    return " ".join(words).strip(" ,")


def slug(name: str) -> str:
    ascii_name = unicodedata.normalize("NFKD", name.translate(GHANAIAN_LETTERS)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")


def name_variants(name: str) -> list[str]:
    """Forms the Hansard uses for one MP: full name, initials + surname, first name + surname, surname."""
    parts = name.split()
    if len(parts) < 2:
        return [name]
    *given, surname = parts
    forms = [name, " ".join(f"{g[0]}." for g in given) + f" {surname}", f"{given[0]} {surname}", surname]
    return list(dict.fromkeys(forms))  # unique, order kept


def table_to_mps(html: str, parliament: int, start_date: str) -> list[dict]:
    """Read the page's MP table: region heading rows, header rows, then one row per seat."""
    doc = lxml_html.fromstring(html)
    table = None
    for t in doc.iter("table"):  # the MP table is the first one with a "Constituency" header cell
        headers = [c.text_content().strip() for c in t.iter("th")]
        if "Constituency" in headers:
            table = t
            break
    rows, seen, region, col = [], {}, "", 0
    for tr in table.iter("tr"):
        cells = [re.sub(r"\[[^\]]*\]", "", c.text_content()).strip() for c in tr.xpath("./th|./td")]
        filled = [c for c in cells if c]
        if not filled:
            continue
        heading = re.match(r"(.+?) Region\b", filled[0])
        if heading and len(filled) == 1:
            region = heading.group(1).strip()
            continue
        if "Constituency" in cells:  # header row; the 2020 page has an extra "No." column first
            col = cells.index("Constituency")
            continue
        if len(cells) < col + 3 or not region:
            continue
        seat, name, party = cells[col], clean_name(cells[col + 1]), cells[col + 2]
        if not name:  # a seat the page lists with no MP (e.g. after a by-election); see decision 0003
            continue
        base = slug(name)
        seen[base] = seen.get(base, 0) + 1
        rows.append({
            "mp_id": base if seen[base] == 1 else f"{base}-{seen[base]}",
            "name": name,
            "name_variants": name_variants(name),
            "party": party.strip(),
            "constituency": seat.strip(),
            "region": region,
            "parliament": parliament,
            "start_date": start_date,
            "end_date": None,
        })
    return rows


def seat_key(seat: str) -> str:
    """'Adansi-Akrofuom(formerly Akrofuom)' and 'Adansi Akrofuom' give the same key."""
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\(.*", "", seat).lower())


def _day_before(iso: str) -> str:
    return (date.fromisoformat(iso) - timedelta(days=1)).isoformat()


def link_people(by_parliament: dict[int, list[dict]]) -> list[dict]:
    """Give each person one mp_id across Parliaments, newest Parliament first so today's ids stay put.

    Same name words (in any order) and same seat: the same person; the 4th Parliament page often puts the
    surname first (issue #103). Same slug, other seat, same party, only one candidate:
    the same person (moved seat). Anything else: a new person with a -2, -3 suffix. A wrong MP is worse
    than two ids for one person (decision 0003).
    ponytail: exact slugs only, so a name spelled differently on two pages becomes two ids.
    """
    people, out = [], []
    for parl in sorted(by_parliament, reverse=True):
        used = set()
        for r in by_parliament[parl]:
            s, seat = slug(r["name"]), seat_key(r["constituency"])
            words = sorted(s.split("-"))
            # 1. the same name words on the same seat
            match = None
            for p in people:
                if p["words"] == words and seat in p["seats"] and p["id"] not in used:
                    match = p
                    break
            # 2. the same slug (any name form seen for that person) and the same party, if only one person fits
            if match is None:
                same_party = []
                for p in people:
                    if s in p["slugs"] and p["id"] not in used and p["party"] == r["party"]:
                        same_party.append(p)
                if len(same_party) == 1:
                    match = same_party[0]
            # 3. a new person; the second one with this slug gets "-2", the third "-3"
            if match is None:
                n = 0
                for p in people:
                    if p["slug"] == s:
                        n += 1
                new_id = s if n == 0 else f"{s}-{n + 1}"
                match = {"id": new_id, "slug": s, "slugs": set(), "words": words, "seats": set(), "party": r["party"]}
                people.append(match)
            match["seats"].add(seat)
            match["slugs"].add(s)
            used.add(match["id"])
            nxt = TERMS.get(parl + 1)
            row = dict(r)
            row["mp_id"] = match["id"]
            row["start_date"] = TERMS[parl]
            row["end_date"] = _day_before(nxt) if nxt else None  # the newest Parliament is still sitting
            out.append(row)
    return out


def apply_by_elections(rows: list[dict], by_elections) -> list[dict]:
    """Close the sitting MP's row the day before each by-election and add the winner's row."""
    ids = {r["mp_id"] for r in rows}
    rows = [dict(r) for r in rows]  # copies, so the caller's rows are not changed
    for b in by_elections:
        seat, name, party, day = b[:4]
        # the MP sitting on that seat when the by-election came
        old = None
        for r in rows:
            if seat_key(r["constituency"]) == seat_key(seat) and r["end_date"] is None:
                old = r
                break
        if old:
            old["end_date"] = _day_before(day)
        # the winner's id: the slug, or slug-2, slug-3 if it is taken
        base = slug(name)
        mp_id, n = base, 1
        while mp_id in ids:
            n += 1
            mp_id = f"{base}-{n}"
        ids.add(mp_id)
        if old:
            constituency, region, parliament = old["constituency"], old["region"], old["parliament"]
        else:  # a seat missing from the table: the by-election entry gives its region
            constituency, region, parliament = seat, b[4], max(TERMS)
        rows.append({
            "mp_id": mp_id, "name": name, "name_variants": name_variants(name), "party": party,
            "constituency": constituency, "region": region,
            "parliament": parliament, "start_date": day, "end_date": None,
        })
    return rows


def write_csv(rows: list[dict], path) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        for r in rows:
            row = dict(r)
            row["name_variants"] = ";".join(r["name_variants"])
            row["end_date"] = r["end_date"] or ""  # a sitting MP has no end date
            w.writerow(row)


def main() -> int:
    by_parliament = {}
    for parl, page in PAGES.items():
        req = urllib.request.Request(URL.format(page), headers={"User-Agent": "nlp-group-1-capstone/0.1"})
        html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8")
        by_parliament[parl] = table_to_mps(html, parliament=parl, start_date=TERMS[parl])
        print(f"Parliament {parl}: {len(by_parliament[parl])} seats")
        time.sleep(1)  # be polite to Wikipedia
    rows = apply_by_elections(link_people(by_parliament), BY_ELECTIONS)
    out = Path(__file__).resolve().parents[1] / "common" / "mps.csv"
    write_csv(rows, out)
    print(f"wrote {len(rows)} rows ({len({r['mp_id'] for r in rows})} people) to {out.relative_to(out.parents[1])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
