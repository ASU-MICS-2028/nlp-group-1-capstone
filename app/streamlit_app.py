"""What Did My MP Say? The page (issue #19).

    uv run streamlit run app/streamlit_app.py

Needs data/utterances_corpus.csv and data/index/bm25/ (see README "Start here").
"""

import csv
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # so `streamlit run` finds common/, pipeline/, app/

from app import theme  # noqa: E402
from app.find_mp import find_mp  # noqa: E402
from app.service import ROOT, load_default  # noqa: E402
from app.voice import question_input  # noqa: E402
from common.contracts import read_topics  # noqa: E402
from common.llm import env  # noqa: E402
from pipeline.promises.news import saved  # noqa: E402
from pipeline.stance.topics import COUNTS, topics  # noqa: E402

st.set_page_config(page_title="What did my MP say?", page_icon=str(ROOT / "app" / "seal.png"), layout="centered")


@st.cache_resource(show_spinner="Loading 20 years of Parliament speeches...")
def service():
    return load_default()


@st.cache_data
def constituencies_by_region() -> dict[str, list[str]]:
    out: dict[str, set[str]] = {}
    with open(ROOT / "common" / "places.csv", encoding="utf-8", newline="") as f:
        for p in csv.DictReader(f):
            out.setdefault(p["region"], set()).add(p["constituency"])
    return {r: sorted(s) for r, s in sorted(out.items())}


def label(m) -> str:
    return f"{m.name} ({m.party}), {m.constituency}"


theme.head(st, "What did my MP say?", "Find out what your Member of Parliament has said in Parliament, on any topic, with the record to prove it.")
twi = st.segmented_control("Language", ["English", "Twi"], default="English") == "Twi"  # #81: ask and read in Twi

# 1. Where do you live?
place = st.text_input("Your town or constituency", placeholder="e.g. Tamale, Ejisu, Ketu South")
with st.expander("Or pick your constituency from a list"):
    regions = constituencies_by_region()
    region = st.selectbox("Region", [""] + list(regions), format_func=lambda r: r or "Choose a region")
    if region:
        seat = st.selectbox("Constituency", [""] + regions[region], format_func=lambda s: s or "Choose a constituency")
        place = seat or place

if not place.strip():
    st.stop()

svc = service()
found = find_mp(place)
if not found:
    st.warning(f"We could not find a constituency for **{place}**. Try a nearby district capital, or pick from the list above.")
    st.stop()

mp = found[0] if len(found) == 1 else st.radio("More than one constituency matches. Which one is yours?", found, format_func=label)

# 2. Whose speeches? (A new MP may have none yet: the records end in the latest Daily Report we parsed.)
history = svc.seat_mps(mp)
st.subheader(mp.name)
st.caption(f"{mp.party} · {mp.constituency}, {mp.region} Region · MP since {svc.since(mp)[:4]}")
speaker = mp
if svc.speech_count(mp.mp_id) == 0:
    st.info(f"We have no speeches from {mp.name} yet. Our records run from 2005 to {svc.last_date}. "
            "You can read what earlier MPs for this seat said.")
    earlier = [m for m in history if m.mp_id != mp.mp_id and svc.speech_count(m.mp_id) > 0]
    if not earlier:
        st.stop()
    speaker = st.selectbox("Earlier MPs for this seat", earlier,
                           format_func=lambda m: f"{m.name} ({m.party}), until {(m.end_date or 'now')[:4]}")
st.caption(f"{svc.speech_count(speaker.mp_id):,} speeches on record from {speaker.name}.")

# Most-discussed topics by year (decision 0013): counts only, from common/topic_counts.csv
top = topics(speaker.mp_id)[:5] if COUNTS.exists() else []
if top:
    with st.expander(f"What {speaker.name.split()[0]} spoke about most, year by year"):
        rows = [(str(y), t, n) for t, c in top for y, n in sorted(c.items())]
        st.bar_chart({"year": [r[0] for r in rows], "topic": [r[1] for r in rows], "speeches": [r[2] for r in rows]},
                     x="year", y="speeches", color="topic")
        st.caption("Number of speeches on each topic. AI sorts each speech into one of 15 topics from its opening lines "
                   "and leaves out procedural ones; when it names a topic, it is right about 6 times in 10 in our tests, "
                   "so read this as a rough picture.")

# 3. Promises made in Parliament, and the evidence since (issue #25, decision 0010). Evidence only, never a verdict.
STATUS = {"done": "✅ reported done", "in_progress": "🚧 reported in progress", "not_done": "⛔ reported not done",
          "repeated": "🔁 promised again", "unclear": "❔ unclear"}
pledges = svc.promises.get(speaker.mp_id, [])
if pledges:
    with st.expander(f"Promises {speaker.name.split()[0]} made in Parliament ({len(pledges)})"):
        st.caption("Found by AI in the speeches and checked against later speeches and the news. We show the evidence; "
                   "we do not judge whether a promise was kept. News coverage of local projects is patchy, so no news "
                   "does not mean nothing happened.")
        for n, p in enumerate(pledges[:15]):
            who = "" if p["promiser"] == "mp" else " (for the government)"
            st.markdown(f"**{p['date'][:4]}: {p['what']}**{who}")
            st.caption(f"“{p['sentence']}”")
            for f in p["followups"]:
                u = svc.utts.get(f["utt_id"])
                st.markdown(f"- {f['utt_id'].split(':')[1]}, in Parliament: {STATUS[f['label']]}: {f['why']}"
                            + (f" ({u.speaker_raw})" if u else ""))
            news = saved(p["pledge_id"])
            if news is None and st.button("Check the news", key=f"news{n}"):
                with st.spinner("Searching Ghanaian news (about 30 seconds)..."):
                    news, note = svc.news(p)
                if note:
                    st.caption(note)
            if news:
                st.markdown(f"- News, checked {news['checked_on']}: {news['summary']}")
                for i in news["items"]:
                    st.markdown(f"  - {i['date']}: {STATUS[i['status']]}: [{i['what']}]({i['url']})")

# 4. Ask
topics = read_topics(ROOT / "common" / "topics.csv")
question = question_input(
    f"What has {speaker.name.split()[0]} said about...",
    topics,
    speaker.mp_id,
    env("WHISPER_MODEL_DIR"),
)
if not question.strip():
    st.stop()
if twi:  # search and write in English, the language of the record; translate the checked answer back
    question, twi_note = svc.from_twi(question)
    if question is None:
        st.warning(twi_note)
        st.stop()
    st.caption(f"Searched for: *{question}*")

results = svc.speeches(speaker.mp_id, question, k=8)
if not results:
    st.warning(f"No speech by {speaker.name} on record mentions that. Try other words.")
    st.stop()

answer, note = svc.cited_answer(question, results)
number = {h.utt_id: i for i, (h, _) in enumerate(results, 1)}
if answer:
    answer, partly, checked_note = svc.check_claims(question, answer)
    flags = [c.text in partly for c in answer.claims]  # before translating: partly holds the English texts
    if twi:
        answer, twi_note = svc.to_twi(answer)
        if twi_note:
            st.caption(twi_note)
    with st.container(key="answer"):  # inks in, then the seal stamps it (app/theme.py)
        theme.stamp(st)
        st.markdown("#### In short")
        st.write(answer.summary)
        st.markdown("\n".join(f"- {c.text} " + " ".join(f":red[**[{number[u]}]**]" for u in c.utt_ids if u in number)
                               + (" *(partly in the speech: one detail is not)*" if f else "") for c, f in zip(answer.claims, flags)))
        st.caption(checked_note or "Each point was checked against the speech it cites by a second AI model; points the speech "
                   "does not back are left out.")
elif note:
    st.caption(note)

STANCE = {"support": ":blue[●] backs the government", "oppose": ":red[●] criticises the government", "neutral": "○ no clear side"}  # the deck's colours
leans = svc.stances(question, results)
st.markdown("#### What they said")
if leans:
    st.caption("Next to each speech: where the speaker stands on the government's handling of your question, as read by AI. "
               "It agrees with a stronger AI model on about 8 in 10 speeches; read the speech to be sure.")
with st.container(key="said"):
    for i, (h, u) in enumerate(results, 1):
        lean = f" · {STANCE[leans[u.utt_id][0]]}" if u.utt_id in leans else ""
        with st.expander(f":red[**[{i}]**] {u.sitting_date} · {u.speaker_raw}{lean}", expanded=i <= 2):
            st.write(u.text if len(u.text) < 1500 else u.text[:1500] + "…")
            st.caption(f"Source: Parliament of Ghana Hansard, sitting of {u.sitting_date} ({'Daily Report' if u.source == 'hansard_pdf' else 'corpus record'} {u.source_ref})")

st.divider()
st.caption("Speeches 2005 to July 2024 come from the Political Debates Corpus (CC BY-NC-ND 4.0), which lost the numbers in the "
           f"original text, so figures may be missing. Later speeches, to {svc.last_date}, come from Parliament's Daily Reports. MP lists: Wikipedia (CC BY-SA 4.0). Towns: GeoNames (CC BY 4.0). Seal: Kontire ne akwamu (Adinkra), drawing by Pablo Busatto (CC BY-SA 4.0). "
           "An Ashesi University ICS554 student project.")
