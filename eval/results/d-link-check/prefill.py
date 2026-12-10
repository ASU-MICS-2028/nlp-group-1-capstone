"""Pre-fill sheet.csv's `correct` column with Opus's judgement, for a person to review and correct (#7).

    uv run python eval/results/d-link-check/prefill.py

Opus sees the printed speaker name, the linked MP, and every MP sitting that day who shares a name word with it,
so it can say "unsure" when the name fits more than one person. Fills only empty cells; the reason goes in `note`.
"""

import csv
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from common.contracts import read_mps  # noqa: E402
from common.llm import MODEL, client, cost_usd  # noqa: E402
from pipeline.data.link_speakers import key, speaker_tokens  # noqa: E402

SYSTEM = ("You check whether a speaker named in Ghana's Hansard is the MP our system linked them to. 'yes' if the "
          "printed name clearly refers to the linked MP; 'no' if it refers to someone else; 'unsure' if it could be "
          "the linked MP or another MP sitting that day. why: under 20 words.")
SCHEMA = {"type": "object", "properties": {"correct": {"type": "string", "enum": ["yes", "no", "unsure"]},
                                           "why": {"type": "string"}}, "required": ["correct", "why"], "additionalProperties": False}
mps = read_mps(ROOT / "common" / "mps.csv")
api = client()


def similar(row):
    words = {key(w) for w in speaker_tokens(row["speaker_raw"]) or row["speaker_raw"].split()}
    day = row["sitting_date"]
    return sorted({f"{m.name} ({m.party}, {m.constituency})" for m in mps
                   if m.start_date <= day <= (m.end_date or "9999") and words & {key(w) for w in m.name.replace("-", " ").split()}})


def judge(row):
    msg = (f"Date: {row['sitting_date']}\nPrinted speaker: {row['speaker_raw']}\nLinked MP: {row['linked_mp']} "
           f"({row['party']}, {row['constituency']})\nMPs sitting that day sharing a name word: {'; '.join(similar(row)) or 'none'}")
    r = api.messages.create(model=MODEL, max_tokens=2000, system=SYSTEM, messages=[{"role": "user", "content": msg}],
                            output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}})
    return json.loads("".join(b.text for b in r.content if b.type == "text")), cost_usd(r.usage)


rows = list(csv.DictReader(open(HERE / "sheet.csv")))
todo = [r for r in rows if not r["correct"].strip()]
with ThreadPoolExecutor(8) as pool:
    got = list(pool.map(judge, todo))
for r, (v, _) in zip(todo, got):
    r["correct"], r["note"] = v["correct"], f"Opus: {v['why']}"
with open(HERE / "sheet.csv", "w", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys())
    w.writeheader()
    w.writerows(rows)
print(f"pre-filled {len(todo)} rows; US${sum(c for _, c in got):.3f}")
