"""Regenerate every folder index (README.md) from the files' frontmatter.

    python3 scripts/build_indexes.py           # rewrite the indexes
    python3 scripts/build_indexes.py --check   # exit 1 if any index is stale (hook and CI)

Everything above the `<!-- index -->` line in a README is kept; everything below is replaced.
Nobody edits below that line by hand. Parallel PRs merge the indexes with git's union driver
(.gitattributes); if rows come out in the wrong order, --check fails, and a rebuild fixes it.
"""

import argparse
import re
import sys
from pathlib import Path

MARKER = "<!-- index -->"
NOTE = ("title", "ai-use")  # every note, learning, decision and change says how AI was used
# folder, which files, extra columns after the linked title, required frontmatter
FOLDERS = [
    ("knowledge", "*.md", ["tags", "author"], NOTE),
    ("knowledge/sources", "*.md", ["source"], NOTE),
    ("learnings", "*.md", ["tags", "author"], NOTE),
    ("docs/decisions", "[0-9]*.md", ["status", "date"], NOTE),
    ("docs/changes", "*.md", ["owner", "issue", "ai-use"], NOTE),
    ("eval/results", "*/run.md", ["stage", "owner", "metric"], ("title",)),
]


def read_frontmatter(path: Path, required: tuple[str, ...] = NOTE) -> dict[str, str]:
    lines = path.read_text().splitlines()
    if not lines or lines[0].strip() != "---" or "---" not in [l.strip() for l in lines[1:]]:
        raise ValueError(f"{path}: no frontmatter (the file must start with a --- block)")
    end = [l.strip() for l in lines[1:]].index("---") + 1
    meta = {}
    for line in lines[1:end]:
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip().strip('"')
    for key in required:
        if not meta.get(key):
            raise ValueError(f"{path}: frontmatter has no {key}")
    return meta


def table(folder: Path, pattern: str, columns: list[str], required: tuple[str, ...]) -> str:
    files = []
    for p in folder.glob(pattern):
        if p.name != "README.md" and not p.name.startswith("TEMPLATE"):  # skip the index itself and templates
            files.append(p)
    files.sort()

    def cell(s):
        return s.replace("|", "\\|")  # a "|" in a value would break the table's columns

    header = "| Title | " + " | ".join(columns) + " |"
    divider = "|---" * (len(columns) + 1) + "|"  # one "|---" per column, e.g. "|---|---|" for two columns
    rows = [header, divider]
    for p in files:
        meta = read_frontmatter(p, required)
        link = f"[{cell(meta['title'])}]({p.relative_to(folder).as_posix()})"
        cells = [link]
        for c in columns:
            cells.append(cell(meta.get(c, "")))  # "" when the file has no such frontmatter key
        rows.append("| " + " | ".join(cells) + " |")
    return "\n".join(rows) + "\n"


def check_decision_numbers(folder: Path) -> None:
    seen = {}
    for p in sorted(folder.glob("[0-9]*.md")):
        number = re.match(r"\d+", p.name).group()
        if number in seen:
            raise ValueError(f"decision number {number} used twice: {seen[number].name} and {p.name}; renumber the newer one")
        seen[number] = p


def build(root: Path) -> dict[Path, str]:
    out = {}
    for name, pattern, columns, required in FOLDERS:
        readme = root / name / "README.md"
        if not readme.exists():
            continue
        if name == "docs/decisions":
            check_decision_numbers(root / name)
        text = readme.read_text()
        if MARKER not in text:
            raise ValueError(f"{readme}: missing the {MARKER} line")
        out[readme] = text.split(MARKER)[0] + MARKER + "\n\n" + table(root / name, pattern, columns, required)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = ap.parse_args(argv)
    try:
        new = build(args.root)
    except ValueError as e:
        print(e, file=sys.stderr)
        return 1
    stale = []  # the indexes whose text would change
    for p, text in new.items():
        if p.read_text() != text:
            stale.append(p)
    if args.check:
        for p in stale:
            print(f"stale index: {p} (run python3 scripts/build_indexes.py)", file=sys.stderr)
        return 1 if stale else 0
    for p in stale:
        p.write_text(new[p])
    return 0


if __name__ == "__main__":
    sys.exit(main())
