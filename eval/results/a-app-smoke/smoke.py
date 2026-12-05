"""Drive the real page headless (Streamlit AppTest) on the real data, for four journeys. Output: smoke.txt."""
import time
from streamlit.testing.v1 import AppTest

def page(place, question=None, pick_index=None):
    at = AppTest.from_file(str(__import__("pathlib").Path(__file__).resolve().parents[3] / "app" / "streamlit_app.py"), default_timeout=180)
    at.run()
    at.text_input[0].input(place).run()
    if pick_index is not None and at.radio:
        at.radio[0].set_value(at.radio[0].options[pick_index]).run()
    if question and len(at.text_input) > 1:
        at.text_input[1].input(question).run()
    return at

def show(title, at):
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
