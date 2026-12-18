"""Drive the real page headless (Streamlit AppTest) on the real data, for four journeys. Output: smoke.txt.

Issue #19. AppTest runs app/streamlit_app.py as a script without a browser, so this checks that the page
loads the real data and answers without an exception; it does not check layout or phone width.

Run (from the repo root):

    PYTHONPATH=. uv run python eval/results/a-app-smoke/smoke.py > eval/results/a-app-smoke/smoke.txt

Reads: app/streamlit_app.py and everything it loads (data/utterances_corpus.csv, data/index/bm25/,
common/mps.csv, common/places.csv).
Writes: one block per journey to stdout (saved as smoke.txt), plus the time the first load took.

The four journeys: "Tamale South" with the question "roads", "Tamale" (several seats), "Ejisu" (the MP
elected in 2024, who has no speeches yet) and "Zzyzx" (a place that does not exist). run.md has the result.
"""
import time
from streamlit.testing.v1 import AppTest

def page(place, question=None, pick_index=None):
    """Open the page, type a place, optionally pick a seat and ask a question, and return the AppTest.

    The timeout is 180 s because the first run loads the whole corpus and the BM25 index.

    Args:
        place: what the person types in the town or constituency box.
        question: the topic typed in the second box; skipped when None or when no MP box appears.
        pick_index: which radio option to choose when the place matches several seats.

    Returns:
        The AppTest after the last run, ready for show() to read.
    """
    at = AppTest.from_file(str(__import__("pathlib").Path(__file__).resolve().parents[3] / "app" / "streamlit_app.py"), default_timeout=180)
    at.run()
    at.text_input[0].input(place).run()
    if pick_index is not None and at.radio:
        at.radio[0].set_value(at.radio[0].options[pick_index]).run()
    if question and len(at.text_input) > 1:
        at.text_input[1].input(question).run()
    return at

def show(title, at):
    """Print the exceptions, headings, messages, choices and number of speeches the page showed.

    Args:
        title: the journey's name, printed as a header.
        at: the AppTest returned by page().
    """
    print(f"\n=== {title}")
    print("exceptions:", [e.value for e in at.exception])
    for kind in ("subheader", "warning", "info", "caption"):
        for el in getattr(at, kind):
            print(f"  {kind}: {str(el.value)[:160]}")
    if at.radio: print("  radio options:", at.radio[0].options)
    if at.selectbox: print("  selectboxes:", [s.label for s in at.selectbox])
    print("  speeches shown:", len(at.expander) - 1)  # minus the 'pick from a list' expander

t = time.perf_counter()
show("Tamale South + roads", page("Tamale South", "roads"))
print(f"(first load incl. data: {time.perf_counter()-t:.0f}s)")
show("Tamale (several seats)", page("Tamale"))
show("Ejisu (MP elected 2024: speeches?)", page("Ejisu", "education"))
show("Nonsense place", page("Zzyzx"))
