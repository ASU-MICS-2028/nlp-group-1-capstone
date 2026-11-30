"""Block secrets and big files from being committed. The repo is public.

    python3 scripts/check_secrets.py --staged   # check what is about to be committed (pre-commit hook)
    python3 scripts/check_secrets.py --all      # check every tracked file (GitHub check)
"""

import re
import subprocess
import sys
from pathlib import Path

KEY = re.compile(r"sk-ant-[A-Za-z0-9_\-]{16,}|sk-[A-Za-z0-9]{32,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|hf_[A-Za-z0-9]{30,}")
BAD_PATH = re.compile(
    r"(^|/)\.env$|(^|/)data/|(^|/)africa\.csv$"  # the HF corpus is CC-BY-NC-ND: download it, never commit it
    r"|\.pdf$"  # Hansard PDFs are scraped data; only the report's own PDF is allowed (see main)
    r"|\.(gguf|safetensors|bin|pt|pth|ckpt|onnx|h5|keras|tflite|msgpack|npy|npz|pkl|parquet|arrow"  # models and data
    r"|wav|mp3|flac|ogg|opus|m4a|aac|webm|mp4"  # audio: a doctor's voice must never reach a public repo
    r"|zip|tar|tgz|tar\.gz)$",
    re.I,
)
MAX_MB = 5


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, errors="replace", check=True).stdout  # images are not text


def main():
    staged = "--staged" in sys.argv
    files = git("diff", "--cached", "--name-only", "--diff-filter=ACMR") if staged else git("ls-files")
    problems = []
    for path in filter(None, files.splitlines()):
        if BAD_PATH.search(path) and not (path.startswith("report/") and path.lower().endswith(".pdf")):
            problems.append(f"{path}: this file must never be committed (secrets, data, a model, audio or a PDF)")
            continue
        blob = git("show", f":{path}") if staged else Path(path).read_text(errors="ignore")
        if len(blob.encode()) > MAX_MB * 1024 * 1024:
            problems.append(f"{path}: larger than {MAX_MB} MB; big files go on the Drive, not in git")
        for n, line in enumerate(blob.splitlines(), 1):
            if KEY.search(line):
                problems.append(f"{path}:{n}: looks like an API key or private key")
    if problems:
        sys.exit("Blocked, the repo is public:\n  " + "\n  ".join(problems) + "\nRemove these from the commit (git restore --staged <file>) and try again.")


if __name__ == "__main__":
    main()
