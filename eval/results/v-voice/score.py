"""Score the voice test (#80): fine-tuned M3 against zero-shot whisper-small on the recorded questions.

    uv run python eval/results/v-voice/score.py <clips folder> <M3 checkpoint folder>

The clips folder holds v01.wav ... v30.wav (16 kHz mono 16-bit; convert a phone recording on a Mac with
`afconvert -f WAVE -d LEI16@16000 -c 1 in.m4a v01.wav`). The audio stays in the team Drive, never in git.
Writes predictions.csv (clip, model, seconds, hypothesis) and scores.json here: WER, and name accuracy (did the MP
or constituency name said come out right? a wrong name sends the search to the wrong MP).
"""

import csv
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from app.voice import transcribe  # noqa: E402

HERE = Path(__file__).parent


def words(text: str) -> list[str]:
    return re.sub(r"[^a-z0-9' ]", " ", text.lower().replace("-", " ")).split()


def edits(ref: list[str], hyp: list[str]) -> int:
    row = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        prev, row[0] = row[0], i
        for j, h in enumerate(hyp, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (r != h))
    return row[-1]


def name_ok(name: str, hyp: str) -> bool:
    return f" {' '.join(words(name))} " in f" {' '.join(words(hyp))} "


def main(clips: Path, m3: str):
    from transformers import pipeline
    refs = list(csv.DictReader(open(HERE / "references.csv")))
    zero = pipeline("automatic-speech-recognition", model="openai/whisper-small", device="cpu")
    models = {"m3": lambda b: transcribe(m3, b), "zero_shot": lambda b: _zero(zero, b)}
    rows, scores = [], {}
    for name, run in models.items():
        errs = total = names = 0
        secs = []
        for r in refs:
            clip = clips / f"{r['clip_id']}.wav"
            if not clip.exists():
                continue
            t = time.time()
            hyp = run(clip.read_bytes())
            secs.append(time.time() - t)
            errs += edits(words(r["text"]), words(hyp))
            total += len(words(r["text"]))
            names += name_ok(r["name_said"], hyp)
            rows.append([r["clip_id"], name, round(secs[-1], 2), hyp])
        n = len(secs)
        scores[name] = {"clips": n, "wer": round(errs / total, 3) if total else None,
                        "name_accuracy": round(names / n, 3) if n else None,
                        "seconds_median": round(sorted(secs)[n // 2], 2) if n else None}
    with open(HERE / "predictions.csv", "w", newline="") as f:
        csv.writer(f).writerows([["clip_id", "model", "seconds", "hypothesis"], *rows])
    (HERE / "scores.json").write_text(json.dumps(scores, indent=1) + "\n")
    print(json.dumps(scores, indent=1))


def _zero(pipe, recording: bytes) -> str:
    """Zero-shot whisper-small with the same reading and decoding as the app."""
    import app.voice as v
    real = v.load_whisper
    v.load_whisper = lambda _: pipe
    try:
        return transcribe("zero-shot", recording)
    finally:
        v.load_whisper = real


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2])
