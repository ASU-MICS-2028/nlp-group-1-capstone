"""Stance, zero-shot (#72, decision 0013): does a speech support or oppose the government's policy or record on a
topic? `stance(text, topic) -> (label, confidence)`, label in common.contracts.STANCES.

Haiku 5.5 with a JSON schema; eval/results/c-stance compares it with zero-shot DeBERTa NLI.
"""

import json

from common.contracts import STANCES
from common.llm import HAIKU

DEFINITION = (
    "You read one speech from Ghana's Parliament and say where the speaker stands on the GOVERNMENT's policy, "
    "actions or record on the given topic. support: defends, praises or backs them. oppose: criticises them, "
    "blames the government, or demands it do what it has failed to do. neutral: asks a question without taking a "
    "side, is procedural, mixed, or does not touch the topic. Judge the speaker's own position, not views they "
    "quote. confidence is your probability that the label is right."
)
SCHEMA = {"type": "object", "properties": {"stance": {"type": "string", "enum": list(STANCES)},
                                           "confidence": {"type": "number"}},
          "required": ["stance", "confidence"], "additionalProperties": False}
MAX_CHARS = 4000


def request(text: str, topic: str, model: str = HAIKU) -> dict:
    # Haiku runs out of tokens thinking before the JSON (promise tracking), so it is off; Opus refuses "disabled"
    thinking = {"thinking": {"type": "disabled"}} if model == HAIKU else {}
    return {"model": model, "max_tokens": 200 if model == HAIKU else 2000, **thinking, "system": DEFINITION,
            "messages": [{"role": "user", "content": f"Topic: {topic}\n\nSpeech:\n{text[:MAX_CHARS]}"}],
            "output_config": {"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}}}


def stance(text: str, topic: str, client=None, model: str = HAIKU) -> tuple[str, float]:
    if client is None:
        from common.llm import client as make

        client = make()
    r = client.messages.create(**request(text, topic, model))
    out = json.loads("".join(b.text for b in r.content if b.type == "text"))
    return out["stance"], float(out["confidence"])
