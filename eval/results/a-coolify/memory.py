"""Memory and speed of the app's own loading, search and voice paths on a CPU, with no paid call (#151).

Run inside the app's container (Dockerfile), with this folder at /check and the data at /app/data; run.md has the command.
Prints one line per step: seconds, memory now and the peak so far (MB, from /proc/self/status).
"""
import io
import sys
import time
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, "/app")


def step(name, fn):
    """Run fn, print its time and the process's memory, and return what it returned."""
    t = time.time()
    out = fn()
    mem = dict(line.split(":", 1) for line in Path("/proc/self/status").read_text().splitlines() if line.startswith("Vm"))
    print(f"{name:28} {time.time() - t:6.2f} s  now {int(mem['VmRSS'].split()[0]) // 1024:5} MB  "
          f"peak {int(mem['VmHWM'].split()[0]) // 1024:5} MB", flush=True)
    return out


def main():
    """Load the service, search twice (the first loads the index), then transcribe 5 s of noise twice."""
    from app.service import load_default
    from app.voice import transcribe

    svc = step("load_default", load_default)
    print("speeches", len(svc.utts))
    for q in ("roads in my area", "school feeding programme", "galamsey and rivers"):
        hits = step(f"search: {q}", lambda: svc.search_fn(q, mp_id=None, k=8))
        print("   ", " ".join(h.utt_id for h in hits))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(16_000)
        w.writeframes((np.random.default_rng(0).normal(0, 800, 5 * 16_000)).astype("<i2").tobytes())
    for n in (1, 2):
        step(f"voice, 5 s clip, run {n}", lambda: transcribe("/whisper", buf.getvalue()))


main()
