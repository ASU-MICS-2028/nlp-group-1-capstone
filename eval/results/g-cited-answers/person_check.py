"""A person checks the judge (#13): is each of the 63 claims supported by the speech it cites?

    uv run python eval/results/g-cited-answers/person_check.py make    # writes data/checks/g_claims.csv (quotes speeches: never commit)
    # fill the `person` column: yes / no / partly, without looking at the judge's verdict
    uv run python eval/results/g-cited-answers/person_check.py score   # writes person.csv (IDs and verdicts only) and person_scores.json
"""

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHEET = ROOT / "data" / "checks" / "g_claims.csv"
MAX_CHARS = 3000  # what the writer and the judge saw


def claims():
    for q in json.load(open(HERE / "scores.json"))["per_question"]:
        for i, c in enumerate(q["claims"], 1):
            yield f"{q['qid']}-c{i}", q, c


def make():
    sys.path.insert(0, str(ROOT))
    from common.contracts import read_utterances

    want = {u for _, _, c in claims() for u in c["utt_ids"]}
    text = {u.utt_id: u.text for u in read_utterances(ROOT / "data" / "utterances_corpus.csv") if u.utt_id in want}
    SHEET.parent.mkdir(parents=True, exist_ok=True)
    with open(SHEET, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["claim_id", "mp_id", "question", "claim", "cited_speech", "person", "note"])
        for cid, q, c in claims():
            speech = "\n\n".join(f"[{u}] {text[u][:MAX_CHARS]}" for u in c["utt_ids"])
            w.writerow([cid, q["mp_id"], q["question"], c["text"], speech, "", ""])
    print(f"wrote {SHEET.relative_to(ROOT)}")


def score():
    judge = {cid: c["supported"] for cid, _, c in claims()}
    rows = [r for r in csv.DictReader(open(SHEET, encoding="utf-8")) if r["person"].strip().lower() in ("yes", "no", "partly")]
    with open(HERE / "person.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["claim_id", "person", "judge_supported"])
        for r in rows:
            w.writerow([r["claim_id"], r["person"].strip().lower(), judge[r["claim_id"]]])
    person_yes = [r["person"].strip().lower() == "yes" for r in rows]
    agree = sum(p == judge[r["claim_id"]] for p, r in zip(person_yes, rows))
    out = {"checked": len(rows), "person_supported": sum(person_yes),
           "person_partly": sum(r["person"].strip().lower() == "partly" for r in rows),
           "judge_supported_on_checked": sum(judge[r["claim_id"]] for r in rows),
           "agreement_person_vs_judge": round(agree / len(rows), 3) if rows else None}
    (HERE / "person_scores.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    {"make": make, "score": score}[sys.argv[1]]()
