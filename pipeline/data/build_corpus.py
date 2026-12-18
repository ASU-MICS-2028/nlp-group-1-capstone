"""Turn the corpus's Ghana rows into the utterance table, with every speaker linked or `unknown` (decision 0003).

    uv run python -m pipeline.data.download_corpus   # once
    uv run python -m pipeline.data.build_corpus      # writes data/utterances_corpus.csv

Never commit the output: the corpus is CC-BY-NC-ND (decision 0005).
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
    out = ROOT / "data" / "utterances_corpus.csv"
    n = build(ROOT / "data" / "raw" / "africa.csv", out, read_mps(ROOT / "common" / "mps.csv"))
    print(f"wrote {n} utterances to {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
