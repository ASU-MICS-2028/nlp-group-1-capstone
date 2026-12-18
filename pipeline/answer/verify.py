"""Check each cited claim against the speeches it cites, with TypeSafe's Jev (a second model, from another company).

    check(question, answer, utterances, jev) -> (answer with unsupported claims dropped, partly-supported claim texts, note)

Jev judges; code decides: "says_nothing" or "contradicts" drops the claim, "partly_supports" keeps it marked.
Measured on the 63 person-checked claims in eval/results/j-jev-check/run.md. A failed call never counts as a pass:
the claims are kept and the note says they were not checked.

Decision 0017: on those 63 claims Jev dropped none of the real ones; given a speech from another question it dropped
62 of 63. eval/results/j-jev-check/jev_check.py imports Q_SUPPORT, so the measured question is the one the app asks.
Run: no command of its own. app/service.py calls check() after cited.py's answer, only when TYPESAFE_API_KEY (or
TYPESAFE_JEV_API_KEY) is set; without a key the check is off.
Reads and writes no files.
Place in the pipeline: after cited.py; twi.py translates the checked answer, so a dropped claim is never translated.
"""

import logging
from concurrent.futures import ThreadPoolExecutor

from typesafe_sdk import Choice

from common.contracts import Answer
from pipeline.answer.cited import MAX_CHARS, REFUSAL

log = logging.getLogger(__name__)

MODEL = "jev-latest"
Q_SUPPORT = {
    "support": Choice(
        instructions="How does `speech` relate to `claim` about what the MP said?",
        criteria={
            "supports": "The speech states what the claim says.",
            "partly_supports": "The speech states the main point, but the claim adds a detail the speech does not give, such as a year, a name or a place.",
            "says_nothing": "The speech does not state what the claim says.",
            "contradicts": "The speech says the opposite of the claim.",
        },
    ),
}
DROP = {"says_nothing", "contradicts"}


def _state(question, claim, utterances):
    """What Jev sees for one claim: the question, the claim, and the cited speeches (first MAX_CHARS of each)."""
    speech = "\n\n".join(f"[{u}] {utterances[u].text[:MAX_CHARS]}" for u in claim.utt_ids if u in utterances)
    return {"question": question, "claim": claim.text, "speech": speech}


def check(question: str, answer: Answer, utterances, jev) -> tuple[Answer, set[str], str]:
    """Check every claim against its own speeches and drop the unsupported ones.

    Steps:
      1. Ask Jev the Q_SUPPORT question for each claim, 8 at a time, so the page waits for about one call.
      2. If any call fails (a bad key, a timeout), keep every claim and return a note saying they were not checked:
         a failed check never counts as a pass.
      3. Drop the claims Jev says the speech says nothing about or contradicts (DROP); mark "partly_supports" ones.
      4. If no claim is left, the summary becomes cited.py's REFUSAL.

    Args:
        question: the voter's question, in English.
        answer: cited.py's answer.
        utterances: utt_id -> Utterance.
        jev: a TypeSafe client for MODEL.

    Returns:
        (the answer with only the kept claims, the texts of the partly supported claims, a note for the page or "").
    """
    def one(c):
        """Jev's label for one claim: supports, partly_supports, says_nothing or contradicts."""
        return jev.system_one(state=_state(question, c, utterances), questions=Q_SUPPORT).choices["support"].choice

    try:
        with ThreadPoolExecutor(8) as pool:
            verdicts = list(pool.map(one, answer.claims))
    except Exception as e:  # a bad key, a timeout: show the claims, but say they were not checked
        log.warning("%s", repr(e))  # in journalctl; the voter sees a plain sentence
        return answer, set(), "The claims below were not checked against the speeches this time."
    kept, partly = [], set()
    for c, v in zip(answer.claims, verdicts):
        if v not in DROP:
            kept.append(c)
        if v == "partly_supports":  # kept, but marked on the page
            partly.add(c.text)
    kept = tuple(kept)
    return Answer(answer.summary if kept else REFUSAL, kept), partly, ""
