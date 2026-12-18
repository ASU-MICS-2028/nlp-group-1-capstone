"""A preview page for the app's theme (issue #105), filled with made-up placeholder text.

It uses the real app/theme.py and .streamlit/config.toml, so it shows the deck's look (palette, Georgia
headings, seal, paper cards) and its motion, but it loads no speeches and calls no API.

Run (from this folder):

    streamlit run preview.py

Reads: app/theme.py and .streamlit/config.toml. Writes nothing; preview.jpg is a screenshot of the page,
and motion.py opens the same page to check its motion.
"""
# Theme preview with made-up placeholder content (no data, no API calls). Issue #105.
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[3]))  # repo root
import streamlit as st
from app import theme
st.set_page_config(page_title="Preview", layout="centered")
theme.head(st, "What did my MP say?", "Find out what your Member of Parliament has said in Parliament, on any topic, with the record to prove it.")
st.text_input("Your town or constituency", value="Tamale South")
st.subheader("Placeholder MP")
st.caption("NDC · Placeholder seat, Northern Region · MP since 2005")
with st.expander("What Placeholder spoke about most, year by year", expanded=True):
    st.bar_chart({"roads": [3, 5, 2], "health": [1, 2, 4], "education": [2, 2, 3], "finance": [4, 1, 1], "security": [1, 3, 2], "year": ["2019", "2020", "2021"]}, x="year")
st.pills("Popular topics", ["roads", "galamsey", "teachers' pay"], selection_mode="single")
st.text_input("What has Placeholder said about...", value="placeholder topic")
with st.container(key="answer"):
    theme.stamp(st)
    st.markdown("#### In short")
    st.write("Placeholder summary sentence for the preview.")
    st.markdown("- First placeholder claim :red[**[1]**]\n- Second placeholder claim :red[**[2]**] :red[**[3]**]\n- Third placeholder claim *(partly in the speech: one detail is not)*")
    st.caption("Each point was checked against the speech it cites by a second AI model.")
st.markdown("#### What they said")
with st.container(key="said"):
    for i, lean in enumerate([":blue[●] backs the government", ":red[●] criticises the government", "○ no clear side"], 1):
        with st.expander(f":red[**[{i}]**] 2020-02-18 · Placeholder speaker · {lean}", expanded=i == 1):
            st.write("Placeholder speech text. " * 12)
            st.caption("Source: placeholder")
