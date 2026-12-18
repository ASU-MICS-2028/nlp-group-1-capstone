"""Train MeMo's memory model on a Kaggle T4 (issue #11): Qwen2.5-1.5B-Instruct + LoRA on the synthetic QA, then a
memorisation probe. Never run it on a laptop (decision 0006). The recorded runs used a Modal L4 through
deploy/modal_gpu.py instead of Kaggle (eval/results/m-memo/run.md).

In a Kaggle notebook (GPU T4, internet on, qa.jsonl attached as a PRIVATE dataset):
    !git clone -b 11-memo https://github.com/ASU-MICS-2028/nlp-group-1-capstone repo
    !pip install -q peft
    !python repo/pipeline/memo/train_kaggle.py --qa /kaggle/input/<dataset>/qa.jsonl --condition 1xN --out /kaggle/working/memo-1xN

Settings are the paper's LoRA ones (App. O) for a 1-2B model, sized to a T4 (issue #11 Plan, section 3). Loss is on the
answer tokens only. A checkpoint is saved after each epoch. The probe asks 200 random training questions; a pair is
right if the answer's first date matches and its word F1 with the training answer is at least 0.5. Gate: >= half right.

Reads: qa.jsonl from make_qa.py. Writes to --out: the adapter and tokenizer, a checkpoint per epoch, probe.jsonl
(corpus text, so it stays in the Kaggle output) and probe_summary.json.
Place in the pipeline: after make_qa.py; answer.py and modal_memory.py load the adapter. The adapters used in the
comparison are rank 64 with 4 epochs: rank 8 x 2 epochs remembered 33 and 35 of 200, the retry 115 of 200
(eval/results/m-rag-vs-memo/run.md).
"""

import argparse
import json
import math
import os
import random
import re
import sys
from collections import Counter
from pathlib import Path

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "0")  # ponytail: one T4 of the two; use accelerate/DDP if time is short
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

BASE = "Qwen/Qwen2.5-1.5B-Instruct"
MAX_LEN, EPOCHS, BATCH, SEED, PROBE = 512, 2, 64, 11, 200
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def pairs(path: Path, condition: str) -> list[tuple[str, str]]:
    """Training pairs from make_qa.py's qa.jsonl: steps b, c and d (a is the draft b replaced); 0xN drops distractors."""
    out = []
    for line in open(path, encoding="utf-8"):
        j = json.loads(line)
        if j["step"] in "bcd" and (condition == "1xN" or j["role"] == "memo"):
            out += [(p["q"], p["a"]) for p in j["pairs"]]
    return out


def f1(pred: str, gold: str) -> float:
    """Word-overlap F1 between two answers, lowercased, counting repeated words."""
    p, g = re.findall(r"\w+", pred.lower()), re.findall(r"\w+", gold.lower())
    common = sum((Counter(p) & Counter(g)).values())
    return 0.0 if not common else 2 * common / (len(p) + len(g))


def remembered(pred: str, gold: str) -> bool:
    """True if the reply gives the training answer's first date and has word F1 >= 0.5 with it.

    The date has to match because it is what links a MeMo claim to a speech; F1 alone would pass a reply with the
    right words and the wrong day.
    """
    d = DATE.search(gold)
    return bool(d) and DATE.search(pred) is not None and DATE.search(pred).group() == d.group() and f1(pred, gold) >= 0.5


def main():
    """Train the LoRA adapter (unless --probe-only), save it, then run the memorisation probe.

    Steps:
      1. Turn each pair into chat-format tokens with encode(); only the answer tokens carry a loss.
      2. Add LoRA (rank --rank, alpha twice the rank, dropout 0.05) to every attention and MLP projection.
      3. Train in fp16 with an effective batch of BATCH (per-device batch times gradient accumulation), learning
         rate 2e-4, constant after a 5% warm-up, saving after each epoch.
      4. Ask PROBE random training questions (seed SEED) with answer.ask and count how many are remembered().
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--qa", type=Path, required=True)
    ap.add_argument("--condition", choices=["1xN", "0xN"], required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--base", default=BASE)
    ap.add_argument("--epochs", type=int, default=EPOCHS)  # the retry: 4 (rank 8 x 2 epochs remembered 33/200)
    ap.add_argument("--rank", type=int, default=8)
    ap.add_argument("--probe-only", action="store_true", help="skip training; probe the adapter already in --out")  # the plan's retry: 64 (alpha stays 2 x rank)
    ap.add_argument("--per-device", type=int, default=8, help="lower to 4 if the T4 runs out of memory")
    a = ap.parse_args()

    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import (AutoModelForCausalLM, AutoTokenizer, DataCollatorForSeq2Seq, Trainer,
                              TrainingArguments)

    from pipeline.memo.answer import ask

    data = pairs(a.qa, a.condition)
    print(f"{len(data)} training pairs ({a.condition})", flush=True)
    tok = AutoTokenizer.from_pretrained(a.base)

    def encode(q, ans):
        """Tokens for one pair: the chat prompt then the answer and <|im_end|>, cut to MAX_LEN.

        The prompt's labels are -100, so the loss is only on the answer.
        """
        prompt = tok.apply_chat_template([{"role": "user", "content": q}], add_generation_prompt=True, tokenize=False)
        p = tok(prompt, add_special_tokens=False)["input_ids"]
        y = tok(ans + "<|im_end|>", add_special_tokens=False)["input_ids"]
        ids = (p + y)[:MAX_LEN]
        return {"input_ids": ids, "attention_mask": [1] * len(ids), "labels": ([-100] * len(p) + y)[:MAX_LEN]}

    if a.probe_only:  # the adapter is already in --out (a run cut off after training)
        from peft import AutoPeftModelForCausalLM
        model = AutoPeftModelForCausalLM.from_pretrained(a.out, torch_dtype=torch.float16).cuda()
    else:
        train = [encode(q, ans) for q, ans in data]
        model = AutoModelForCausalLM.from_pretrained(a.base, torch_dtype=torch.float16).cuda()
        model = get_peft_model(model, LoraConfig(
            r=a.rank, lora_alpha=2 * a.rank, lora_dropout=0.05, task_type="CAUSAL_LM",
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))
        model.print_trainable_parameters()
        steps = math.ceil(len(train) / BATCH) * a.epochs
        args = TrainingArguments(
            output_dir=str(a.out), num_train_epochs=a.epochs, per_device_train_batch_size=a.per_device,
            gradient_accumulation_steps=BATCH // a.per_device, learning_rate=2e-4, lr_scheduler_type="constant_with_warmup",
            warmup_steps=int(0.05 * steps), weight_decay=0.01, fp16=True, logging_steps=10, save_strategy="epoch",
            report_to="none", seed=SEED)
        Trainer(model=model, args=args, train_dataset=train,
                data_collator=DataCollatorForSeq2Seq(tok, padding=True, label_pad_token_id=-100)).train()
        model.save_pretrained(a.out)
        tok.save_pretrained(a.out)

    model.eval()
    probe = random.Random(SEED).sample(data, min(PROBE, len(data)))
    rows = [{"q": q, "gold": g, "pred": ask(model, tok, q)} for q, g in probe]
    for r in rows:
        r["ok"] = remembered(r["pred"], r["gold"])
    with open(a.out / "probe.jsonl", "w", encoding="utf-8") as f:  # corpus text: keep it in the Kaggle output only
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    ok = sum(r["ok"] for r in rows)
    summary = {"condition": a.condition, "base": a.base, "rank": a.rank, "epochs": a.epochs, "pairs": len(data), "probe": len(rows),
               "remembered": ok, "share": round(ok / len(rows), 3), "gate_passed": ok >= len(rows) / 2,
               "mean_f1": round(sum(f1(r["pred"], r["gold"]) for r in rows) / len(rows), 3)}
    (a.out / "probe_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
