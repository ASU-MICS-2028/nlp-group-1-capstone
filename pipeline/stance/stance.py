"""Stance, zero-shot (#72, decision 0013): does a speech support or oppose the government's policy or record on a
topic? `stance(text, topic) -> (label, confidence)`, label in common.contracts.STANCES.

Haiku 5.5 with a JSON schema; eval/results/c-stance compares it with zero-shot DeBERTa NLI.

Measured against Opus labels on 120 speeches, told the date, the government, the speaker and their party: macro-F1
0.818 for Haiku, 0.523 for DeBERTa-v3-large NLI (eval/results/c-stance/run.md).
Run: no command of its own. app/service.py calls stance() for each speech shown; eval/results/c-stance/label.py and
eval/results/c-distil/label.py use request() to label speeches.
Reads and writes no files.
Place in the pipeline: after the search; the app shows the label next to each speech, "as read by AI".
"""

import json

from common.contracts import STANCES
from common.llm import HAIKU

DEFINITION = (
    "You read one speech from Ghana's Parliament and say where the speaker stands on the GOVERNMENT's policy, "
    "actions or record on the given topic. support: defends, praises or backs them. oppose: criticises them, "
    "blames the government, or demands it do what it has failed to do. neutral: asks a question without taking a "
    "side, is procedural, mixed, or does not touch the topic. Judge the speaker's own position, not views they "
    "quote. The government is the one in office on the speech's date. Blaming an earlier government is not "
    "opposing this one: a speaker from the governing party who blames the previous administration is defending "
    "the current one, which is support. confidence is your probability that the label is right."
)
SCHEMA = {"type": "object", "properties": {"stance": {"type": "string", "enum": list(STANCES)},
                                           "confidence": {"type": "number"}},
          "required": ["stance", "confidence"], "additionalProperties": False}
MAX_CHARS = 4000
# Who "the government" is changes with the date: without it, Haiku read a 2025 NDC minister attacking the old NPP
# government as opposing the government.
GOVERNMENTS = [("2025-01-07", "NDC (President Mahama)"), ("2017-01-07", "NPP (President Akufo-Addo)"),
               ("2009-01-07", "NDC (Presidents Mills, then Mahama)"), ("2001-01-07", "NPP (President Kufuor)")]


def government(date: str) -> str | None:
    """The party (and President) in office on a date, from GOVERNMENTS; None before 7 January 2001."""
    for start, g in GOVERNMENTS:  # latest first, so the first one started by that date
        if date >= start:
            return g
    return None


def request(text: str, topic: str, model: str = HAIKU, date: str | None = None, speaker: str | None = None,
            party: str | None = None) -> dict:
    """The messages.create arguments for one stance call (also used as a Batch API request's params).

    The user message gives the topic, then the date and government (_when), then the speaker and their side
    (_who), then the first MAX_CHARS characters of the speech.

    Args:
        text: the speech.
        topic: one of the topics in common/topics.csv.
        model: HAIKU (thinking off, 200 tokens) or another model (2,000 tokens).
        date: the sitting date, YYYY-MM-DD, or None.
        speaker: the speaker's name, or None.
        party: the speaker's party, or None.

    Returns:
        A dict of keyword arguments for messages.create.
    """
    params = {"model": model, "max_tokens": 200 if model == HAIKU else 2000}
    # Haiku runs out of tokens thinking before the JSON (promise tracking), so it is off; Opus refuses "disabled"
    if model == HAIKU:
        params["thinking"] = {"type": "disabled"}
    params["system"] = DEFINITION
    params["messages"] = [{"role": "user", "content": f"Topic: {topic}\n{_when(date)}{_who(speaker, party, date)}\nSpeech:\n{text[:MAX_CHARS]}"}]
    params["output_config"] = {"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}}
    return params


def _when(date: str | None) -> str:
    """The prompt line naming the government on the speech's date, or "" if the date is missing or before 2001."""
    g = government(date) if date else None
    return (f"Date: {date}. The government then: {g}. Attacking an earlier government or the opposition while "
            "defending this one is support.\n") if g else ""


def _who(speaker: str | None, party: str | None, date: str | None) -> str:
    """Without the speaker, Haiku read a 2025 NDC Finance Minister's mid-year review as opposing the government."""
    if not speaker:
        return ""
    g = government(date) if date else None
    side = ""  # no party or no government on that date: say nothing about the side
    if party and g:
        if g.startswith(party):
            side = f", {party}, the governing party"
        else:
            side = f", {party}, in opposition"
    return f"Speaker: {speaker}{side}.\n"


def stance(text: str, topic: str, client=None, model: str = HAIKU, date: str | None = None, speaker: str | None = None,
           party: str | None = None) -> tuple[str, float]:
    """Where the speaker stands on the government's record on the topic, with one Claude call.

    Args:
        text, topic, model, date, speaker, party: as for request().
        client: an Anthropic client; defaults to common.llm.client(). The app passes one with a daily spend cap.

    Returns:
        (label, confidence): label is "support", "oppose" or "neutral" (common.contracts.STANCES), confidence is
        the model's own probability that the label is right.
    """
    if client is None:
        from common.llm import client as make

        client = make()
    r = client.messages.create(**request(text, topic, model, date, speaker, party))
    out = json.loads("".join(b.text for b in r.content if b.type == "text"))
    return out["stance"], float(out["confidence"])
