"""The one place the project talks to Claude (slots G and M; decision 0006).

    from common.llm import client, MODEL
    client().messages.create(model=MODEL, ...)

The key comes from LLM_API_KEY in the environment or in .env. It is never printed or logged.

Run: not on its own; the answer writer, stance, promises, news checks, Twi translation and MeMo import it.
Reads: LLM_API_KEY (and other settings, through env) from the environment or .env.
Writes: only DailyCapped writes, to the ledger file it is given (the app's is data/spend.json, decision 0006).
Prices are US$ per million tokens: Opus 4.00 in and 20.00 out, Haiku 0.10 and 0.50; web search US$10 per 1,000.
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
    """The Claude key (LLM_API_KEY).

    Raises:
        RuntimeError: no key is set; the message says where to put it, never the key itself.
    """
    key = env("LLM_API_KEY", env_file)
    if not key:
        raise RuntimeError("No Claude key: put LLM_API_KEY=... in .env (never commit it)")
    return key


def client() -> anthropic.Anthropic:
    """A Claude client with the key from api_key()."""
    return anthropic.Anthropic(api_key=api_key())


def cost_usd(usage, model: str = MODEL) -> float:
    """What one Claude call cost, in US$, from its usage: tokens in and out at the model's price, plus web searches.

    Args:
        usage: the response's usage (input_tokens, output_tokens, and server_tool_use when a tool ran).
        model: MODEL or HAIKU.

    Returns:
        The cost in US$.
    """
    p = PRICE_PER_MTOK[model]
    tool_use = getattr(usage, "server_tool_use", None)  # only there when the call used a server tool
    searches = getattr(tool_use, "web_search_requests", 0) or 0
    return (usage.input_tokens * p["input"] + usage.output_tokens * p["output"]) / 1e6 + searches * PRICE_PER_SEARCH


def _today() -> str:
    """Today's date as YYYY-MM-DD."""
    return date.today().isoformat()


class SpendCapReached(RuntimeError):
    """Today's Claude budget is used up (decision 0006)."""


class DailyCapped:
    """A Claude client that stops calling once today's spend reaches cap_usd.

    The spend per day lives in a small JSON file, so a restart does not reset it. The call that crosses the cap is
    allowed (its cost is only known afterwards); the next one is refused. The client is built on first use, so the app
    starts even without a key.
    """

    def __init__(self, make_client, cap_usd: float, ledger: Path, today=_today):
        """Set up the cap; no client is built and no file is read yet.

        Args:
            make_client: builds the real client when first needed (common.llm.client in the app).
            cap_usd: the most to spend in a day (US$2 in the app).
            ledger: the JSON file of spend per day.
            today: gives today's date as YYYY-MM-DD.
        """
        self.make_client = make_client
        self.cap = cap_usd
        self.ledger = Path(ledger)
        self.today = today  # a function giving today's date; tests pass their own
        self.inner = None  # the real client, built on first use
        self.lock = threading.Lock()  # one ledger update at a time (the app answers from several threads)
        self.messages = self  # so callers can write capped.messages.create(...) as with the real client

    def _spent(self) -> dict:
        """The ledger: {date: US$ spent}, or {} before the first call."""
        return json.loads(self.ledger.read_text()) if self.ledger.exists() else {}

    def create(self, **kw):
        """messages.create with the cap: refuse if today's spend has reached it, else call and add the cost.

        The lock is held for the ledger checks but not during the call itself, so the page's parallel stance calls
        do not wait for each other. A model with no price in PRICE_PER_MTOK is counted at Opus prices.

        Args:
            kw: the arguments for the real messages.create.

        Returns:
            The real response.

        Raises:
            SpendCapReached: today's spend has reached the cap.
        """
        with self.lock:
            if self._spent().get(self.today(), 0.0) >= self.cap:
                raise SpendCapReached()
            if not self.inner:
                self.inner = self.make_client()
        r = self.inner.messages.create(**kw)
        with self.lock:
            spent = self._spent()
            model = kw.get("model")
            if model not in PRICE_PER_MTOK:
                model = MODEL  # a model with no price is counted at Opus prices
            spent[self.today()] = spent.get(self.today(), 0.0) + cost_usd(r.usage, model)
            self.ledger.parent.mkdir(parents=True, exist_ok=True)
            self.ledger.write_text(json.dumps(spent, indent=1))
        return r
