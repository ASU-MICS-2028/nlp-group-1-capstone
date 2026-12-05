"""The one place the project talks to Claude (slots G and M; decision 0006).

    from common.llm import client, MODEL
    client().messages.create(model=MODEL, ...)

The key comes from LLM_API_KEY in the environment or in .env. It is never printed or logged.
"""

import os
from pathlib import Path

import anthropic

ROOT = Path(__file__).resolve().parents[1]
MODEL = "claude-opus-5-5"  # $4 / $20 per million input / output tokens
PRICE_PER_MTOK = {"input": 4.00, "output": 20.00}


def api_key(env_file: Path = ROOT / ".env") -> str:
    key = os.environ.get("LLM_API_KEY", "").strip()
    if not key and env_file.exists():
        for line in env_file.read_text().splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "LLM_API_KEY":
                key = value.strip().strip("'\"")
    if not key:
        raise RuntimeError("No Claude key: put LLM_API_KEY=... in .env (never commit it)")
    return key


def client() -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=api_key())


def cost_usd(usage) -> float:
    return (usage.input_tokens * PRICE_PER_MTOK["input"] + usage.output_tokens * PRICE_PER_MTOK["output"]) / 1e6
