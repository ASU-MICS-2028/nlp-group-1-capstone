"""The memory model on a Modal GPU, so memo_answer's Claude calls (and the key) stay on this machine (issue #11).

    memory = remote_memory("memo-1xN")      # the adapter train_kaggle.py saved to the mp-capstone volume
    memory("Osei Kyei Mensah Bonsu, MP for Suame: what did he say about road tolls?")

One L4 container loads the adapter once and stays up 10 minutes between questions.

Run once before `compare memo`: `uv run --with modal modal deploy pipeline/memo/modal_memory.py` (compare.py).
Reads: the adapters memo-1xN-r64 and memo-0xN-r64 on the mp-capstone Modal volume. Writes: nothing.
Place in the pipeline: compare.py's memo() passes remote_memory(...) to answer.py's memo_answer as its memory.
"""

import modal

app = modal.App("mp-memo-memory")
volume = modal.Volume.from_name("mp-capstone")
image = (modal.Image.debian_slim(python_version="3.12").pip_install("torch", "transformers", "accelerate", "peft")
         .add_local_python_source("pipeline", "common"))


@app.cls(gpu="L4", image=image, volumes={"/vol": volume}, scaledown_window=600, timeout=3600)
class Memory:
    """The memory model for one adapter, kept loaded on the GPU between calls."""

    adapter: str = modal.parameter()

    @modal.enter()
    def load(self):
        """Load the adapter when the container starts (answer.load_memory)."""
        from pipeline.memo.answer import load_memory
        self.memory = load_memory(f"/vol/{self.adapter}")

    @modal.method()
    def ask(self, question: str) -> str:
        """The memory model's greedy reply to one question."""
        return self.memory(question)


def remote_memory(adapter: str):
    """A memory(question) function that sends each question to the deployed Memory class on Modal.

    Args:
        adapter: the adapter's folder on the volume, for example "memo-1xN-r64".

    Returns:
        memory(question) -> reply text.
    """
    m = modal.Cls.from_name("mp-memo-memory", "Memory")(adapter=adapter)

    def memory(q):
        """Ask the remote memory model one question."""
        return m.ask.remote(q)
    return memory
