"""One native speaker picks the better Twi answer for each question (#81).

    uv run python eval/results/t-twi/prefer.py          # rate: a, b or s (same); q quits, picks up where you left off
    uv run python eval/results/t-twi/prefer.py score    # prefs.csv + key.csv -> prefs.json

For each question the rater sees the English answer and its two Twi translations, labelled only A and B (the order in
sheet.csv is already shuffled, seed 81). Choose the one that says what the English says better, in better Twi.
score: wins per translator, and a two-sided sign test (ties left out) for "could this gap be chance?".

Dropped after 3 questions (run.md): the rater picked the answer in her own dialect each time, which says
nothing about the translation. Kept because prefs.csv is in the folder. Reads sheet.csv and key.csv from
ratings.py make; writes prefs.csv (rate) and prefs.json (score).
"""

import csv
import json
import sys
from math import comb
from pathlib import Path

HERE = Path(__file__).parent
PREFS = HERE / "prefs.csv"


def pairs():
    """Group sheet.csv by question and keep the questions with exactly two Twi answers, as (qid, [row A, row B])."""
    by_q = {}
    for row in csv.DictReader(open(HERE / "sheet.csv", encoding="utf-8")):
        by_q.setdefault(row["qid"], []).append(row)
    return [(qid, rows) for qid, rows in sorted(by_q.items()) if len(rows) == 2]


def rate():
    """Show each unrated pair in the terminal and append the rater's pick to prefs.csv.

    Each pick is flushed at once, so quitting (q) or a crash keeps every pick made so far, and the next
    run starts from the first question not yet in prefs.csv.
    """
    done = {r["qid"] for r in csv.DictReader(open(PREFS, encoding="utf-8"))} if PREFS.exists() else set()
    todo = [p for p in pairs() if p[0] not in done]
    new = not PREFS.exists()
    with open(PREFS, "a", newline="", encoding="utf-8") as f:
        out = csv.writer(f)
        if new:
            out.writerow(["qid", "a_item", "b_item", "choice"])
        for n, (qid, (a, b)) in enumerate(todo, len(done) + 1):
            print(f"\n{'=' * 70}\n{n}/30  {qid}\n\nENGLISH:\n{a['english_answer']}\n")
            print(f"--- A ---\n{a['twi_answer']}\n\n--- B ---\n{b['twi_answer']}\n")
            choice = ""
            while choice not in ("a", "b", "s", "q"):
                choice = input("Better: a, b, s (same), q (quit)? ").strip().lower()
            if choice == "q":
                break
            out.writerow([qid, a["item"], b["item"], choice])
            f.flush()


def score():
    """Count wins per translator through key.csv and run a two-sided sign test, ties left out; write prefs.json."""
    key = {r["item"]: r["translator"] for r in csv.DictReader(open(HERE / "key.csv", encoding="utf-8"))}
    wins, ties = {}, 0
    for r in csv.DictReader(open(PREFS, encoding="utf-8")):
        if r["choice"] == "s":
            ties += 1
            continue
        winner = key[r["a_item"] if r["choice"] == "a" else r["b_item"]]
        wins[winner] = wins.get(winner, 0) + 1
    n, k = sum(wins.values()), max(wins.values(), default=0)
    p = min(1.0, 2 * sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n) if n else 1.0  # two-sided sign test
    result = {"questions": n + ties, "wins": wins, "same": ties, "sign_test_p": round(p, 4)}
    (HERE / "prefs.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    score() if sys.argv[1:] == ["score"] else rate()
