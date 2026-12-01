import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import pr_to_change as p2c  # noqa: E402

TEMPLATE = (Path(__file__).resolve().parents[1] / ".github" / "pull_request_template.md").read_text()

FILLED = """Closes #8

## What changed
BM25 search over the sample, in `pipeline/retrieval/bm25.py`.

## Who did it
Michael Boadi

## AI use
Claude wrote the BM25 wrapper; Michael checked it on 10 queries
- What AI did: the wrapper (Claude Code)
- What I did myself: the tokenizer
- How I checked: ran 10 queries by hand

## Produced
eval/results/r-bm25/

## Checklist
- [x] Every reported number is saved in `eval/results/`
"""


def pr(body, number=30, title="Retrieval: BM25 baseline", branch="8-bm25"):
    return {"number": number, "title": title, "body": body, "headRefName": branch}


def test_builds_change_file():
    name, text = p2c.change_file(pr(FILLED))
    assert name == "8-bm25.md"
    assert "title: Retrieval: BM25 baseline\n" in text
    assert "owner: Michael Boadi\n" in text
    assert 'issue: "#8"\n' in text
    assert 'pr: "#30"\n' in text
    assert "ai-use: Claude wrote the BM25 wrapper; Michael checked it on 10 queries\n" in text
    assert "## What changed" in text and "## AI use" in text and "## Produced" in text
    assert "How I checked: ran 10 queries by hand" in text
    assert "## Checklist" not in text


def test_refuses_empty_ai_use():
    body = FILLED.split("## AI use")[0] + "## AI use\n" + TEMPLATE.split("## AI use\n")[1]
    with pytest.raises(ValueError, match="AI use"):
        p2c.change_file(pr(body))


def test_refuses_missing_closes():
    with pytest.raises(ValueError, match="Closes"):
        p2c.change_file(pr(FILLED.replace("Closes #8", "")))


def test_cli_writes_nothing_on_error(tmp_path, monkeypatch):
    body = FILLED.split("## AI use")[0] + "## AI use\n<!-- nothing -->\n"
    fake = subprocess.CompletedProcess([], 0, stdout=json.dumps(pr(body)), stderr="")
    monkeypatch.setattr(p2c.subprocess, "run", lambda *a, **k: fake)
    assert p2c.main(["30", "--root", str(tmp_path)]) == 1
    assert not (tmp_path / "docs" / "changes").exists() or not any((tmp_path / "docs" / "changes").iterdir())


def test_blank_line_after_title():
    _, text = p2c.change_file(pr(FILLED))
    assert "# Retrieval: BM25 baseline\n\n## What changed" in text


def test_name_from_issue_when_branch_is_not_issue_slug():
    for branch in ["ama/7-linker", "patch-1", "main"]:
        name, _ = p2c.change_file(pr(FILLED, branch=branch))
        assert name == "8-retrieval-bm25-baseline.md", branch
