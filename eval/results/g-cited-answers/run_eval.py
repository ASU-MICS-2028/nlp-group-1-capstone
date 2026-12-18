"""Live eval of the cited answer writer (#12): BM25 top 8 per question, one answer each, then a Claude judge
reads every claim against the speeches it cites. Prints JSON; spends real money (~US$1).

Run (from the repo root):

    PYTHONPATH=. uv run python eval/results/g-cited-answers/run_eval.py > eval/results/g-cited-answers/scores.json 2> eval/results/g-cited-answers/run.log

Reads: questions.csv here (qid, mp_id, question, expect = answer or refuse), data/utterances_corpus.csv and
the BM25 index through pipeline.retrieval.bm25.search.
Writes: scores.json (to stdout): totals (claims citing a speech they were given, claims the judge
supported, real questions answered, off-topic questions refused, cost) and every answer with its
claims and verdicts; one progress line per question to stderr (run.log).
The judge is the same model as the writer (common.llm.MODEL) and sees only the claim and the cited text.
person_check.py has a person check the judge on these claims. The run cost US$0.58 (run.md).
"""
import csv, json, sys
from common.contracts import read_utterances
from common.llm import MODEL, client, cost_usd
from pipeline.answer.cited import MAX_CHARS, answer
from pipeline.retrieval.bm25 import search

c, spent = client(), 0.0


class Metered:  # counts what each call costs
    """A stand-in for the Anthropic client that adds each call's cost to the global `spent`.

    answer() calls client.messages.create, so `messages` points back at this object.
    """
    def __init__(self):
        """Make `self.messages.create` resolve to create() below."""
        self.messages = self

    def create(self, **kw):
        """Send the call to the real client, add its cost to `spent`, and return the response."""
        global spent
        r = c.messages.create(**kw)
        spent += cost_usd(r.usage)
        return r


JUDGE = ("Does the speech text support the claim? Answer with JSON {\"supported\": true|false, \"why\": \"...\"}. "
         "Supported means the speech says it, or plainly implies it; anything extra or different is not supported.")
SCHEMA = {"type": "object", "properties": {"supported": {"type": "boolean"}, "why": {"type": "string"}},
          "required": ["supported", "why"], "additionalProperties": False}
utts = {u.utt_id: u for u in read_utterances("data/utterances_corpus.csv")}
rows, m = [], Metered()
for q in csv.DictReader(open("eval/results/g-cited-answers/questions.csv")):
    hits = search(q["question"], mp_id=q["mp_id"], k=8)
    a = answer(q["question"], hits, utts, client=m)
    given = {h.utt_id for h in hits}
    claims = []
    for cl in a.claims:
        text = "\n\n".join(utts[u].text[:MAX_CHARS] for u in cl.utt_ids)
        r = m.create(model=MODEL, max_tokens=500, system=JUDGE, messages=[{"role": "user", "content": f"Claim: {cl.text}\n\nSpeech:\n{text}"}],
                     output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}})
        v = json.loads("".join(b.text for b in r.content if b.type == "text"))
        claims.append({"text": cl.text, "utt_ids": cl.utt_ids, "cites_given": set(cl.utt_ids) <= given, **v})
    rows.append({**q, "hits": len(hits), "summary": a.summary, "refused": not a.claims, "claims": claims})
    print(q["qid"], "refused" if not a.claims else f"{len(claims)} claims", file=sys.stderr)
cl = [x for r in rows for x in r["claims"]]
real, off = [r for r in rows if r["expect"] == "answer"], [r for r in rows if r["expect"] == "refuse"]
print(json.dumps({"model": MODEL, "questions": len(rows), "claims": len(cl),
    "claims_citing_given_speech": sum(x["cites_given"] for x in cl), "claims_supported_by_judge": sum(x["supported"] for x in cl),
    "answered_real": sum(not r["refused"] for r in real), "real": len(real),
    "refused_off_topic": sum(r["refused"] for r in off), "off_topic": len(off),
    "cost_usd": round(spent, 4), "per_question": rows}, indent=1, default=list))
