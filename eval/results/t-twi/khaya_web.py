"""Add Khaya to the 30-question Twi search test (#81) without re-running Claude.

    bash eval/results/t-twi/khaya_curl.sh          # 30 calls to Khaya's web API (free tier) -> khaya_raw.tsv
    uv run python eval/results/t-twi/khaya_web.py  # search with those translations, score

    uv run python eval/results/t-twi/khaya_web.py nllb-3.3b   # the same for any <name>_raw.tsv (NLLB: nllb_modal.py)

The calls were run from Joseph's laptop, with the anonymous token the app.khaya.ai web page uses. Adds "khaya" rows to translations.csv and a "khaya" entry to scores.json; the other
translators' rows are kept as they are.

Each saved reply is fed to pipeline.answer.twi.to_english through saved(), in place of a live translator,
so the English goes through the same steps as in run_eval.py. The gold top 3 is read back from the rows
already in translations.csv, so it is the same English search run_eval.py did.
Reads: <name>_raw.tsv, questions.csv, translations.csv, scores.json and the full speech tables (for search).
Writes: translations.csv and scores.json in place; one progress line per question to stderr (khaya_web.log,
nllb-600m.log, nllb-3.3b.log).
"""

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from sentence_transformers import CrossEncoder  # noqa: E402

from pipeline.answer.twi import to_english  # noqa: E402
from pipeline.retrieval.bm25 import read_tables, search as bm25  # noqa: E402
from pipeline.retrieval.hybrid import APP_RERANKER, reranked_search  # noqa: E402

HERE = Path(__file__).parent
URL = "https://api.khaya.ai/translate/v1/translate"
NAME = sys.argv[1] if len(sys.argv) > 1 else "khaya"
SOURCE = {"khaya": URL, "nllb-600m": "facebook/nllb-200-distilled-600M", "nllb-3.3b": "facebook/nllb-200-3.3B"}[NAME]


RAW = {}  # khaya_raw.tsv from khaya_curl.sh: qid, HTTP code, reply (a JSON string when it worked)
for line in (HERE / f"{NAME}_raw.tsv").read_text(encoding="utf-8").splitlines():
    qid, code, reply = line.split("\t", 2)
    RAW[qid] = (code, reply)


def saved(qid):
    """Return a translator function that answers with the saved reply for this question.

    It has the same shape as the live translators in pipeline.answer.twi (text, src, dst -> English), so
    to_english can use it unchanged.

    Raises (from the returned function):
        RuntimeError: when the saved call did not return HTTP 200.
    """
    def translate(text: str, src: str, dst: str) -> str:
        """The saved reply as a string (a JSON reply that is not a string is passed on as JSON text)."""
        code, reply = RAW[qid]
        if code != "200":
            raise RuntimeError(f"HTTP {code} {reply[:80]}")
        out = json.loads(reply)
        return out if isinstance(out, str) else json.dumps(out)
    return translate


qs = [q for q in csv.DictReader(open(HERE / "questions.csv", encoding="utf-8")) if q["twi"].strip()]
rows = [r for r in csv.DictReader(open(HERE / "translations.csv", encoding="utf-8")) if r["translator"] != NAME]
gold = {r["qid"]: r["gold"].split(";") if r["gold"] else [] for r in rows}
search = reranked_search(bm25, {u.utt_id: u.text for u in read_tables()}, CrossEncoder(APP_RERANKER, device="cpu").predict)

new = []
for q in qs:
    try:
        en, error = to_english(q["twi"], saved(q["qid"])), ""
    except Exception as e:  # a refused call or an empty reply counts as a miss, and is written down
        en, error = "", f"{type(e).__name__}: {e}"[:120]
    got = [h.utt_id for h in search(en, mp_id=q["mp_id"], k=3)] if en else []
    g = gold[q["qid"]]
    new.append({"qid": q["qid"], "case": q["case"], "translator": NAME, "english": en, "error": error,
                "overlap": len(set(g) & set(got)), "of": len(g), "same_top3": bool(g) and set(g) == set(got),
                "gold": ";".join(g), "got": ";".join(got)})
    print(q["qid"], new[-1]["overlap"], en or error, file=sys.stderr)

with open(HERE / "translations.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows + new)
scores = json.loads((HERE / "scores.json").read_text())
scores["by_translator"][NAME] = {
    "same_top3": round(sum(r["same_top3"] for r in new) / len(new), 3),
    "top3_overlap": round(sum(r["overlap"] for r in new) / max(1, sum(r["of"] for r in new)), 3),
    "errors": sum(bool(r["error"]) for r in new), "api": SOURCE}
(HERE / "scores.json").write_text(json.dumps(scores, indent=1) + "\n")
print(json.dumps(scores["by_translator"], indent=1))
