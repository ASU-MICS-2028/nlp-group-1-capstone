"""Write the BM25 rankings (top 50 per question, MP-filtered) that score.py and the Kaggle run read (#8).

    uv run --with PyStemmer python eval/results/r-retrieval/bm25_rankings.py --data <dir with utterances_corpus.csv>

Uses the existing plain index in <data>/index/bm25/ and builds a stemmed one in <data>/index/bm25_stem/ if missing.
Also writes <data>/kaggle/speeches.csv: utt_id, mp_id, text of every searchable speech (>= 5 words) by the
question set's MPs, the only speeches the Kaggle run embeds. That file is corpus text (CC BY-NC-ND): never commit it.

Reads: eval/questions.csv and <data>/utterances_corpus.csv. Writes: rankings/bm25.csv and rankings/bm25_stem.csv
here, which score.py scores. The GPU run (deploy/modal_gpu.py, the Kaggle copy stayed queued) read
speeches.csv and wrote the dense, hybrid and rerank files in rankings/; run.md has its details.
"""

import argparse
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from common.contracts import read_utterances  # noqa: E402
from pipeline.retrieval import bm25  # noqa: E402

DEPTH = 50  # deep enough for the reranker and for fusion


def write_ranking(path: Path, questions: list[dict], search) -> None:
    """Write the top DEPTH hits of search for every question, filtered to its MP, as qid, rank, utt_id, score.

    Args:
        path: the CSV to write.
        questions: rows of eval/questions.csv.
        search: a BM25Search.search method, called as search(question, mp_id, k).
    """
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["qid", "rank", "utt_id", "score"])
        for q in questions:
            for rank, h in enumerate(search(q["question"], q["mp_id"], DEPTH), 1):
                w.writerow([q["qid"], rank, h.utt_id, f"{h.score:.4f}"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, required=True)
    data = ap.parse_args().data
    questions = list(csv.DictReader(open(ROOT / "eval" / "questions.csv", newline="", encoding="utf-8")))
    if not (data / "index" / "bm25_stem" / "rows.json").exists():
        print("stemmed index:", bm25.build(data / "utterances_corpus.csv", data / "index" / "bm25_stem", stem=True), file=sys.stderr)
    for name, index in (("bm25", "bm25"), ("bm25_stem", "bm25_stem")):
        write_ranking(HERE / "rankings" / f"{name}.csv", questions, bm25.BM25Search(data / "index" / index).search)

    mps = {q["mp_id"] for q in questions}
    (data / "kaggle").mkdir(exist_ok=True)
    with open(data / "kaggle" / "speeches.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["utt_id", "mp_id", "text"])
        n = 0
        for u in read_utterances(data / "utterances_corpus.csv"):
            if u.mp_id in mps and len(u.text.split()) >= bm25.MIN_WORDS:
                w.writerow([u.utt_id, u.mp_id, u.text])
                n += 1
    print(f"kaggle/speeches.csv: {n} speeches by {len(mps)} MPs", file=sys.stderr)
