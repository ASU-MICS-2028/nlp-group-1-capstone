"""Synthetic QA ("reflections") for MeMo (#11): Claude Haiku turns each subset speech into question-answer pairs.

    PYTHONPATH=. uv run python pipeline/memo/make_qa.py --data <main checkout data/> --pilot 20   # 20 speeches
    PYTHONPATH=. uv run python pipeline/memo/make_qa.py --data <main checkout data/>              # all of subset.csv

The paper's 5 steps as 4 calls (knowledge/sources/memo-paper.md, issue #11 Plan):
  a  per speech: direct and indirect fact pairs
  b  per speech: consolidate a's pairs and check each one against the speech (b's pairs replace a's)
  c  per speech: entity-surfacing pairs ("Which MP said X?"), against the reversal curse
  d  per group (one MP, one topic, 2 to 10 speeches): pairs that need several speeches
Every answer names the MP and the sitting date, so MeMo's answers can be traced to a speech (the paper leaves IDs out).
Output (corpus text, CC BY-NC-ND, never committed): <data>/memo/qa.jsonl (pilot: <data>/memo/pilot/qa.jsonl), one line
per call, which is also the cache: a re-run skips done calls. Training pairs are the b, c and d lines.
Every call's tokens and cost go to eval/results/m-memo/calls.log; the run stops at MAX_USD (all calls in the log).

Reads: eval/results/m-memo/subset.csv, <data>/utterances_corpus.csv and common/mps.csv.
Place in the pipeline: after subset.py, which picks the speeches; train_kaggle.py trains the memory model on
qa.jsonl. The full run made 6,918 calls for US$5.26 (eval/results/m-memo/run.md).
"""

import argparse
import csv
import json
import random
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from common.llm import HAIKU, client, cost_usd  # noqa: E402

HERE = ROOT / "eval" / "results" / "m-memo"
LOG = HERE / "calls.log"
MAX_CHARS, GROUP, SEED, MAX_USD = 3000, 10, 11, 12.0  # the issue's hard stop is US$16 including the eval
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["pairs"], "properties": {"pairs": {
    "type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["q", "a"],
                               "properties": {"q": {"type": "string"}, "a": {"type": "string"}}}}}}
RULES = """Rules for every pair:
- Only what {name} says. If {name} quotes or answers another member, never give that member's words to {name}.
- The question must make sense on its own: name the MP and the subject. Never "he", "the bill", "this speech".
- The answer is one or two sentences and starts with "On <date>, {name}" (e.g. "On 2019-03-12, {name} said ...").
- Nothing that is not in the speech. Digits were removed from the text: do not invent numbers or guess them."""
STEP_A = """Write question-answer pairs that teach a reader what {name} said in this speech.
- Direct pairs: what {name} states (views, demands, complaints, proposals, facts about their constituency, who they
  criticise or praise, what they asked the minister).
- Indirect pairs: what the speech clearly implies (their stance, which side they take, what they want changed).
Up to 20 pairs for a long speech with substance; fewer for a short one; 1 to 3 for a purely procedural speech
(moving a motion, a point of order).
{rules}

{speech}"""
STEP_B = """Below are a speech and draft question-answer pairs about it. Return the final set:
- drop any pair the speech does not support, or that gives another member's words to {name};
- merge pairs that ask about the same thing into one question with several facts, where that reads naturally;
- rewrite any question that does not make sense on its own;
- keep every supported fact.
{rules}

{speech}

Draft pairs:
{pairs}"""
STEP_C = """Write up to 5 pairs whose question describes something said in this speech (the view, the year, the
constituency or the party) and asks WHO said it. The answer names {name} and the date, e.g.
Q: Which MP argued in 2014 that ...? A: On 2014-03-12, {name}, MP for ..., argued that ...
{rules}

{speech}"""
STEP_D = """Below are {n} speeches by {name} on {topic}, in date order. Write up to 10 pairs that each need two or more
of the speeches: how their view changed, what they asked for again and again, how two speeches differ.
Each answer gives the date of every speech it uses ("On 2014-02-03, {name} said ...; on 2016-05-10 ...").
{rules}

{speeches}"""


def mp_info(mps_csv: Path) -> dict:
    """mp_id -> rows of (start_date, name, constituency, party), latest first."""
    out = {}
    for r in csv.DictReader(open(mps_csv, encoding="utf-8")):
        out.setdefault(r["mp_id"], []).append((r["start_date"], r["name"], r["constituency"], r["party"]))
    return {k: sorted(v, reverse=True) for k, v in out.items()}


def header(info: list, date: str) -> tuple[str, str]:
    """(name, 'Name, MP for X (Party)') for the seat held on that date (or the earliest one)."""
    row = info[-1]  # the earliest seat, if none started by that date
    for r in info:  # latest first, so the first match is the seat held on that date
        if r[0] <= date:
            row = r
            break
    _, name, seat, party = row
    return name, f"{name}, MP for {seat} ({party})"


class Gen:
    """Makes the Haiku calls, with a cache, a spend cap and a log, safe to share between 8 threads."""

    def __init__(self, out: Path):
        """Load what was already spent (from calls.log) and the calls already done (from out), so a re-run resumes.

        Args:
            out: the qa.jsonl file, which is both the output and the cache.
        """
        self.out, self.lock, self.client = out, threading.Lock(), None
        self.spent = 0.0  # the cost of every call in the log so far
        if LOG.exists():
            self.spent = sum(float(line.rsplit("cost=", 1)[1].split()[0]) for line in LOG.read_text().splitlines())
        self.done = {}
        if out.exists():
            for line in out.read_text().splitlines():
                j = json.loads(line)
                self.done[j["key"]] = j

    def __call__(self, key: str, prompt: str, role: str, utt_ids: list[str]) -> list[dict]:
        """One call: the cached pairs if this key was done before, otherwise ask Haiku and save the result.

        The spend check and the client set-up happen under the lock, the call itself outside it, so 8 calls can
        run at once. The result is added to qa.jsonl and calls.log under the lock, so lines never mix.

        Args:
            key: "<step>:<utt_id>" for steps a, b and c, "d:<mp_id>|<topic>|<first utt_id>" for step d.
            prompt: the full prompt.
            role: "memo" or "distractor", kept so train_kaggle.py can leave distractors out at 0xN.
            utt_ids: the speeches the prompt contains.

        Returns:
            The question-answer pairs, as dicts with "q" and "a".

        Raises:
            RuntimeError: when the money spent has reached MAX_USD.
        """
        if key in self.done:
            return self.done[key]["pairs"]
        with self.lock:
            if self.spent >= MAX_USD:
                raise RuntimeError(f"spend cap US${MAX_USD} reached")
            self.client = self.client or client()
        r = self.client.messages.create(
            model=HAIKU, max_tokens=8000, messages=[{"role": "user", "content": prompt}],
            output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}})
        pairs = json.loads(next(b.text for b in r.content if b.type == "text"))["pairs"]
        cost = cost_usd(r.usage, HAIKU)
        j = {"key": key, "step": key[0], "role": role, "utt_ids": utt_ids, "pairs": pairs}
        with self.lock:
            self.spent += cost
            self.done[key] = j
            with open(self.out, "a", encoding="utf-8") as f:
                f.write(json.dumps(j, ensure_ascii=False) + "\n")
            with open(LOG, "a") as f:  # no corpus text here: this file is committed
                f.write(f"{key} {r.stop_reason} pairs={len(pairs)} in={r.usage.input_tokens} out={r.usage.output_tokens} "
                        f"cost={cost:.5f} total={self.spent:.4f}\n")
        return pairs


def main():
    """Write the QA pairs for every subset speech and every group of speeches by one MP on one topic.

    Steps:
      1. Read the subset, the speech texts (cut to MAX_CHARS) and the MPs' seats.
      2. Group the speeches that have a topic by (MP, topic), in date order, in groups of up to GROUP; groups of
         one speech are dropped, since step d needs two or more.
      3. With --pilot N, take N random speeches and 2 random groups (seed SEED) and write to the pilot folder.
      4. Run steps a, b and c per speech and step d per group on 8 threads. A failed job is counted and printed,
         not fatal: a re-run retries it, since done calls come from the cache.
      5. Print the counts: calls, errors, training pairs (steps b, c, d) and those for 0xN, and the money spent.
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=ROOT / "data")
    ap.add_argument("--pilot", type=int, default=0, help="only this many random speeches, plus 2 groups")
    a = ap.parse_args()
    csv.field_size_limit(sys.maxsize)

    subset = {r["utt_id"]: r for r in csv.DictReader(open(HERE / "subset.csv", encoding="utf-8"))}
    texts = {u["utt_id"]: u["text"][:MAX_CHARS] for u in csv.DictReader(open(a.data / "utterances_corpus.csv",
                                                                               encoding="utf-8")) if u["utt_id"] in subset}
    info = mp_info(ROOT / "common" / "mps.csv")
    groups: dict[tuple, list] = {}
    for u, r in sorted(subset.items(), key=lambda x: (x[0].split(":")[1], x[0])):  # date order within a group
        if r["topic"]:
            groups.setdefault((r["mp_id"], r["topic"]), []).append(u)
    groups = [(k, ids[i:i + GROUP]) for k, ids in sorted(groups.items()) for i in range(0, len(ids), GROUP)]
    groups = [(k, ids) for k, ids in groups if len(ids) >= 2]
    speeches = sorted(subset)
    out = a.data / "memo" / ("pilot" if a.pilot else "") / "qa.jsonl"
    if a.pilot:
        rng = random.Random(SEED)
        speeches, groups = sorted(rng.sample(speeches, a.pilot)), rng.sample(groups, 2)
    out.parent.mkdir(parents=True, exist_ok=True)
    gen = Gen(out)

    def speech(u):
        """Steps a, b and c for one speech; b checks and replaces a's draft pairs."""
        date, r = u.split(":")[1], subset[u]
        name, who = header(info[r["mp_id"]], date)
        rules, text = RULES.format(name=name), f"Speech by {who} in Ghana's Parliament on {date}:\n{texts[u]}"
        draft = gen("a:" + u, STEP_A.format(name=name, rules=rules, speech=text), r["role"], [u])
        pairs = "\n".join(f"Q: {p['q']}\nA: {p['a']}" for p in draft)
        gen("b:" + u, STEP_B.format(name=name, rules=rules, speech=text, pairs=pairs), r["role"], [u])
        gen("c:" + u, STEP_C.format(name=name, rules=rules, speech=text), r["role"], [u])

    def group(k, ids):
        """Step d for one group: the speeches in date order, the MP named with the seat held on the last date."""
        name, who = header(info[k[0]], ids[-1].split(":")[1])
        body = "\n\n".join(f"Speech on {u.split(':')[1]}:\n{texts[u]}" for u in ids)
        gen(f"d:{k[0]}|{k[1].replace(' ', '_')}|{ids[0]}", STEP_D.format(n=len(ids), name=who, topic=k[1], rules=RULES.format(name=name),
                                                        speeches=body), subset[ids[0]]["role"], ids)

    print(f"{len(speeches)} speeches, {len(groups)} groups, spent so far US${gen.spent:.4f}", file=sys.stderr)
    with ThreadPoolExecutor(8) as ex:
        jobs = [ex.submit(speech, u) for u in speeches] + [ex.submit(group, k, ids) for k, ids in groups]
        errors = 0
        for f in jobs:
            try:
                f.result()
            except Exception as e:  # one failed call must not lose the rest; a re-run retries it from the cache
                errors += 1
                print(f"failed: {e!r}"[:300], file=sys.stderr)
    final = [j for j in gen.done.values() if j["step"] in "bcd"]
    print(json.dumps({"calls": len(gen.done), "errors": errors, "training_pairs": sum(len(j["pairs"]) for j in final),
                      "pairs_0xN": sum(len(j["pairs"]) for j in final if j["role"] == "memo"),
                      "spent_total_usd": round(gen.spent, 4)}, indent=1))


if __name__ == "__main__":
    main()
