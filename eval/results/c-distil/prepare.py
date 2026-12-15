"""Join the labelled speeches and the 120 test speeches to their text and speaker, for train.py (#83).

    uv run python eval/results/c-distil/prepare.py    # writes data/distil/speeches.csv (speech text: never commit)

The test rows have no label: the training job never sees the answers.
"""

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from common.contracts import read_mps, read_utterances  # noqa: E402
from pipeline.stance.stance import MAX_CHARS, government  # noqa: E402

rows = [("train", r["utt_id"], r["utt_id"], r["topic"], r["stance"]) for r in csv.DictReader(open(HERE / "train_labels.csv"))]
rows += [("test", r["pair_id"], r["utt_id"], r["topic"], "") for r in csv.DictReader(open(HERE.parent / "c-stance" / "pairs.csv"))]
want = {r[2] for r in rows}
mps = read_mps(ROOT / "common" / "mps.csv")
utt = {u.utt_id: u for t in ("corpus", "hansard") for u in read_utterances(ROOT / "data" / f"utterances_{t}.csv")
       if u.utt_id in want}
out = ROOT / "data" / "distil" / "speeches.csv"
out.parent.mkdir(exist_ok=True)
with open(out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["split", "id", "topic", "label", "date", "government", "speaker", "party", "governs", "text"])
    for split, row_id, utt_id, topic, label in rows:
        u = utt[utt_id]
        gov = government(u.sitting_date)
        party = next(m.party for m in mps if m.mp_id == u.mp_id and m.start_date <= u.sitting_date <= (m.end_date or "9999"))
        w.writerow([split, row_id, topic, label, u.sitting_date, gov, u.speaker_raw, party,
                    "yes" if gov.startswith(party) else "no", u.text[:MAX_CHARS]])
print(len(rows), "rows,", out.stat().st_size // 1000, "KB")
