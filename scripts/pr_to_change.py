"""Write a PR's change record from the PR's own text, so nobody writes it twice.

Run:

    python3 scripts/pr_to_change.py <PR#>    # writes docs/changes/<branch>.md

Reads:
    - the PR's number, title, body and branch name, through `gh pr view` (GitHub's command-line tool).
Writes:
    - docs/changes/<branch>.md: frontmatter (title, owner, issue, pr, ai-use) and the PR's "What changed",
      "Who did it", "AI use" and "Produced" sections.

The PR body must follow .github/pull_request_template.md: "Closes #N", and the sections
"What changed", "Who did it" and "AI use" filled in. If any is missing, nothing is written.

Place in the repo's workflow: the finish-task guide runs it once a PR is open; then
scripts/build_indexes.py adds the new file to docs/changes/README.md.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

REQUIRED = ["What changed", "Who did it", "AI use"]
KEPT = ["What changed", "Who did it", "AI use", "Produced"]


def sections(body: str) -> dict[str, str]:
    """Split a PR body into its "## Heading" sections.

    HTML comments (the template's hints) are removed first, so a hint alone never counts as a filled-in
    section. Text before the first heading is dropped.

    Args:
        body: the PR body in Markdown.

    Returns:
        {heading: the text under it, trimmed}. A heading used twice keeps its last text.
    """
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    parts = re.split(r"^## +(.+?)\s*$", body, flags=re.M)  # [text before, heading 1, text 1, heading 2, text 2, ...]
    found = {}
    for i in range(1, len(parts) - 1, 2):
        found[parts[i].strip()] = parts[i + 1].strip()
    return found


def change_file(pr: dict) -> tuple[str, str]:
    """Turn a PR into a change file's name and text.

    Steps:
      1. Find "Closes #N"; the issue number goes in the frontmatter.
      2. Check that the required sections are filled in. They say who did the work and how AI was used,
         and the script never guesses those.
      3. Take the first line of "Who did it" as the owner and of "AI use" as the one-line ai-use summary
         (double quotes become single ones so the frontmatter line stays valid).
      4. Name the file after the branch. A branch that is not `<issue#>-<slug>` (patch-1, a fork's main)
         gets `<issue#>-<title slug>` instead, so every change file follows one pattern.

    Args:
        pr: the JSON from `gh pr view --json number,title,body,headRefName`.

    Returns:
        (file name, file text).

    Raises:
        ValueError: no "Closes #N" line, or a required section is empty.
    """
    closes = re.search(r"\bCloses #(\d+)", pr["body"] or "")
    if not closes:
        raise ValueError('the PR body has no "Closes #N" line')
    found = sections(pr["body"])
    for name in REQUIRED:
        if not found.get(name):
            raise ValueError(f'the PR body\'s "{name}" section is empty; fill it in (never guess who did what)')
    owner = found["Who did it"].splitlines()[0].strip()
    ai_use = found["AI use"].splitlines()[0].strip().removeprefix("- ").strip()
    ai_use = ai_use.replace('"', "'")  # a double quote would break the frontmatter line
    head = [
        "---",
        f"title: {pr['title']}",
        f"owner: {owner}",
        f'issue: "#{closes.group(1)}"',
        f'pr: "#{pr["number"]}"',
        f"ai-use: {ai_use}",
        "---",
        "",
        f"# {pr['title']}",
        "",
    ]
    body = []
    for name in KEPT:
        if found.get(name):  # leave out empty sections, e.g. no "Produced"
            body.append(f"## {name}\n\n{found[name]}\n")
    branch = pr["headRefName"]
    if not re.fullmatch(r"\d+-[a-z0-9-]+", branch):  # e.g. patch-1, or a fork's main: name it <issue#>-<title slug>
        branch = f"{closes.group(1)}-" + re.sub(r"[^a-z0-9]+", "-", pr["title"].lower()).strip("-")[:50].rstrip("-")
    return f"{branch}.md", "\n".join(head) + "\n" + "\n".join(body)


def main(argv=None) -> int:
    """Command-line entry: fetch the PR with `gh`, then write its change file into docs/changes/.

    Args:
        argv: the arguments (None means the real command line).

    Returns:
        0 when the file was written, 1 when the PR body is missing something.
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("pr", help="the PR number")
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = ap.parse_args(argv)
    out = subprocess.run(
        ["gh", "pr", "view", args.pr, "--json", "number,title,body,headRefName"],
        capture_output=True, text=True, check=True,
    ).stdout
    try:
        name, text = change_file(json.loads(out))
    except ValueError as e:
        print(f"No change file written: {e}", file=sys.stderr)
        return 1
    folder = args.root / "docs" / "changes"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(text)
    print(f"wrote docs/changes/{name}; now run python3 scripts/build_indexes.py and commit it")
    return 0


if __name__ == "__main__":
    sys.exit(main())
