"""Ask and answer in Twi (issue #81).

    to_english(question, translate) -> str          # a Twi question, in English for the search
    to_twi(answer, translate) -> Answer             # the checked answer's summary and claims, in Twi

A translator is any function translate(text, src, dst) -> str, with src and dst "en" or "tw". Two kinds are compared
in eval/results/t-twi/: Claude (claude(HAIKU), claude(MODEL)) and GhanaNLP's Khaya (khaya()). Only the summary and
the claims are translated, after the claim check, so a dropped claim is never translated. Citations stay attached to
each claim, and the speeches stay in English: they are the record. An empty translation raises, so the page can fall
back to English rather than show a blank.

Run: no command of its own. app/service.py translates with claude(MODEL), that is Opus 5.5, in both directions
(decision 0018: same top 3 speeches as the English question 0.60 of the time, Haiku 0.27, Khaya 0.30);
scripts/translate_promises.py reuses SYSTEM and TWI_WORDS; eval/results/t-twi/run_eval.py compares translators.
Reads and writes no files; khaya() reads KHAYA_API_KEY from the environment or .env when no key is given.
Place in the pipeline: to_english runs before the search, to_twi after verify.py's claim check.
"""

import json
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from common.contracts import Answer, Claim
from common.llm import HAIKU, client as default_client, env

LANGS = {"en": "English", "tw": "Twi (Asante Twi, as written in Ghana, not Akuapem)"}
SYSTEM = ("You translate for a Ghanaian voter. Translate the user's text from {src} to {dst}. Keep names of people, "
          "places, parties and institutions, abbreviations such as IMF, ECOWAS or NHIS, and every number exactly as "
          "written. Reply with the translation only.")
TWI_WORDS = " In Twi, write Minister as ɔsoafoɔ."  # the native speaker's word list (#81); add a word here
KHAYA_URL = "https://translation-api.ghananlp.org/v1/translate"  # not yet checked with a live call (#81)


def claude(model: str = HAIKU, client=None):
    """A translator that asks Claude.

    The system prompt names both languages, asks to keep names, abbreviations and numbers as written, and, when
    the target is Twi, adds TWI_WORDS, the native speaker's word list (#81).

    Args:
        model: the Claude model; the app passes Opus 5.5 (decision 0018).
        client: an Anthropic client; defaults to common.llm.client() on each call.

    Returns:
        translate(text, src, dst) -> the translated text.
    """
    def translate(text: str, src: str, dst: str) -> str:
        """Translate text from src to dst ("en" or "tw") with one Claude call."""
        api = client or default_client()
        system = SYSTEM.format(src=LANGS[src], dst=LANGS[dst])
        if dst == "tw":
            system += TWI_WORDS  # the native speaker's word list
        r = api.messages.create(model=model, max_tokens=1000, system=system, messages=[{"role": "user", "content": text}])
        return "".join(b.text for b in r.content if b.type == "text")
    return translate


def khaya(key: str = "", urlopen=urllib.request.urlopen):
    """A translator that calls GhanaNLP's Khaya API.

    Args:
        key: the API key; empty means KHAYA_API_KEY.
        urlopen: the function that sends the request; tests pass a fake one.

    Returns:
        translate(text, src, dst) -> the translated text.
    """
    def translate(text: str, src: str, dst: str) -> str:
        """Translate text with one POST to KHAYA_URL (language pair "en-tw" or "tw-en"), 30-second timeout."""
        req = urllib.request.Request(
            KHAYA_URL, data=json.dumps({"in": text, "lang": f"{src}-{dst}"}).encode(), method="POST",
            headers={"Content-Type": "application/json", "Ocp-Apim-Subscription-Key": key or env("KHAYA_API_KEY")})
        with urlopen(req, timeout=30) as r:
            return json.loads(r.read())
    return translate


def _one(translate, text: str, src: str, dst: str) -> str:
    """Translate one text; a blank text is returned as it is, without a call.

    Raises:
        ValueError: when the translator returns nothing, so the page falls back to English.
    """
    if not text.strip():
        return text
    out = translate(text, src, dst).strip()
    if not out:
        raise ValueError("empty translation")
    return out


def to_english(question: str, translate) -> str:
    """A Twi question in English, for the search (which runs on the English speeches)."""
    return _one(translate, question, "tw", "en")


def to_twi(answer: Answer, translate) -> Answer:
    """The answer's summary and claims in Twi, each claim keeping its citations.

    The texts are translated on 8 threads at once, so the page does not wait for one call after another; the
    results come back in the same order as the texts.

    Args:
        answer: the answer after the claim check.
        translate: a translator from claude() or khaya().

    Returns:
        A new Answer in Twi, with the same utt_ids on each claim.

    Raises:
        ValueError: when any translation comes back empty.
    """
    texts = [answer.summary] + [c.text for c in answer.claims]

    def one(t):
        """One text from English to Twi."""
        return _one(translate, t, "en", "tw")
    with ThreadPoolExecutor(8) as pool:
        out = list(pool.map(one, texts))  # in the same order as texts
    return Answer(out[0], tuple(Claim(t, c.utt_ids) for t, c in zip(out[1:], answer.claims)))
