"""Download the Ghana part of the corpus into data/ (decision 0005). Never commit the result.

    uv run python -m pipeline.data.download_corpus

Fetches africa.csv (about 600 MB, CC-BY-NC-ND 4.0) once into data/raw/ and skips it if it is already there.
It comes in 8 MB byte ranges: from a Google Cloud server, Hugging Face's file bridge answers 502 to one 600 MB
request and cuts each reply after about 1 MB. Bytes that arrive are kept and the next range starts after them;
a range that fails outright is tried up to 5 times.

Writes data/raw/africa.csv.part while downloading and renames it to africa.csv only at the end, so a
half-finished file never looks complete. build_corpus.py reads the result.
"""

import http.client
import time
import urllib.error
import urllib.request
from pathlib import Path

URL = "https://huggingface.co/datasets/MARIANNE-INRIA/PoliticalDebatesCorpus-EN/resolve/main/africa.csv"
OUT = Path(__file__).resolve().parents[2] / "data" / "raw" / "africa.csv"
CHUNK = 8 << 20


def _piece(start: int, chunk: int) -> bytes:
    """Up to `chunk` bytes from `start` (fewer if the reply is cut), b"" past the end; retries failures up to 5 times."""
    req = urllib.request.Request(URL, headers={"User-Agent": "nlp-group-1-capstone/0.1", "Range": f"bytes={start}-{start + chunk - 1}"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except http.client.IncompleteRead as e:
            if e.partial:
                return e.partial
            if attempt == 4:
                raise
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
    """Download the whole file range by range into out.

    Each range starts where the file on disk ends, so a reply cut short costs nothing: the next request
    asks for the rest. A short reply cannot mean "the end", so the loop stops only at an empty answer.

    Args:
        out: the final path; the download goes to out with ".part" until it is complete.
        chunk: bytes asked for per request (8 MB).
    """
    out.parent.mkdir(parents=True, exist_ok=True)
    part = out.with_suffix(".part")
    with open(part, "wb") as f:
        while True:
            data = _piece(f.tell(), chunk)
            if not data:  # stop only at the "past the end" answer, since a short reply may just be cut
                break
            f.write(data)
    part.rename(out)  # only a complete download gets the real name


def main() -> None:
    """Download africa.csv into data/raw/ unless it is already there."""
    if OUT.exists():
        print(f"already there: {OUT}")
        return
    download()
    print(f"saved {OUT} ({OUT.stat().st_size / 1e6:.0f} MB)")


if __name__ == "__main__":
    main()
