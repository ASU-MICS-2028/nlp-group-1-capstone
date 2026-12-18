"""Does the app's claim check (pipeline/answer/verify.py) keep good claims and drop claims their speech does not back?

    uv run python eval/results/j-jev-check/verify_eval.py   # needs TYPESAFE_JEV_API_KEY in .env; a few US cents

The 63 person-checked claims (data/checks/g_claims.csv, #13) are each checked three ways:
own = the speech it really cites; other_topic = a speech cited for a different question (an easy negative);
same_topic = a different speech cited for the same question (a hard negative). Writes ids and verdicts only.

The same question, Q_SUPPORT, and the same DROP set as the app (pipeline/answer/verify.py, decision 0017)
are used, so this measures the app's claim check itself. Negatives are drawn with random.Random(2026).
A claim with no other speech cited for its question gets no same_topic case.
Reads: data/checks/g_claims.csv (git-ignored: it holds speech text).
Writes: verify_eval.jsonl (one line per case: claim, kind, whose speech, the person's label, Jev's verdict)
and verify_eval.json (cases, dropped and marked partly per kind), also printed. run.md's last table comes
from verify_eval.json.
"""

import csv
import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from typesafe_sdk import TypeSafeClient  # noqa: E402

from common.llm import env  # noqa: E402
from pipeline.answer.verify import DROP, MODEL, Q_SUPPORT  # noqa: E402

csv.field_size_limit(sys.maxsize)
rows = list(csv.DictReader(open(ROOT / "data" / "checks" / "g_claims.csv", encoding="utf-8")))
rng = random.Random(2026)
cases = []
for r in rows:
    q = r["claim_id"].split("-")[0]
    cases.append((r, "own", r))
    cases.append((r, "other_topic", rng.choice([x for x in rows if x["claim_id"].split("-")[0] != q])))
    same = [x for x in rows if x["claim_id"].split("-")[0] == q and x["cited_speech"] != r["cited_speech"]]
    if same:
        cases.append((r, "same_topic", rng.choice(same)))

with TypeSafeClient(model=MODEL, api_key=env("TYPESAFE_JEV_API_KEY"), timeout=60.0) as jev:
    def one(case):
        """Ask Jev whether one speech backs one claim; return the ids and Jev's verdict."""
        r, kind, src = case
        a = jev.system_one(state={"question": r["question"], "claim": r["claim"], "speech": src["cited_speech"]},
                           questions=Q_SUPPORT)
        return {"claim_id": r["claim_id"], "kind": kind, "speech_of": src["claim_id"], "person": r["person"],
                "verdict": a.choices["support"].choice}

    with ThreadPoolExecutor(8) as pool:
        out = list(pool.map(one, cases))

(HERE / "verify_eval.jsonl").write_text("".join(json.dumps(o) + "\n" for o in out))
summary = {}
for kind in ("own", "other_topic", "same_topic"):
    xs = [o for o in out if o["kind"] == kind]
    summary[kind] = {"cases": len(xs), "dropped": sum(o["verdict"] in DROP for o in xs),
                     "partly": sum(o["verdict"] == "partly_supports" for o in xs)}
(HERE / "verify_eval.json").write_text(json.dumps(summary, indent=1) + "\n")
print(json.dumps(summary, indent=1))
