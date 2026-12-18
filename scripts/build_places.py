"""Build common/places.csv (place -> constituency) from Wikipedia (issue #18).

    uv run python scripts/build_places.py

One HTTP request to "List of parliamentary constituencies of Ghana" (CC BY-SA 4.0; attribution in common/README.md).
Each region's table has District, Capital, Constituency; a district with several seats uses merged cells.
"""

import csv
import re
import sys
import urllib.request
from pathlib import Path

from lxml import html as lxml_html

URL = "https://en.wikipedia.org/wiki/List_of_parliamentary_constituencies_of_Ghana"
COLUMNS = ["place", "kind", "constituency", "region"]
# This page and the MP list (common/mps.csv) spell 10 seats differently; use the MP list's name.
SAME_SEAT = {
    "Abokobi-Madina": "Madina", "Akrofuom": "Adansi-Akrofuom", "Ayawaso West": "Ayawaso West Wuogon",
    "Bole": "Bole-Bamboi", "Bortianor-Ngleshie-Amanfrom": "Bortianor-Ngleshie Amanfro", "Evalue-Gwira": "Evalue-Ajomoro-Gwira",
    "Lower Manya": "Lower Manya Krobo", "Nalerigu": "Nalerigu-Gambaga", "Upper Manya": "Upper Manya Krobo", "Weija": "Weija-Gbawe",
}


def _text(cell) -> str:
    return re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", "", cell.text_content())).strip()


def table_rows(table_html, region: str) -> list[tuple[str, str, str, str]]:
    """(district, capital, constituency, region) per seat, with merged (rowspan) cells filled in."""
    table = lxml_html.fromstring(table_html) if isinstance(table_html, str) else table_html
    if table.tag != "table":
        table = next(table.iter("table"))
    out, carry = [], {}  # carry: column -> [text, rows left]
    for tr in table.iter("tr"):
        cells = list(tr.xpath("./th|./td"))
        row = []
        col = 0
        while cells or col in carry:
            if col in carry:  # a cell from a row above still spans this one
                row.append(carry[col][0])
                carry[col][1] -= 1
                if carry[col][1] == 0:
                    del carry[col]
            else:
                c = cells.pop(0)
                text = _text(c)
                span = int(c.get("rowspan", "1") or 1)
                row.append(text)
                if span > 1:
                    carry[col] = [text, span - 1]
            col += 1
        if len(row) >= 3 and row[0] != "District" and row[2]:
            out.append((row[0], row[1], row[2], region))
    return out


def _k(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())


_SAME = {_k(a): b for a, b in SAME_SEAT.items()}


def to_places(rows) -> list[dict]:
    seen = set()
    out = []
    for district, capital, seat, region in rows:
        seat = _SAME.get(_k(seat), seat)
        capital = re.sub(r",\s*Ghana$", "", capital)  # "Tease, Ghana"
        for place, kind in ((seat, "constituency"), (capital, "capital"), (district, "district")):
            if place and (place, seat) not in seen:
                seen.add((place, seat))
                out.append({"place": place, "kind": kind, "constituency": seat, "region": region})
    return out


def old_name_places(old_rows, places) -> list[dict]:
    """Seats renamed or split since 2004 (common/old_constituencies.csv, each row sourced) as extra place names."""
    region = {p["constituency"]: p["region"] for p in places}
    out = []
    for r in old_rows:
        for seat in r["current"].split(";"):  # a split seat lists each of today's seats
            out.append({"place": r["old_name"], "kind": "old_name", "constituency": seat, "region": region.get(seat, "")})
    return out


def main() -> int:
    req = urllib.request.Request(URL, headers={"User-Agent": "nlp-group-1-capstone/0.1"})
    doc = lxml_html.fromstring(urllib.request.urlopen(req, timeout=60).read().decode("utf-8"))
    rows = []
    for t in doc.iter("table"):
        if "wikitable" not in (t.get("class") or "") or "Capital" not in _text(t.xpath(".//tr")[0]):
            continue
        heading = t.xpath("preceding::h2[1]")  # region headings; h3s are sub-sections
        region = re.sub(r"\s*Region\b.*", "", _text(heading[0])) if heading else ""
        rows += table_rows(t, region)
    places = to_places(rows)
    common = Path(__file__).resolve().parents[1] / "common"
    with open(common / "old_constituencies.csv", encoding="utf-8", newline="") as f:
        places += old_name_places(list(csv.DictReader(f)), places)
    out = common / "places.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(places)
    print(f"{len(rows)} seats, {len(places)} places -> common/places.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
