import csv
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("us", Path(__file__).parents[1] / "eval/results/u-user-study/score.py")
us = importlib.util.module_from_spec(spec)
spec.loader.exec_module(us)


def test_sus_all_best_answers_is_100_and_all_neutral_is_50():
    assert us.sus([5, 1, 5, 1, 5, 1, 5, 1, 5, 1]) == 100.0
    assert us.sus([3] * 10) == 50.0
    assert us.sus([1, 5, 1, 5, 1, 5, 1, 5, 1, 5]) == 0.0


def test_summary_reads_a_google_forms_export(tmp_path):
    grid = "System Usability Scale"
    head = (["Timestamp", "Participant ID"] + [f"{grid} [{s}]" for s in us.SUS]
            + [f"Trust [{t}]" for t in us.TRUST] + [f"Task {n}: result" for n in range(1, 5)]
            + [f"Task {n}: time in minutes" for n in range(1, 5)])
    rows = [["t", "P1"] + ["5", "1"] * 5 + ["4", "5", "3"] + ["Done", "Done with help", "Not done", "Done"] + ["2", "3", "4", "1"],
            ["t", "P2"] + ["3"] * 10 + ["2", "3", "4"] + ["Done", "Done", "Done", "Not done"] + ["1", "2", "3", "5"]]
    f = tmp_path / "answers.csv"
    with open(f, "w", newline="") as fh:
        csv.writer(fh).writerows([head] + rows)
    out = us.summary(f)
    assert out["participants"] == 2
    assert out["sus"] == {"mean": 75.0, "min": 50.0, "max": 100.0}
    assert out["tasks"]["Task 1"] == {"done": 2, "done_with_help": 0, "not_done": 0, "median_minutes": 1.5}
    assert out["trust"]["I trust the summary."] == {"mean": 3.0, "min": 2, "max": 4}
