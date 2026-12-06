"""Score promise tracking (#25) on data/promises/label_sheet.csv (from sample.py).

    uv run python eval/results/p-promises/score.py judge   # Opus fills `opus` where empty (~US$1.50 for 200 rows)
    uv run python eval/results/p-promises/score.py         # scores.json; a person's `gold` beats `opus`

Writes labels.csv here (ids and labels only, no corpus text) and prints scores.json.
"""

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from common.llm import MODEL, client, cost_usd  # noqa: E402
from pipeline.promises.extract import OUT, SYSTEM as DETECT  # noqa: E402
from pipeline.promises.followups import LABELS, MAX_CHARS, SYSTEM as LINK  # noqa: E402

SHEET = OUT / "label_sheet.csv"
COLS = ["part", "id", "machine", "gold", "opus", "text", "context"]


def _ask(system, content, enum):
    schema = {"type": "object", "properties": {"label": {"type": "string", "enum": enum}},
              "required": ["label"], "additionalProperties": False}
    r = client().messages.create(model=MODEL, max_tokens=2000, system=system,
                                 messages=[{"role": "user", "content": content}],
                                 output_config={"effort": "low", "format": {"type": "json_schema", "schema": schema}})
    return json.loads("".join(b.text for b in r.content if b.type == "text"))["label"], cost_usd(r.usage)


def judge():
    rows = list(csv.DictReader(open(SHEET)))
    csv.field_size_limit(sys.maxsize)
    want = {r["context"] for r in rows if r["part"] == "link"}
    texts = {r["utt_id"]: r["text"] for r in csv.DictReader(open(OUT.parent / "utterances_corpus.csv")) if r["utt_id"] in want}
    pledges = {p["pledge_id"]: p for p in map(json.loads, open(OUT / "pledges.jsonl"))}
    spent = 0.0
    for r in rows:
        if r.get("opus"):
            continue
        if r["part"] == "detect":
            r["opus"], c = _ask(DETECT + " Answer only: is it a concrete pledge?",
                                f"Sentence: {r['text']}\nAround it: {r['context'] or '(not kept)'}", ["yes", "no"])
        else:
            p = pledges[r["id"].split(">")[0]]
            r["opus"], c = _ask(LINK, f"Pledge ({p['date']}): {p['what']}. Places: {p['place'] or 'not named'}. "
                                      f"Words: {p['sentence']}\n\nLater speech:\n{texts[r['context']][:MAX_CHARS]}", LABELS)
        spent += c
    with open(SHEET, "w", newline="") as f:
        w = csv.DictWriter(f, COLS)
        w.writeheader()
        w.writerows({k: r.get(k, "") for k in COLS} for r in rows)
    print(f"judged; ${spent:.2f}")


def score():
    rows = list(csv.DictReader(open(SHEET)))
    for r in rows:
        r["truth"] = r["gold"] or r["opus"]
    det = [r for r in rows if r["part"] == "detect" and r["machine"] != "filtered"]
    tp = sum(r["machine"] == "yes" and r["truth"] == "yes" for r in det)
    fp = sum(r["machine"] == "yes" and r["truth"] == "no" for r in det)
    fn = sum(r["machine"] == "no" and r["truth"] == "yes" for r in det)
    missed = [r for r in rows if r["machine"] == "filtered"]
    link = [r for r in rows if r["part"] == "link"]
    rel = lambda x: x != "unrelated"  # noqa: E731
    out = {
        "labels_by": {"person": sum(bool(r["gold"]) for r in rows), "opus": sum(not r["gold"] for r in rows)},
        "haiku_pledge_precision": round(tp / max(tp + fp, 1), 3),
        "haiku_pledge_recall_within_candidates": round(tp / max(tp + fn, 1), 3),
        "keyword_filter_dropped_real_pledges": f"{sum(r['truth'] == 'yes' for r in missed)} of {len(missed)}",
        "link_same_pledge_precision": round(sum(rel(r["machine"]) and rel(r["truth"]) for r in link)
                                            / max(sum(rel(r["machine"]) for r in link), 1), 3),
        "link_label_accuracy": round(sum(r["machine"] == r["truth"] for r in link) / len(link), 3),
        "n": {"detect": len(det), "filtered": len(missed), "link": len(link)},
    }
    with open(HERE / "labels.csv", "w", newline="") as f:
        w = csv.DictWriter(f, ["part", "id", "machine", "gold", "opus"], extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    judge() if sys.argv[1:] == ["judge"] else score()
