"""The one place the project talks to Claude (slots G and M; decision 0006).

    from common.llm import client, MODEL
    client().messages.create(model=MODEL, ...)

The key comes from LLM_API_KEY in the environment or in .env. It is never printed or logged.
"""

import json
import os
import threading
from datetime import date
from pathlib import Path

import anthropic

ROOT = Path(__file__).resolve().parents[1]
MODEL = "claude-opus-5-5"
HAIKU = "claude-haiku-5-5"  # bulk work, e.g. MeMo's synthetic QA (#11)
PRICE_PER_MTOK = {MODEL: {"input": 4.00, "output": 20.00}, HAIKU: {"input": 0.10, "output": 0.50}}  # US$
PRICE_PER_SEARCH = 0.01  # web search: $10 per 1,000


def env(name: str, env_file: Path = ROOT / ".env") -> str:
    """A setting from the environment, else from .env; "" if neither has it."""
    value = os.environ.get(name, "").strip()
    if not value and env_file.exists():
        for line in env_file.read_text().splitlines():
            k, _, v = line.partition("=")
            if k.strip() == name:
                value = v.strip().strip("'\"")
    return value


def api_key(env_file: Path = ROOT / ".env") -> str:
    key = env("LLM_API_KEY", env_file)
    if not key:
        raise RuntimeError("No Claude key: put LLM_API_KEY=... in .env (never commit it)")
    return key


def client() -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=api_key())


def cost_usd(usage, model: str = MODEL) -> float:
    p = PRICE_PER_MTOK[model]
    searches = getattr(getattr(usage, "server_tool_use", None), "web_search_requests", 0) or 0
    return (usage.input_tokens * p["input"] + usage.output_tokens * p["output"]) / 1e6 + searches * PRICE_PER_SEARCH


class SpendCapReached(RuntimeError):
    """Today's Claude budget is used up (decision 0006)."""


class DailyCapped:
    """A Claude client that stops calling once today's spend reaches cap_usd.

    The spend per day lives in a small JSON file, so a restart does not reset it. The call that crosses the cap is
    allowed (its cost is only known afterwards); the next one is refused. The client is built on first use, so the app
    starts even without a key.
    """

    def __init__(self, make_client, cap_usd: float, ledger: Path, today=lambda: date.today().isoformat()):
        self.make_client, self.cap, self.ledger, self.today = make_client, cap_usd, Path(ledger), today
        self.inner, self.lock, self.messages = None, threading.Lock(), self

    def _spent(self) -> dict:
        return json.loads(self.ledger.read_text()) if self.ledger.exists() else {}

    def create(self, **kw):
        with self.lock:
            if self._spent().get(self.today(), 0.0) >= self.cap:
                raise SpendCapReached()
            self.inner = self.inner or self.make_client()
        r = self.inner.messages.create(**kw)
        with self.lock:
            spent = self._spent()
            spent[self.today()] = spent.get(self.today(), 0.0) + cost_usd(r.usage, kw.get("model") if kw.get("model") in PRICE_PER_MTOK else MODEL)
            self.ledger.parent.mkdir(parents=True, exist_ok=True)
            self.ledger.write_text(json.dumps(spent, indent=1))
        return r
