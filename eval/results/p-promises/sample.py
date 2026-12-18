"""Draw the promise-tracking eval sample (#25). Writes data/promises/label_sheet.csv: corpus text, so it stays in data/.

    uv run python eval/results/p-promises/sample.py

Three parts, one row each, `gold` left empty for a person:
- detect: 100 random candidate sentences (did Haiku keep the real pledges?) and 50 random commitment-sounding
  sentences the keyword filter dropped (what does the filter miss?). gold = yes / no
- link:   50 random (pledge, later speech) pairs. gold = done / in_progress / not_done / repeated / unrelated

Reads: data/promises/candidates.jsonl, pledges.jsonl, followups.jsonl and followup_pairs.jsonl (from
pipeline/promises/), and data/utterances_corpus.csv for the sentences the keyword filter dropped.
Writes: data/promises/label_sheet.csv, 200 rows (100 + 50 + 50) with part, id, machine, gold, text, context.
Next step: score.py judge, then score.py.
"""

import csv
import json
import random
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3]))
from pipeline.promises.candidates import PLEDGE, PROCEDURE, WORK, sentences  # noqa: E402
from pipeline.promises.extract import OUT, _cid  # noqa: E402

SEED = 2026  # 554 drew the sample the prompts were tuned on (run.md)


def main():
    """Draw the three parts with one seeded generator and write the sheet.

    A "dropped" sentence is one the pledge pattern matches but the filter rejects: it has no work word,
    or it has a work word and a procedure word. The same patterns as pipeline/promises/candidates.py are
    used, so these are exactly the sentences the filter threw away. A link pair with no saved label counts
    as "unrelated", which is what the pipeline does with it.
    """
    rng = random.Random(SEED)
    cands = [json.loads(line) for line in open(OUT / "candidates.jsonl")]
    kept = {p["pledge_id"] for p in map(json.loads, open(OUT / "pledges.jsonl"))}
    rows = [{"part": "detect", "id": c["pledge_id"], "machine": "yes" if c["pledge_id"] in kept else "no",
             "text": c["sentence"], "context": c["context"]} for c in rng.sample(cands, 100)]

    csv.field_size_limit(sys.maxsize)
    dropped = [(r["utt_id"], s) for r in csv.DictReader(open(OUT.parent / "utterances_corpus.csv")) if r["mp_id"]
               for s in sentences(r["text"]) if PLEDGE.search(s) and not (WORK.search(s) and not PROCEDURE.search(s))]
    rows += [{"part": "detect", "id": f"{u}~{i}", "machine": "filtered", "text": s, "context": ""}
             for i, (u, s) in enumerate(rng.sample(dropped, 50))]

    pledges = {p["pledge_id"]: p for p in map(json.loads, open(OUT / "pledges.jsonl"))}
    labels = {(f["pledge_id"], f["utt_id"]): f["label"] for f in map(json.loads, open(OUT / "followups.jsonl"))}
    pairs = [json.loads(line) for line in open(OUT / "followup_pairs.jsonl")]
    rows += [{"part": "link", "id": f"{p['pledge_id']}>{p['utt_id']}",
              "machine": labels.get((p["pledge_id"], p["utt_id"]), "unrelated"),
              "text": pledges[p["pledge_id"]]["what"], "context": p["utt_id"]} for p in rng.sample(pairs, 50)]

    with open(OUT / "label_sheet.csv", "w", newline="") as f:
        w = csv.DictWriter(f, ["part", "id", "machine", "gold", "text", "context"])
        w.writeheader()
        w.writerows({**r, "gold": ""} for r in rows)
    print(len(rows), "rows ->", OUT / "label_sheet.csv")


if __name__ == "__main__":
    main()
