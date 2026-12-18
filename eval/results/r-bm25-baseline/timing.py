"""Build the BM25 index and time it and a fixed set of queries. Output: scores.json.

Issue #34. Measures speed only; search quality is measured in r-retrieval.

Run (from the repo root; the run used /usr/bin/time -l, saved in build.log, for peak memory):

    PYTHONPATH=. uv run python eval/results/r-bm25-baseline/timing.py > eval/results/r-bm25-baseline/scores.json

Reads: data/utterances_corpus.csv (bm25.TABLES[0]; when this ran the module had only that one table, as
bm25.TABLE). A re-run today indexes the Daily Reports too, so its counts and times would be higher. Writes: the BM25 index, through pipeline.retrieval.bm25.build,
and scores.json (to stdout): speeches indexed, build and load seconds, the median query time over the six
queries, and each query's time and top 3 hits. Three queries are filtered to one MP.
"""
import json, time
from pipeline.retrieval import bm25
from common.contracts import read_utterances
t = time.perf_counter(); n = bm25.build(); build_s = time.perf_counter() - t
t = time.perf_counter(); eng = bm25.BM25Search(); load_s = time.perf_counter() - t
QUERIES = [("roads", None), ("galamsey illegal mining", None), ("free senior high school", None),
           ("roads in Tamale", "haruna-iddrisu"), ("cedi depreciation", "kwaku-agyemang-kwarteng"), ("teachers allowance", "osei-kyei-mensah-bonsu")]
texts = {u.utt_id: u for u in read_utterances(bm25.TABLES[0])}
runs = []
for q, mp in QUERIES:
    t = time.perf_counter(); hits = eng.search(q, mp, k=5); ms = (time.perf_counter() - t) * 1000
    runs.append({"query": q, "mp_id": mp, "ms": round(ms, 1), "hits": len(hits),
                 "top": [{"utt_id": h.utt_id, "score": round(h.score, 2), "mp_id": texts[h.utt_id].mp_id, "start": texts[h.utt_id].text[:90]} for h in hits[:3]]})
print(json.dumps({"indexed_speeches": n, "build_seconds": round(build_s, 1), "load_seconds": round(load_s, 1),
                  "median_query_ms": sorted(r["ms"] for r in runs)[len(runs) // 2], "queries": runs}, indent=1))
