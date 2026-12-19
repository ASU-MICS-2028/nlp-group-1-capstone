"""What Did My MP Say? The page (issue #19).

    uv run streamlit run app/streamlit_app.py

Needs data/utterances_corpus.csv and data/index/bm25/ (see README "Reproduce it").

The page, top to bottom:
  1. Where do you live? The person types a place or picks a seat from a list; find_mp gives the MP (several
     matches: the person chooses).
  2. The MP card. If this MP has no speeches yet, the person can pick an earlier MP for the seat. Then the topic
     chart (decision 0013) and the promises (decision 0010).
  3. What do you want to know? Typed, a tapped topic, or by voice (app/voice.py). The page shows the cited summary
     after the Jev check (decision 0017), then the 8 speeches it came from, each with a stance dot.
In Twi mode the page's own words come from app/twi_ui.csv, and the question and the summary are translated
(decision 0018); the speeches stay in English, with a button to read one in Twi.

Reads: common/places.csv, common/topics.csv, common/topic_counts.csv, data/promises_twi.json, and everything
app/service.py reads.
Writes: nothing itself. The day's Claude spend goes to data/spend.json, and a news check is saved in
data/promise_checks.sqlite.

Place in the pipeline: the last step. The live copy runs at https://nlp1-mp.asumics.online, built from the
Dockerfile by the class Coolify server (decision 0020).
"""

import csv
import json
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # so `streamlit run` finds common/, pipeline/, app/

from app import theme, twi_ui  # noqa: E402
from app.find_mp import find_mp  # noqa: E402
from app.service import ROOT, load_default  # noqa: E402
from app.voice import khaya_asr, question_input  # noqa: E402
from common.contracts import read_topics  # noqa: E402
from common.llm import env  # noqa: E402
from pipeline.promises.news import saved  # noqa: E402
from pipeline.stance.topics import COUNTS, topics  # noqa: E402

st.set_page_config(page_title="What did my MP say?", page_icon=str(ROOT / "app" / "seal.png"), layout="centered")


@st.cache_resource(show_spinner="Loading 20 years of Parliament speeches...")
def service():
    """The Service with the real data, built once per server process and shared by every visitor."""
    return load_default()


@st.cache_data
def constituencies_by_region() -> dict[str, list[str]]:
    """Seat names by region from common/places.csv, regions and seats both A to Z, for the pick-from-a-list boxes."""
    out: dict[str, set[str]] = {}
    with open(ROOT / "common" / "places.csv", encoding="utf-8", newline="") as f:
        for p in csv.DictReader(f):
            out.setdefault(p["region"], set()).add(p["constituency"])
    return {r: sorted(s) for r, s in sorted(out.items())}


def label(m) -> str:
    """How an MP shows in the "which one is yours?" choice: name (party), constituency."""
    return f"{m.name} ({m.party}), {m.constituency}"


twi = st.session_state.get("lang") == "Twi"  # #81, #119: the whole page in Twi, not only the summary
t = twi_ui.translator(twi)
theme.head(st, t("What did my MP say?"), t("Find out what your MP has said in Parliament, with the record to prove it."))
st.segmented_control("Language", ["English", "Twi"], default="English", key="lang", label_visibility="collapsed")

# 1. Where do you live?
theme.step(st, t("1 · Where do you live?"))
typed = theme.search(st, "where", t("Search"), t("Your town or constituency, e.g. Tamale, Ejisu, Ketu South"),
                     st.session_state.get("place", ""))
st.caption(t("Just type the name of your town. You do not need to know your constituency or your MP."))
if typed is not None:
    st.session_state["place"] = typed
place = st.session_state.get("place", "")
with st.expander(t("Or pick your constituency from a list")):
    regions = constituencies_by_region()
    region = st.selectbox(t("Region"), [""] + list(regions), format_func=lambda r: r or t("Choose a region"))
    if region:
        seat = st.selectbox(t("Constituency"), [""] + regions[region], format_func=lambda s: s or t("Choose a constituency"))
        place = seat or place

if not place.strip():
    st.stop()

svc = service()
found = find_mp(place)
if not found:
    st.warning(t("We could not find a constituency for {place}. Try a nearby district capital, or pick from the list above.").format(place=f"**{place}**"))
    st.stop()

mp = found[0] if len(found) == 1 else st.radio(t("More than one constituency matches. Which one is yours?"), found, format_func=label)

# The MP (a new MP may have no speeches yet: the records end in the latest Daily Report we parsed)
history = svc.seat_mps(mp)
speaker = mp
with st.container(key="mp-card"):
    st.markdown(f"### {mp.name}")
    st.caption(t("{party} · {constituency}, {region} Region · MP since {year}").format(
        party=mp.party, constituency=mp.constituency, region=mp.region, year=svc.since(mp)[:4]))
    if svc.speech_count(mp.mp_id) == 0:
        st.info(t("We have no speeches from {name} yet. Our records run from 2005 to {last}. You can read what earlier MPs for this seat said.").format(name=mp.name, last=svc.last_date))
        earlier = []  # earlier MPs for this seat who have speeches on record
        for m in history:
            if m.mp_id != mp.mp_id and svc.speech_count(m.mp_id) > 0:
                earlier.append(m)
        if not earlier:
            st.stop()
        speaker = st.selectbox(t("Earlier MPs for this seat"), earlier,
                               format_func=lambda m: f"{m.name} ({m.party}), {(m.end_date or 'now')[:4]}")
    st.caption(t("{n} speeches on record from {name}.").format(n=f"{svc.speech_count(speaker.mp_id):,}", name=speaker.name))
first = speaker.name.split()[0]

# More about the MP, before any question (as before #119): the topic chart (decision 0013) and promises (issue #25, decision 0010)
top = topics(speaker.mp_id)[:5] if COUNTS.exists() else []
pledges = svc.promises.get(speaker.mp_id, [])
if top or pledges:
    st.markdown(f"#### {t('More about {name}').format(name=speaker.name)}")
if top:
    with st.expander(t("What {name} spoke about most, year by year").format(name=first)):
        rows = []  # (year, topic, number of speeches), one row per topic per year
        for tp, c in top:
            for y, n in sorted(c.items()):
                rows.append((str(y), tp, n))
        st.bar_chart({"year": [r[0] for r in rows], "topic": [t(r[1]) for r in rows], "speeches": [r[2] for r in rows]},
                     x="year", y="speeches", color="topic")
        st.caption(t("Number of speeches on each topic. AI sorts each speech into one of 15 topics from its opening lines and leaves out procedural ones; when it names a topic, it is right about 6 times in 10 in our tests, so read this as a rough picture."))
STATUS = {"done": "✅ " + t("reported done"), "in_progress": "🚧 " + t("reported in progress"), "not_done": "⛔ " + t("reported not done"),
          "repeated": "🔁 " + t("promised again"), "unclear": "❔ " + t("unclear")}


@st.cache_data
def promise_twi() -> dict:
    """The promise texts in Twi, translated once by scripts/translate_promises.py (data/, not in git)."""
    f = ROOT / "data" / "promises_twi.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def pt(s: str) -> str:
    """A promise text in Twi when the page is in Twi and data/promises_twi.json has it, else as it is."""
    if twi:
        return promise_twi().get(s, s)  # a text with no Twi stays English
    return s


@st.dialog(t("Promises {name} made in Parliament ({n})").format(name=first, n=len(pledges)), width="large")
def promise_list():
    """All the MP's promises, each with what the record says since. Evidence only, never a verdict (decision 0010)."""
    st.caption(t("Found by AI in the speeches and checked against later speeches and the news. We show the evidence; we do not judge whether a promise was kept. News coverage of local projects is patchy, so no news does not mean nothing happened."))
    latest = []  # the label of each promise's latest mention, None if it has none
    for p in pledges:
        if p["followups"]:
            latest.append(p["followups"][-1]["label"])
        else:
            latest.append(None)
    parts = []  # e.g. "✅ reported done 3", in STATUS order, only the labels that occur
    for k, status in STATUS.items():
        count = latest.count(k)
        if count:
            parts.append(f"{status} {count}")
    line = " · ".join(parts)
    if None in latest:
        line += f" · ➖ {t('no later mention found')} {latest.count(None)}"
    st.markdown(line)
    for n, p in enumerate(pledges):
        who = "" if p["promiser"] == "mp" else " " + t("(for the government)")
        last = STATUS[latest[n]] if latest[n] else "➖ " + t("no later mention found")
        with st.container(border=True):
            st.markdown(f"**{p['date'][:4]}: {pt(p['what'])}**{who}")
            st.markdown(f"{t('Latest on record:')} {last}")
            st.caption(f"“{p['sentence']}”")
            for f in p["followups"]:
                u = svc.utts.get(f["utt_id"])
                st.markdown(f"- {f['utt_id'].split(':')[1]}, {t('in Parliament')}: {STATUS[f['label']]}: {pt(f['why'])}"
                            + (f" ({u.speaker_raw})" if u else ""))
            news = saved(p["pledge_id"])
            if news is None and st.button(t("Check the news"), key=f"news{n}"):
                with st.spinner(t("Searching Ghanaian news (about 30 seconds)...")):
                    news, note = svc.news(p)
                if note:
                    st.caption(t(note))
            if news:
                st.markdown(f"- {t('News, checked {date}:').format(date=news['checked_on'])} {news['summary']}")
                for i in news["items"]:
                    st.markdown(f"  - {i['date']}: {STATUS[i['status']]}: [{i['what']}]({i['url']})")


if not pledges:
    st.caption(t("We found no promises by {name} in Parliament. We only keep clear, checkable pledges (\"we will build X by next year\"), and most of those were made by ministers.").format(name=speaker.name))
elif st.button(t("See {name}'s promises and what happened ({n})").format(name=first, n=len(pledges)),
                         icon=":material/fact_check:", type="primary", use_container_width=True):
    promise_list()

# 2. Ask
theme.step(st, t("2 · What do you want to know?"))
topics_list = read_topics(ROOT / "common" / "topics.csv")
question = question_input(t("Search"), topics_list, speaker.mp_id, env("WHISPER_MODEL_DIR"), t,
                          t("What has {name} said about... e.g. roads, galamsey").format(name=first),
                          twi_asr=khaya_asr(env("KHAYA_API_KEY")) if twi and env("KHAYA_API_KEY") else None)
if not question.strip():
    st.stop()
if twi and st.session_state.get(f"source-{speaker.mp_id}") in ("typed", "voice-twi"):  # topics and Whisper are English
    question, twi_note = svc.from_twi(question)
    if question is None:
        st.warning(t(twi_note))
        st.stop()
    st.caption(t("Your question in English, for the search: {q}").format(q=f"*{question}*"))

results = svc.speeches(speaker.mp_id, question, k=8)
if not results:
    st.warning(t("No speech by {name} on record mentions that. Try other words.").format(name=speaker.name))
    st.stop()

answer, note = svc.cited_answer(question, results)
number = {h.utt_id: i for i, (h, _) in enumerate(results, 1)}
if answer:
    answer, partly, checked_note = svc.check_claims(question, answer)
    flags = [c.text in partly for c in answer.claims]  # before translating: partly holds the English texts
    if twi:
        answer, twi_note = svc.to_twi(answer)
        if twi_note:
            st.warning(t(twi_note))
    with st.container(key="answer"):  # the seal stamps the checked summary (app/theme.py)
        theme.stamp(st)
        st.markdown(f"#### {t('In short')}")
        st.write(answer.summary)
        lines = []  # one bullet per claim, with the numbers of the speeches it cites
        for c, f in zip(answer.claims, flags):
            cites = []
            for u in c.utt_ids:
                if u in number:
                    cites.append(f":red[**[{number[u]}]**]")
            line = f"- {c.text} " + " ".join(cites)
            if f:
                line += f" *{t('(partly in the speech: one detail is not)')}*"
            lines.append(line)
        st.markdown("\n".join(lines))
        st.info(t(checked_note) if checked_note else t("Each point was checked against the speech it cites by a second AI model; points the speech does not back are left out. Open the numbered speeches below to check for yourself."), icon=":material/verified:")
elif note:
    st.caption(t(note))

STANCE = {"support": ":blue[●] " + t("backs the government"), "oppose": ":red[●] " + t("criticises the government"),
          "neutral": "○ " + t("no clear side")}  # the deck's colours
leans = svc.stances(question, results)
st.markdown(f"#### {t('What they said')}")
if leans:
    st.info(f"**{t('What the dots mean')}:** {STANCE['support']} · {STANCE['oppose']} · {STANCE['neutral']}. "
            + t("An AI reads each speech for where the speaker stands on the government's handling of your question. It agrees with a stronger AI model on about 8 in 10 speeches, so read the speech to be sure."),
            icon=":material/info:")
if twi:
    st.caption(t("The speeches are the record, so they are shown as spoken, in English. Tap \"Read it in Twi\" under a speech."))
with st.container(key="said"):
    for i, (h, u) in enumerate(results, 1):
        lean = f" · {STANCE[leans[u.utt_id][0]]}" if u.utt_id in leans else ""
        with st.expander(f":red[**[{i}]**] {u.sitting_date} · {u.speaker_raw}{lean}", expanded=i <= 2):
            text = u.text if len(u.text) < 1500 else u.text[:1500] + "…"
            if twi and st.button(t("Read it in Twi"), key=f"tw-{u.utt_id}"):
                with st.spinner(t("Translating...")):
                    tw, tw_note = svc.text_to_twi(text)
                if tw:
                    st.write(tw)
                else:
                    st.warning(t(tw_note))
            st.write(text)
            st.caption(t("Source: Parliament of Ghana Hansard, sitting of {date}").format(date=u.sitting_date)
                       + f" ({'Daily Report' if u.source == 'hansard_pdf' else 'corpus record'} {u.source_ref})")

st.divider()
st.caption("Speeches 2005 to July 2024 come from the Political Debates Corpus (CC BY-NC-ND 4.0), which lost the numbers in the "
           f"original text, so figures may be missing. Later speeches, to {svc.last_date}, come from Parliament's Daily Reports. MP lists: Wikipedia (CC BY-SA 4.0). Towns: GeoNames (CC BY 4.0). Seal: Kontire ne akwamu (Adinkra), drawing by Pablo Busatto (CC BY-SA 4.0). "
           "An Ashesi University ICS554 student project.")
