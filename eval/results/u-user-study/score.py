"""Score the user study (#84) from the Google Form's answers: SUS, task success, trust. Anonymous totals only.

In the form's linked Sheet (team Drive, NLP-GROUP-1/final project/): File > Download > CSV, save it as
data/user_study.csv (git-ignored, never commit it), then:

    uv run python eval/results/u-user-study/score.py > eval/results/u-user-study/scores.json

SUS (Brooke 1996): odd statements score answer - 1, even ones 5 - answer; the sum times 2.5 gives 0 to 100.
About 68 is average; above 80 is good.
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
    return 2.5 * sum(a - 1 if i % 2 == 0 else 5 - a for i, a in enumerate(answers))


def _col(row: dict, text: str) -> str:
    """Google Forms names a grid column '<question> [<statement>]': find it by the statement."""
    return next(v for k, v in row.items() if k.endswith(f"[{text}]") or k == text)


def summary(path: Path) -> dict:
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
