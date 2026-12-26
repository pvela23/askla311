"""Offline tests for citylens/llm.py: provider config, key redaction, rate-limit retry, Gemini adapter."""
from types import SimpleNamespace as NS

import pytest
from langchain_core.messages import AIMessage, ToolMessage

from citylens import baseline, llm
from citylens.executor import DEFAULT_DB, Executor

FAKE_KEY = "AIzaFAKE-test-key-0123456789"


# ---------------------------------------------------------------- config and redaction

@pytest.fixture
def env_file(monkeypatch, tmp_path):
    """An existing .env file, so these tests don't depend on the repo's own (a fresh copy has none)."""
    f = tmp_path / ".env"
    f.write_text("# test\n")
    monkeypatch.setattr(llm, "ENV_FILE", f)
    return f


def test_provider_and_model_from_env(monkeypatch, env_file):
    monkeypatch.setenv("LLM_PROVIDER", "Gemini")
    monkeypatch.delenv("LLM_MODEL", raising=False)
    monkeypatch.delenv("CITYLENS_MODEL", raising=False)
    assert llm.provider_name() == "gemini"
    assert llm.model_name("gemini") == "gemini-flash-latest"
    monkeypatch.setenv("LLM_MODEL", "gemini-pro-latest")
    assert llm.model_name("gemini") == "gemini-pro-latest"


def test_unknown_provider(monkeypatch, env_file):
    monkeypatch.setenv("LLM_PROVIDER", "nope")
    with pytest.raises(llm.ConfigError, match="not supported"):
        llm.provider_name()


def test_missing_key_message_has_no_value(monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "")
    with pytest.raises(llm.ConfigError, match="GOOGLE_API_KEY is not set"):
        llm.GeminiLLM(model="gemini-flash-latest")


def test_redact(monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", FAKE_KEY)
    out = llm.redact(f"failed: key={FAKE_KEY} https://x/y?key=abc123&z=1")
    assert FAKE_KEY not in out and "abc123" not in out and "<GOOGLE_API_KEY redacted>" in out


# ---------------------------------------------------------------- rate-limit retry

class Fake429(Exception):
    status_code = 429


def test_retry_pauses_then_succeeds(capsys):
    calls, sleeps = [], []

    def fn():
        calls.append(1)
        if len(calls) < 3:
            raise Fake429("Please retry in 7.5s.")
        return "ok"

    out = llm.call_with_rate_limit_retry(fn, lambda e: isinstance(e, Fake429), label="Test",
                                         retries=5, sleep=sleeps.append)
    assert out == "ok" and len(calls) == 3 and len(sleeps) == 2
    assert all(8.5 <= s <= 9.5 for s in sleeps)              # server hint + 1s + jitter
    assert "Test rate limited" in capsys.readouterr().err


def test_retry_gives_up():
    def fn():
        raise Fake429("slow down")
    with pytest.raises(llm.RateLimited):
        llm.call_with_rate_limit_retry(fn, lambda e: True, label="Test", retries=2, sleep=lambda s: None)


def test_non_rate_limit_errors_are_not_retried():
    calls = []

    def fn():
        calls.append(1)
        raise ValueError("bad request")
    with pytest.raises(ValueError):
        llm.call_with_rate_limit_retry(fn, lambda e: isinstance(e, Fake429), label="Test", sleep=lambda s: None)
    assert len(calls) == 1


def test_is_retryable():
    class E(Exception):
        pass
    assert llm.is_retryable(Fake429("x"))
    assert llm.is_retryable(E("503 UNAVAILABLE. {'error': {'code': 503}}"))
    assert llm.is_retryable(E("504 DEADLINE_EXCEEDED. {...}"))
    assert not llm.is_retryable(E("400 INVALID_ARGUMENT. {...}"))
    assert llm.is_retryable(E("[429] Too Many Requests\nRequestID: x"))     # NVIDIA NIM format
    assert not llm.is_retryable(E("[400] Bad Request\nbad tool"))
    assert not llm.is_retryable(ValueError("bad sql"))


def test_retry_after_header():
    e = Fake429("x")
    e.response = NS(headers={"retry-after": "12"})
    assert llm._retry_after_s(e) == 12.0


# ---------------------------------------------------------------- Gemini adapter (fake chat model)

class FakeChat:
    """Stands in for ChatGoogleGenerativeAI: bind_tools() returns itself, invoke() replays messages."""
    def __init__(self, replies):
        self.replies, self.calls, self.tool_choices = list(replies), [], []

    def bind_tools(self, tools, tool_choice=None):
        self.tools = tools
        self.tool_choices.append(tool_choice)
        return self

    def invoke(self, messages):
        self.calls.append(list(messages))
        r = self.replies.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


def ai(content="", tool_calls=None, finish="STOP"):
    return AIMessage(content=content, tool_calls=tool_calls or [],
                     response_metadata={"finish_reason": finish, "model_name": "gemini-flash-latest"},
                     usage_metadata={"input_tokens": 1000, "output_tokens": 50, "total_tokens": 1050,
                                     "input_token_details": {"cache_read": 400}})


@pytest.mark.skipif(not DEFAULT_DB.exists(), reason="data/citylens.duckdb not built")
def test_gemini_tool_loop(monkeypatch):
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)
    fc = FakeChat([
        Fake429("quota"),                                                  # retried, not fatal
        ai(tool_calls=[{"name": "run_sql", "args": {"sql": "SELECT count(*) AS n FROM cases", "purpose": "t"},
                        "id": "c1"}]),
        ai(content=[{"type": "thinking", "thinking": "summing up"}, {"type": "text", "text": "**Answer:** lots."}]),
    ])
    g = llm.GeminiLLM(model="gemini-flash-latest", chat=fc)
    with Executor() as ex:
        s = baseline.answer("how many?", graph=baseline.build_graph(executor=ex, llm=g))
    assert s["final_text"] == "**Answer:** lots." and s["thinking_summaries"] == ["summing up"]
    assert len(s["sql_runs"]) == 1 and s["sql_runs"][0]["ok"]
    # schema sent to Gemini has no additionalProperties; system prompt goes first
    assert "additionalProperties" not in fc.tools[0]["parameters"]
    assert "# data/quirks.md" in fc.calls[0][0].content
    # the tool result goes back as a ToolMessage paired with the call id
    tm = fc.calls[-1][-1]
    assert isinstance(tm, ToolMessage) and tm.tool_call_id == "c1" and tm.status == "success"
    assert s["usage"] == {"input_tokens": 1200, "output_tokens": 100,
                          "cache_creation_input_tokens": 0, "cache_read_input_tokens": 800}
    assert s["cost_usd"] is None                                         # no Gemini prices on file


def test_gemini_stop_reasons():
    fc = FakeChat([ai("cut", finish="MAX_TOKENS"), ai("", finish="SAFETY")])
    g = llm.GeminiLLM(model="m", chat=fc)
    assert g.call("sys", [], baseline.RUN_SQL_TOOL, allow_tools=False).stop_reason == "max_tokens"
    assert g.call("sys", [], baseline.RUN_SQL_TOOL, allow_tools=True).stop_reason == "refusal"
    assert fc.tool_choices == ["none", "auto"]


# ---------------------------------------------------------------- NVIDIA adapter (fake chat model)

def test_nvidia_turn_parsing(monkeypatch):
    monkeypatch.setenv("NVIDIA_API_KEY", "nvapi-FAKE-0123456789")
    msg = AIMessage(content="", tool_calls=[{"name": "run_sql", "args": {"sql": "SELECT 1", "purpose": "p"}, "id": "x1"}],
                    additional_kwargs={"reasoning_content": "let me count"},
                    response_metadata={"finish_reason": "tool_calls", "model_name": "deepseek-ai/deepseek-v4-pro"},
                    usage_metadata={"input_tokens": 500, "output_tokens": 20, "total_tokens": 520})
    fc = FakeChat([msg, ai("cut", finish="length")])
    n = llm.NvidiaLLM(model="deepseek-ai/deepseek-v4-pro", chat=fc)
    t = n.call("sys", [], baseline.RUN_SQL_TOOL, allow_tools=True)
    assert t.stop_reason == "tool_use" and t.content[0].type == "thinking"
    assert t.content[-1].input == {"sql": "SELECT 1", "purpose": "p"} and t.usage["input_tokens"] == 500
    assert n.call("sys", [], baseline.RUN_SQL_TOOL, allow_tools=False).stop_reason == "max_tokens"


def test_nvidia_auth_error(monkeypatch):
    class Bad(FakeChat):
        def invoke(self, messages):
            raise Exception("[401] Unauthorized\nPlease check or regenerate your API key.")
    n = llm.NvidiaLLM(model="m", chat=Bad([]))
    with pytest.raises(llm.AuthError, match="NVIDIA_API_KEY"):
        n.call("sys", [], baseline.RUN_SQL_TOOL, allow_tools=True)


def test_nvidia_final_call_has_no_tools(monkeypatch):
    """NIM answers 400 to tool_choice="none": out of query budget, call the model with no tools attached."""
    class Chat(FakeChat):
        def __init__(self, replies):
            super().__init__(replies)
            self.unbound_calls = 0

        def bind_tools(self, tools, tool_choice=None):
            self.tool_choices.append(tool_choice)
            return FakeChat.__new__(FakeChat)  # never invoked in this test

        def invoke(self, messages):
            self.unbound_calls += 1
            return super().invoke(messages)

    fc = Chat([ai("**Answer:** done.")])
    n = llm.NvidiaLLM(model="m", chat=fc)
    t = n.call("sys", [], baseline.RUN_SQL_TOOL, allow_tools=False)
    assert t.stop_reason == "end_turn" and fc.unbound_calls == 1 and "none" not in fc.tool_choices

    g = llm.GeminiLLM(model="m", chat=FakeChat([ai("x")]))         # Gemini still uses tool_choice="none"
    g.call("sys", [], baseline.RUN_SQL_TOOL, allow_tools=False)
    assert g.chat.tool_choices == ["none"]
