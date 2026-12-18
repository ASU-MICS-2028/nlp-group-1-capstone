"""Translate the promise texts the page shows (what was promised, why each follow-up got its tag) into Twi, once.

    uv run python scripts/translate_promises.py --limit 10   # a cost test on the first 10 promises
    uv run python scripts/translate_promises.py              # all of them; texts already done are skipped

Writes data/promises_twi.json ({English: Twi}, not in git: it is built from the corpus). The quoted sentence from the
speech is not translated: it is the record. One Claude Opus call per promise, its texts sent as a JSON list.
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
    out = [p["what"]]
    for f in p["followups"]:
        if f.get("why"):  # a follow-up with no tag reason has nothing to translate
            out.append(f["why"])
    return out


def main(limit: int | None) -> None:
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
