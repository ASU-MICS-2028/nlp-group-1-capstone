"""Fine-tune DeBERTa-v3 on Haiku's stance labels (#83). Runs on Modal (L4), never on a laptop.

    python train.py --data /vol/in/speeches.csv --out /vol/<run> --inputs all            # the model
    python train.py --data ... --out ... --inputs no_date no_party speech_only no_speech  # the ablation

Each input set is trained with three seeds. One day in ten is held out (dev) to choose the epoch; the 120 test speeches
are only predicted, and their answers are not in the data. Writes pred_<inputs>_s<seed>.csv and dev_<inputs>_s<seed>.csv.
"""

import argparse
import csv
import gc
import random
import time
from pathlib import Path

import numpy as np
import torch
from transformers import (AutoModelForSequenceClassification, AutoTokenizer, DataCollatorWithPadding, Trainer,
                          TrainingArguments)

LABELS = ("support", "oppose", "neutral")
INPUTS = ("all", "no_date", "no_party", "speech_only", "no_speech")


def fields(r: dict, inputs: str) -> str:
    """What the model is told besides the speech."""
    out = f"Topic: {r['topic']}."
    if inputs in ("all", "no_party", "no_speech"):
        out += f" Date: {r['date']}. Government: {r['government']}."
    if inputs in ("all", "no_speech"):
        out += f" Speaker: {r['speaker']}, {r['party']}, {'governing party' if r['governs'] == 'yes' else 'opposition'}."
    if inputs == "no_date":  # the party's name, but not whether it governs: that follows from the date
        out += f" Speaker: {r['speaker']}, {r['party']}."
    return out


def macro_f1(gold, pred) -> float:
    f1s = []
    for c in range(len(LABELS)):
        tp = sum((gold == c) & (pred == c))
        f1s.append(2 * tp / (sum(gold == c) + sum(pred == c)) if tp else 0.0)
    return float(np.mean(f1s))


def split_dev(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    """One sitting day in ten is dev, so one debate is never on both sides."""
    days = sorted({r["date"] for r in rows})
    dev_days = set(random.Random(83).sample(days, len(days) // 10))
    return [r for r in rows if r["date"] not in dev_days], [r for r in rows if r["date"] in dev_days]


def run(rows, test, inputs: str, seed: int, args) -> None:
    tok = AutoTokenizer.from_pretrained(args.model)

    def encode(part):
        # 512 tokens is all the model reads: a long speech loses its end, the fields stay whole
        enc = [tok(fields(r, inputs), "" if inputs == "no_speech" else r["text"], truncation="only_second", max_length=512)
               for r in part]
        return [{**e, "labels": LABELS.index(r["label"])} if r["label"] else dict(e) for e, r in zip(enc, part)]

    torch.manual_seed(seed)  # the new classification layer starts at random
    # float32 on purpose: the checkpoint may load as half precision, which turns DeBERTa-v3's training loss into NaN
    model = AutoModelForSequenceClassification.from_pretrained(
        args.model, num_labels=3, id2label=dict(enumerate(LABELS)), label2id={c: i for i, c in enumerate(LABELS)},
        dtype=torch.float32)
    train, dev = split_dev(rows)
    name = f"{inputs}_s{seed}"
    trainer = Trainer(
        model=model, processing_class=tok, data_collator=DataCollatorWithPadding(tok),
        train_dataset=encode(train), eval_dataset=encode(dev),
        compute_metrics=lambda p: {"f1": macro_f1(p.label_ids, p.predictions.argmax(1))},
        args=TrainingArguments(
            output_dir=f"/tmp/{name}", seed=seed, num_train_epochs=args.epochs, learning_rate=2e-5, weight_decay=0.01,
            warmup_steps=100, per_device_train_batch_size=8, per_device_eval_batch_size=32,
            eval_strategy="epoch", save_strategy="epoch", save_total_limit=1, load_best_model_at_end=True,
            metric_for_best_model="f1", logging_steps=50, report_to="none", disable_tqdm=True))
    start = time.time()
    trainer.train()
    for part, kind in ((dev, "dev"), (test, "pred")):
        data = [{k: v for k, v in e.items() if k != "labels"} for e in encode(part)]
        p = torch.softmax(torch.tensor(trainer.predict(data).predictions), 1).numpy()
        with open(args.out / f"{kind}_{name}.csv", "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["utt_id", "haiku", "stance", "confidence"] if kind == "dev" else ["pair_id", "stance", "confidence"])
            for r, q in zip(part, p):
                w.writerow([r["id"]] + [r["label"]] * (kind == "dev") + [LABELS[q.argmax()], f"{q.max():.3f}"])
    print(f"RESULT {name}: train {len(train)}, dev {len(dev)}, best dev macro-F1 {trainer.state.best_metric:.3f}, "
          f"{time.time() - start:.0f} s", flush=True)
    if inputs == "all":
        trainer.save_model(str(args.out / f"model_s{seed}"))
        if seed == args.seeds[0]:
            cpu_speed(trainer.model.to("cpu").eval(), encode(test), tok)


def cpu_speed(model, data, tok) -> None:
    torch.set_num_threads(2)
    start = time.time()
    with torch.no_grad():
        for e in data:
            model(**tok.pad([e], return_tensors="pt"))
    print(f"SPEED cpu, 2 threads, one speech at a time: {(time.time() - start) / len(data):.2f} s a speech", flush=True)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--data", type=Path, required=True)
    a.add_argument("--out", type=Path, required=True)
    a.add_argument("--inputs", nargs="+", choices=INPUTS, default=["all"])
    a.add_argument("--seeds", nargs="+", type=int, default=[1, 2, 3])
    a.add_argument("--epochs", type=int, default=5)
    a.add_argument("--model", default="microsoft/deberta-v3-base")
    args = a.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    all_rows = list(csv.DictReader(open(args.data)))
    for inputs in args.inputs:
        for seed in args.seeds:
            run([r for r in all_rows if r["split"] == "train"], [r for r in all_rows if r["split"] == "test"], inputs, seed, args)
            gc.collect()  # the last model must leave the GPU before the next one loads
            torch.cuda.empty_cache()
