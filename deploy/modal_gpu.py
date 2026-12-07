"""Run a GPU job from a branch of this repo on Modal (no queue, unlike Kaggle; about US$0.80 an hour on an L4).

    modal volume create mp-capstone                       # once
    modal volume put mp-capstone data/memo/qa.jsonl /in/qa.jsonl
    modal run --detach deploy/modal_gpu.py --branch 11-memo --name memo-1xN \
        --cmd "python repo/pipeline/memo/train_kaggle.py --qa /vol/in/qa.jsonl --condition 1xN --out /vol/memo-1xN"
    modal volume get mp-capstone /memo-1xN/run.log .

The inputs are corpus text (CC BY-NC-ND): they live only on the private volume. Everything the job prints goes to
/vol/<name>/run.log, with nvidia-smi and the commit first, as proof for run.md.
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
    run.remote(branch, name, cmd)
