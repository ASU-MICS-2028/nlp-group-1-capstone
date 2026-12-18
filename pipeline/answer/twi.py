"""Ask and answer in Twi (issue #81).

    to_english(question, translate) -> str          # a Twi question, in English for the search
    to_twi(answer, translate) -> Answer             # the checked answer's summary and claims, in Twi

A translator is any function translate(text, src, dst) -> str, with src and dst "en" or "tw". Two kinds are compared
in eval/results/t-twi/: Claude (claude(HAIKU), claude(MODEL)) and GhanaNLP's Khaya (khaya()). Only the summary and
the claims are translated, after the claim check, so a dropped claim is never translated. Citations stay attached to
each claim, and the speeches stay in English: they are the record. An empty translation raises, so the page can fall
back to English rather than show a blank.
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
    def translate(text: str, src: str, dst: str) -> str:
        api = client or default_client()
        system = SYSTEM.format(src=LANGS[src], dst=LANGS[dst])
        if dst == "tw":
            system += TWI_WORDS  # the native speaker's word list
        r = api.messages.create(model=model, max_tokens=1000, system=system, messages=[{"role": "user", "content": text}])
        return "".join(b.text for b in r.content if b.type == "text")
    return translate


def khaya(key: str = "", urlopen=urllib.request.urlopen):
    def translate(text: str, src: str, dst: str) -> str:
        req = urllib.request.Request(
            KHAYA_URL, data=json.dumps({"in": text, "lang": f"{src}-{dst}"}).encode(), method="POST",
            headers={"Content-Type": "application/json", "Ocp-Apim-Subscription-Key": key or env("KHAYA_API_KEY")})
        with urlopen(req, timeout=30) as r:
            return json.loads(r.read())
    return translate


def _one(translate, text: str, src: str, dst: str) -> str:
    if not text.strip():
        return text
    out = translate(text, src, dst).strip()
    if not out:
        raise ValueError("empty translation")
    return out


def to_english(question: str, translate) -> str:
    return _one(translate, question, "tw", "en")


def to_twi(answer: Answer, translate) -> Answer:
    texts = [answer.summary] + [c.text for c in answer.claims]

    def one(t):
        return _one(translate, t, "en", "tw")
    with ThreadPoolExecutor(8) as pool:
        out = list(pool.map(one, texts))  # in the same order as texts
    return Answer(out[0], tuple(Claim(t, c.utt_ids) for t, c in zip(out[1:], answer.claims)))
