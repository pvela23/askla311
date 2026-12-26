"""Offline tests for the OpenRouter provider and the strict provider settings (citylens/llm.py).

No real API is called: OpenRouter's SDK is pointed at an httpx MockTransport that records each request and
returns a canned reply.
"""
import json

import httpx
import pytest

from citylens import baseline, llm

FAKE_OR_KEY = "sk-or-v1-FAKE-test-key-0123456789abcdef"
FAKE_NV_KEY = "nvapi-FAKE-0123456789"
MODEL = "nvidia/nemotron-3-ultra-550b-a55b"


@pytest.fixture
def env(monkeypatch, tmp_path):
    """A clean provider setup: an existing .env file, OpenRouter chosen, both keys set."""
    f = tmp_path / ".env"
    f.write_text("# test\n")
    monkeypatch.setattr(llm, "ENV_FILE", f)
    monkeypatch.setenv("LLM_PROVIDER", "openrouter")
    monkeypatch.delenv("LLM_MODEL", raising=False)
    monkeypatch.delenv("CITYLENS_MODEL", raising=False)
    monkeypatch.setenv("OPENROUTER_API_KEY", FAKE_OR_KEY)
    monkeypatch.setenv("NVIDIA_API_KEY", FAKE_NV_KEY)
    return f


def reply(provider="DeepInfra", tool_call=False, cost=0.00123, reasoning="counting first",
          selected=None, attempts=None, metadata=True, tier=None):
    """A reply in the shape OpenRouter really sent on 2026-12-24 (Nemotron 3 Ultra pinned to DeepInfra):
    openrouter_metadata.endpoints.available lists the eligible endpoints, exactly one with selected=true, and
    there is no `attempts` list. `selected` overrides the selected flags as [(company, selected), …];
    `attempts` adds an attempts list as [(company, status), …]; metadata=False leaves the metadata out."""
    msg = {"role": "assistant", "content": None if tool_call else "**Answer:** 42.", "reasoning": reasoning,
           "reasoning_details": [{"type": "reasoning.text", "text": reasoning}] if reasoning else None}
    if tool_call:
        msg["tool_calls"] = [{"id": "call_1", "type": "function",
                              "function": {"name": "run_sql", "arguments": json.dumps({"sql": "SELECT 1", "purpose": "p"})}}]
    body = {"id": "gen-1", "object": "chat.completion", "created": 1766500000, "model": MODEL,
            "system_fingerprint": None, "service_tier": tier,
            "choices": [{"index": 0, "message": msg, "finish_reason": "tool_calls" if tool_call else "stop"}],
            "usage": {"prompt_tokens": 1000, "completion_tokens": 50, "total_tokens": 1050}}
    if cost is not None:
        body["usage"]["cost"] = cost
    body["provider"] = "Fireworks"        # a top-level field like this is dropped by the SDK, so it's ignored
    if selected is None:
        selected = [(provider, True), ("DeepInfra", False), ("DeepInfra", False)] if provider is not None \
            else [("DeepInfra", False), ("DeepInfra", False), ("DeepInfra", False)]
    available = [{"model": f"{MODEL}-20260604", "provider": c, "selected": s} for c, s in selected]
    if metadata:
        body["openrouter_metadata"] = {"attempt": 1, "endpoints": {"available": available, "total": 7},
                                       "generation_time": 1200, "is_byok": False, "region": None,
                                       "requested": MODEL, "strategy": "direct", "summary": "test"}
        if attempts is not None:
            body["openrouter_metadata"]["attempts"] = [{"model": MODEL, "provider": c, "status": s} for c, s in attempts]
    return body


def mocked(responses):
    """An OpenRouterLLM whose SDK sends requests to a mock. Returns (llm, list of request bodies);
    each body also gets the request's headers under "_headers"."""
    sent = []
    queue = list(responses)

    def handler(request: httpx.Request) -> httpx.Response:
        sent.append({**json.loads(request.content), "_headers": {k.lower(): v for k, v in request.headers.items()}})
        status, body = queue.pop(0)
        return httpx.Response(status, json=body)

    o = llm.OpenRouterLLM(model=MODEL)
    o.chat.client.sdk_configuration.client = httpx.Client(transport=httpx.MockTransport(handler))
    return o, sent


# ---------------------------------------------------------------- missing settings stop with a clear error

def test_missing_env_file_stops(env, monkeypatch, tmp_path):
    monkeypatch.setattr(llm, "ENV_FILE", tmp_path / "nope" / ".env")
    with pytest.raises(llm.ConfigError, match=r"\.env is missing"):
        llm.provider_name()
    with pytest.raises(llm.ConfigError, match=r"\.env is missing"):
        llm.make_llm()


def test_missing_provider_setting_stops_and_has_no_default(env, monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER")
    with pytest.raises(llm.ConfigError, match="LLM_PROVIDER is not set"):
        llm.provider_name()
    monkeypatch.setenv("LLM_PROVIDER", "  ")
    with pytest.raises(llm.ConfigError, match="LLM_PROVIDER is not set"):
        llm.make_llm()


def test_missing_openrouter_key_stops_without_using_nvidia(env, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "")          # NVIDIA's key is still set
    built = []
    monkeypatch.setattr(llm.NvidiaLLM, "_make_chat", lambda self: built.append(self.name))
    with pytest.raises(llm.ConfigError, match="OPENROUTER_API_KEY is not set") as e:
        llm.make_llm()
    assert FAKE_NV_KEY not in str(e.value)
    assert built == []                                    # no NVIDIA client was made in its place


def test_missing_nvidia_key_stops_without_using_openrouter(env, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "nvidia")
    monkeypatch.delenv("NVIDIA_API_KEY")
    monkeypatch.setattr(llm, "OpenRouterLLM", lambda *a, **k: pytest.fail("switched to OpenRouter"))
    with pytest.raises(llm.ConfigError, match="NVIDIA_API_KEY is not set"):
        llm.make_llm()


def test_nvidia_404_is_raised_and_openrouter_is_never_tried(env, monkeypatch):
    """The NVIDIA failure we saw: the error comes back to the caller; no other provider is called."""
    monkeypatch.setenv("LLM_PROVIDER", "nvidia")
    monkeypatch.setattr(llm, "OpenRouterLLM", lambda *a, **k: pytest.fail("switched to OpenRouter"))

    class Chat404:
        def bind_tools(self, tools, tool_choice=None):
            return self

        def invoke(self, messages):
            raise Exception("[404] Not Found\nFunction 'x': Not found for account 'y'")

    n = llm.NvidiaLLM(model=MODEL, chat=Chat404())
    with pytest.raises(Exception, match=r"\[404\] Not Found"):
        n.call("sys", n.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=True)


@pytest.mark.parametrize("bad", [f"{MODEL}:free", f"{MODEL}:nitro", "nvidia/nemotron-3-super-120b-a12b"])
def test_only_the_approved_model_and_never_a_variant(env, monkeypatch, bad):
    monkeypatch.setenv("LLM_MODEL", bad)
    with pytest.raises(llm.ConfigError):
        llm.model_name("openrouter")
    with pytest.raises(llm.ConfigError):
        llm.OpenRouterLLM(model=bad)


# ---------------------------------------------------------------- the client's settings

def test_settings_timeout_in_ms_and_no_sdk_retries(env):
    o = llm.make_llm()
    assert isinstance(o, llm.OpenRouterLLM) and o.model == MODEL
    c = o.chat
    assert c.request_timeout == 180_000                   # milliseconds
    assert c.client.sdk_configuration.timeout_ms == 180_000
    assert c.max_retries == 0
    # max_retries=0 alone leaves the SDK's retry setting unset, and the SDK then retries for up to an hour
    assert c.client.sdk_configuration.retry_config.strategy == "none"
    assert c.temperature == 0 and c.max_tokens == llm.MAX_TOKENS == 16000
    assert c.reasoning == {"enabled": True}
    assert c.openrouter_provider == {"order": ["deepinfra/fp4"], "allow_fallbacks": False,
                                     "require_parameters": True, "data_collection": "deny"}


def test_a_server_error_is_sent_once(env):
    o, sent = mocked([(500, {"error": {"code": 500, "message": "boom"}})])
    with pytest.raises(Exception):
        o.call("sys", o.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=True)
    assert len(sent) == 1                                 # neither the SDK nor we retried a 500


def test_request_body_pins_the_company(env):
    o, sent = mocked([(200, reply())])
    o.call("sys", o.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=True)
    b = sent[0]
    assert b["model"] == MODEL and b["temperature"] == 0 and b["max_tokens"] == 16000
    assert b["provider"] == {"order": ["deepinfra/fp4"], "allow_fallbacks": False,
                             "require_parameters": True, "data_collection": "deny"}
    assert b["reasoning"] == {"enabled": True}
    assert [t["function"]["name"] for t in b["tools"]] == ["run_sql"]
    assert b["_headers"].get("x-openrouter-metadata") == "enabled"      # asks the reply to name the company
    assert FAKE_OR_KEY not in json.dumps({k: v for k, v in b.items() if k != "_headers"})


def test_final_call_has_no_tools(env):
    o, sent = mocked([(200, reply())])
    o.call("sys", o.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=False)
    assert "tools" not in sent[0] and "tool_choice" not in sent[0]


def test_every_call_asks_for_the_standard_tier_and_keeps_the_pin(env):
    o, sent = mocked([(200, reply()), (200, reply())])
    o.call("sys", o.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=True)     # with tools
    o.call("sys", o.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=False)    # the final no-tools call
    for b in sent:
        assert b["service_tier"] == "default" == llm.OPENROUTER_SERVICE_TIER          # top-level field, as sent
        assert "service_tier" not in b["provider"]
        assert b["provider"] == {"order": ["deepinfra/fp4"], "allow_fallbacks": False,
                                 "require_parameters": True, "data_collection": "deny"}
        assert ":floor" not in b["model"] and "sort" not in b["provider"] and "route" not in b


def test_reported_tier_is_kept(env):
    o, _ = mocked([(200, reply(tier="default")), (200, reply(tier="flex")), (200, reply())])
    assert o.call("sys", o.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=True).service_tier == "default"
    assert o.call("sys", o.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=True).service_tier == "flex"
    t = o.call("sys", o.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=True)
    assert t.service_tier is None and t.retries == 0 and t.waited_s == 0.0         # not reported, no retries


def test_retries_and_waits_are_counted():
    calls, slept, stats = [], [], {}

    class Busy(Exception):
        pass

    def fn():
        calls.append(1)
        if len(calls) < 3:
            raise Busy()
        return "ok"
    out = llm.call_with_rate_limit_retry(fn, lambda e: isinstance(e, Busy), label="t", retries=5,
                                         sleep=slept.append, stats=stats)
    assert out == "ok" and stats["retries"] == 2 and stats["waited_s"] == pytest.approx(sum(slept))


# ---------------------------------------------------------------- the reply: reasoning, company, cost

def test_reply_keeps_reasoning_company_and_cost(env):
    o, _ = mocked([(200, reply(tool_call=True, cost=0.00123)), (200, reply(cost=0.0005))])
    t = o.call("sys", o.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=True)
    assert t.model == f"{MODEL} · OpenRouter / DeepInfra"
    assert t.stop_reason == "tool_use" and t.content[0].type == "thinking" and t.content[0].thinking == "counting first"
    assert t.content[-1].type == "tool_use" and t.content[-1].input == {"sql": "SELECT 1", "purpose": "p"}
    assert t.usage["cost_usd"] == pytest.approx(0.00123) and t.usage["input_tokens"] == 1000
    t2 = o.call("sys", o.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=True)
    assert t2.stop_reason == "end_turn" and t2.content[-1].text == "**Answer:** 42."
    total = baseline._add_usage(t.usage, t2.usage)
    assert total["cost_usd"] == pytest.approx(0.00173)


def test_no_cost_in_reply_means_no_cost_field(env):
    o, _ = mocked([(200, reply(cost=None))])
    assert "cost_usd" not in o.call("sys", o.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=True).usage


@pytest.mark.parametrize("company", ["Fireworks", None, ""])
def test_wrong_or_missing_company_stops(env, company):
    o, _ = mocked([(200, reply(provider=company))])
    with pytest.raises(llm.RoutingError, match="DeepInfra"):
        o.call("sys", o.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=True)


def test_no_routing_metadata_stops(env):
    o, _ = mocked([(200, reply(metadata=False))])
    with pytest.raises(llm.RoutingError, match="no routing metadata"):
        o.call("sys", o.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=True)


@pytest.mark.parametrize("sel", [[("DeepInfra", True), ("DeepInfra", True)],
                                 [("DeepInfra", True), ("Fireworks", True)]])
def test_more_than_one_selected_endpoint_stops(env, sel):
    o, _ = mocked([(200, reply(selected=sel))])
    with pytest.raises(llm.RoutingError, match="2 endpoints as selected"):
        o.call("sys", o.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=True)


def test_attempts_agreeing_with_the_selected_endpoint_pass(env):
    o, _ = mocked([(200, reply(attempts=[("DeepInfra", 200)]))])
    assert o.call("sys", o.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=True).model.endswith("/ DeepInfra")


@pytest.mark.parametrize("att", [[("Fireworks", 200)], [("Fireworks", 503), ("DeepInfra", 200)], [("DeepInfra", 503)], []])
def test_attempts_disagreeing_with_the_selected_endpoint_stop(env, att):
    o, _ = mocked([(200, reply(attempts=att))])
    with pytest.raises(llm.RoutingError, match="disagree"):
        o.call("sys", o.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=True)


def test_company_name_spelling_is_tolerated(env):
    o, _ = mocked([(200, reply(provider="deepinfra"))])
    assert o.call("sys", o.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=True).model.endswith("/ DeepInfra")


def test_routing_error_is_not_caught_by_the_safety_net():
    from citylens import reviewer
    assert not issubclass(llm.RoutingError, reviewer.SAFETY_NET_ERRORS)
    assert not issubclass(llm.ConfigError, reviewer.SAFETY_NET_ERRORS)


def test_rejected_key_names_the_setting_never_the_value(env):
    o, _ = mocked([(401, {"error": {"code": 401, "message": f"bad key {FAKE_OR_KEY}"}})])
    with pytest.raises(llm.AuthError, match="OPENROUTER_API_KEY") as e:
        o.call("sys", o.user_message("hi"), baseline.RUN_SQL_TOOL, allow_tools=True)
    assert FAKE_OR_KEY not in str(e.value)
    assert FAKE_OR_KEY not in llm.redact(f"error: {FAKE_OR_KEY}")


# ---------------------------------------------------------------- reports

def test_report_cost_lines():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
    from run_benchmark import cost_text, total_cost_row
    assert cost_text(0.0123, "reported") == "cost: $0.0123 (reported by OpenRouter)"
    assert cost_text(0.0123, "estimate") == "est. cost: $0.012"
    assert cost_text(None, None) == "est. cost: n/a"
    rep = [{"cost_usd": 0.02, "cost_source": "reported"}, {"cost_usd": 0.03, "cost_source": "reported"}]
    assert total_cost_row(rep) == "| Total cost (reported by OpenRouter) | $0.0500 for 2 questions |"
    assert "unknown" in total_cost_row([{"cost_usd": None}])
    assert total_cost_row([{"cost_usd": 0.5, "cost_source": "estimate"}]).startswith("| Est. total cost | $0.50")


def test_reviewer_report_shows_company_and_cost():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
    import run_reviewer as rr
    s = {"final_text": "**Answer:** x", "outcome": "approved_first", "latency_s": 3.0,
         "rounds": [{"round": 0, "answer": "a", "sql_runs": [], "served_by": [f"{MODEL} · OpenRouter / DeepInfra"]}],
         "reviews": [], "usage": {"input_tokens": 10, "output_tokens": 2, "cost_usd": 0.0042}}
    md = rr.render_question({"n": 1, "question": "q?", "section": "t"}, s)
    assert f"served by: {MODEL} · OpenRouter / DeepInfra" in md
    assert "cost: $0.0042 (reported by OpenRouter)" in md
