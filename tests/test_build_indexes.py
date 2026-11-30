import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_indexes as bi  # noqa: E402


def note(path, title, extra="", ai_use="none"):
    path.parent.mkdir(parents=True, exist_ok=True)
    ai = f"ai-use: {ai_use}\n" if ai_use is not None else ""
    path.write_text(f"---\ntitle: {title}\n{ai}{extra}---\n\nBody.\n")


def setup_knowledge(root):
    (root / "knowledge").mkdir(parents=True)
    (root / "knowledge" / "README.md").write_text("# Knowledge\n\nIntro stays.\n\n<!-- index -->\nold table\n")
    note(root / "knowledge" / "b-note.md", "B title", "tags: [asr]\nauthor: Ann\n")
    note(root / "knowledge" / "a-note.md", "A title", "tags: [rnn]\nauthor: Bo\n")


def test_index_lists_notes_sorted(tmp_path):
    setup_knowledge(tmp_path)
    text = bi.build(tmp_path)[tmp_path / "knowledge" / "README.md"]
    assert "[A title](a-note.md)" in text and "[B title](b-note.md)" in text
    assert text.index("a-note.md") < text.index("b-note.md")
    assert "old table" not in text


def test_keeps_text_above_marker(tmp_path):
    setup_knowledge(tmp_path)
    text = bi.build(tmp_path)[tmp_path / "knowledge" / "README.md"]
    assert text.startswith("# Knowledge\n\nIntro stays.\n\n<!-- index -->\n")


def test_missing_title_names_file(tmp_path):
    setup_knowledge(tmp_path)
    (tmp_path / "knowledge" / "bad.md").write_text("no frontmatter here\n")
    with pytest.raises(ValueError, match="bad.md"):
        bi.build(tmp_path)


def test_duplicate_decision_number(tmp_path):
    d = tmp_path / "docs" / "decisions"
    d.mkdir(parents=True)
    (d / "README.md").write_text("# Decisions\n\n<!-- index -->\n")
    note(d / "0003-a.md", "A", "status: Accepted\ndate: 2026-11-18\n")
    note(d / "0003-b.md", "B", "status: Accepted\ndate: 2026-11-18\n")
    with pytest.raises(ValueError, match=r"0003-a\.md.*0003-b\.md"):
        bi.build(tmp_path)


def test_check_detects_stale(tmp_path):
    setup_knowledge(tmp_path)
    assert bi.main(["--root", str(tmp_path)]) == 0
    assert bi.main(["--check", "--root", str(tmp_path)]) == 0
    note(tmp_path / "knowledge" / "c-note.md", "C title")
    assert bi.main(["--check", "--root", str(tmp_path)]) == 1


def test_missing_ai_use_fails(tmp_path, capsys):
    (tmp_path / "learnings").mkdir()
    (tmp_path / "learnings" / "README.md").write_text("# Learnings\n\n<!-- index -->\n")
    note(tmp_path / "learnings" / "x.md", "X", ai_use=None)
    assert bi.main(["--root", str(tmp_path)]) == 1
    err = capsys.readouterr().err
    assert "learnings/x.md" in err and "ai-use" in err


def test_results_need_only_title(tmp_path):
    r = tmp_path / "eval" / "results"
    r.mkdir(parents=True)
    (r / "README.md").write_text("# Results\n\n<!-- index -->\n")
    note(r / "r1" / "run.md", "BM25 baseline", "stage: R\nowner: Michael\nmetric: nDCG@10 0.41\n", ai_use=None)
    assert bi.main(["--root", str(tmp_path)]) == 0
    text = (r / "README.md").read_text()
    assert "| R |" in text and "nDCG@10 0.41" in text


def test_no_plans_folder(tmp_path):
    p = tmp_path / "docs" / "plans"
    p.mkdir(parents=True)
    (p / "README.md").write_text("# Plans\n\n<!-- index -->\n")
    assert tmp_path / "docs" / "plans" / "README.md" not in bi.build(tmp_path)
