"""Slot G: a short answer written only from the retrieved speeches, every claim cited (issue #12, decision 0003).

    answer(question, hits, utterances) -> Answer

The app holds the speeches already, so it passes them in (functools.partial) rather than this module loading 346k
speeches a second time. One Claude call returns JSON; speech numbers map back to utt_ids, and a claim citing no
speech it was given is dropped. No hits, or no claim left, is a refusal: an Answer with no claims.
"""

import json

from common.contracts import Answer, Claim, Hit, Utterance
from common.llm import MODEL, client as default_client

MAX_CHARS = 3000  # per speech: some run past 100,000 characters
SYSTEM = (
    "You summarise what a Ghanaian Member of Parliament said, using ONLY the numbered Hansard speeches given. "
    "Each claim must be one short sentence that the cited speeches directly support, with the numbers of those speeches. "
    "Do not add facts, opinions or context from outside the speeches. If no speech is about the question, "
    "return no claims and say so in the summary. Plain English a voter would understand."
)
SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "claims": {"type": "array", "items": {"type": "object", "properties": {
            "text": {"type": "string"}, "sources": {"type": "array", "items": {"type": "integer"}}},
            "required": ["text", "sources"], "additionalProperties": False}},
    },
    "required": ["summary", "claims"],
    "additionalProperties": False,
}
REFUSAL = "None of the speeches we found is about that."


def _prompt(question: str, utts: list[Utterance]) -> str:
    speeches = "\n\n".join(f"[{i}] {u.sitting_date}, {u.speaker_raw}:\n{u.text[:MAX_CHARS]}" for i, u in enumerate(utts, 1))
    return f"Question: {question}\n\nSpeeches:\n\n{speeches}"


def answer(question: str, hits: list[Hit], utterances: dict[str, Utterance], client=None) -> Answer:
    utts = [utterances[h.utt_id] for h in hits if h.utt_id in utterances]
    if not utts:
        return Answer(REFUSAL, ())
    r = (client or default_client()).messages.create(
        model=MODEL, max_tokens=2000, system=SYSTEM, messages=[{"role": "user", "content": _prompt(question, utts)}],
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}})
    out = json.loads("".join(b.text for b in r.content if b.type == "text"))
    claims = []
    for c in out["claims"]:
        ids = []  # the speeches it cites; a number we did not give is dropped
        for n in c["sources"]:
            if 1 <= n <= len(utts):
                ids.append(utts[n - 1].utt_id)
        if ids:
            claims.append(Claim(c["text"], tuple(ids)))
    return Answer(out["summary"] if claims or out["summary"] else REFUSAL, tuple(claims))
