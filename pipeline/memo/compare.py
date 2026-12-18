"""RAG vs MeMo on the same 22 questions (issue #11, scoring as planned in #10).

    uv run python -m pipeline.memo.compare rag                       # local: BM25 + cited.py, 3 RAG systems
    uv run --with modal modal deploy pipeline/memo/modal_memory.py             # the memory model on a Modal GPU
    uv run --with modal python -m pipeline.memo.compare memo 1xN           # local executive, remote memory model
    uv run python -m pipeline.memo.compare judge-submit              # Opus judges, one Batch API job
    uv run python -m pipeline.memo.compare score                     # -> scores.json

Systems: memo-1xN, memo-0xN; rag-1xN and rag-0xN search every speech in the subset (no MP filter, or robustness
would be trivial); rag-1xN-filtered is what the app does. Every question names its MP, for every system.
Accuracy: Opus judges the answer against the question's relevant speeches; a question with no relevant speech is
correct only if the system gives no claim. A claim is faithful if its cited speech or a relevant speech supports it,
traceable if its own citation (RAG's utt_id, MeMo's MP + date lookup) supports it.

Two more commands: `compare rejudge` sends the v2 judge calls again but skips the citation checks, which v2 did not
change (run.md, "Judge versions"); `judge-submit --dry-run` prints the expected cost and sends nothing.
Reads: eval/questions.csv, common/mps.csv, eval/results/m-memo/subset.csv, data/utterances_corpus.csv, the
predictions files below and data/memo/judge_batch_id.txt.
Writes: eval/results/m-rag-vs-memo/predictions_rag.jsonl and predictions_memo-<1xN|0xN>.jsonl, data/memo/
judge_batch_id.txt (one Batch API id a line), verdicts.json, and the scores as JSON on the terminal (saved as
scores.json).
Place in the pipeline: the last step of MeMo (#11). It uses answer.py and modal_memory.py for MeMo, and
pipeline/answer/cited.py with BM25 for RAG. eval/results/m-rag-vs-memo/run.md reports scores.json.
"""

import csv
import json
import sys
from pathlib import Path

from common.contracts import Hit, read_mps

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "eval" / "results" / "m-rag-vs-memo"
SUBSET = ROOT / "eval" / "results" / "m-memo" / "subset.csv"
MAX_CHARS = 1500  # per speech shown to the judge
MAX_RELEVANT = 6  # the ones the answer used come first (v1 took the first 5 by date: run.md)
K = 8
ADAPTER = {"1xN": "memo-1xN-r64", "0xN": "memo-0xN-r64"}  # rank 8 x 2 epochs failed the probe (run.md)
ACC = {"type": "object", "additionalProperties": False, "required": ["label"],
       "properties": {"label": {"type": "string", "enum": ["correct", "partly", "wrong"]}}}
YES = {"type": "object", "additionalProperties": False, "required": ["label"],
       "properties": {"label": {"type": "string", "enum": ["yes", "no"]}}}
ACC_SYSTEM = ("You grade an answer about what a Ghanaian MP said in Parliament, against the speeches that answer the "
              "question. 'correct': its claims are right and cover the main point; 'partly': some right, some missing "
              "or wrong; 'wrong': mostly wrong, made up, or a refusal when the speeches do answer it.")
YES_SYSTEM = "Do the speeches given directly support the claim, including who said it? Answer yes or no."


def questions() -> list[dict]:
    """The 22 questions about the 5 subset MPs (subset.MPS), each prefixed with the MP's name and seat.

    The prefix is added for every system, so RAG and MeMo get the same question; MeMo needs the name to ask about
    the right MP.

    Returns:
        One dict per question: qid, mp_id, relevant (the utt_ids eval/questions.csv marks relevant, maybe none)
        and prompt.
    """
    from pipeline.memo.subset import MPS
    mps = {m.mp_id: m for m in read_mps(ROOT / "common" / "mps.csv") if m.mp_id in MPS}  # latest row wins
    out = []
    for r in csv.DictReader(open(ROOT / "eval" / "questions.csv", encoding="utf-8")):
        if r["mp_id"] in MPS:
            m = mps[r["mp_id"]]
            out.append({"qid": r["qid"], "mp_id": r["mp_id"], "relevant": [u for u in r["relevant_utt_ids"].split(";") if u],
                        "prompt": f"{m.name}, MP for {m.constituency}: {r['question']}"})
    return out


def _speeches(ids, texts) -> str:
    """The speeches shown to the judge: "[utt_id]" and the first MAX_CHARS characters of each one we have."""
    return "\n\n".join(f"[{u}]\n{texts[u][:MAX_CHARS]}" for u in ids if u in texts)


def _req(cid, system, content, schema):
    """One Batch API request: Opus 5.5, effort low, the answer forced into the given JSON schema."""
    return {"custom_id": cid, "params": {"model": "claude-opus-5-5", "max_tokens": 1500, "system": system,
                                         "messages": [{"role": "user", "content": content}],
                                         "output_config": {"effort": "low", "format": {"type": "json_schema", "schema": schema}}}}


def judge_requests(pred: dict, q: dict, texts: dict) -> list[dict]:
    """All the judge calls for one answer.

    Steps:
      1. Accuracy (only if the question has relevant speeches): the whole answer against up to MAX_RELEVANT
         relevant speeches, the ones the answer cited first. v1 showed the first 5 by date and marked right
         answers built from later speeches wrong, which is why v2 puts the cited ones first.
      2. Per claim, "cited": does the speech the claim cites support it? This is traceability.
      3. Per claim, "rel": do the relevant speeches support it? Together with "cited", this is faithfulness.
    A check with no speech to show is not sent.

    Args:
        pred: one line of a predictions file (system, qid, summary, claims).
        q: the question, as from questions().
        texts: utt_id -> speech text.

    Returns:
        Batch API requests, with custom_ids "<system>__<qid>__acc" and "<system>__<qid>__<claim>__cited|rel".
    """
    base = f"{pred['system']}__{pred['qid']}"

    def rel_for(used):
        """The relevant speeches with those in `used` first, cut to MAX_RELEVANT."""
        return ([u for u in q["relevant"] if u in used] + [u for u in q["relevant"] if u not in used])[:MAX_RELEVANT]
    rel = rel_for({u for c in pred["claims"] for u in c["utt_ids"]})
    answer = pred.get("summary", "") + "\n" + "\n".join(f"- {c['text']}" for c in pred["claims"])
    reqs = [_req(f"{base}__acc", ACC_SYSTEM, f"Question: {q['prompt']}\n\nAnswer:\n{answer}\n\nSpeeches:\n"
                 f"{_speeches(rel, texts)}", ACC)] if rel else []
    for i, c in enumerate(pred["claims"]):
        cited = [u for u in c["utt_ids"] if u in texts]
        for kind, ids in (("cited", cited), ("rel", rel_for(set(cited)) if rel else [])):
            if ids:
                reqs.append(_req(f"{base}__{i}__{kind}", YES_SYSTEM, f"Claim: {c['text']}\n\nSpeeches:\n"
                                 f"{_speeches(ids, texts)}", YES))
    return reqs


def score(preds: list[dict], qs: dict, v: dict) -> dict:
    """Turn the judge verdicts into accuracy, faithful and traceable counts per system.

    A question with no relevant speech is correct only if the system gave no claim (it should refuse). A missing
    accuracy verdict counts as wrong. A claim is traceable if its cited check says yes, and faithful if either its
    cited or its relevant check says yes.

    Args:
        preds: every prediction, from _preds().
        qs: qid -> question, from questions().
        v: custom_id -> label ("correct", "partly", "wrong", "yes" or "no"), from verdicts.json.

    Returns:
        system -> {"accuracy": {correct, partly, wrong, n}, "faithful": "f/claims", "traceable": "t/claims"}.
    """
    out = {}
    for p in preds:
        s = out.setdefault(p["system"], {"accuracy": {"correct": 0, "partly": 0, "wrong": 0, "n": 0}, "f": 0, "t": 0, "c": 0})
        base = f"{p['system']}__{p['qid']}"
        if qs[p["qid"]]["relevant"]:
            label = v.get(f"{base}__acc", "wrong")
        else:
            label = "wrong" if p["claims"] else "correct"
        s["accuracy"][label] += 1
        s["accuracy"]["n"] += 1
        for i, _ in enumerate(p["claims"]):
            cited = v.get(f"{base}__{i}__cited") == "yes"
            s["c"] += 1
            s["t"] += cited
            s["f"] += cited or v.get(f"{base}__{i}__rel") == "yes"
    return {name: {"accuracy": s["accuracy"], "faithful": f"{s['f']}/{s['c']}", "traceable": f"{s['t']}/{s['c']}"}
            for name, s in out.items()}


def _subset(condition: str) -> dict[str, str]:
    """utt_id -> mp_id for the speeches in this condition."""
    return {r["utt_id"]: r["mp_id"] for r in csv.DictReader(open(SUBSET, encoding="utf-8"))
            if condition == "1xN" or r["role"] != "distractor"}


def _texts(ids: set[str]) -> dict[str, str]:
    csv.field_size_limit(sys.maxsize)
    return {r["utt_id"]: r["text"] for r in csv.DictReader(open(ROOT / "data" / "utterances_corpus.csv", encoding="utf-8"))
            if r["utt_id"] in ids}


def _write(path: Path, preds: list[dict]):
    """Write predictions as JSON lines."""
    path.write_text("".join(json.dumps(p) + "\n" for p in preds))


def rag():
    """Answer the 22 questions with the three RAG systems and write predictions_rag.jsonl.

    For each system a BM25 index (pipeline/retrieval/bm25.py's tokens) is built over the speeches of that condition.
    rag-1xN and rag-0xN search every speech, with no MP filter, or the distractors would never be found;
    rag-1xN-filtered keeps only the MP's own speeches, as the app does. The top K hits with a score above 0 go to
    cited.py's answer, which calls Opus (paid).
    """
    import bm25s
    from pipeline.answer.cited import answer
    from pipeline.retrieval.bm25 import _tokens
    from common.contracts import read_utterances
    qs = questions()
    want = set(_subset("1xN")) | {u for q in qs for u in q["relevant"]}
    utts = {u.utt_id: u for u in read_utterances(ROOT / "data" / "utterances_corpus.csv") if u.utt_id in want}
    preds = []
    for system, cond, filtered in (("rag-1xN", "1xN", False), ("rag-0xN", "0xN", False), ("rag-1xN-filtered", "1xN", True)):
        ids = [u for u in _subset(cond) if u in utts]
        index = bm25s.BM25()
        index.index(_tokens([utts[u].text for u in ids]), show_progress=False)
        for q in qs:
            pool = [i for i, u in enumerate(ids) if not filtered or utts[u].mp_id == q["mp_id"]]
            scores = index.get_scores(_tokens([q["prompt"]])[0])
            best = sorted(pool, key=lambda i: -scores[i])[:K]
            a = answer(q["prompt"], [Hit(ids[i], float(scores[i])) for i in best if scores[i] > 0], utts)
            preds.append({"system": system, "qid": q["qid"], "summary": a.summary,
                          "claims": [{"text": c.text, "utt_ids": list(c.utt_ids)} for c in a.claims]})
            print(system, q["qid"], len(a.claims), flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    _write(OUT / "predictions_rag.jsonl", preds)


def memo(condition: str):
    """Answer the 22 questions with MeMo and write predictions_memo-<condition>.jsonl.

    The memory model for the condition (ADAPTER) runs on Modal, so modal_memory.py must be deployed first. Each
    prediction keeps the trace: the questions the executive asked and the memory model's replies.

    Args:
        condition: "1xN" (trained with the distractor speeches) or "0xN" (without).
    """
    from pipeline.memo.answer import memo_answer
    from pipeline.memo.modal_memory import remote_memory
    memory, preds = remote_memory(ADAPTER[condition]), []
    for q in questions():
        trace = []
        a = memo_answer(q["prompt"], memory=memory, trace=trace)
        preds.append({"system": f"memo-{condition}", "qid": q["qid"], "summary": a.summary, "trace": trace,
                      "claims": [{"text": c.text, "utt_ids": list(c.utt_ids)} for c in a.claims]})
        print(q["qid"], len(a.claims), flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    _write(OUT / f"predictions_memo-{condition}.jsonl", preds)


def _preds() -> list[dict]:
    """Every prediction from every predictions_*.jsonl file, files in name order."""
    return [json.loads(line) for f in sorted(OUT.glob("predictions_*.jsonl")) for line in open(f)]


def judge_submit(rejudge: bool = False):
    """Send every judge call as one Batch API job (half price) and save its id.

    Prints the expected input tokens and cost first; with --dry-run on the command line it stops there.

    Args:
        rejudge: leave out the "cited" checks, and add the new batch id to judge_batch_id.txt instead of
            replacing the file, so score_main reads both batches.
    """
    from common.llm import client
    qs = {q["qid"]: q for q in questions()}
    preds = _preds()
    texts = _texts(set(_subset("1xN")) | {u for q in qs.values() for u in q["relevant"]})
    reqs = [r for p in preds for r in judge_requests(p, qs[p["qid"]], texts)
            if not (rejudge and r["custom_id"].endswith("__cited"))]  # citation checks were unaffected
    chars = sum(len(r["params"]["messages"][0]["content"]) + len(r["params"]["system"]) for r in reqs)
    print(f"about {chars / 4 / 1e6:.2f}M input tokens, about US${chars / 4 / 1e6 * 2 + len(reqs) * 300 * 10 / 1e6:.2f} "
          "at batch prices", flush=True)
    if "--dry-run" in sys.argv:
        return
    b = client().messages.batches.create(requests=reqs)
    ids = ROOT / "data" / "memo" / "judge_batch_id.txt"
    ids.write_text((ids.read_text() + "\n" if rejudge and ids.exists() else "") + b.id)
    print(f"{len(reqs)} judge calls for {len(preds)} answers; batch {b.id}")


def score_main():
    """Collect the verdicts of every judge batch, save verdicts.json and print the scores with the judge cost.

    Batches are read in the order of judge_batch_id.txt, so a later batch's verdict replaces an earlier one. The
    cost uses Opus batch prices (US$4 and US$20 per million tokens, halved).
    """
    from common.llm import client
    v, cost = {}, 0.0
    api = client()
    for r in (r for bid in (ROOT / "data" / "memo" / "judge_batch_id.txt").read_text().split()
              for r in api.messages.batches.results(bid)):  # later batches win
        if r.result.type == "succeeded":
            m = r.result.message
            cost += (m.usage.input_tokens * 4 + m.usage.output_tokens * 20) / 2e6
            v[r.custom_id] = json.loads("".join(b.text for b in m.content if b.type == "text"))["label"]
    (OUT / "verdicts.json").write_text(json.dumps(v, indent=0, sort_keys=True))
    s = score(_preds(), {q["qid"]: q for q in questions()}, v)
    print(json.dumps({"judge_cost_usd": round(cost, 2), **s}, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "memo":
        memo(sys.argv[2])
    else:
        {"rag": rag, "judge-submit": judge_submit, "rejudge": lambda: judge_submit(True), "score": score_main}[cmd]()
