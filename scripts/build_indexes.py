"""Regenerate every folder index (README.md) from the files' frontmatter.

Run:

    python3 scripts/build_indexes.py           # rewrite the indexes
    python3 scripts/build_indexes.py --check   # exit 1 if any index is stale (hook and CI)

Reads:
    - the frontmatter (the `---` block at the top) of every note in knowledge/, knowledge/sources/,
      learnings/, docs/decisions/, docs/changes/ and every eval/results/*/run.md;
    - each folder's README.md, to keep everything above its `<!-- index -->` line.
Writes:
    - each of those README.md files, with a fresh table below the marker (only the ones that changed).

Everything above the `<!-- index -->` line in a README is kept; everything below is replaced.
Nobody edits below that line by hand. Parallel PRs merge the indexes with git's union driver
(.gitattributes); if rows come out in the wrong order, --check fails, and a rebuild fixes it.

Place in the repo's workflow: the pre-commit hook (.githooks/pre-commit) and the GitHub check
(.github/workflows/checks.yml) run it with --check; whoever adds a note, decision or change file runs
it without --check (AGENTS.md).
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
    """Read the `key: value` lines between a file's two `---` lines.

    Only simple one-line values are read (no YAML library), because every frontmatter in the repo is a flat
    list of keys. Quotes around a value are dropped, so `issue: "#8"` gives `#8`.

    Args:
        path: the Markdown file.
        required: keys that must be present and not empty.

    Returns:
        {key: value} for every line with a colon.

    Raises:
        ValueError: when the file has no `---` block, or a required key is missing or empty.
    """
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
    """Build the Markdown table for one folder: one row per file, sorted by path.

    README.md and TEMPLATE files are left out. The first column is the title linked to the file; the
    others are the requested frontmatter keys ("" when a file has no such key).

    Args:
        folder: the folder to index.
        pattern: which files to list, e.g. "*.md" or "*/run.md".
        columns: frontmatter keys to show after the title.
        required: keys every file must have (see read_frontmatter).

    Returns:
        The table as text, ending in a newline.
    """
    files = []
    for p in folder.glob(pattern):
        if p.name != "README.md" and not p.name.startswith("TEMPLATE"):  # skip the index itself and templates
            files.append(p)
    files.sort()

    def cell(s):
        """Escape "|" in a value."""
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
    """Stop when two decision records share a number, which happens when two PRs add one at once.

    Raises:
        ValueError: naming both files, so the newer one can be renumbered.
    """
    seen = {}
    for p in sorted(folder.glob("[0-9]*.md")):
        number = re.match(r"\d+", p.name).group()
        if number in seen:
            raise ValueError(f"decision number {number} used twice: {seen[number].name} and {p.name}; renumber the newer one")
        seen[number] = p


def build(root: Path) -> dict[Path, str]:
    """Work out the new text of every index, without writing anything.

    Folders with no README.md are skipped. docs/decisions/ is first checked for duplicate numbers.

    Args:
        root: the repo's top folder.

    Returns:
        {README path: its full new text}.

    Raises:
        ValueError: a bad frontmatter, a duplicate decision number, or a README with no marker line.
    """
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
    """Command-line entry: compare each index with its new text, then report (--check) or rewrite it.

    Args:
        argv: the arguments (None means the real command line); tests pass their own.

    Returns:
        0 when all is well, 1 when a file is bad or (with --check) an index is stale.
    """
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
