"""Step 2 of promise tracking (#25, decision 0010): Haiku reads each candidate sentence and keeps the real pledges.

    uv run python -m pipeline.promises.extract submit    # candidates -> one Batch API job (half price)
    uv run python -m pipeline.promises.extract retry     # resubmit answers that were cut off or failed
    uv run python -m pipeline.promises.extract collect   # results of every batch -> data/promises/pledges.jsonl
    uv run python -m pipeline.promises.extract verify    # Sonnet re-checks Haiku's pledges (pledges_haiku.jsonl kept)
    uv run python -m pipeline.promises.extract collect-verified
Set PROMISES_SOURCE=hansard to run every step on the Daily Reports (#87): data/utterances_hansard.csv -> data/promises_hansard/.

Output stays in data/ (git-ignored): it quotes the corpus, which is CC BY-NC-ND.

Reads: data/utterances_corpus.csv (or utterances_hansard.csv), then the files each step before wrote.
Writes, in data/promises/: candidates.jsonl and batch_id.txt (submit, retry), pledges.jsonl (collect), then
pledges_haiku.jsonl and verify_batch_id.txt (verify) and pledges.jsonl again (collect-verified).
Place in the pipeline: candidates.py finds the sentences; followups.py finds later speeches about each pledge; the
app shows data/promises/pledges.jsonl. Measured: pledge precision 0.875, recall 0.78 within the candidates
(eval/results/p-promises/run.md).
"""

import csv
import json
import os
import sys

from common.contracts import Utterance
from common.llm import ROOT, client
from pipeline.promises.candidates import candidates, sentences

MODEL = "claude-haiku-5-5"  # $0.10 / $0.50 per million tokens; batch halves it
VERIFY = "claude-sonnet-5-5"  # $2 / $10: re-checks only what Haiku kept (Haiku alone: 54% precision, run.md)
PRICE = {MODEL: (0.10, 0.50), VERIFY: (2.00, 10.00)}
SOURCE = os.environ.get("PROMISES_SOURCE", "corpus")  # or "hansard": the Daily Reports (#87)
OUT = ROOT / "data" / ("promises" if SOURCE == "corpus" else f"promises_{SOURCE}")
TABLE = ROOT / "data" / f"utterances_{SOURCE}.csv"
SYSTEM = (
    "You read one sentence from a speech in Ghana's Parliament, with the sentences around it. Decide if the sentence "
    "is a concrete pledge: a promise that a specific, checkable thing will be done, such as a named road, school, "
    "hospital, borehole, payment or appointment, so that a journalist could later find out whether it happened. "
    "Not pledges: plans in ministry language ('the Ministry will continue efforts to...', 'will strengthen capacity'), "
    "conditional or hedged intentions ('where there is a need', 'we might'), promises to the House itself (to brief, "
    "supply details, write a letter), quoting someone else's promise, procedure, questions and opinions. "
    "promiser: 'mp' if the speaker promises it personally or for their constituency, 'government' if they promise it "
    "for the government or a ministry, 'other' otherwise. what: the pledge in under 15 plain words. "
    "place: the towns, districts or regions named, ';'-separated, or ''."
)
SCHEMA = {
    "type": "object",
    "properties": {"is_pledge": {"type": "boolean"}, "promiser": {"type": "string", "enum": ["mp", "government", "other"]},
                   "what": {"type": "string"}, "place": {"type": "string"}},
    "required": ["is_pledge", "promiser", "what", "place"],
    "additionalProperties": False,
}


def find(utterances) -> list[dict]:
    """Every candidate sentence in the speeches, with the sentence before and after it as context.

    Each sentence is passed to candidates() on its own. The context helps Haiku see what "it" or "the road" is.

    Args:
        utterances: Utterances (only linked ones are passed).

    Returns:
        One dict per candidate: pledge_id ("<utt_id>#<n>", n counting from 1 within the speech), utt_id, mp_id,
        speaker, date, sentence and context.
    """
    out = []
    for u in utterances:
        sents, n = sentences(u.text), 0
        for i, s in enumerate(sents):
            if candidates(s):
                n += 1
                out.append({"pledge_id": f"{u.utt_id}#{n}", "utt_id": u.utt_id, "mp_id": u.mp_id,
                            "speaker": u.speaker_raw, "date": u.sitting_date, "sentence": s,
                            "context": " ".join(sents[max(i - 1, 0):i + 2])})
    return out


def _cid(pledge_id: str) -> str:
    """The pledge_id as a Batch API custom_id, which does not allow ":" or "#"."""
    return pledge_id.replace(":", "_").replace("#", "_")


def settings(model: str) -> dict:
    """Thinking off: on Haiku it ran out of tokens before the JSON. Sonnet 5.5 refuses "disabled"."""
    if model == MODEL:
        return {"model": model, "max_tokens": 300, "thinking": {"type": "disabled"}}
    return {"model": model, "max_tokens": 600, "thinking": {"type": "between_tools"}}


def request(c: dict, model: str = MODEL) -> dict:
    """One Batch API request asking the model whether candidate c is a pledge, with the answer forced into SCHEMA.

    Args:
        c: a candidate from find(), or a pledge when Sonnet re-checks it.
        model: MODEL (Haiku) or VERIFY (Sonnet).

    Returns:
        {"custom_id": ..., "params": ...} for messages.batches.create.
    """
    custom_id = _cid(c["pledge_id"])
    params = settings(model)  # model, max_tokens, thinking; then the rest in this order
    params["system"] = SYSTEM
    params["messages"] = [{"role": "user", "content": f"{c['date']}, {c['speaker']}.\nSentence: {c['sentence']}\n"
                                                      f"Around it: {c['context']}"}]
    params["output_config"] = {"format": {"type": "json_schema", "schema": SCHEMA}}
    return {"custom_id": custom_id, "params": params}


def parse(text: str) -> dict | None:
    """The model's JSON answer if it says the sentence is a pledge, else None."""
    out = json.loads(text)
    return out if out["is_pledge"] else None


def _linked():
    """Yield the speeches in TABLE that are linked to an MP; unlinked ones cannot be shown on an MP's page."""
    csv.field_size_limit(sys.maxsize)
    for r in csv.DictReader(open(TABLE)):
        if r["mp_id"]:
            yield Utterance(**r)


def submit():
    """Find the candidates, save them, and send them to Haiku as one batch."""
    OUT.mkdir(parents=True, exist_ok=True)
    cands = find(_linked())
    (OUT / "candidates.jsonl").write_text("".join(json.dumps(c) + "\n" for c in cands))
    batch = client().messages.batches.create(requests=[request(c) for c in cands])
    (OUT / "batch_id.txt").write_text(batch.id)
    print(f"{len(cands)} candidates; batch {batch.id}")


def _results(api, ids: str = "batch_id.txt"):
    """custom_id -> answer text, over every batch in the ids file (one id a line; later batches win).

    Only answers that finished ("end_turn") count; one cut off before the end of the JSON is left out, so
    `retry` sends it again. The cost uses PRICE at half (Batch API), with Sonnet's price for any other model.

    Args:
        api: an Anthropic client.
        ids: the file in OUT holding the batch ids.

    Returns:
        (custom_id -> answer text, cost in US$).
    """
    out, cost = {}, 0.0
    for bid in (OUT / ids).read_text().split():
        for r in api.messages.batches.results(bid):
            if r.result.type == "succeeded":
                m = r.result.message
                i, o = PRICE[m.model] if m.model in PRICE else PRICE[VERIFY]
                cost += (m.usage.input_tokens * i + m.usage.output_tokens * o) / 2e6
                if m.stop_reason == "end_turn":
                    out[r.custom_id] = "".join(b.text for b in m.content if b.type == "text")
    return out, cost


def retry():
    """Send again, as a new batch, every candidate with no finished answer, and add the batch id to batch_id.txt."""
    api = client()
    done, _ = _results(api)
    todo = [c for c in map(json.loads, open(OUT / "candidates.jsonl")) if _cid(c["pledge_id"]) not in done]
    batch = api.messages.batches.create(requests=[request(c) for c in todo])
    with open(OUT / "batch_id.txt", "a") as f:
        f.write("\n" + batch.id)
    print(f"{len(todo)} resubmitted; batch {batch.id}")


def collect():
    """Keep the candidates Haiku calls pledges, with its fields added, in pledges.jsonl, and print the counts."""
    by_cid = {_cid(c["pledge_id"]): c for c in map(json.loads, open(OUT / "candidates.jsonl"))}
    done, cost = _results(client())
    kept = []
    for cid, text in done.items():
        p = parse(text)
        if p:  # a real pledge: the candidate, with Haiku's fields added
            row = dict(by_cid[cid])
            row.update(p)
            kept.append(row)
    (OUT / "pledges.jsonl").write_text("".join(json.dumps(p) + "\n" for p in kept))
    print(f"{len(kept)} pledges of {len(by_cid)} candidates; {len(by_cid) - len(done)} without an answer; ${cost:.2f}")


def verify():
    """Save Haiku's pledges as pledges_haiku.jsonl and send them all to Sonnet as one batch.

    Haiku alone was right on 54% of the pledges it kept (eval/results/p-promises/run.md), so Sonnet re-checks them.
    """
    ps = (OUT / "pledges.jsonl").read_text()
    (OUT / "pledges_haiku.jsonl").write_text(ps)
    batch = client().messages.batches.create(requests=[request(json.loads(line), VERIFY) for line in ps.splitlines()])
    (OUT / "verify_batch_id.txt").write_text(batch.id)
    print(f"{len(ps.splitlines())} pledges to re-check; batch {batch.id}")


def collect_verified():
    """Keep only the pledges Sonnet confirms, with Sonnet's fields, in pledges.jsonl, and print the counts."""
    ps = {_cid(p["pledge_id"]): p for p in map(json.loads, open(OUT / "pledges_haiku.jsonl"))}
    done, cost = _results(client(), "verify_batch_id.txt")
    kept = []
    for cid, text in done.items():
        p = parse(text)
        if p:  # Sonnet agrees it is a pledge: its fields replace Haiku's
            row = dict(ps[cid])
            row.update(p)
            kept.append(row)
    (OUT / "pledges.jsonl").write_text("".join(json.dumps(p) + "\n" for p in kept))
    print(f"{len(kept)} of {len(ps)} pledges confirmed; {len(ps) - len(done)} without an answer; ${cost:.2f}")


if __name__ == "__main__":
    {"submit": submit, "retry": retry, "collect": collect, "verify": verify, "collect-verified": collect_verified}[sys.argv[1]]()
