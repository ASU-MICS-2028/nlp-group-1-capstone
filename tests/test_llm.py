import pytest

from common import llm


def test_key_read_from_env_file_without_exporting(tmp_path, monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    env = tmp_path / ".env"
    env.write_text("# comment\nHF_TOKEN=\nLLM_API_KEY = 'abc123'\n")
    assert llm.api_key(env) == "abc123"


def test_environment_variable_wins(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "from-env")
    assert llm.api_key(tmp_path / "missing.env") == "from-env"


def test_missing_key_says_where_to_put_it(tmp_path, monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    (tmp_path / ".env").write_text("LLM_API_KEY=\n")
    with pytest.raises(RuntimeError, match="LLM_API_KEY"):
        llm.api_key(tmp_path / ".env")


def test_cost_is_priced_by_model():
    from types import SimpleNamespace
    usage = SimpleNamespace(input_tokens=1_000_000, output_tokens=1_000_000)
    assert llm.cost_usd(usage) == pytest.approx(24.0)  # Opus is the default
    assert llm.cost_usd(usage, llm.HAIKU) == pytest.approx(0.60)


@pytest.mark.network
def test_live_call():
    r = llm.client().messages.create(model=llm.MODEL, max_tokens=200, output_config={"effort": "low"},
                                     messages=[{"role": "user", "content": "Reply with the single word OK."}])
    assert r.stop_reason == "end_turn" and "OK" in "".join(b.text for b in r.content if b.type == "text")


class FakeMessages:
    def __init__(self):
        self.calls = 0

    def create(self, **kw):
        from types import SimpleNamespace
        self.calls += 1
        return SimpleNamespace(usage=SimpleNamespace(input_tokens=100_000, output_tokens=0))  # US$0.40 a call


def test_daily_cap_stops_calls_once_the_day_is_spent(tmp_path):
    inner = __import__("types").SimpleNamespace(messages=FakeMessages())
    day = {"d": "2026-12-06"}
    capped = llm.DailyCapped(lambda: inner, cap_usd=1.0, ledger=tmp_path / "spend.json", today=lambda: day["d"])
    for _ in range(3):  # 0.40 + 0.40 + 0.40: the third goes over and is allowed, the fourth is not
        capped.messages.create(model="m")
    with pytest.raises(llm.SpendCapReached):
        capped.messages.create(model="m")
    assert inner.messages.calls == 3
    again = llm.DailyCapped(lambda: inner, cap_usd=1.0, ledger=tmp_path / "spend.json", today=lambda: day["d"])
    with pytest.raises(llm.SpendCapReached):  # the ledger survives a restart
        again.messages.create(model="m")
    day["d"] = "2026-12-07"
    again.messages.create(model="m")  # a new day starts at zero
    assert inner.messages.calls == 4


def test_capped_client_is_only_built_when_first_used(tmp_path):
    def no_key():
        raise RuntimeError("No Claude key")
    llm.DailyCapped(no_key, cap_usd=2.0, ledger=tmp_path / "spend.json")  # the app must still start without a key


def test_cost_counts_web_searches():
    from types import SimpleNamespace as NS
    from common.llm import cost_usd
    u = NS(input_tokens=1_000_000, output_tokens=0, server_tool_use=NS(web_search_requests=3))
    assert cost_usd(u) == 4.00 + 0.03


def test_daily_cap_prices_haiku_calls_at_haiku_rates(tmp_path):
    inner = __import__("types").SimpleNamespace(messages=FakeMessages())
    capped = llm.DailyCapped(lambda: inner, cap_usd=1.0, ledger=tmp_path / "spend.json", today=lambda: "2026-12-09")
    capped.messages.create(model=llm.HAIKU)
    assert __import__("json").loads((tmp_path / "spend.json").read_text()) == {"2026-12-09": pytest.approx(0.01)}
