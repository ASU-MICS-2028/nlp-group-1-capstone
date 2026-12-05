"""Download the Ghana part of the corpus into data/ (decision 0005). Never commit the result.

    uv run python -m pipeline.data.download_corpus

Fetches africa.csv (about 600 MB, CC-BY-NC-ND 4.0) once into data/raw/ and skips it if it is already there.
"""

import shutil
import urllib.request
from pathlib import Path

URL = "https://huggingface.co/datasets/MARIANNE-INRIA/PoliticalDebatesCorpus-EN/resolve/main/africa.csv"
OUT = Path(__file__).resolve().parents[2] / "data" / "raw" / "africa.csv"


def main() -> None:
    if OUT.exists():
        print(f"already there: {OUT}")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    part = OUT.with_suffix(".part")
    with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "nlp-group-1-capstone/0.1"}), timeout=60) as r, open(part, "wb") as f:
        shutil.copyfileobj(r, f, length=1 << 20)
    part.rename(OUT)  # only a complete download gets the real name
    print(f"saved {OUT} ({OUT.stat().st_size / 1e6:.0f} MB)")


if __name__ == "__main__":
    main()
