"""Step 3 of promise tracking (#25, decision 0010): later speeches in Parliament about the same pledge, any speaker.

    uv run python -m pipeline.promises.followups submit    # BM25 top 5 later speeches per pledge -> one Haiku batch
    uv run python -m pipeline.promises.followups collect   # -> data/promises/followups.jsonl

Haiku labels each pair; "unrelated" is dropped (a different road with the same name is the usual case).
"""

import csv
import json
import sys

from common.llm import client
from pipeline.promises.extract import MODEL, OUT, VERIFY, _cid, _results, settings

K = 5
MAX_CHARS = 2500
LABELS = ["done", "in_progress", "not_done", "repeated", "unrelated"]
SYSTEM = (
    "You get a pledge made in Ghana's Parliament and a later speech. Does the later speech report on that same "
    "pledge: the same project in the same place, not just the same sector or programme? label: 'done' (reported finished), 'in_progress', 'not_done' (reported not started, stalled or "
    "abandoned), 'repeated' (the pledge is made again), or 'unrelated' (another project, place or topic, general progress "
    "in the sector, or only a passing mention). When unsure, 'unrelated'. why: under 20 words, from the speech only."
)
SCHEMA = {"type": "object", "properties": {"label": {"type": "string", "enum": LABELS}, "why": {"type": "string"}},
          "required": ["label", "why"], "additionalProperties": False}


def later(pledge: dict, search_fn, k: int = K) -> list[str]:
    hits = search_fn(f"{pledge['what']} {pledge['place'].replace(';', ' ')}", k * 6)
    keep = [h.utt_id for h in hits if h.utt_id.split(":")[1] >= pledge["date"] and h.utt_id != pledge["utt_id"]]
    return keep[:k]


def request(pledge: dict, utt_id: str, text: str, model: str = MODEL) -> dict:
    custom_id = f"{_cid(pledge['pledge_id'])}__{_cid(utt_id)}"
    params = settings(model)  # model, max_tokens, thinking; then the rest in this order
    params["system"] = SYSTEM
    params["messages"] = [{"role": "user", "content": f"Pledge ({pledge['date']}): {pledge['what']}. Places: "
                           f"{pledge['place'] or 'not named'}. Words: {pledge['sentence']}\n\nLater speech "
                           f"({utt_id.split(':')[1]}):\n{text[:MAX_CHARS]}"}]
    params["output_config"] = {"format": {"type": "json_schema", "schema": SCHEMA}}
    return {"custom_id": custom_id, "params": params}


def parse(text: str) -> dict | None:
    out = json.loads(text)
    return None if out["label"] == "unrelated" else out


def _texts(want: set[str]) -> dict[str, str]:
    csv.field_size_limit(sys.maxsize)
    out = {}
    for t in sorted(OUT.parent.glob("utterances_*.csv")):  # later speeches can be in either table
        for r in csv.DictReader(open(t)):
            if r["utt_id"] in want:
                out[r["utt_id"]] = r["text"]
    return out


def submit():
    from pipeline.retrieval.bm25 import search
    pledges = [json.loads(line) for line in open(OUT / "pledges.jsonl")]

    def search_fn(q, k):
        return search(q, k=k)
    pairs = {}  # (pledge_id, later utt_id) -> pledge
    for p in pledges:
        for u in later(p, search_fn):
            pairs[(p["pledge_id"], u)] = p
    texts = _texts({u for _, u in pairs})
    reqs = [request(p, u, texts[u]) for (_, u), p in pairs.items()]
    (OUT / "followup_pairs.jsonl").write_text("".join(json.dumps({"pledge_id": pid, "utt_id": u}) + "\n"
                                                      for pid, u in pairs))
    batch = client().messages.batches.create(requests=reqs)
    (OUT / "followup_batch_id.txt").write_text(batch.id)
    print(f"{len(reqs)} pairs from {len(pledges)} pledges; batch {batch.id}")


def collect():
    pairs = {f"{_cid(r['pledge_id'])}__{_cid(r['utt_id'])}": r for r in map(json.loads, open(OUT / "followup_pairs.jsonl"))}
    kept, failed, cost = [], 0, 0.0
    for r in client().messages.batches.results((OUT / "followup_batch_id.txt").read_text().strip()):
        if r.result.type != "succeeded":
            failed += 1
            continue
        m = r.result.message
        cost += (m.usage.input_tokens * 0.10 + m.usage.output_tokens * 0.50) / 2e6
        if m.stop_reason != "end_turn":  # cut off before the JSON
            failed += 1
            continue
        out = parse("".join(b.text for b in m.content if b.type == "text"))
        if out:  # the pair, with Haiku's label and reason added
            row = dict(pairs[r.custom_id])
            row.update(out)
            kept.append(row)
    (OUT / "followups.jsonl").write_text("".join(json.dumps(f) + "\n" for f in kept))
    print(f"{len(kept)} follow-ups of {len(pairs)} pairs; {failed} failed; ${cost:.2f}")


def verify():
    """Sonnet re-checks the pairs Haiku linked (followups_haiku.jsonl kept); its label replaces Haiku's."""
    fs = (OUT / "followups.jsonl").read_text()
    (OUT / "followups_haiku.jsonl").write_text(fs)
    fs = [json.loads(line) for line in fs.splitlines()]
    pledges = {p["pledge_id"]: p for p in map(json.loads, open(OUT / "pledges.jsonl"))}
    texts = _texts({f["utt_id"] for f in fs})
    batch = client().messages.batches.create(
        requests=[request(pledges[f["pledge_id"]], f["utt_id"], texts[f["utt_id"]], VERIFY) for f in fs])
    (OUT / "followup_verify_batch_id.txt").write_text(batch.id)
    print(f"{len(fs)} follow-ups to re-check; batch {batch.id}")


def collect_verified():
    fs = {f"{_cid(f['pledge_id'])}__{_cid(f['utt_id'])}": f for f in map(json.loads, open(OUT / "followups_haiku.jsonl"))}
    done, cost = _results(client(), "followup_verify_batch_id.txt")
    kept = []
    for cid, text in done.items():
        out = parse(text)
        if out:  # Sonnet's label replaces Haiku's
            row = dict(fs[cid])
            row.update(out)
            kept.append(row)
    (OUT / "followups.jsonl").write_text("".join(json.dumps(f) + "\n" for f in kept))
    print(f"{len(kept)} of {len(fs)} follow-ups confirmed; {len(fs) - len(done)} without an answer; ${cost:.2f}")


if __name__ == "__main__":
    {"submit": submit, "collect": collect, "verify": verify, "collect-verified": collect_verified}[sys.argv[1]]()
