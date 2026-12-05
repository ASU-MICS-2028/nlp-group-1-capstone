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


@pytest.mark.network
def test_live_call():
    r = llm.client().messages.create(model=llm.MODEL, max_tokens=200, output_config={"effort": "low"},
                                     messages=[{"role": "user", "content": "Reply with the single word OK."}])
    assert r.stop_reason == "end_turn" and "OK" in "".join(b.text for b in r.content if b.type == "text")
