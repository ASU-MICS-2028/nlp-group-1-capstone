"""Turn the corpus's Ghana rows into the utterance table, with every speaker linked or `unknown` (decision 0003).

Run:

    uv run python -m pipeline.data.download_corpus   # once
    uv run python -m pipeline.data.build_corpus      # writes data/utterances_corpus.csv

Reads:
    - data/raw/africa.csv (from download_corpus.py): the PoliticalDebatesCorpus-EN rows; only the
      GhanaParliament_ rows with text are used;
    - common/mps.csv (from scripts/build_mps.py), for the speaker linker.
Writes:
    - data/utterances_corpus.csv, in decision 0003's columns. The full build gives 346,173 speeches from
      1,583 sittings, 2005 to July 2024, in about 10 seconds (eval/results/d-corpus-linking/run.md).

Never commit the output: the corpus is CC-BY-NC-ND (decision 0005).

Place in the pipeline: pipeline/retrieval/bm25.py indexes the table, and the app, stance, MeMo and
promise steps read it through common/contracts.py.
"""

import csv
import sys
from collections import defaultdict
from pathlib import Path

from common.contracts import MP, Utterance, read_mps
from pipeline.data.link_speakers import Linker

ROOT = Path(__file__).resolve().parents[2]
COLUMNS = ["utt_id", "sitting_date", "source", "source_ref", "speaker_raw", "mp_id", "link_method", "text"]


def build(src: Path, out: Path, mps: list[MP]) -> int:
    """Group the corpus's Ghana rows by sitting, link each speaker, and write the utterance table.

    Steps:
      1. Read the CSV and keep rows whose ID starts with "GhanaParliament_" and whose text is not blank.
         The corpus writes dates as DD-MM-YYYY; they become ISO dates.
      2. Group the rows by sitting date, in file order, because the linker needs a whole sitting at once
         (a short name like "Mr Iddrisu" is resolved by a full name said the same day).
      3. For each sitting, oldest first, link its speakers and write one row per speech. The utt_id is
         "corpus:<date>:<number in the sitting>", so it stays the same on every rebuild.

    Args:
        src: the corpus CSV (africa.csv).
        out: where to write the table; its folder is made if needed.
        mps: the MP list.

    Returns:
        The number of utterances written.
    """
    csv.field_size_limit(sys.maxsize)  # some speeches are very long
    sittings = defaultdict(list)  # ISO date -> [(corpus ID, speaker, text)], in file order
    with open(src, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["ID"].startswith("GhanaParliament_") and r["text"].strip():
                d, m, y = r["date"].split("-")
                sittings[f"{y}-{m}-{d}"].append((r["ID"], r["speaker"], r["text"]))
    linker = Linker(mps)
    n = 0
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        for day in sorted(sittings):
            rows = sittings[day]
            speakers = [speaker for _, speaker, _ in rows]
            links = linker.link_sitting(day, speakers)  # one (mp_id, link_method) per row, same order
            for seq, ((cid, speaker, text), (mp_id, method)) in enumerate(zip(rows, links), 1):
                u = Utterance(f"corpus:{day}:{seq:05d}", day, "corpus", f"{cid}#{seq}", speaker, mp_id, method, text)
                w.writerow([u.utt_id, u.sitting_date, u.source, u.source_ref, u.speaker_raw, u.mp_id or "", u.link_method, u.text])
                n += 1
    return n


def main() -> None:
    """Build data/utterances_corpus.csv from data/raw/africa.csv and common/mps.csv."""
    out = ROOT / "data" / "utterances_corpus.csv"
    n = build(ROOT / "data" / "raw" / "africa.csv", out, read_mps(ROOT / "common" / "mps.csv"))
    print(f"wrote {n} utterances to {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
