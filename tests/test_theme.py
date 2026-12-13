import tomllib
from pathlib import Path

from app import theme

ROOT = Path(__file__).resolve().parents[1]
PALETTE = {"#F4EEDF", "#1C2541", "#B23A2E", "#EADFC8", "#C9BFA8"}  # the deck's "Hansard paper" (issue #105)


def test_css_uses_the_deck_palette_and_respects_reduced_motion():
    css = theme.css()
    assert all(c in css for c in {"#B23A2E", "#C9BFA8", "#FBF8F0"})
    assert "@keyframes" in css and "prefers-reduced-motion: reduce" in css


def test_streamlit_theme_matches_the_deck():
    t = tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text())["theme"]
    assert {t["backgroundColor"], t["textColor"], t["primaryColor"], t["secondaryBackgroundColor"], t["borderColor"]} == PALETTE
