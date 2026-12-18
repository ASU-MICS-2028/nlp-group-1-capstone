"""Native-speaker ratings of the Twi answers (#81).

    uv run python eval/results/t-twi/ratings.py make     # answers + translations -> sheet.csv (blind) and key.csv
    uv run python eval/results/t-twi/ratings.py score    # filled sheet.csv -> ratings.json

make: one English cited answer per question, written like the app's (app search top 8, Opus), translated by each
translator. The sheet hides which translator wrote which Twi and shuffles the order (fixed seed); key.csv holds the
answer. Raters fill meaning_1, fluency_1 (rater 1) and meaning_2, fluency_2 (rater 2), each 1-5: meaning = the Twi says
what the English says; fluency = it reads like natural Twi. Costs about US$1 of Claude. Khaya only with KHAYA_API_KEY.

score: mean meaning and fluency per translator (both raters together), and how often the raters agree, exactly and
within 1 point.

Reads: questions.csv and the full speech tables (make); sheet.csv and key.csv (score).
Writes: sheet.csv and key.csv (make); ratings.json (score). Khaya was left out of the ratings (run.md).
The two raters were not independent (run.md says why), so the agreement numbers are not two separate judgements.
"""

import csv
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).parent
RATE = ["meaning_1", "fluency_1", "meaning_2", "fluency_2"]


def make():
    """Write one cited answer per question, translate it with each translator, and write the blind sheet and its key.

    Steps:
      1. Search like the app (stemmed BM25 then the MiniLM reranker, top 8, filtered to the MP) for the
         English question, and write an Opus cited answer from those speeches.
      2. Translate the summary and every claim with each translator (pipeline.answer.twi.to_twi). A failed
         translation is written in as "(no translation: ...)", so the rater sees the failure.
      3. Shuffle the versions of each question with seed 81 and number the items, so the order does not
         give away the translator. key.csv maps each item to its translator.
    """
    from sentence_transformers import CrossEncoder

    from common.llm import HAIKU, MODEL, client, cost_usd, env
    from pipeline.answer.cited import answer
    from pipeline.answer.twi import claude, khaya, to_twi
    from pipeline.retrieval.bm25 import read_tables, search as bm25
    from pipeline.retrieval.hybrid import APP_RERANKER, reranked_search

    spent = [0.0]

    class Metered:  # counts what each Claude call costs
        """A stand-in for the Anthropic client that adds each call's cost to spent[0]."""

        def __init__(self):
            """Make the real client; `messages` points back here so callers can use messages.create."""
            self.inner, self.messages = client(), self

        def create(self, **kw):
            """Send the call on, add its cost for the model used, and return the response."""
            r = self.inner.messages.create(**kw)
            spent[0] += cost_usd(r.usage, kw["model"])
            return r

    m = Metered()
    translators = {"haiku": claude(HAIKU, m), "opus": claude(MODEL, m)}
    if env("KHAYA_API_KEY"):
        translators["khaya"] = khaya()
    utts = {u.utt_id: u for u in read_tables()}
    search = reranked_search(bm25, {k: u.text for k, u in utts.items()}, CrossEncoder(APP_RERANKER, device="cpu").predict)
    rng, sheet, key = random.Random(81), [], []
    for q in csv.DictReader(open(HERE / "questions.csv", encoding="utf-8")):
        a = answer(q["english"], search(q["english"], mp_id=q["mp_id"], k=8), utts, client=m)
        english = "\n".join([a.summary] + [f"- {c.text}" for c in a.claims])
        versions = []
        for name, t in translators.items():
            try:
                tw = to_twi(a, t)
                versions.append((name, "\n".join([tw.summary] + [f"- {c.text}" for c in tw.claims])))
            except Exception as e:  # written down as a failed translation, not skipped
                versions.append((name, f"(no translation: {type(e).__name__})"))
        rng.shuffle(versions)
        for name, text in versions:
            item = f"{q['qid']}-{len(sheet) + 1:03d}"
            sheet.append({"item": item, "qid": q["qid"], "english_answer": english, "twi_answer": text, **dict.fromkeys(RATE, "")})
            key.append({"item": item, "translator": name})
        print(q["qid"], f"US${spent[0]:.3f}", file=sys.stderr)
    for name, rows in (("sheet.csv", sheet), ("key.csv", key)):
        with open(HERE / name, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=rows[0].keys())
            w.writeheader()
            w.writerows(rows)
    print(f"{len(sheet)} items for rating; Claude cost US${spent[0]:.3f}")


def score():
    """Average the ratings per translator and measure how often the two raters agree.

    Only items with all four ratings filled count. Meaning and fluency are the mean of both raters'
    scores. Agreement is the share of items where the two scores are equal, and where they are at most
    1 point apart.
    """
    who = {r["item"]: r["translator"] for r in csv.DictReader(open(HERE / "key.csv", encoding="utf-8"))}
    rows = [r for r in csv.DictReader(open(HERE / "sheet.csv", encoding="utf-8")) if all(r[c].strip() for c in RATE)]
    out = {"rated_items": len(rows), "by_translator": {}, "rater_agreement": {}}
    for name in sorted(set(who.values())):
        rs = [r for r in rows if who[r["item"]] == name]
        if rs:
            out["by_translator"][name] = {
                "items": len(rs),
                "meaning": round(sum(int(r["meaning_1"]) + int(r["meaning_2"]) for r in rs) / (2 * len(rs)), 2),
                "fluency": round(sum(int(r["fluency_1"]) + int(r["fluency_2"]) for r in rs) / (2 * len(rs)), 2)}
    for scale in ("meaning", "fluency"):
        gaps = [abs(int(r[f"{scale}_1"]) - int(r[f"{scale}_2"])) for r in rows]
        out["rater_agreement"][scale] = {"exact": round(gaps.count(0) / max(1, len(gaps)), 3),
                                         "within_1": round(sum(g <= 1 for g in gaps) / max(1, len(gaps)), 3)}
    (HERE / "ratings.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"make": make, "score": score}[sys.argv[1]]()
