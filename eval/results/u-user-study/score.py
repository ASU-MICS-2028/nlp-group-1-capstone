"""Score the user study (#84) from the Google Form's answers: SUS, task success, trust. Anonymous totals only.

In the form's linked Sheet (team Drive, NLP-GROUP-1/final project/): File > Download > CSV, save it as
data/user_study.csv (git-ignored, never commit it), then:

    uv run python eval/results/u-user-study/score.py > eval/results/u-user-study/scores.json

SUS (Brooke 1996): odd statements score answer - 1, even ones 5 - answer; the sum times 2.5 gives 0 to 100.
About 68 is average; above 80 is good.

An optional first argument names another CSV in place of data/user_study.csv.
Reads: the form's CSV export (one row per form; P5's two people gave one joint form, so 6 people gave 5 rows).
Writes: scores.json (to stdout): forms counted, SUS mean, min and max, each task's done / done with help /
not done counts and median minutes, and the mean, min and max of each trust statement. run.md's tables
come from it; the protocol is protocol.md.
"""

import csv
import json
import statistics
import sys
from pathlib import Path

SUS = [  # the 10 statements, in order, exactly as in the form
    "I think that I would like to use this website frequently.",
    "I found the website unnecessarily complex.",
    "I thought the website was easy to use.",
    "I think that I would need the support of a technical person to be able to use this website.",
    "I found the various functions in this website were well integrated.",
    "I thought there was too much inconsistency in this website.",
    "I would imagine that most people would learn to use this website very quickly.",
    "I found the website very cumbersome to use.",
    "I felt very confident using the website.",
    "I needed to learn a lot of things before I could get going with this website.",
]
TRUST = ["I trust the summary.", "The sources helped me check the summary.", "I would use this before an election."]
RESULTS = {"Done": "done", "Done with help": "done_with_help", "Not done": "not_done"}


def sus(answers: list[int]) -> float:
    """SUS score (0 to 100) from the ten 1-to-5 answers, in form order.

    The odd statements (index 0, 2, ...) are worded for the site and the even ones against it, so odd
    answers count answer - 1 and even answers count 5 - answer; the sum times 2.5 gives 0 to 100.
    """
    return 2.5 * sum(a - 1 if i % 2 == 0 else 5 - a for i, a in enumerate(answers))


def _col(row: dict, text: str) -> str:
    """Google Forms names a grid column '<question> [<statement>]': find it by the statement."""
    return next(v for k, v in row.items() if k.endswith(f"[{text}]") or k == text)


def summary(path: Path) -> dict:
    """Read the form export and work out the SUS, task and trust totals.

    Args:
        path: the CSV downloaded from the form's Sheet.

    Returns:
        {"participants": forms, "sus": {...}, "tasks": {...}, "trust": {...}}.
    """
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    scores = [sus([int(_col(r, s)) for s in SUS]) for r in rows]
    tasks = {}
    for n in range(1, 5):
        results = [r[f"Task {n}: result"] for r in rows]
        tasks[f"Task {n}"] = {**{v: results.count(k) for k, v in RESULTS.items()},
                              "median_minutes": statistics.median(float(r[f"Task {n}: time in minutes"]) for r in rows)}
    trust = {}
    for t in TRUST:
        xs = [int(_col(r, t)) for r in rows]
        trust[t] = {"mean": round(statistics.mean(xs), 2), "min": min(xs), "max": max(xs)}
    return {"participants": len(rows),
            "sus": {"mean": round(statistics.mean(scores), 1), "min": min(scores), "max": max(scores)},
            "tasks": tasks, "trust": trust}


if __name__ == "__main__":
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3] / "data" / "user_study.csv"
    print(json.dumps(summary(src), indent=1))
