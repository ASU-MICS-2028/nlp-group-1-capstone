"""Zero-shot DeBERTa NLI stance on pairs.csv (#72), run on Modal with the topics job:
    python repo/eval/results/c-stance/nli_modal.py --table /vol/in/utterances_corpus.csv --out /vol/c-run/nli.csv

Each label is a hypothesis; the model picks the one the speech most entails. Writes pair_id, stance, confidence.

It ran inside the c-run GPU job started by deploy/modal_gpu.py (see ../c-topics/run.md), on an L4.
Reads: pairs.csv here and the --table speeches. Only the first 350 words go in, because the model reads
at most 512 tokens. The hypotheses never mention the date, so this method cannot tell which government is meant.
Writes: --out, copied back here as nli.csv, which score.py and ../c-distil/gaps.py read.
"""

import argparse
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from common.contracts import read_utterances  # noqa: E402

MODEL = "MoritzLaurer/deberta-v3-large-zeroshot-v2.0"
HYPOTHESES = {"support": "The speaker supports the government's policy or record on {}.",
              "oppose": "The speaker criticises the government's policy or record on {}.",
              "neutral": "The speaker takes no side on the government's policy on {}."}
WORDS = 350

if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--table", type=Path, required=True)
    a.add_argument("--out", type=Path, required=True)
    args = a.parse_args()
    from transformers import pipeline

    pairs = list(csv.DictReader(open(HERE / "pairs.csv")))
    want = {p["utt_id"] for p in pairs}
    text = {u.utt_id: u.text for u in read_utterances(args.table) if u.utt_id in want}
    clf = pipeline("zero-shot-classification", model=MODEL, device=0)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["pair_id", "stance", "confidence"])
        for p in pairs:
            hyps = {h.format(p["topic"]): k for k, h in HYPOTHESES.items()}
            r = clf(" ".join(text[p["utt_id"]].split()[:WORDS]), candidate_labels=list(hyps), hypothesis_template="{}")
            w.writerow([p["pair_id"], hyps[r["labels"][0]], f"{r['scores'][0]:.3f}"])
    print(len(pairs), "pairs", flush=True)
