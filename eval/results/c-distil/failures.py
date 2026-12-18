"""Where the small stance model fails on the 120 test pairs (#83): long speeches, and speakers who break the party line.

    uv run python eval/results/c-distil/failures.py > eval/results/c-distil/failures.log

Needs data/distil/speeches.csv (prepare.py). Accuracy against the Opus labels, the model's averaged over its seeds.

Reads: data/distil/speeches.csv (test rows: speech text, party, whether it governs), ../c-stance/labels.csv
(the Opus and Haiku answers), preds/pred_all_s*.csv and preds/pred_speech_only_s*.csv from train.py, and
preds/dev_all_s*.csv for the held-out Daily Reports speeches.
Writes: to stdout (saved as failures.log): the share right per group for the full model, the speech-only
model and Haiku; the pairs every seed got wrong; and, per seed, macro-F1 against Haiku on the held-out
Daily Reports speeches. run.md's "Where it fails" table comes from this log.
"""

from score import HERE, macro_f1, rows

WORDS = 350  # about 512 tokens with the fields: the model never sees the rest of a longer speech


test = {r["id"]: r for r in rows(HERE.parents[2] / "data" / "distil" / "speeches.csv") if r["split"] == "test"}
labels = {r["pair_id"]: r for r in rows(HERE.parent / "c-stance" / "labels.csv")}


def trained(inputs: str) -> list[dict]:
    """Load one input set's test answers, one {pair_id: stance} dict per seed, in seed order."""
    return [{r["pair_id"]: r["stance"] for r in rows(f)} for f in sorted((HERE / "preds").glob(f"pred_{inputs}_s*.csv"))]


models, speech_only = trained("all"), trained("speech_only")


def line(i: str) -> str:  # what the party alone suggests
    """The party line for pair i: "support" if the speaker's party governs, else "oppose"."""
    return "support" if test[i]["governs"] == "yes" else "oppose"


groups = {
    "all": lambda i: True,
    f"speech of {WORDS} words or fewer": lambda i: len(test[i]["text"].split()) <= WORDS,
    f"speech over {WORDS} words": lambda i: len(test[i]["text"].split()) > WORDS,
    "stance follows the party": lambda i: labels[i]["opus"] == line(i),
    "neutral": lambda i: labels[i]["opus"] == "neutral",
    "stance against the party": lambda i: labels[i]["opus"] not in ("neutral", line(i)),
    "neutral, governing side": lambda i: labels[i]["opus"] == "neutral" and test[i]["governs"] == "yes",
    "neutral, opposition": lambda i: labels[i]["opus"] == "neutral" and test[i]["governs"] == "no",
}


def right(preds: list[dict], ids: list[str]) -> float:
    """Share of the pairs in ids that agree with Opus, averaged over the seeds in preds.

    Args:
        preds: one {pair_id: stance} dict per seed (a single dict for Haiku).
        ids: the pair IDs in one group.

    Returns:
        Right answers over (pairs x seeds), between 0 and 1.
    """
    return sum(p[i] == labels[i]["opus"] for p in preds for i in ids) / len(ids) / len(preds)


print(f"{'group':34s} {'n':>4s} {'small':>6s} {'speech only':>12s} {'Haiku':>6s}   ({len(models)} seeds)")
for name, inside in groups.items():
    ids = [i for i in test if inside(i)]
    print(f"{name:34s} {len(ids):4d} {right(models, ids):6.2f} {right(speech_only, ids):12.2f} "
          f"{right([{i: r['haiku'] for i, r in labels.items()}], ids):6.2f}")
wrong = [i for i in test if all(m[i] != labels[i]["opus"] for m in models)]
print("\nwrong in every seed (pair, topic, Opus, small model, words):")
for i in wrong:
    print(i, test[i]["topic"], labels[i]["opus"], "/".join(sorted({m[i] for m in models})), len(test[i]["text"].split()), sep=", ")

print("\nheld-out Daily Reports speeches (2024 to 2026), agreement with Haiku, not Opus:")
for s in (1, 2, 3):
    held = [r for r in rows(HERE / "preds" / f"dev_all_s{s}.csv") if r["utt_id"].startswith("hansard")]
    print(f"seed {s}: macro-F1 {macro_f1([r['haiku'] for r in held], [r['stance'] for r in held]):.3f} on {len(held)}")
