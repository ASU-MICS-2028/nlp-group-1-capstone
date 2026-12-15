"""Label train_pairs.csv with Haiku 5.5, the app's own stance prompt (#83). Costs money: stops at US$0.50 in all.

    uv run python eval/results/c-distil/label.py 100    # a pilot: the first 100 not labelled yet
    uv run python eval/results/c-distil/label.py        # the rest

Each answer is saved as it arrives, so a crash loses nothing: run it again and it carries on.
Writes train_labels.csv (no speech text) and calls.log (one line per call, with its cost).
"""

import csv
import json
import sys
import threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from common.contracts import read_mps, read_utterances  # noqa: E402
from common.llm import HAIKU, DailyCapped, client, cost_usd  # noqa: E402
from pipeline.stance.stance import request  # noqa: E402

CAP_USD = 0.50  # what Joseph approved for #83
LABELS, CALLS = HERE / "train_labels.csv", HERE / "calls.log"

# The ledger counts spend per day; a fixed "day" makes the cap cover the whole run, restarts included
api = DailyCapped(client, CAP_USD, ROOT / "data" / "distil_spend.json", today=lambda: "c-distil")
if not LABELS.exists():
    LABELS.write_text("utt_id,topic,stance,confidence\n")
done = {r["utt_id"] for r in csv.DictReader(open(LABELS))}
limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
todo = [p for p in csv.DictReader(open(HERE / "train_pairs.csv")) if p["utt_id"] not in done][:limit]
want = {p["utt_id"] for p in todo}
mps = read_mps(ROOT / "common" / "mps.csv")
utt = {u.utt_id: u for t in ("corpus", "hansard") for u in read_utterances(ROOT / "data" / f"utterances_{t}.csv")
       if u.utt_id in want}
lock = threading.Lock()


def one(p):
    u = utt[p["utt_id"]]
    party = next((m.party for m in mps if m.mp_id == u.mp_id and m.start_date <= u.sitting_date <= (m.end_date or "9999")), None)
    r = api.create(**request(u.text, p["topic"], HAIKU, u.sitting_date, u.speaker_raw, party))
    try:
        out = json.loads("".join(b.text for b in r.content if b.type == "text"))
    except ValueError:  # a refusal or a cut-off answer: logged, and left without a label
        out = {"stance": "failed", "confidence": 0}
    with lock:
        with open(CALLS, "a") as f:
            f.write(f"{u.utt_id} {out['stance']} conf={out['confidence']} usd={cost_usd(r.usage, HAIKU):.6f} stop={r.stop_reason}\n")
        if out["stance"] != "failed":
            with open(LABELS, "a", newline="") as f:
                csv.writer(f, lineterminator="\n").writerow([u.utt_id, p["topic"], out["stance"], out["confidence"]])


with ThreadPoolExecutor(8) as pool:
    list(pool.map(one, todo))
calls = [line.split() for line in open(CALLS)]
print(len(calls), "calls, US$%.3f" % sum(float(c[3][4:]) for c in calls), Counter(c[1] for c in calls))
