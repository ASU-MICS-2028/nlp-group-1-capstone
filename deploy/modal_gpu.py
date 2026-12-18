"""Run a GPU job from a branch of this repo on Modal (no queue, unlike Kaggle; about US$0.80 an hour on an L4).

    modal volume create mp-capstone                       # once
    modal volume put mp-capstone data/memo/qa.jsonl /in/qa.jsonl
    modal run --detach deploy/modal_gpu.py --branch 11-memo --name memo-1xN \
        --cmd "python repo/pipeline/memo/train_kaggle.py --qa /vol/in/qa.jsonl --condition 1xN --out /vol/memo-1xN"
    modal volume get mp-capstone /memo-1xN/run.log .

The inputs are corpus text (CC BY-NC-ND): they live only on the private volume. Everything the job prints goes to
/vol/<name>/run.log, with nvidia-smi and the commit first, as proof for run.md.

Reads: the branch, cloned fresh from GitHub inside the job, and the inputs put on the mp-capstone volume.
Writes: /vol/<name>/ on the volume (run.log and whatever the command writes there).
Used for the runs in eval/results/r-retrieval/, c-topics/ and m-memo/ (see each run.md).
"""

import subprocess
import sys

import modal

app = modal.App("mp-capstone-gpu")
volume = modal.Volume.from_name("mp-capstone", create_if_missing=True)
image = (modal.Image.debian_slim(python_version="3.12").apt_install("git")
         .pip_install("torch", "transformers", "accelerate", "peft", "datasets", "sentence-transformers",
                      "bm25s", "PyStemmer", "numpy"))


@app.function(gpu="L4", image=image, volumes={"/vol": volume}, timeout=8 * 3600)
def run(branch: str, name: str, cmd: str):
    """On the GPU: run nvidia-smi, clone the branch, then the command, each logged to /vol/<name>/run.log.

    Each line of output goes to the terminal and the log as it comes, and the volume is saved after every step. A
    step that fails stops the job with its exit code.

    Args:
        branch: the git branch to clone.
        name: the run's folder on the volume.
        cmd: the shell command to run, from /root (the clone is in /root/repo).
    """
    out = f"/vol/{name}"
    subprocess.run(["mkdir", "-p", out], check=True)
    with open(f"{out}/run.log", "a") as log:
        for c in ["nvidia-smi", f"git clone -q -b {branch} https://github.com/ASU-MICS-2028/nlp-group-1-capstone repo "
                  "&& git -C repo log --oneline -1", cmd]:
            log.write(f"$ {c}\n")
            p = subprocess.Popen(c, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd="/root")
            for line in p.stdout:
                sys.stdout.write(line)
                log.write(line)
                log.flush()
            code = p.wait()
            log.write(f"[exit {code}]\n")
            volume.commit()
            if code:
                raise SystemExit(code)


@app.local_entrypoint()
def main(branch: str, name: str, cmd: str):
    """What `modal run` calls on the laptop: start run() on Modal with the same arguments."""
    run.remote(branch, name, cmd)
