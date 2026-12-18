"""Run the live news check (pipeline/promises/news.py) on 20 random pledges and record what it costs and returns.

    uv run python eval/results/p-news/run_sample.py

Writes results.jsonl and cost.json here (news summaries and URLs, no corpus text), and
data/promises/news_label_sheet.csv (holds the pledge sentence, so it stays in data/) for a person to fill in:
same_pledge = yes / no (is the news item about this pledge?), status_ok = yes / no (does the page support the status?).
Checks are saved in data/promise_checks.sqlite, so a re-run costs nothing.

Issue #68 (decision 0010). Reads data/promises/pledges.jsonl (from pipeline/promises/extract.py) and draws 20
pledges with seed 2026. Each check is Opus with web search, through pipeline.promises.news.check, the code
the app runs. cost.json also counts the links that open for a plain script. The v1 round is kept as
results_v1.jsonl, cost_v1.json and run_v1.log; run.md has both rounds.
"""

import csv
import json
import random
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from common.llm import client, cost_usd  # noqa: E402
from pipeline.promises.extract import OUT  # noqa: E402
from pipeline.promises.news import check, saved  # noqa: E402

SEED, N = 2026, 20
spent = []


class Recording:
    """Passes calls to the real client and keeps each call's cost."""
    def __init__(self, real):
        """Wrap the real client; `messages` points back here so check() can call messages.create."""
        self.messages = self
        self.real = real

    def create(self, **kw):
        """Send the call on, add its cost to `spent`, and return the response."""
        r = self.real.messages.create(**kw)
        spent.append(cost_usd(r.usage))
        return r


def reachable(url: str) -> bool:
    """True if a GET with a browser User-Agent answers below 400 within 20 seconds.

    Any error counts as not reachable, so a site that blocks scripts or times out reads the same as a
    dead link; run.md tells them apart by hand.
    """
    try:
        req = urllib.request.Request(url, method="GET", headers={"User-Agent": "Mozilla/5.0"})
        return urllib.request.urlopen(req, timeout=20).status < 400
    except Exception:
        return False


def main():
    """Draw the 20 pledges, run the checks (5 at a time), test every link, and write the four outputs.

    `checked_now` counts the pledges that were not saved before the run, so it shows how many checks
    were paid for this time.
    """
    pledges = [json.loads(line) for line in open(OUT / "pledges.jsonl")]
    sample = random.Random(SEED).sample(pledges, N)
    fresh = [p for p in sample if not saved(p["pledge_id"])]
    rec = Recording(client())
    with ThreadPoolExecutor(5) as pool:
        results = list(pool.map(lambda p: check(p, rec), sample))
    with open(HERE / "results.jsonl", "w") as f:
        for p, r in zip(sample, results):
            f.write(json.dumps({**r, "mp_id": p["mp_id"], "pledge_date": p["date"], "what": p["what"]}) + "\n")
    urls = sorted({i["url"] for r in results for i in r["items"]})
    with ThreadPoolExecutor(8) as pool:
        ok = dict(zip(urls, pool.map(reachable, urls)))
    items = [i for r in results for i in r["items"]]
    stats = {"pledges": N, "checked_now": len(fresh), "cost_usd": round(sum(spent), 2),
             "cost_per_check_usd": round(sum(spent) / max(len(spent), 1), 3),
             "with_items": sum(1 for r in results if r["items"]), "items": len(items),
             "status": {s: sum(1 for i in items if i["status"] == s) for s in ("done", "in_progress", "not_done", "unclear")},
             "urls": len(urls), "urls_reachable": sum(ok.values())}
    (HERE / "cost.json").write_text(json.dumps(stats, indent=1) + "\n")
    with open(OUT / "news_label_sheet.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["pledge_id", "mp_id", "pledge_date", "sentence", "status", "what", "url", "date", "reachable",
                    "same_pledge", "status_ok"])
        for p, r in zip(sample, results):
            for i in r["items"] or [{"status": "", "what": "(nothing found)", "url": "", "date": ""}]:
                w.writerow([p["pledge_id"], p["mp_id"], p["date"], p["sentence"], i["status"], i["what"], i["url"],
                            i["date"], ok.get(i["url"], ""), "", ""])
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
