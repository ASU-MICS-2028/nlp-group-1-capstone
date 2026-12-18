"""Translate the promise texts the page shows (what was promised, why each follow-up got its tag) into Twi, once.

    uv run python scripts/translate_promises.py --limit 10   # a cost test on the first 10 promises
    uv run python scripts/translate_promises.py              # all of them; texts already done are skipped

Writes data/promises_twi.json ({English: Twi}, not in git: it is built from the corpus). The quoted sentence from the
speech is not translated: it is the record. One Claude Opus call per promise, its texts sent as a JSON list.

Reads:
    - the promises, through app/service.py's load_promises, from data/promises/ (the corpus run) and
      data/promises_hansard/ (the Daily Reports run);
    - data/promises_twi.json itself, so texts already translated are skipped and a stopped run resumes.
Writes:
    - data/promises_twi.json after every reply, and one summary line (promises, calls, characters,
      texts in the file, cost in US$) at the end. A reply with the wrong number of texts is reported on
      stderr and those texts stay in English.

Uses the Anthropic API (common/llm.py, decision 0018 for the model), 16 calls at a time. The full run
on 18 Dec 2026 put 657 of 659 texts into Twi (eval/results/t-promises-twi/run.md).

Place in the pipeline: app/streamlit_app.py reads data/promises_twi.json to show promises in Twi.
"""

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.service import load_promises  # noqa: E402
from common.llm import MODEL, client, cost_usd  # noqa: E402
from pipeline.answer.twi import LANGS, SYSTEM, TWI_WORDS  # noqa: E402

OUT = ROOT / "data" / "promises_twi.json"
ASK = SYSTEM.format(src=LANGS["en"], dst=LANGS["tw"]) + TWI_WORDS + (
    " The user sends a JSON array of English texts; reply with only a JSON array of their Twi translations, "
    "same length, same order.")


def texts(p: dict) -> list[str]:
    """The texts of one promise to translate: what was promised, then why each follow-up got its tag."""
    out = [p["what"]]
    for f in p["followups"]:
        if f.get("why"):  # a follow-up with no tag reason has nothing to translate
            out.append(f["why"])
    return out


def main(limit: int | None) -> None:
    """Translate every promise's texts that are not in the file yet, 16 promises at a time.

    The threads share the running cost, the call count, the {English: Twi} dict and the file, so they
    update them under one lock. The file is rewritten after every good reply, so a stopped run loses at
    most the calls in flight.

    Args:
        limit: translate only the first `limit` promises (a cost test); None or 0 means all.
    """
    done = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    pledges = []
    for ps in load_promises(ROOT / "data" / "promises", ROOT / "data" / "promises_hansard").values():  # one list per MP
        pledges.extend(ps)
    pledges = pledges[:limit] if limit else pledges
    c = client()
    spent = 0.0
    calls = 0
    lock = Lock()  # the threads share spent, calls, done and the output file

    def one(p):
        """Send one promise's new texts in one call and save the reply, if it has one Twi text per English one."""
        nonlocal spent, calls
        todo = []
        for t in dict.fromkeys(texts(p)):  # each text once, order kept
            if t not in done:
                todo.append(t)
        if not todo:
            return
        r = c.messages.create(model=MODEL, max_tokens=4000, system=ASK,
                              messages=[{"role": "user", "content": json.dumps(todo, ensure_ascii=False)}])
        reply = ""
        for b in r.content:
            if b.type == "text":
                reply += b.text
        reply = reply.strip()
        try:
            tw = json.loads(reply[reply.index("["):reply.rindex("]") + 1])
        except ValueError:
            tw = []
        with lock:
            spent += cost_usd(r.usage, MODEL)
            calls += 1
            if len(tw) != len(todo):  # a bad reply leaves these texts in English; a re-run tries again
                print(p["pledge_id"], "skipped: reply did not match", file=sys.stderr)
                return
            done.update(zip(todo, tw))
            OUT.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")

    with ThreadPoolExecutor(16) as pool:
        list(pool.map(one, pledges))  # list() waits for every call to finish
    chars = 0
    for p in pledges:
        for t in texts(p):
            chars += len(t)
    print(json.dumps({"promises": len(pledges), "calls": calls, "english_chars": chars, "texts_in_file": len(done),
                      "cost_usd": round(spent, 4)}))


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--limit", type=int)
    main(a.parse_args().limit)
