"""Topics over time, zero-shot (#72, decision 0013): each linked speech goes to the nearest of the 15 topics in
common/topics.csv, or to "procedure", by embedding similarity. No training and no labels needed.

    topics(mp_id) -> [(topic, {year: count}), ...]   most-discussed first, from common/topic_counts.csv

The GPU half runs on Modal (deploy/modal_gpu.py):
    python repo/pipeline/stance/topics.py --table /vol/in/utterances_corpus.csv --out /vol/topics
Then, locally: uv run python -m pipeline.stance.topics --counts data/topics --margin <from eval/results/c-topics/margin_bge-base.json>
(the app's counts were made with `--model bge-base --margin 0`, eval/results/c-topics/run.md).

Reads: data/utterances_corpus.csv (or --table) and common/topics.csv; the local step also reads the GPU output.
Writes: on the GPU, sims_<model>.npy and assign_<model>.csv per model in --out (kept in data/topics/, not
committed); locally, common/topic_counts.csv (counts only, no corpus text).
Place in the pipeline: the app's topics chart reads common/topic_counts.csv through topics(). Measured: bge-base
gave 42.5% of 1,808 on-topic speeches their topic, bge-small 27.5% (eval/results/c-topics/run.md).
"""

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from common.contracts import read_topics  # noqa: E402

COUNTS = ROOT / "common" / "topic_counts.csv"
PROCEDURE = "procedure"  # points of order, thanks to the Speaker...: most speeches; not shown in the app
PROCEDURE_TEXT = ("Parliamentary procedure: points of order, the order of business, motions, adjournment, "
                  "thanking the Speaker, the votes and proceedings, and who may speak.")
MODELS = {"bge-small": "BAAI/bge-small-en-v1.5", "bge-base": "BAAI/bge-base-en-v1.5"}
QUERY = "Represent this sentence for searching relevant passages: "  # bge's prefix for the short side
WORDS = 300  # the opening of a speech: about 400 tokens, under the 512 limit


def topic_texts() -> tuple[list[str], list[str]]:
    """The topic names and the texts to embed for them: the 15 topics of common/topics.csv, then "procedure" last.

    Each text is bge's query prefix (QUERY) plus "topic: description", since the topic is the short side of the
    match and the speech the long one.

    Returns:
        (names, texts), in the same order.
    """
    rows = list(csv.DictReader(open(ROOT / "common" / "topics.csv")))
    return ([r["topic"] for r in rows] + [PROCEDURE],
            [QUERY + f"{r['topic']}: {r['description']}" for r in rows] + [QUERY + PROCEDURE_TEXT])


def similarities(texts: list[str], encode, descriptions: list[str]):
    """Cosine of each speech's opening to each topic. `encode(list[str], normalize_embeddings=True) -> array`."""
    import numpy as np

    t = np.asarray(encode(descriptions, normalize_embeddings=True))
    s = np.asarray(encode([" ".join(x.split()[:WORDS]) for x in texts], normalize_embeddings=True, batch_size=256))
    return s @ t.T


def pick(sims, names: list[str], margin: float = 0.0) -> list[tuple[str, float]]:
    """The nearest topic; "procedure" (the last column) only if it beats the best real topic by more than margin."""
    best = sims[:, :-1].argmax(1)
    out = []
    for r, i in enumerate(best):
        proc = sims[r, -1] - sims[r, i] > margin
        out.append((names[-1], float(sims[r, -1])) if proc else (names[i], float(sims[r, i])))
    return out


def assign(texts: list[str], encode, names: list[str], descriptions: list[str], margin: float = 0.0):
    """The nearest topic for each speech, with its cosine: similarities() then pick()."""
    return pick(similarities(texts, encode, descriptions), names, margin)


def count_by_year(rows) -> dict:
    """rows: (utt_id, mp_id, sitting_date, topic). Procedure and unlinked speeches are not counted."""
    out = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    for _, mp, day, topic in rows:
        if mp and topic != PROCEDURE:
            out[mp][topic][int(day[:4])] += 1
    return {m: {t: dict(y) for t, y in ts.items()} for m, ts in out.items()}


def topics(mp_id: str, path: Path = COUNTS) -> list[tuple[str, dict[int, int]]]:
    """One MP's speech counts per topic and year, for the app's chart.

    Args:
        mp_id: the MP.
        path: the counts file; tests pass a small one.

    Returns:
        [(topic, {year: count}), ...], the topic with the most speeches first; [] for an MP with no counts.
    """
    by = defaultdict(dict)
    for r in csv.DictReader(open(path)):
        if r["mp_id"] == mp_id:
            by[r["topic"]][int(r["year"])] = int(r["count"])
    return sorted(by.items(), key=lambda kv: -sum(kv[1].values()))


def _gpu(table: Path, out: Path) -> None:
    """On Modal: embed every linked speech of 5 words or more with both MODELS and save the similarities and topics.

    The similarities are saved (as float16, to halve the file) so the procedure margin can be chosen later without
    the GPU. The topics saved here use margin 0.

    Args:
        table: the utterance table.
        out: the folder for sims_<model>.npy and assign_<model>.csv.

    Raises:
        AssertionError: when topics.csv no longer matches common.contracts.read_topics.
    """
    from sentence_transformers import SentenceTransformer

    from common.contracts import read_utterances

    utts = [u for u in read_utterances(table) if u.mp_id and len(u.text.split()) >= 5]
    names, desc = topic_texts()
    assert names[:-1] == read_topics(ROOT / "common" / "topics.csv")
    out.mkdir(parents=True, exist_ok=True)
    import numpy as np

    for short, name in MODELS.items():
        sims = similarities([u.text for u in utts], SentenceTransformer(name, device="cuda").encode, desc)
        np.save(out / f"sims_{short}.npy", sims.astype(np.float16))  # for choosing the procedure margin (c-topics)
        got = pick(sims, names)
        with open(out / f"assign_{short}.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["utt_id", "topic", "score"])
            w.writerows((u.utt_id, t, f"{s:.4f}") for u, (t, s) in zip(utts, got))
        print(short, len(got), "speeches", flush=True)


def _write_counts(folder: Path, model: str, margin: float, table: Path, out: Path = COUNTS) -> None:
    """Pick each speech's topic again from the saved similarities, with the chosen margin, and write the counts.

    Args:
        folder: the GPU output (data/topics).
        model: "bge-small" or "bge-base".
        margin: how much "procedure" must beat the best real topic by; the app uses 0.
        table: the utterance table, for each speech's MP and date.
        out: the counts file, sorted by MP, topic and year.
    """
    import numpy as np

    from common.contracts import read_utterances

    ids = [r["utt_id"] for r in csv.DictReader(open(folder / f"assign_{model}.csv"))]
    got = pick(np.load(folder / f"sims_{model}.npy").astype(np.float32), topic_texts()[0], margin)
    topic = {u: t for u, (t, _) in zip(ids, got)}
    rows = []  # (utt_id, mp_id, sitting_date, topic) for every speech that was given a topic
    for u in read_utterances(table):
        if u.utt_id in topic:
            rows.append((u.utt_id, u.mp_id, u.sitting_date, topic[u.utt_id]))
    counts = count_by_year(rows)
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["mp_id", "topic", "year", "count"])
        for mp in sorted(counts):
            for t in sorted(counts[mp]):
                for y in sorted(counts[mp][t]):
                    w.writerow([mp, t, y, counts[mp][t][y]])


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--table", type=Path, default=ROOT / "data" / "utterances_corpus.csv")
    a.add_argument("--out", type=Path)
    a.add_argument("--counts", type=Path, help="folder with the GPU output: write common/topic_counts.csv from it")
    a.add_argument("--model", default="bge-base")
    a.add_argument("--margin", type=float, default=0.0, help="chosen in eval/results/c-topics/margin_bge-base.json")
    args = a.parse_args()
    if args.counts:  # locally, from the GPU output
        _write_counts(args.counts, args.model, args.margin, args.table)
    else:  # on Modal
        _gpu(args.table, args.out)
