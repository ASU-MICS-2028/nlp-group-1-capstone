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
    return [p["what"]] + [f["why"] for f in p["followups"] if f.get("why")]


def main(limit: int | None) -> None:
    done = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    pledges = [p for ps in load_promises(ROOT / "data" / "promises", ROOT / "data" / "promises_hansard").values() for p in ps]
    pledges = pledges[:limit] if limit else pledges
    c, spent, calls, lock = client(), 0.0, 0, Lock()

    def one(p):
        nonlocal spent, calls
        todo = [t for t in dict.fromkeys(texts(p)) if t not in done]
        if not todo:
            return
        r = c.messages.create(model=MODEL, max_tokens=4000, system=ASK,
                              messages=[{"role": "user", "content": json.dumps(todo, ensure_ascii=False)}])
        reply = "".join(b.text for b in r.content if b.type == "text").strip()
        try:
            tw = json.loads(reply[reply.index("["):reply.rindex("]") + 1])
        except ValueError:
            tw = []
        with lock:
            spent, calls = spent + cost_usd(r.usage, MODEL), calls + 1
            if len(tw) != len(todo):  # a bad reply leaves these texts in English; a re-run tries again
                print(p["pledge_id"], "skipped: reply did not match", file=sys.stderr)
                return
            done.update(zip(todo, tw))
            OUT.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")

    with ThreadPoolExecutor(16) as pool:
        list(pool.map(one, pledges))
    chars = sum(len(t) for p in pledges for t in texts(p))
    print(json.dumps({"promises": len(pledges), "calls": calls, "english_chars": chars, "texts_in_file": len(done),
                      "cost_usd": round(spent, 4)}))


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--limit", type=int)
    main(a.parse_args().limit)
