"""A person checks the machine's relevance labels (#62): 50 random (question, speech) pairs, 25 the machine
called relevant and 25 not, shown blind.

    uv run python eval/results/r-question-set/person_check.py make    # writes data/checks/q_pairs.csv (quotes speeches: never commit)
    # fill `person` with yes / no: does this speech answer the question for this MP?
    uv run python eval/results/r-question-set/person_check.py score   # writes person.csv (IDs only) and person_scores.json

Reads: pool.csv (build.py's verdicts), eval/questions.csv and, for make, data/utterances_corpus.csv.
The sheet was also given to ../j-jev-check/jev_check.py, and Joseph decided the rows where the
machines disagreed (../j-jev-check/run.md).
"""

import csv
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHEET = ROOT / "data" / "checks" / "q_pairs.csv"


def make():
    """Draw 25 "yes" and 25 "no" pairs from pool.csv with seed 62, shuffle them so the verdict cannot be guessed from the order, and write the sheet with each speech cut at 4,000 characters."""
    sys.path.insert(0, str(ROOT))
    from common.contracts import read_utterances

    pool = list(csv.DictReader(open(HERE / "pool.csv")))
    rng = random.Random(62)
    pick = rng.sample([r for r in pool if r["relevant"] == "yes"], 25) + rng.sample([r for r in pool if r["relevant"] == "no"], 25)
    rng.shuffle(pick)
    qs = {q["qid"]: q for q in csv.DictReader(open(ROOT / "eval" / "questions.csv"))}
    want = {r["utt_id"] for r in pick}
    text = {u.utt_id: u.text for u in read_utterances(ROOT / "data" / "utterances_corpus.csv") if u.utt_id in want}
    SHEET.parent.mkdir(parents=True, exist_ok=True)
    with open(SHEET, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["check_id", "qid", "utt_id", "mp_id", "question", "speech", "person", "note"])
        for i, r in enumerate(pick, 1):
            q = qs[r["qid"]]
            w.writerow([f"r{i:02d}", r["qid"], r["utt_id"], q["mp_id"], q["question"], text[r["utt_id"]][:4000], "", ""])
    print(f"wrote {SHEET.relative_to(ROOT)}")


def score():
    """Compare the person's yes / no with the machine's verdict; write person.csv and person_scores.json.

    Reports overall agreement and, separately, how many machine "yes" and machine "no" verdicts the
    person upheld, since the two kinds of mistake matter differently.
    """
    machine = {(r["qid"], r["utt_id"]): r["relevant"] for r in csv.DictReader(open(HERE / "pool.csv"))}
    rows = [r for r in csv.DictReader(open(SHEET, encoding="utf-8")) if r["person"].strip().lower() in ("yes", "no")]
    with open(HERE / "person.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["qid", "utt_id", "person", "machine"])
        for r in rows:
            w.writerow([r["qid"], r["utt_id"], r["person"].strip().lower(), machine[r["qid"], r["utt_id"]]])
    pairs = [(r["person"].strip().lower(), machine[r["qid"], r["utt_id"]]) for r in rows]
    yes_m = [p for p, m in pairs if m == "yes"]
    no_m = [p for p, m in pairs if m == "no"]
    out = {"checked": len(pairs), "agreement": round(sum(p == m for p, m in pairs) / len(pairs), 3) if pairs else None,
           "machine_yes_person_yes": f"{yes_m.count('yes')}/{len(yes_m)}", "machine_no_person_no": f"{no_m.count('no')}/{len(no_m)}"}
    (HERE / "person_scores.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    {"make": make, "score": score}[sys.argv[1]]()
