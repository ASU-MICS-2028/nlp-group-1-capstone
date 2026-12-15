"""The training speeches for the small stance model (#83) never touch the test set, and carry no speech text."""

import csv
from pathlib import Path

from common.contracts import STANCES, read_topics

ROOT = Path(__file__).resolve().parents[1]
DISTIL = ROOT / "eval" / "results" / "c-distil"


def test_training_pairs_are_clean():
    pairs = list(csv.DictReader(open(DISTIL / "train_pairs.csv")))
    test = [p["utt_id"] for p in csv.DictReader(open(ROOT / "eval" / "results" / "c-stance" / "pairs.csv"))]
    ids = [p["utt_id"] for p in pairs]
    assert list(pairs[0]) == ["utt_id", "topic"]  # IDs only: the corpus is CC BY-NC-ND
    assert len(ids) == len(set(ids)) == 1980
    assert not {i.split(":")[1] for i in ids} & {i.split(":")[1] for i in test}  # no shared day, so no shared speech
    assert {p["topic"] for p in pairs} == set(read_topics(ROOT / "common" / "topics.csv"))


def test_every_pair_has_one_label_and_no_text():
    pairs, labels = (list(csv.DictReader(open(DISTIL / f"train_{n}.csv"))) for n in ("pairs", "labels"))
    assert list(labels[0]) == ["utt_id", "topic", "stance", "confidence"]
    assert sorted((r["utt_id"], r["topic"]) for r in labels) == sorted((p["utt_id"], p["topic"]) for p in pairs)
    assert {r["stance"] for r in labels} == set(STANCES)
