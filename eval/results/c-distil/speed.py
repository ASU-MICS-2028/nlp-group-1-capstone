"""How long the small stance model takes per speech without a GPU (#83). Run on Modal, not on a laptop.

    CUDA_VISIBLE_DEVICES= python speed.py --data /vol/in/speeches.csv --model /vol/distil-all/model_s1

The GPU must be hidden: transformers otherwise loads GPU-only code that crashes on the CPU.

Run inside the Modal job (deploy/modal_gpu.py), from this folder, after train.py saved model_s1.
Reads: the test rows of the uploaded speeches.csv (prepare.py) and a saved model folder.
Writes: one "SPEED" line to stdout (it is in distil-all.log). Uses 2 threads and one speech at a time,
with the same fields and 512-token cut as train.py, so the time is what the app would see on a small CPU.
"""

import argparse
import csv
import time

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from train import fields

if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--data", required=True)
    a.add_argument("--model", required=True)
    args = a.parse_args()
    torch.set_num_threads(2)
    tok = AutoTokenizer.from_pretrained(args.model)
    model = AutoModelForSequenceClassification.from_pretrained(args.model, dtype=torch.float32).eval()
    test = [r for r in csv.DictReader(open(args.data)) if r["split"] == "test"]
    start = time.time()
    with torch.no_grad():
        for r in test:
            model(**tok(fields(r, "all"), r["text"], truncation="only_second", max_length=512, return_tensors="pt"))
    print(f"SPEED cpu, 2 threads, one speech at a time: {(time.time() - start) / len(test):.3f} s a speech, {len(test)} speeches")
