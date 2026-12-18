"""The page's look (issues #105, #119): Hansard paper colours, kept as plain as possible.

Colours and fonts are in .streamlit/config.toml; this adds what the theme file cannot: a soft paper background,
Georgia headings, the seal, pill-shaped search bars with a round ink search button, a card for the MP and the answer,
and the seal stamping the checked summary. All motion stops for people who ask their device for reduced motion.
Seal: Kontire ne akwamu (Adinkra), drawing by Pablo Busatto, CC BY-SA 4.0 (credited in the footer).

Run: not on its own. app/streamlit_app.py calls head, step, search and stamp; the question bar in app/voice.py is
styled here through its "ask-" key. Looked at in eval/results/a-app-theme/.
Reads: app/seal.png, once, when the module is imported. Writes: nothing.
"""

import base64
from pathlib import Path
from urllib.parse import quote

SEAL = "data:image/png;base64," + base64.b64encode((Path(__file__).parent / "seal.png").read_bytes()).decode()
PAPER, CARD, TINT, LINE, RED, INK, MUTED = "#F4EEDF", "#FBF8F0", "#EADFC8", "#C9BFA8", "#B23A2E", "#1C2541", "#6B6455"
ICONS = {  # drawn at the left of each search bar
    "place": f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><path fill='{INK}' d='M21 3 3 10.5l7.5 2.9L13.5 21z'/></svg>",
    "ask": f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><path fill='{INK}' d='M4 4h16v12H8l-4 4z'/></svg>",
}


def _icon(name: str) -> str:
    """One of ICONS as a data: URL, so the CSS can draw it with no extra file."""
    return "data:image/svg+xml;utf8," + quote(ICONS[name])


def css() -> str:
    """All the page's extra CSS, as one string to go inside a <style> tag (head() puts it there).

    The place bar has a fixed key ("where") and gets its styles from pill(). The question bars have one key per MP
    ("ask-<mp_id>"), so they are matched with [class*="st-key-ask-"] and their block is written out in full.
    """
    def pill(key: str, icon: str) -> str:  # the styles for one search bar, found by its st-key- class
        """The CSS for the search bar with this key, with ICONS[icon] drawn at its left."""
        return f"""
.st-key-{key} {{ background: linear-gradient(90deg, {CARD} 0%, {PAPER} 70%, {TINT} 100%); border: 1px solid {LINE};
  border-radius: 999px; padding: .45rem .5rem .45rem 3.1rem; box-shadow: 0 6px 24px rgba(28,37,65,.08);
  background-image: url("{_icon(icon)}"), linear-gradient(90deg, {CARD} 0%, {PAPER} 70%, {TINT} 100%);
  background-repeat: no-repeat; background-position: 1.15rem center, 0 0; background-size: 1.3rem, 100% 100%; }}
.st-key-{key} [data-testid="stTextInputRootElement"], .st-key-{key} [data-baseweb="input"],
.st-key-{key} [data-baseweb="base-input"], .st-key-{key} input {{ background: transparent !important; border: none !important; }}
.st-key-{key} input {{ font-size: 1.1rem; color: {INK}; padding-left: 0; }}
.st-key-{key} [data-testid="stFormSubmitButton"] button {{ width: 3.2rem; height: 3.2rem; border-radius: 50%; padding: 0;
  background: radial-gradient(circle at 50% 45%, {INK} 55%, #2E3A63 100%); color: {CARD}; border: 3px solid {TINT}; }}
.st-key-{key} [data-testid="stFormSubmitButton"] button:hover {{ background: {RED}; }}
.st-key-{key} [data-testid="stFormSubmitButton"] button p {{ display: none; }}
"""
    return f"""
[data-testid="stAppViewContainer"] {{ background: radial-gradient(ellipse at 15% 0%, {CARD} 0%, {PAPER} 45%, {TINT} 100%) fixed; }}
[data-testid="stHeader"] {{ background: transparent; }}
h1, h2, h3, h4, [data-testid="stHeading"] * {{ font-family: Georgia, 'Times New Roman', serif !important; color: {INK}; }}
html, body, p, li, label, input {{ font-family: Calibri, Carlito, 'Source Sans Pro', Arial, sans-serif; }}
[data-testid="stExpander"] details {{ background: {CARD}; border: 1px solid {LINE}; border-radius: 14px; }}
[data-testid="stMarkdownContainer"] a {{ color: {RED}; }}
.mp-head {{ text-align: center; margin: 1.2rem 0 1.4rem; }}
.mp-head img {{ width: 56px; height: 56px; }}
.mp-head h1 {{ margin: .3rem 0 0; padding: 0; font-size: 2.3rem; }}
.mp-head p {{ color: {MUTED}; font-size: 1rem; margin: .3rem auto 0; max-width: 32rem; }}
.mp-step {{ color: {MUTED}; font-size: .85rem; letter-spacing: .08em; text-transform: uppercase; margin: 1.4rem 0 .4rem .4rem; }}
{pill("where", "place")}
[data-testid="InputInstructions"] {{ display: none; }}
.st-key-where [data-testid="stHorizontalBlock"], [class*="st-key-ask-"] [data-testid="stHorizontalBlock"] {{ flex-wrap: nowrap !important; gap: .4rem; }}
.st-key-where [data-testid="stColumn"], [class*="st-key-ask-"] [data-testid="stColumn"] {{ min-width: 0 !important; }}
.st-key-where [data-testid="stColumn"]:last-child, [class*="st-key-ask-"] [data-testid="stColumn"]:last-child {{ flex: 0 0 3.4rem !important; }}
[class*="st-key-ask-"] {{ background: linear-gradient(90deg, {CARD} 0%, {PAPER} 70%, {TINT} 100%); border: 1px solid {LINE};
  border-radius: 999px; padding: .45rem .5rem .45rem 3.1rem; box-shadow: 0 6px 24px rgba(28,37,65,.08);
  background-image: url("{_icon('ask')}"), linear-gradient(90deg, {CARD} 0%, {PAPER} 70%, {TINT} 100%);
  background-repeat: no-repeat; background-position: 1.15rem center, 0 0; background-size: 1.2rem, 100% 100%; }}
[class*="st-key-ask-"] [data-testid="stTextInputRootElement"], [class*="st-key-ask-"] [data-baseweb="input"],
[class*="st-key-ask-"] [data-baseweb="base-input"], [class*="st-key-ask-"] input {{ background: transparent !important; border: none !important; }}
[class*="st-key-ask-"] input {{ font-size: 1.1rem; color: {INK}; padding-left: 0; }}
[class*="st-key-ask-"] [data-testid="stFormSubmitButton"] button {{ width: 3.2rem; height: 3.2rem; border-radius: 50%; padding: 0;
  background: radial-gradient(circle at 50% 45%, {INK} 55%, #2E3A63 100%); color: {CARD}; border: 3px solid {TINT}; }}
[class*="st-key-ask-"] [data-testid="stFormSubmitButton"] button:hover {{ background: {RED}; }}
[class*="st-key-ask-"] [data-testid="stFormSubmitButton"] button p {{ display: none; }}
.st-key-mp-card, .st-key-answer {{ background: {CARD}; border: 1px solid {LINE}; border-radius: 18px; padding: 1rem 1.2rem;
  box-shadow: 0 4px 18px rgba(28,37,65,.06); position: relative; }}
.st-key-mp-card h3 {{ margin: 0; }}
@keyframes mp-rise {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes mp-stamp {{ 0% {{ opacity: 0; transform: scale(1.8) rotate(-12deg); }} 70% {{ opacity: .95; transform: scale(.94) rotate(-12deg); }}
                       100% {{ opacity: .9; transform: scale(1) rotate(-12deg); }} }}
.st-key-mp-card, .st-key-answer, .st-key-said {{ animation: mp-rise .5s ease-out both; }}
.mp-stamp {{ position: absolute; right: .8rem; top: .6rem; width: 56px; height: 56px; animation: mp-stamp .5s ease-out .8s both; }}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
"""


def head(st, title: str, tagline: str) -> None:
    """Page styles, and the seal over the title."""
    st.html(f"<style>{css()}</style><div class='mp-head'><img src='{SEAL}' alt=''><h1>{title}</h1><p>{tagline}</p></div>")


def step(st, text: str) -> None:
    """A small label over each search bar: 1. Where you live, 2. What you want to know."""
    st.html(f"<div class='mp-step'>{text}</div>")


def search(st, key: str, label: str, placeholder: str, value: str = "") -> str | None:
    """A pill-shaped search bar with a round search button. Returns the text when submitted, else None.

    Args:
        st: the streamlit module.
        key: the bar's key; its CSS class is st-key-<key>.
        label: the label of the text box and of the button; neither shows on the page (collapsed, and hidden by the CSS).
        placeholder: the grey hint in the empty bar.
        value: the text to show in the bar.
    """
    with st.container(key=key), st.form(f"{key}-form", border=False, enter_to_submit=True):  # forms get no st-key- class
        box, button = st.columns([0.86, 0.14], vertical_alignment="center")
        text = box.text_input(label, value=value, placeholder=placeholder, label_visibility="collapsed")
        go = button.form_submit_button(label, icon=":material/search:", type="primary", key=f"{key}-go")
    return text if go else None


def stamp(st) -> None:
    """The seal lands on the checked summary."""
    st.html(f"<img class='mp-stamp' src='{SEAL}' alt='Checked against the speeches'>")
