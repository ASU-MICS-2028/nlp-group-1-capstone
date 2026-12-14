from streamlit.testing.v1 import AppTest
SRC = '''
import streamlit as st
top = [("roads and transport", {2021: 7, 2017: 2}), ("health", {2021: 1})]
rows = [(str(y), t, n) for t, c in top for y, n in sorted(c.items())]
st.bar_chart({"year": [r[0] for r in rows], "topic": [r[1] for r in rows], "speeches": [r[2] for r in rows]},
             x="year", y="speeches", color="topic")
'''
at = AppTest.from_string(SRC).run()
assert not at.exception
import json
el = [e for e in at.main if "vega" in type(e.proto).__name__.lower() or hasattr(e.proto, "spec")]; print([type(e.proto).__name__ for e in at.main]); spec = json.loads(el[0].proto.spec)
tips = [t.get("title", t["field"]) for t in spec["encoding"]["tooltip"]]
print("tooltip:", tips)
assert set(tips) == {"year", "speeches", "topic"}, tips
