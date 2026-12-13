"""The deck's "Hansard paper" look for the app (issue #105): the Kontire seal, paper cards, and light motion.

Colours and fonts are in .streamlit/config.toml; this adds what the theme file cannot: Georgia headings, the seal,
faint Hansard pages drifting behind the page, answers that ink in, and the seal stamping the checked summary.
All motion stops for people who ask their device for reduced motion.
Seal: Kontire ne akwamu (Adinkra), drawing by Pablo Busatto, CC BY-SA 4.0 (credited in the footer).
"""

import base64
from pathlib import Path

SEAL = "data:image/png;base64," + base64.b64encode((Path(__file__).parent / "seal.png").read_bytes()).decode()
CARD, LINE, RED, INK, MUTED = "#FBF8F0", "#C9BFA8", "#B23A2E", "#1C2541", "#6B6455"


def css() -> str:
    page = (f"repeating-linear-gradient(transparent 0 14px, {LINE} 14px 16px) 12px 18px / calc(100% - 24px) 70% no-repeat, {CARD}")
    drift = "".join(f".mp-drift i:nth-child({n}){{left:{x}%;animation-duration:{d}s;animation-delay:-{s}s;transform:rotate({r}deg)}}"
                    for n, (x, d, s, r) in enumerate([(4, 38, 3, -12), (18, 46, 20, 9), (83, 41, 11, 14), (93, 52, 30, -8), (70, 60, 44, 5)], 1))
    return f"""
h1, h2, h3, h4, [data-testid="stHeading"] * {{ font-family: Georgia, 'Times New Roman', serif !important; }}
html, body, p, li, label, input {{ font-family: Calibri, Carlito, 'Source Sans Pro', Arial, sans-serif; }}
[data-testid="stExpander"] details {{ background: {CARD}; border: 1px solid {LINE}; box-shadow: 0 1px 0 {LINE}; }}
[data-testid="stMain"] {{ position: relative; z-index: 1; }}
[data-testid="stMarkdownContainer"] a {{ color: {RED}; }}
.mp-head {{ display: flex; align-items: center; gap: .9rem; margin: .4rem 0 .2rem; animation: mp-ink .9s ease-out both; }}
.mp-head img {{ width: 52px; height: 52px; }}
.mp-head h1 {{ margin: 0; padding: 0; font-size: 2.4rem; color: {INK}; }}
.mp-head small {{ display: block; color: {MUTED}; font-size: .85rem; letter-spacing: .02em; }}
.mp-drift {{ position: fixed; inset: 0; pointer-events: none; z-index: 0; overflow: hidden; }}
.mp-drift i {{ position: absolute; top: -20vh; width: 70px; height: 92px; border: 1.5px solid {INK}; background: {page};
               opacity: .10; animation: mp-fall linear infinite; }}
{drift}
@keyframes mp-fall {{ from {{ top: -20vh; }} to {{ top: 120vh; }} }}
@keyframes mp-ink {{ from {{ opacity: 0; clip-path: inset(0 100% 0 0); }} to {{ opacity: 1; clip-path: inset(0 0 0 0); }} }}
@keyframes mp-rise {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes mp-stamp {{ 0% {{ opacity: 0; transform: scale(1.8) rotate(-12deg); }} 70% {{ opacity: .95; transform: scale(.94) rotate(-12deg); }}
                       100% {{ opacity: .9; transform: scale(1) rotate(-12deg); }} }}
.st-key-answer, .st-key-said {{ animation: mp-ink 1.1s ease-out both; }}
.st-key-answer {{ position: relative; }}
.st-key-answer li {{ animation: mp-rise .6s ease-out both; }}
{"".join(f".st-key-answer li:nth-child({n}){{animation-delay:{0.25 * n:.2f}s}}" for n in range(1, 9))}
.mp-stamp {{ position: absolute; right: .4rem; top: .2rem; width: 64px; height: 64px; animation: mp-stamp .5s ease-out 1.6s both; }}
@media (prefers-reduced-motion: reduce) {{ .mp-drift {{ display: none; }} * {{ animation: none !important; }} }}
"""


def head(st, title: str, tagline: str) -> None:
    """Page styles, the drifting pages, and the seal beside the title."""
    st.html(f"<style>{css()}</style><div class='mp-drift' aria-hidden='true'>{'<i></i>' * 5}</div>"
            f"<div class='mp-head'><img src='{SEAL}' alt=''><div><h1>{title}</h1><small>{tagline}</small></div></div>")


def stamp(st) -> None:
    """The seal lands on the checked summary."""
    st.html(f"<img class='mp-stamp' src='{SEAL}' alt='Checked against the speeches'>")
