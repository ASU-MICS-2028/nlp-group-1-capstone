"""Pick the speeches MeMo memorises (#11): 5 MPs' candidate pools from #9, plus distractor speeches by other MPs.

    PYTHONPATH=. uv run python pipeline/memo/subset.py --data <dir with utterances_corpus.csv>

Writes eval/results/m-memo/subset.csv (IDs only, no corpus text): utt_id, mp_id, role, topic.
- role "memo": every speech in #9's pool (BM25 top 30, keyword scan, random) for the chosen MPs' questions (0xN).
- role "distractor": speeches by OTHER linked MPs that match the same questions' keyword patterns (added for 1xN).
- topic: the topic of the first chosen question whose keyword pattern the speech matches, else empty.
  make_qa.py groups speeches by (mp_id, topic) for cross-speech pairs; it never sees the questions.

Reads: eval/results/r-question-set/spec.csv (each question's MP, topic and keyword pattern), pool.csv (#9's
candidate speeches per question) and <dir>/utterances_corpus.csv.
Place in the pipeline: the first step of MeMo (#11). make_qa.py, answer.py and compare.py all read subset.csv.
The committed file has 2,224 speeches: 1,269 memo and 955 distractors (eval/results/m-memo/run.md).
"""

import argparse
import csv
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SET = ROOT / "eval" / "results" / "r-question-set"
OUT = ROOT / "eval" / "results" / "m-memo" / "subset.csv"
MPS = ("osei-kyei-mensah-bonsu", "anthony-akoto-osei", "cletus-apul-avoka", "joseph-yieleh-chireh",
       "samuel-okudzeto-ablakwa")
N_DISTRACTORS, MIN_WORDS, SEED = 1000, 40, 11


def main():
    """Pick the memo and distractor speeches and write subset.csv.

    Steps:
      1. Take #9's questions for the 5 MPs in MPS, and every pool speech for them: these are the memo speeches.
      2. Scan the whole corpus once. A memo speech gets the topic of the first question whose pattern matches it.
         A speech by another linked MP, at least MIN_WORDS words long, that matches a question's pattern is a
         near miss for that question.
      3. Draw the same number of near misses for each question (N_DISTRACTORS split evenly, seed SEED), so every
         topic gets distractors. A speech drawn for two questions is kept once.
      4. Write the rows sorted by utt_id and print the counts.

    Raises:
        AssertionError: when a pool speech is missing from the corpus.
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=ROOT / "data")
    a = ap.parse_args()
    csv.field_size_limit(sys.maxsize)

    spec = [q for q in csv.DictReader(open(SET / "spec.csv", encoding="utf-8")) if q["mp_id"] in MPS]
    qids = {q["qid"] for q in spec}
    memo = {r["utt_id"] for r in csv.DictReader(open(SET / "pool.csv", encoding="utf-8")) if r["qid"] in qids}
    rxs = [(q["topic"], re.compile(q["pattern"])) for q in spec]

    rows, others = {}, {q["qid"]: [] for q in spec}
    for u in csv.DictReader(open(a.data / "utterances_corpus.csv", encoding="utf-8")):
        topic = ""  # the topic of the first question whose pattern matches
        for t, rx in rxs:
            if rx.search(u["text"]):
                topic = t
                break
        if u["utt_id"] in memo:
            rows[u["utt_id"]] = [u["utt_id"], u["mp_id"], "memo", topic]
        elif u["mp_id"] and u["mp_id"] not in MPS and len(u["text"].split()) >= MIN_WORDS:
            for q in spec:  # a speech can be a near miss for several questions; dedup below
                if re.search(q["pattern"], u["text"]):
                    others[q["qid"]].append([u["utt_id"], u["mp_id"], "distractor", q["topic"]])
    assert len(rows) == len(memo), "a pool speech is missing from the corpus"

    rng, per_q = random.Random(SEED), N_DISTRACTORS // len(spec) + 1
    for qid in sorted(others):  # the same number per question, so every topic gets near misses
        for r in rng.sample(others[qid], min(per_q, len(others[qid]))):
            rows.setdefault(r[0], r)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["utt_id", "mp_id", "role", "topic"])
        w.writerows(sorted(rows.values()))
    n = 0  # memo speeches; the rest are distractors
    for r in rows.values():
        if r[2] == "memo":
            n += 1
    print(f"{len(spec)} questions, {n} memo speeches, {len(rows) - n} distractors", file=sys.stderr)


if __name__ == "__main__":
    main()
