"""Build common/mps.csv for the 9th Parliament from Wikipedia (decision 0003).

    uv run python scripts/build_mps.py

One HTTP request. The page is CC BY-SA 4.0; common/README.md carries the attribution.
"""

import csv
import re
import sys
import unicodedata
import urllib.request
from pathlib import Path

from lxml import html as lxml_html

URL = "https://en.wikipedia.org/wiki/List_of_MPs_elected_in_the_2024_Ghanaian_general_election"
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
    table = next(t for t in doc.iter("table") if any(c.text_content().strip() == "Constituency" for c in t.iter("th")))
    rows, seen, region = [], {}, ""
    for tr in table.iter("tr"):
        cells = [re.sub(r"\[[^\]]*\]", "", c.text_content()).strip() for c in tr.xpath("./th|./td")]
        if not cells:
            continue
        first = cells[0]
        heading = re.match(r"(.+?) Region\b", first)
        if heading and len(cells) == 1:
            region = heading.group(1).strip()
            continue
        if first == "Constituency" or len(cells) < 3 or not region:
            continue
        name = clean_name(cells[1])
        if not name:  # a seat the page lists with no MP (e.g. after a by-election); see decision 0003
            continue
        base = slug(name)
        seen[base] = seen.get(base, 0) + 1
        rows.append({
            "mp_id": base if seen[base] == 1 else f"{base}-{seen[base]}",
            "name": name,
            "name_variants": name_variants(name),
            "party": cells[2].strip(),
            "constituency": first.strip(),
            "region": region,
            "parliament": parliament,
            "start_date": start_date,
            "end_date": None,
        })
    return rows


def write_csv(rows: list[dict], path) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({**r, "name_variants": ";".join(r["name_variants"]), "end_date": r["end_date"] or ""})


def main() -> int:
    req = urllib.request.Request(URL, headers={"User-Agent": "nlp-group-1-capstone/0.1"})
    html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8")
    rows = table_to_mps(html, parliament=9, start_date="2025-01-07")
    out = Path(__file__).resolve().parents[1] / "common" / "mps.csv"
    write_csv(rows, out)
    print(f"wrote {len(rows)} MPs to {out.relative_to(out.parents[1])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
