"""Label pairs.csv with Opus 5.5 (the reference) and Haiku 5.5 (the method), same prompt (#72).

    uv run python eval/results/c-stance/label.py

Writes labels.csv (pair_id, opus, haiku, haiku_confidence; no corpus text) and calls.log (cost per call).
"""

import csv
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from common.contracts import read_mps, read_utterances  # noqa: E402
from common.llm import HAIKU, MODEL, client, cost_usd  # noqa: E402
from pipeline.stance.stance import request  # noqa: E402

api = client()
pairs = list(csv.DictReader(open(HERE / "pairs.csv")))
want = {p["utt_id"] for p in pairs}
mps = read_mps(ROOT / "common" / "mps.csv")
utt = {u.utt_id: u for u in read_utterances(ROOT / "data" / "utterances_corpus.csv") if u.utt_id in want}


def one(job):
    p, model = job
    u = utt[p["utt_id"]]
    party = next((m.party for m in mps if m.mp_id == u.mp_id and m.start_date <= u.sitting_date <= (m.end_date or "9999")), None)
    # v3: the speaker and their party too (a 2025 NDC minister blaming the old government read as opposing)
    r = api.messages.create(**request(u.text, p["topic"], model, u.sitting_date, u.speaker_raw, party))
    out = json.loads("".join(b.text for b in r.content if b.type == "text"))
    return p["pair_id"], model, out["stance"], out["confidence"], cost_usd(r.usage, model), r.stop_reason


jobs = [(p, m) for p in pairs for m in (MODEL, HAIKU)]
with ThreadPoolExecutor(8) as pool:
    got = list(pool.map(one, jobs))
with open(HERE / "calls.log", "w") as f:
    for g in got:
        f.write(f"{g[0]} {g[1]} {g[2]} conf={g[3]} usd={g[4]:.5f} stop={g[5]}\n")
    f.write(f"total usd={sum(g[4] for g in got):.3f}\n")
res = {(g[0], g[1]): g for g in got}
with open(HERE / "labels.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["pair_id", "opus", "haiku", "haiku_confidence", "person"])
    for p in pairs:
        w.writerow([p["pair_id"], res[p["pair_id"], MODEL][2], res[p["pair_id"], HAIKU][2],
                    res[p["pair_id"], HAIKU][3], ""])
print(f"US${sum(g[4] for g in got):.3f}")
