"""Score promise tracking (#25) on data/promises/label_sheet.csv (from sample.py).

    uv run python eval/results/p-promises/score.py judge   # Opus fills `opus` where empty (~US$1.50 for 200 rows)
    uv run python eval/results/p-promises/score.py         # scores.json; a person's `gold` beats `opus`

Writes labels.csv here (ids and labels only, no corpus text) and prints scores.json.

Reads: data/promises/label_sheet.csv (sample.py), and for judge also pledges.jsonl and data/utterances_corpus.csv.
judge asks Opus (common.llm.MODEL) at low effort with the pipeline's own prompts (pipeline.promises.extract.SYSTEM
for detect, pipeline.promises.followups.SYSTEM for link), so the judge answers the same question as the machine.
The person's labels came later, through the Jev check (../j-jev-check/run.md). Earlier versions are kept as
labels_v1.csv, labels_v2.csv, scores_v1.json and scores_v2.json.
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
    """Ask Opus for one label from enum, forced by a JSON schema.

    Returns:
        (label, cost in US$).
    """
    schema = {"type": "object", "properties": {"label": {"type": "string", "enum": enum}},
              "required": ["label"], "additionalProperties": False}
    r = client().messages.create(model=MODEL, max_tokens=2000, system=system,
                                 messages=[{"role": "user", "content": content}],
                                 output_config={"effort": "low", "format": {"type": "json_schema", "schema": schema}})
    return json.loads("".join(b.text for b in r.content if b.type == "text"))["label"], cost_usd(r.usage)


def judge():
    """Fill the empty `opus` cells of the sheet, one Opus call per row, and print the cost.

    A detect row is shown the sentence and the sentences around it; a link row is shown the pledge (date,
    what, places, words) and the later speech cut at the pipeline's MAX_CHARS.
    """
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
    """Score the machine against the truth, where truth is the person's `gold` if filled, else `opus`.

    Pledge precision and recall use the 100 candidate rows only; recall is "within candidates" because
    pledges the keyword filter dropped never reach Haiku. The 50 filtered rows give a separate count of
    real pledges the filter dropped. Link precision asks only whether a later speech is about the same
    pledge (any label but "unrelated"); link label accuracy asks for the exact status.
    """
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
        "pledge_precision": round(tp / max(tp + fp, 1), 3),
        "pledge_recall_within_candidates": round(tp / max(tp + fn, 1), 3),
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
