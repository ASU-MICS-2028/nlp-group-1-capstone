"""Build eval/questions.csv (#9): pool candidate speeches from three sources, let Claude judge each, keep the relevant.

    PYTHONPATH=. uv run python eval/results/r-question-set/build.py --data <dir with utterances_corpus.csv and index/bm25>
    ... build.py --data <dir> --spot-check 40     # afterwards: Opus re-judges a sample of Haiku's verdicts

The questions, MPs, topics and keyword patterns are hand-written in spec.csv. Candidates per question come from
BM25 (top 30 for the MP), a keyword scan of all the MP's speeches (spec.csv pattern), and 15 random speeches by the
MP, so the labels do not only reward what BM25 already finds. Verdicts are cached in judgments.jsonl, so a re-run
spends nothing on pairs already judged. Spends real money (cap MAX_USD).

The final run was `--recheck q093,...,q103` (Opus re-judges every Haiku "yes" in the questions meant to have no
answer); run.md has the three commands in order, with their output files.
Reads: spec.csv, common/topics.csv, common/mps.csv, <data>/utterances_corpus.csv and <data>/index/bm25/.
Writes: eval/questions.csv (qid, question, mp_id, topic, relevant_utt_ids), pool.csv (every candidate with
its sources, verdict and reason), judgments.jsonl (every raw verdict, appended), scores.json (to stdout:
counts, relevant speeches per source, spot-check and recheck agreement, spend) and one line per call to
stderr (run.log). eval/questions.csv is the question set that r-retrieval, c-topics, c-stance and
f-fairness use; person_check.py samples pool.csv.
"""

import argparse
import csv
import json
import random
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from common.contracts import read_mps, read_topics, read_utterances  # noqa: E402

BULK, CHECK = "claude-haiku-5-5", "claude-opus-5-5"
PRICE_PER_MTOK = {BULK: (0.10, 0.50), CHECK: (4.00, 20.00)}  # input, output (US$)
BM25_K, MAX_KEYWORD, N_RANDOM, RANDOM_MIN_WORDS = 30, 80, 15, 40
CHUNK, MAX_CHARS, SEED, MAX_USD = 15, 2500, 9, 2.50
JUDGMENTS = HERE / "judgments.jsonl"

PROMPT = """A voter asked: "{question}"
Below are numbered speeches made in Ghana's Parliament by {name}. For each one, decide whether it helps answer the
voter's question: the MP says something of substance about that subject (a view, a demand, a complaint, a fact about
their area, a policy). It is NOT relevant if the subject is only named in passing or procedurally (the agenda, a
committee referral, a bill title read out), or if the speech is about a different subject that only shares a word.
Give a verdict for every number, with a reason of at most 12 words.

{items}"""
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["items"], "properties": {"items": {
    "type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["n", "relevant", "why"],
                               "properties": {"n": {"type": "integer"}, "relevant": {"type": "boolean"},
                                              "why": {"type": "string"}}}}}}


def snippet(text: str, rx: re.Pattern, n: int = MAX_CHARS) -> str:
    """The speech, cut to n characters; if the first keyword match is past the cut, keep the start and a window on it."""
    if len(text) <= n:
        return text
    m = rx.search(text)
    if not m or m.end() <= n:
        return text[:n]
    head = n // 4
    start = max(head, m.start() - (n - head) // 2)
    return text[:head] + " [...] " + text[start:start + n - head]


def pool(bm25_ids: list[str], mp_utts: list[tuple[str, str]], rx: re.Pattern, rng: random.Random) -> dict[str, set[str]]:
    """utt_id -> the sources that proposed it: 'bm25', 'keyword' (pattern match) and 'random' (any longer speech)."""
    src: dict[str, set[str]] = {}
    keyword = [u for u, t in mp_utts if rx.search(t)]
    if len(keyword) > MAX_KEYWORD:  # ponytail: a sample, so very frequent subjects have incomplete labels
        keyword = rng.sample(keyword, MAX_KEYWORD)
    longer = [u for u, t in mp_utts if len(t.split()) >= RANDOM_MIN_WORDS]
    for name, ids in (("bm25", bm25_ids), ("keyword", keyword), ("random", rng.sample(longer, min(N_RANDOM, len(longer))))):
        for u in ids:
            src.setdefault(u, set()).add(name)
    return src


class Judge:
    """Ask Claude for relevance verdicts, keep a running cost, and cache every verdict in judgments.jsonl.

    One object is shared by eight threads, so the spend, the cache and the file appends go through a lock.
    The client is made on the first call, so a run where everything is cached needs no key.
    """
    def __init__(self, make_client):
        """Load the cached verdicts, keyed by (qid, utt_id, model).

        Args:
            make_client: a function that returns an Anthropic client (common.llm.client).
        """
        self.make_client, self.client, self.spent, self.lock = make_client, None, 0.0, threading.Lock()
        self.done = {}
        if JUDGMENTS.exists():
            for line in JUDGMENTS.read_text().splitlines():
                j = json.loads(line)
                self.done[(j["qid"], j["utt_id"], j["model"])] = j

    def __call__(self, model: str, q: dict, name: str, cands: list, rx: re.Pattern) -> None:
        """Judge cands [(utt_id, date, text)] for question q; append verdicts to judgments.jsonl.

        All candidates go in one call, numbered, each cut by snippet(). Cost is worked out from
        PRICE_PER_MTOK. A verdict whose number is out of range is dropped, so a speech left without
        a verdict shows as unjudged in the stats.

        Args:
            model: BULK (Haiku) or CHECK (Opus).
            q: a row of spec.csv.
            name: the MP's name, used in the prompt.
            cands: [(utt_id, sitting_date, text)].
            rx: the question's keyword pattern, for snippet().

        Raises:
            RuntimeError: when the spend so far has reached MAX_USD.
        """
        with self.lock:
            if self.spent >= MAX_USD:
                raise RuntimeError(f"spend cap US${MAX_USD} reached")
            self.client = self.client or self.make_client()
        items = "\n\n".join(f"[{i}] ({d})\n{snippet(t, rx)}" for i, (_, d, t) in enumerate(cands, 1))
        r = self.client.messages.create(
            model=model, max_tokens=8000, output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
            messages=[{"role": "user", "content": PROMPT.format(question=q["question"], name=name, items=items)}])
        p_in, p_out = PRICE_PER_MTOK[model]
        cost = (r.usage.input_tokens * p_in + r.usage.output_tokens * p_out) / 1e6
        verdicts = json.loads(next(b.text for b in r.content if b.type == "text"))["items"]
        with self.lock:
            self.spent += cost
            got = 0
            with open(JUDGMENTS, "a") as f:
                for v in verdicts:
                    if 1 <= v["n"] <= len(cands):
                        j = {"qid": q["qid"], "utt_id": cands[v["n"] - 1][0], "model": model,
                             "relevant": v["relevant"], "why": v["why"]}
                        self.done[(j["qid"], j["utt_id"], model)] = j
                        f.write(json.dumps(j) + "\n")
                        got += 1
            print(f"{q['qid']} {model} n={len(cands)} judged={got} in={r.usage.input_tokens} out={r.usage.output_tokens} "
                  f"cost=${cost:.4f} total=${self.spent:.4f}", file=sys.stderr, flush=True)


def main():
    """Pool candidates, run the Haiku calls (and any Opus checks), then write questions.csv, pool.csv and the stats.

    Steps:
      1. Check every spec.csv row names a real topic and MP.
      2. For each question, pool candidates (BM25 top 30, keyword scan, 15 random speeches) with its own
         seed ("9-<qid>"), so adding a question does not change another's pool. Queue Haiku calls of 15
         speeches for the pairs not yet judged.
      3. --spot-check: Opus re-judges a seeded sample of Haiku verdicts, half "yes" and half "no", one
         speech per call. --recheck: Opus re-judges every Haiku "yes" of the named questions.
      4. Run all calls on 8 threads.
      5. Label each candidate with Opus's verdict where Opus was asked, else Haiku's, and write the files.
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=ROOT / "data")
    ap.add_argument("--only", help="comma-separated qids (for a smoke test)")
    ap.add_argument("--spot-check", type=int, default=0, help="Opus re-judges this many Haiku verdicts (half relevant)")
    ap.add_argument("--recheck", help="comma-separated qids: Opus re-judges every Haiku 'yes' for them")
    a = ap.parse_args()

    from common.llm import client
    from pipeline.retrieval.bm25 import BM25Search

    spec = list(csv.DictReader(open(HERE / "spec.csv", newline="", encoding="utf-8")))
    if a.only:
        spec = [q for q in spec if q["qid"] in a.only.split(",")]
    topics, names = set(read_topics(ROOT / "common" / "topics.csv")), {}
    for m in read_mps(ROOT / "common" / "mps.csv"):
        names.setdefault(m.mp_id, m.name)
    assert all(q["topic"] in topics and q["mp_id"] in names for q in spec)

    utts = {u.utt_id: u for u in read_utterances(a.data / "utterances_corpus.csv")}
    by_mp: dict[str, list] = {}
    for u in utts.values():
        if u.mp_id and len(u.text.split()) >= 5:
            by_mp.setdefault(u.mp_id, []).append((u.utt_id, u.text))
    bm25 = BM25Search(a.data / "index" / "bm25")
    judge = Judge(client)

    pools, jobs = {}, []
    for q in spec:
        rx = re.compile(q["pattern"])
        hits = [h.utt_id for h in bm25.search(q["question"], mp_id=q["mp_id"], k=BM25_K)]
        pools[q["qid"]] = pool(hits, sorted(by_mp[q["mp_id"]]), rx, random.Random(f"{SEED}-{q['qid']}"))
        todo = sorted(u for u in pools[q["qid"]] if (q["qid"], u, BULK) not in judge.done)
        for i in range(0, len(todo), CHUNK):
            cands = [(u, utts[u].sitting_date, utts[u].text) for u in todo[i:i + CHUNK]]
            jobs.append((BULK, q, names[q["mp_id"]], cands, rx))
    print(f"{len(spec)} questions, {sum(map(len, pools.values()))} candidates, {len(jobs)} calls to make", file=sys.stderr)

    if a.spot_check:  # Opus re-judges a fixed sample, one speech per call, so it never sees Haiku's verdict
        rng, qs = random.Random(SEED), {q["qid"]: q for q in spec}
        bulk = sorted((k, j) for k, j in judge.done.items() if k[2] == BULK and k[0] in qs)
        pos, neg = [j for _, j in bulk if j["relevant"]], [j for _, j in bulk if not j["relevant"]]
        sample = rng.sample(pos, a.spot_check // 2) + rng.sample(neg, a.spot_check - a.spot_check // 2)
        jobs = [(CHECK, qs[j["qid"]], names[qs[j["qid"]]["mp_id"]],
                 [(j["utt_id"], utts[j["utt_id"]].sitting_date, utts[j["utt_id"]].text)], re.compile(qs[j["qid"]]["pattern"]))
                for j in sample if (j["qid"], j["utt_id"], CHECK) not in judge.done]
    if a.recheck:  # Opus re-judges every Haiku "yes" of these questions (the ones meant to have no answer)
        qs = {q["qid"]: q for q in spec if q["qid"] in a.recheck.split(",")}
        jobs += [(CHECK, qs[k[0]], names[qs[k[0]]["mp_id"]],
                  [(k[1], utts[k[1]].sitting_date, utts[k[1]].text)], re.compile(qs[k[0]]["pattern"]))
                 for k, j in sorted(judge.done.items())
                 if k[0] in qs and k[2] == BULK and j["relevant"] and (k[0], k[1], CHECK) not in judge.done]

    with ThreadPoolExecutor(8) as ex:
        for f in [ex.submit(judge, *job) for job in jobs]:
            f.result()

    rows, stats = [], {"questions": 0, "no_answer": 0, "candidates": 0, "unjudged": 0,
                       "relevant_by_source": {"bm25": 0, "keyword": 0, "random": 0}, "relevant_missed_by_bm25_top30": 0}
    with open(HERE / "pool.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["qid", "utt_id", "sources", "relevant", "why"])
        for q in spec:
            rel = []
            for u, src in sorted(pools[q["qid"]].items()):
                j = judge.done.get((q["qid"], u, CHECK)) or judge.done.get((q["qid"], u, BULK))  # Opus wins if asked
                stats["candidates"] += 1
                stats["unjudged"] += j is None
                w.writerow([q["qid"], u, ";".join(sorted(src)), "" if j is None else ("yes" if j["relevant"] else "no"),
                            "" if j is None else j["why"]])
                if j and j["relevant"]:
                    rel.append(u)
                    for s in src:
                        stats["relevant_by_source"][s] += 1
                    stats["relevant_missed_by_bm25_top30"] += "bm25" not in src
            rows.append([q["qid"], q["question"], q["mp_id"], q["topic"], ";".join(rel)])
            stats["questions"] += 1
            stats["no_answer"] += not rel
    stats["relevant_total"] = sum(len(r[4].split(";")) for r in rows if r[4])
    with open(ROOT / "eval" / "questions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["qid", "question", "mp_id", "topic", "relevant_utt_ids"])
        w.writerows(rows)

    rechecked = set((a.recheck or "").split(","))
    for name, keep in (("spot_check", lambda q: q not in rechecked), ("recheck", lambda q: q in rechecked)):
        checks = [(j, judge.done[(j["qid"], j["utt_id"], BULK)]) for k, j in judge.done.items() if k[2] == CHECK and keep(k[0])]
        if checks:
            stats[name] = {"pairs": len(checks), "agree": sum(c["relevant"] == b["relevant"] for c, b in checks),
                           "haiku_yes_opus_no": sum(b["relevant"] and not c["relevant"] for c, b in checks),
                           "haiku_no_opus_yes": sum(c["relevant"] and not b["relevant"] for c, b in checks)}
    stats["spent_this_run_usd"] = round(judge.spent, 4)
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
