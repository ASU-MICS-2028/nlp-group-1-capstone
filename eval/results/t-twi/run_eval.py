"""Search agreement for Twi questions (#81): does each translator's English for a Twi question find the same top 3
speeches as the English original, with the app's search (stemmed BM25 top 50 reranked by MiniLM, decision 0012)?

    uv run python eval/results/t-twi/run_eval.py

"none" searches the Twi as it is (the baseline). Khaya runs only if KHAYA_API_KEY is set. Writes translations.csv and
scores.json next to this file. Costs under US$0.10 of Claude.

The gold for each question is the top 3 that the English original finds, not a set of labelled speeches,
so the score says whether a translation finds the same speeches, not whether they are relevant.
Reads: questions.csv (qid, mp_id, topic, case, english, twi, twi_google) and the full speech tables (read_tables()).
Writes: translations.csv (one row per question and translator: the English, any error, the overlap and
both top-3 lists) and scores.json (same_top3 and top3_overlap per translator, and the cost). khaya_web.py
later adds the Khaya and NLLB rows to both files.
"""

import csv
import json
import sys
from pathlib import Path

from sentence_transformers import CrossEncoder

from common.llm import HAIKU, MODEL, client, cost_usd, env
from pipeline.answer.twi import claude, khaya, to_english
from pipeline.retrieval.bm25 import read_tables, search as bm25
from pipeline.retrieval.hybrid import APP_RERANKER, reranked_search

HERE = Path(__file__).parent
spent = 0.0


class Metered:  # counts what each Claude call costs
    """A stand-in for the Anthropic client that adds each call's cost to the global `spent`."""

    def __init__(self):
        """Make the real client; `messages` points back here so callers can use messages.create."""
        self.inner, self.messages = client(), self

    def create(self, **kw):
        """Send the call on, add its cost for the model used, and return the response."""
        global spent
        r = self.inner.messages.create(**kw)
        spent += cost_usd(r.usage, kw["model"])
        return r


qs = [q for q in csv.DictReader(open(HERE / "questions.csv", encoding="utf-8")) if q["twi"].strip()]
if not qs:
    sys.exit("No Twi questions yet: fill the twi column of questions.csv first.")
m = Metered()
translators = {"none": lambda text, src, dst: text, "haiku": claude(HAIKU, m), "opus": claude(MODEL, m)}
if env("KHAYA_API_KEY"):
    translators["khaya"] = khaya()

texts = {u.utt_id: u.text for u in read_tables()}
search = reranked_search(bm25, texts, CrossEncoder(APP_RERANKER, device="cpu").predict)


def top3(text: str, mp_id: str) -> list[str]:
    """The app's top 3 speech IDs for this text, filtered to the MP."""
    return [h.utt_id for h in search(text, mp_id=mp_id, k=3)]


rows = []
for q in qs:
    gold = top3(q["english"], q["mp_id"])
    for name, t in translators.items():
        try:
            en, error = to_english(q["twi"], t), ""
        except Exception as e:  # an API error or an empty reply counts as a miss, and is written down
            en, error = "", type(e).__name__
        got = top3(en, q["mp_id"]) if en else []
        rows.append({"qid": q["qid"], "case": q["case"], "translator": name, "english": en, "error": error,
                     "overlap": len(set(gold) & set(got)), "of": len(gold), "same_top3": bool(gold) and set(gold) == set(got),
                     "gold": ";".join(gold), "got": ";".join(got)})
    print(q["qid"], " ".join(f"{r['translator']}={r['overlap']}/{r['of']}" for r in rows[-len(translators):]), file=sys.stderr)

with open(HERE / "translations.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)

scores = {"questions": len(qs), "cost_usd": round(spent, 4), "by_translator": {}}
for name in translators:
    rs = [r for r in rows if r["translator"] == name]
    scores["by_translator"][name] = {
        "same_top3": round(sum(r["same_top3"] for r in rs) / len(rs), 3),
        "top3_overlap": round(sum(r["overlap"] for r in rs) / max(1, sum(r["of"] for r in rs)), 3),
        "errors": sum(bool(r["error"]) for r in rs)}
(HERE / "scores.json").write_text(json.dumps(scores, indent=1) + "\n")
print(json.dumps(scores, indent=1))
