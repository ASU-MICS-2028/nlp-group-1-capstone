"""Block secrets, data and big files from being committed. The repo is public.

Run:

    python3 scripts/check_secrets.py --staged   # check what is about to be committed (pre-commit hook)
    python3 scripts/check_secrets.py --all      # check every tracked file (GitHub check)

Reads:
    - the list of staged files (`git diff --cached`) or of tracked files (`git ls-files`), and each file's text.
Writes:
    - nothing; it prints what is wrong and exits with an error, which stops the commit or fails the check.

It blocks three things: paths that must never be in git (.env, data/, the corpus, PDFs other than the
report's, models, audio, archives), files over MAX_MB, and lines that look like an API key or a private key.

Place in the repo's workflow: .githooks/pre-commit runs it with --staged before every commit, and
.github/workflows/checks.yml runs it with --all on every push and pull request.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

KEY = re.compile(
    r"sk-ant-[A-Za-z0-9_\-]{16,}|sk-[A-Za-z0-9_\-]{32,}"  # Anthropic, OpenAI (incl. sk-proj-)
    r"|AIza[0-9A-Za-z_\-]{35}|gsk_[A-Za-z0-9]{40,}|gh[pousr]_[A-Za-z0-9]{36}"  # Google/Gemini, Groq, GitHub
    r"|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|hf_[A-Za-z0-9]{30,}"
)
BAD_PATH = re.compile(
    r"(^|/)\.env(\..+)?$|^data/|(^|/)africa\.csv$"  # .env files; the top-level data/ folder; the corpus (CC-BY-NC-ND)
    r"|\.pdf$"  # Hansard PDFs are scraped data; only the report's own PDF (report/*.pdf) is allowed
    r"|\.(gguf|safetensors|bin|pt|pth|ckpt|onnx|h5|keras|tflite|msgpack|npy|npz|pkl|parquet|arrow"  # models and data
    r"|wav|mp3|flac|ogg|opus|m4a|aac|webm|mp4"  # audio and video
    r"|zip|tar|tgz|tar\.gz)$",
    re.I,
)
ALLOWED = re.compile(r"^report/[^/]+\.pdf$|(^|/)\.env\.example$", re.I)
MAX_MB = 5


def git(*args):
    """Run a git command and return what it prints."""
    # quotePath=false: non-ASCII names (Ɛ, Ɔ, an en dash) come back as plain text, not "\342\200\223"
    return subprocess.run(["git", "-c", "core.quotePath=false", *args], capture_output=True, text=True, errors="replace", check=True).stdout


def main():
    """Check every staged (--staged) or tracked file, and exit with the list of problems if there are any.

    A blocked path is reported without reading the file. With --staged the size and text come from the
    staged copy (`git show :path`), not the working file, because that is what will be committed.
    """
    staged = "--staged" in sys.argv
    files = git("diff", "--cached", "--name-only", "--diff-filter=ACMR") if staged else git("ls-files")
    problems = []
    for path in filter(None, files.splitlines()):
        if BAD_PATH.search(path) and not ALLOWED.search(path):
            problems.append(f"{path}: this file must never be committed (secrets, data, a model, audio or a PDF)")
            continue
        if staged:
            size = int(git("cat-file", "-s", f":{path}"))
            blob = git("show", f":{path}")
        else:
            if not os.path.isfile(path):
                continue  # deleted in the working tree, a folder link or a submodule
            size = os.path.getsize(path)
            blob = Path(path).read_text(errors="ignore")
        if size > MAX_MB * 1024 * 1024:
            problems.append(f"{path}: larger than {MAX_MB} MB; big files go on the Drive, not in git")
        for n, line in enumerate(blob.splitlines(), 1):
            if KEY.search(line):
                problems.append(f"{path}:{n}: looks like an API key or private key")
    if problems:
        sys.exit("Blocked, the repo is public:\n  " + "\n  ".join(problems) + "\nRemove these from the commit (git restore --staged <file>) and try again.")


if __name__ == "__main__":
    main()
