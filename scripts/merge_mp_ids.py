"""Issue #103, one-off: move speeches linked to the 20 mp_ids that build_mps.py has merged.

    uv run python scripts/merge_mp_ids.py            # rewrite data/ in place, then check it
    uv run python scripts/merge_mp_ids.py --dry-run  # only count

Wikipedia lists some MPs with their name words in another order in one Parliament ("Iddrisu Haruna"),
which used to give one person two ids on the same seat. Every pair was checked by hand: same seat,
same party, terms that follow on. The id kept is the newest Parliament's word order.
Afterwards rebuild the BM25 indexes and common/topic_counts.csv (see the README).

Reads and rewrites in place (nothing else is written):
    - data/utterances_corpus.csv and data/utterances_hansard.csv (the mp_id column);
    - data/promises/candidates.jsonl and data/promises/pledges_haiku.jsonl, if they exist.
Reads common/mps.csv to check it was rebuilt first, and afterwards checks every table with
read_utterances, which fails on an mp_id that common/mps.csv does not have (decision 0003).

The run for #103 moved 1,507 corpus speeches (eval/results/a-merge-mp-ids/run.md).
"""

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from common.contracts import read_mps, read_utterances  # noqa: E402

OLD_TO_NEW = {
    "alidu-iddrisu-zakari": "iddrisu-zakari-alidu",
    "bukari-nikpe-joseph": "joseph-bukari-nikpe",
    "djornobuah-alex-tetteh": "alex-tetteh-djornobuah",
    "frimpong-john-osei": "john-frimpong-osei",
    "godfrey-tangu-bayon": "bayon-godfrey-tangu",
    "hennric-david-yeboah": "david-hennric-yeboah",
    "iddrisu-haruna": "haruna-iddrisu",
    "jabaah-john-bennam": "john-bennam-jabaah",
    "john-oti-kwabena-bless": "john-kwabena-bless-oti",
    "joseph-bipoba-naabu": "naabu-joseph-bipoba",
    "kobena-mensah-wisdom-woyome": "wisdom-kobena-mensah-woyome",
    "kwame-alfred-agbesi": "alfred-kwame-agbesi",
    "marfo-amaniampong": "amaniampong-marfo",
    "muntaka-mohammed-mubarak": "mubarak-mohammed-muntaka",
    "mutawakilu-adam": "adam-mutawakilu",
    "naser-mahama-toure": "naser-toure-mahama",
    "oforiwaa-angela-alorwu-tay": "angela-oforiwaa-alorwu-tay",
    "seidu-amadu": "amadu-seidu",
    "ussif-mustapha": "mustapha-ussif",
    "yaw-frimpong-addo": "frimpong-yaw-addo",
}
TABLES = ["data/utterances_corpus.csv", "data/utterances_hansard.csv"]
JSONL = ["data/promises/candidates.jsonl", "data/promises/pledges_haiku.jsonl"]  # pipeline steps before pledges.jsonl


def remap_csv(path: Path, dry: bool) -> int:
    """Count the rows of an utterance table linked to an old id and, unless dry, change them to the new id.

    The table is written to a .tmp file first and then renamed over the old one, so a crash halfway
    never leaves a half-written table. Nothing is written when no row needs moving.

    Args:
        path: the CSV table.
        dry: only count.

    Returns:
        The number of rows with an old id.
    """
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    n = 0  # rows linked to an old id
    for r in rows:
        if r["mp_id"] in OLD_TO_NEW:
            n += 1
    if n and not dry:
        for r in rows:
            r["mp_id"] = OLD_TO_NEW.get(r["mp_id"], r["mp_id"])
        tmp = path.with_suffix(".tmp")
        with open(tmp, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        tmp.replace(path)
    return n


def remap_jsonl(path: Path, dry: bool) -> int:
    """The same as remap_csv for a JSON-lines file; rows with no mp_id are left as they are.

    Args:
        path: the .jsonl file.
        dry: only count.

    Returns:
        The number of rows with an old id.
    """
    rows = [json.loads(line) for line in open(path, encoding="utf-8")]
    n = 0  # rows linked to an old id
    for r in rows:
        if r.get("mp_id") in OLD_TO_NEW:
            n += 1
    if n and not dry:
        with open(path, "w", encoding="utf-8") as f:
            for r in rows:
                if r.get("mp_id") in OLD_TO_NEW:
                    r["mp_id"] = OLD_TO_NEW[r["mp_id"]]
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return n


def main(dry: bool) -> int:
    """Check common/mps.csv has only the new ids, move the old links, then check the tables still load.

    Args:
        dry: only count (--dry-run).

    Returns:
        0. A common/mps.csv that still has an old id stops the run with an AssertionError.
    """
    mps = read_mps(ROOT / "common" / "mps.csv")
    ids = {m.mp_id for m in mps}
    assert not ids & set(OLD_TO_NEW) and set(OLD_TO_NEW.values()) <= ids, "rebuild common/mps.csv with build_mps.py first"
    for p in TABLES:
        print(f"{p}: {remap_csv(ROOT / p, dry)} speeches moved")
    for p in JSONL:
        if (ROOT / p).exists():
            print(f"{p}: {remap_jsonl(ROOT / p, dry)} rows moved")
    if not dry:
        for p in TABLES:  # every mp_id must exist in mps.csv (decision 0003)
            print(f"{p}: {len(read_utterances(ROOT / p, mps))} rows pass read_utterances")
    return 0


if __name__ == "__main__":
    sys.exit(main("--dry-run" in sys.argv))
