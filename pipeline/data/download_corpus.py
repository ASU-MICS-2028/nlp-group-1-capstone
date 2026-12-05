"""Download the Ghana part of the corpus into data/ (decision 0005). Never commit the result.

    uv run python -m pipeline.data.download_corpus

Fetches africa.csv (about 600 MB, CC-BY-NC-ND 4.0) once into data/raw/ and skips it if it is already there.
It comes in 50 MB pieces, each tried up to 5 times: from a Google Cloud server, Hugging Face's file bridge answers
502 to one 600 MB request but serves byte ranges fine.
"""

import time
import urllib.error
import urllib.request
from pathlib import Path

URL = "https://huggingface.co/datasets/MARIANNE-INRIA/PoliticalDebatesCorpus-EN/resolve/main/africa.csv"
OUT = Path(__file__).resolve().parents[2] / "data" / "raw" / "africa.csv"
CHUNK = 50 << 20


def _piece(start: int, chunk: int) -> bytes:
    """Bytes start..start+chunk-1, b"" past the end; retries anything else up to 5 times."""
    req = urllib.request.Request(URL, headers={"User-Agent": "nlp-group-1-capstone/0.1", "Range": f"bytes={start}-{start + chunk - 1}"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 416:  # asked past the end of the file
                return b""
            if attempt == 4:
                raise
        except OSError:
            if attempt == 4:
                raise
        time.sleep(10)


def download(out: Path = OUT, chunk: int = CHUNK) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    part = out.with_suffix(".part")
    with open(part, "wb") as f:
        while data := _piece(f.tell(), chunk):
            f.write(data)
            if len(data) < chunk:
                break
    part.rename(out)  # only a complete download gets the real name


def main() -> None:
    if OUT.exists():
        print(f"already there: {OUT}")
        return
    download()
    print(f"saved {OUT} ({OUT.stat().st_size / 1e6:.0f} MB)")


if __name__ == "__main__":
    main()
