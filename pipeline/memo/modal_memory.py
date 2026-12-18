"""The memory model on a Modal GPU, so memo_answer's Claude calls (and the key) stay on this machine (issue #11).

    memory = remote_memory("memo-1xN")      # the adapter train_kaggle.py saved to the mp-capstone volume
    memory("Osei Kyei Mensah Bonsu, MP for Suame: what did he say about road tolls?")

One L4 container loads the adapter once and stays up 10 minutes between questions.
"""

import modal

app = modal.App("mp-memo-memory")
volume = modal.Volume.from_name("mp-capstone")
image = (modal.Image.debian_slim(python_version="3.12").pip_install("torch", "transformers", "accelerate", "peft")
         .add_local_python_source("pipeline", "common"))


@app.cls(gpu="L4", image=image, volumes={"/vol": volume}, scaledown_window=600, timeout=3600)
class Memory:
    adapter: str = modal.parameter()

    @modal.enter()
    def load(self):
        from pipeline.memo.answer import load_memory
        self.memory = load_memory(f"/vol/{self.adapter}")

    @modal.method()
    def ask(self, question: str) -> str:
        return self.memory(question)


def remote_memory(adapter: str):
    m = modal.Cls.from_name("mp-memo-memory", "Memory")(adapter=adapter)

    def memory(q):
        return m.ask.remote(q)
    return memory
