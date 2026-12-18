"""The GPU half of #8, run on a Kaggle T4 (decision 0006): dense, hybrid and reranked rankings for eval/questions.csv.

In a Kaggle notebook (GPU T4, internet on, the private dataset with speeches.csv attached):

    !git clone -b 8-retrieval https://github.com/ASU-MICS-2028/nlp-group-1-capstone repo
    !cd repo && python -m pipeline.retrieval.dense_kaggle --speeches /kaggle/input/<dataset>/speeches.csv --out /kaggle/working

Writes <out>/rankings/<method>.csv (qid, rank, utt_id, score; top 50, MP-filtered) for score.py, <out>/index_<model>/
(the embeddings, corpus-derived: keep out of git) and <out>/kaggle_run.log (timings and GPU, for run.md).
speeches.csv (utt_id, mp_id, text) is written locally by eval/results/r-retrieval/bm25_rankings.py.

The recorded run used a Modal L4 instead (the Kaggle copy stayed queued), through deploy/modal_gpu.py on
7 Dec 2026: 72,716 speeches by the 26 eval MPs, 84,489 windows, about 10 GPU minutes, under US$0.50
(eval/results/r-retrieval/run.md).

Steps: read the stemmed BM25 rankings made on the CPU; for each embedder (bge-small, bge-base) build a dense
index, search every question, and fuse it with BM25 by reciprocal rank fusion (hybrid); then for each
cross-encoder (MiniLM, bge-reranker) rerank the BM25 and the hybrid bge-base top 50. Every ranking except
BM25's own is saved.
"""

import argparse
import csv
import sys
import time
from pathlib import Path

from common.contracts import Hit
from pipeline.retrieval.dense import DenseSearch, build
from pipeline.retrieval.hybrid import rerank, rrf

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "eval" / "results" / "r-retrieval"
EMBEDDERS = {"bge-small": "BAAI/bge-small-en-v1.5", "bge-base": "BAAI/bge-base-en-v1.5"}
RERANKERS = {"minilm": "cross-encoder/ms-marco-MiniLM-L-6-v2", "bge-reranker": "BAAI/bge-reranker-base"}
BM25 = "bm25_stem"  # the better BM25 on CPU (eval/results/r-retrieval/run.md)
DEPTH = 50


def read_ranking(path: Path) -> dict[str, list[Hit]]:
    """Read a rankings CSV into {qid: hits in rank order}."""
    out: dict[str, list[Hit]] = {}
    for r in csv.DictReader(open(path, newline="")):  # rows are already in rank order
        out.setdefault(r["qid"], []).append(Hit(r["utt_id"], float(r["score"])))
    return out


def write_ranking(path: Path, ranking: dict[str, list[Hit]]) -> None:
    """Write {qid: hits} as a rankings CSV (qid, rank from 1, utt_id, score to 6 decimals)."""
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["qid", "rank", "utt_id", "score"])
        for qid, hits in ranking.items():
            w.writerows([qid, i, h.utt_id, f"{h.score:.6f}"] for i, h in enumerate(hits, 1))


def log(f, msg: str) -> None:
    """Print a line and also write it to the open log file at once, so a crashed run keeps its log."""
    print(msg)
    f.write(msg + "\n")
    f.flush()


if __name__ == "__main__":
    import torch
    from sentence_transformers import CrossEncoder

    ap = argparse.ArgumentParser()
    ap.add_argument("--speeches", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    csv.field_size_limit(sys.maxsize)
    speeches = [(r["utt_id"], r["mp_id"], r["text"]) for r in csv.DictReader(open(args.speeches, newline="", encoding="utf-8"))]
    texts = {u: t for u, _, t in speeches}
    questions = list(csv.DictReader(open(ROOT / "eval" / "questions.csv", newline="", encoding="utf-8")))
    (args.out / "rankings").mkdir(parents=True, exist_ok=True)
    logf = open(args.out / "kaggle_run.log", "w")
    log(logf, f"gpu={torch.cuda.get_device_name(0)} speeches={len(speeches)} questions={len(questions)}")

    rankings = {BM25: read_ranking(RESULTS / "rankings" / f"{BM25}.csv")}
    for name, model in EMBEDDERS.items():
        t = time.perf_counter()
        n = build(speeches, args.out / f"index_{name}", model)
        log(logf, f"embed {model}: {n} chunks in {time.perf_counter() - t:.0f} s")
        engine = DenseSearch(args.out / f"index_{name}")
        rankings[f"dense_{name}"] = {q["qid"]: engine.search(q["question"], q["mp_id"], DEPTH) for q in questions}
        rankings[f"hybrid_{name}"] = {q["qid"]: rrf([rankings[BM25].get(q["qid"], []), rankings[f"dense_{name}"][q["qid"]]], DEPTH)
                                      for q in questions}
        del engine
        torch.cuda.empty_cache()

    for name, model in RERANKERS.items():
        ce = CrossEncoder(model, device="cuda", max_length=512)
        for base in (BM25, "hybrid_bge-base"):
            t = time.perf_counter()
            rankings[f"rerank_{name}_{base}"] = {
                q["qid"]: rerank(q["question"], rankings[base].get(q["qid"], []), texts,
                                 lambda pairs: ce.predict(pairs, batch_size=64, show_progress_bar=False), DEPTH)
                for q in questions}
            log(logf, f"rerank {model} over {base} top {DEPTH}: {time.perf_counter() - t:.0f} s")
        del ce
        torch.cuda.empty_cache()

    for name, ranking in rankings.items():
        if name != BM25:
            write_ranking(args.out / "rankings" / f"{name}.csv", ranking)
    log(logf, "done: " + ", ".join(sorted(set(rankings) - {BM25})))
