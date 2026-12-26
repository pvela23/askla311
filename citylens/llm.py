"""LLM providers behind one small interface, chosen in .env.

    LLM_PROVIDER   required, no default: anthropic | gemini | nvidia | openrouter
    LLM_MODEL      default: claude-opus-5-5 (anthropic) · gemini-flash-latest (gemini) ·
                   NVIDIA_DEFAULT_MODEL below (nvidia; any NIM chat model that supports tool calling;
                   openrouter: only OPENROUTER_MODELS, and never a ":free" or other variant)
                   (CITYLENS_MODEL is still read as a fallback, for older .env files)
    ANTHROPIC_API_KEY / GOOGLE_API_KEY / NVIDIA_API_KEY / OPENROUTER_API_KEY   the key for the chosen provider
    LLM_RATE_LIMIT_RETRIES   default 5: how many times to pause and retry after a rate-limit (429) or
                             temporary overload (503 / 504 / 529) error

A missing .env file, a missing LLM_PROVIDER or a missing key for the chosen provider stops with a
ConfigError. Nothing ever switches to another provider: if the chosen one fails, the call fails.

OpenRouter is pinned to one company (OPENROUTER_ROUTING: DeepInfra's standard endpoint, OpenRouter's
fallbacks off, providers that store or train on requests refused). A reply that names another company,
or no company, raises RoutingError.

API keys are read from the environment and handed straight to the provider SDK. They are never
printed, logged or stored in run state, and `redact()` scrubs them from any error text we show.

Each provider turns one model call into a `Turn` with the same shape, so the LangGraph loop in
baseline.py doesn't care which one is running:
    content      blocks with .type "text" (.text), "tool_use" (.id .name .input), "thinking" (.thinking)
    stop_reason  "tool_use" | "end_turn" | "max_tokens" | "refusal"
    usage        input_tokens, output_tokens, cache_creation_input_tokens, cache_read_input_tokens
    model        the model that served the call
    messages     what to append to the conversation (provider-native message objects)
"""
from __future__ import annotations

import os
import random
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace as NS
from typing import Any, Callable

PROVIDERS = ("anthropic", "gemini", "nvidia", "openrouter")
NVIDIA_DEFAULT_MODEL = "nvidia/nemotron-3-ultra-550b-a55b"
DEFAULT_MODELS = {"anthropic": "claude-opus-5-5", "gemini": "gemini-flash-latest", "nvidia": NVIDIA_DEFAULT_MODEL,
                  "openrouter": NVIDIA_DEFAULT_MODEL}
KEY_VARS = {"anthropic": "ANTHROPIC_API_KEY", "gemini": "GOOGLE_API_KEY", "nvidia": "NVIDIA_API_KEY",
            "openrouter": "OPENROUTER_API_KEY"}
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"

MAX_TOKENS = 16000
TIMEOUT_S = 180                  # per model call; busy hosted models can take a while to start

# OpenRouter: the same model as on NVIDIA NIM, served by one fixed company so runs are comparable.
OPENROUTER_MODELS = (NVIDIA_DEFAULT_MODEL,)
OPENROUTER_COMPANY = "DeepInfra"
OPENROUTER_ROUTING = {
    "order": ["deepinfra/fp4"],      # DeepInfra's standard endpoint (not its flex or priority tiers)
    "allow_fallbacks": False,        # never route to another company
    "require_parameters": True,      # the company must support every setting we send (tools, reasoning, …)
    "data_collection": "deny",       # refuse companies that store or train on requests
}
OPENROUTER_REASONING = {"enabled": True}   # on at the model's default level, as on NVIDIA NIM
OPENROUTER_SERVICE_TIER = "default"       # the standard tier, asked for on every call (never flex, never priority)
RATE_LIMIT_RETRIES = int(os.environ.get("LLM_RATE_LIMIT_RETRIES", "5"))
BASE_PAUSE_S, MAX_PAUSE_S = 5.0, 90.0


class ConfigError(RuntimeError):
    """Bad or missing provider settings. The message never contains a key."""


class AuthError(RuntimeError):
    """The provider rejected the API key."""


class RateLimited(RuntimeError):
    """Still rate limited (or the provider still overloaded) after every retry."""


class RoutingError(RuntimeError):
    """A reply came from a company other than the one the provider is pinned to, or didn't say which."""


# 429 = rate limit; 503 / 504 / 529 = provider temporarily overloaded. All are worth a pause and a retry.
RETRYABLE_STATUS = {429, 503, 504, 529}
_RETRYABLE_NAMES = {"RateLimitError", "OverloadedError", "GoogleRateLimitError", "ModelRateLimitError",
                    "ReadTimeout", "ConnectTimeout"}     # a stalled read is treated like an overload


def _status(e: BaseException) -> int | None:
    for attr in ("status_code", "code"):
        v = getattr(e, attr, None)
        if isinstance(v, int):
            return v
    # "503 UNAVAILABLE. {...}" from Google wrappers; "[429] Too Many Requests ..." from NVIDIA's
    m = re.match(r"\s*(?:(\d{3}) [A-Z_]+|\[(\d{3})\] )", str(e))
    return int(m.group(1) or m.group(2)) if m else None


def is_retryable(e: BaseException) -> bool:
    return type(e).__name__ in _RETRYABLE_NAMES or _status(e) in RETRYABLE_STATUS


def require_env_file(path: Path | None = None) -> None:
    path = ENV_FILE if path is None else path
    if not path.is_file():
        raise ConfigError(f"{path} is missing. Copy .env.example to .env and set LLM_PROVIDER and its key.")


def provider_name() -> str:
    """The provider set by LLM_PROVIDER. There is no default: a missing .env or setting is an error."""
    require_env_file()
    p = os.environ.get("LLM_PROVIDER", "").strip().lower()
    if not p:
        raise ConfigError(f"LLM_PROVIDER is not set. Add it to .env: one of {', '.join(PROVIDERS)}.")
    if p not in PROVIDERS:
        raise ConfigError(f"LLM_PROVIDER={p!r} is not supported; use one of: {', '.join(PROVIDERS)}")
    return p


def check_model(provider: str, model: str) -> str:
    if provider == "openrouter":
        if ":" in model:
            raise ConfigError(f"OpenRouter model {model!r}: variants such as ':free' aren't allowed; "
                              f"use {', '.join(OPENROUTER_MODELS)}")
        if model not in OPENROUTER_MODELS:
            raise ConfigError(f"OpenRouter model {model!r} isn't approved; use {', '.join(OPENROUTER_MODELS)}")
    return model


def model_name(provider: str) -> str:
    m = (os.environ.get("LLM_MODEL") or os.environ.get("CITYLENS_MODEL") or DEFAULT_MODELS[provider]).strip()
    return check_model(provider, m)


def _key(provider: str) -> str:
    var = KEY_VARS[provider]
    k = os.environ.get(var, "").strip()
    if not k:
        raise ConfigError(f"{var} is not set. Add it to .env (LLM_PROVIDER={provider}).")
    return k


def redact(text: str) -> str:
    """Remove any configured API key from text before it is shown or saved."""
    for var in KEY_VARS.values():
        k = os.environ.get(var, "").strip()
        if len(k) >= 8:
            text = text.replace(k, f"<{var} redacted>")
    return re.sub(r"([?&]key=)[^&\s\"']+", r"\1<redacted>", text)


# ---------------------------------------------------------------- rate-limit pause and retry

def _retry_after_s(exc: BaseException) -> float | None:
    """The server's suggested wait, from a Retry-After header or Gemini's retryDelay."""
    resp = getattr(exc, "response", None)
    headers = getattr(resp, "headers", None)
    if headers is not None:
        try:
            v = headers.get("retry-after")
            if v is not None:
                return float(v)
        except (TypeError, ValueError):
            pass
    cur: BaseException | None = exc
    for _ in range(4):                      # walk wrapped exceptions too
        if cur is None:
            break
        m = re.search(r"retry(?:Delay)?['\"]?\s*(?:[:=]|in)\s*['\"]?(\d+(?:\.\d+)?)\s*s", str(cur), re.I)
        if m:
            return float(m.group(1))
        cur = cur.__cause__ or cur.__context__
    return None


def call_with_rate_limit_retry(fn: Callable[[], Any], is_rate_limit: Callable[[BaseException], bool], *,
                               label: str, retries: int | None = None,
                               sleep: Callable[[float], None] = time.sleep, stats: dict | None = None) -> Any:
    """Call fn(); on a rate-limit error pause (server hint, else exponential backoff) and retry.
    `stats`, when given, gets "retries" (how many) and "waited_s" (seconds paused) added up."""
    retries = RATE_LIMIT_RETRIES if retries is None else retries
    for attempt in range(retries + 1):
        try:
            return fn()
        except Exception as e:                       # noqa: BLE001 — filtered by is_rate_limit
            if not is_rate_limit(e):
                raise
            if attempt == retries:
                raise RateLimited(f"{label}: still rate limited or overloaded after {retries} retries "
                                  f"(last error: HTTP {_status(e) or '?'})") from e
            hint = _retry_after_s(e)
            pause = min(MAX_PAUSE_S, hint + 1 if hint is not None else BASE_PAUSE_S * 2 ** attempt)
            pause += random.uniform(0, 1)
            kind = "rate limited" if _status(e) in (429, None) else f"overloaded (HTTP {_status(e)})"
            print(f"   [{label} {kind}; pausing {pause:.0f}s, retry {attempt + 1}/{retries}]",
                  file=sys.stderr, flush=True)
            if stats is not None:
                stats["retries"] = stats.get("retries", 0) + 1
                stats["waited_s"] = stats.get("waited_s", 0.0) + pause
            sleep(pause)


# ---------------------------------------------------------------- providers

@dataclass
class Turn:
    content: list[Any]
    stop_reason: str
    usage: dict[str, int]            # plus "cost_usd" when the provider reports the call's actual cost
    model: str                       # who served the call, e.g. "<model> · OpenRouter / DeepInfra"
    messages: list[Any]
    refusal_category: str | None = None
    service_tier: str | None = None  # the tier the response reports it ran on (OpenRouter), when it says
    retries: int = 0                 # rate-limit or overload retries before this call succeeded
    waited_s: float = 0.0            # seconds paused for those retries


@dataclass
class AnthropicLLM:
    """Claude through the native SDK: adaptive thinking, prompt caching, server-side fallback."""
    model: str
    effort: str = "high"
    client: Any = None
    name: str = field(default="anthropic", init=False)

    def __post_init__(self):
        if self.client is None:
            import anthropic
            self.client = anthropic.Anthropic(api_key=_key("anthropic"), max_retries=1)

    def user_message(self, text: str) -> list[Any]:
        return [{"role": "user", "content": text}]

    def tool_results(self, results: list[dict]) -> list[Any]:
        return [{"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": r["id"], "content": r["content"], "is_error": r["is_error"]}
            for r in results]}]

    def call(self, system_text: str, messages: list[Any], tool: dict | list[dict], allow_tools: bool) -> Turn:
        tools = tool if isinstance(tool, list) else [tool]

        def go():
            return self.client.beta.messages.create(
                model=self.model,
                max_tokens=MAX_TOKENS,
                system=[{"type": "text", "text": system_text, "cache_control": {"type": "ephemeral"}}],
                tools=tools,
                # Out of query budget: the model must answer with what it has.
                tool_choice={"type": "auto"} if allow_tools else {"type": "none"},
                messages=messages,
                thinking={"type": "adaptive", "display": "summarized"},
                output_config={"effort": self.effort},
                cache_control={"type": "ephemeral"},   # also cache the growing conversation
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",                   # re-run on another model if a safety classifier declines
            )
        try:
            resp = call_with_rate_limit_retry(go, is_retryable, label="Anthropic")
        except Exception as e:
            if type(e).__name__ == "AuthenticationError":
                raise AuthError("Anthropic rejected the API key: check ANTHROPIC_API_KEY in .env") from None
            raise
        u = resp.usage
        det = getattr(resp, "stop_details", None)
        return Turn(
            content=list(resp.content), stop_reason=resp.stop_reason, model=resp.model,
            usage={k: getattr(u, k, 0) or 0 for k in ("input_tokens", "output_tokens",
                                                      "cache_creation_input_tokens", "cache_read_input_tokens")},
            messages=[{"role": "assistant", "content": resp.content}],
            refusal_category=getattr(det, "category", None) if det else None,
        )


class LangChainLLM:
    """Shared part of the providers that run through a LangChain chat model (Gemini, NVIDIA NIM)."""
    model: str
    chat: Any
    name = "langchain"
    label = "LangChain"

    def __init__(self, model: str, chat: Any = None):
        self.model = model
        self.chat = chat if chat is not None else self._make_chat()
        self._bound: dict[str, Any] = {}

    # ---- hooks for each provider
    def _make_chat(self) -> Any:
        raise NotImplementedError

    def _is_auth_error(self, e: BaseException) -> bool:
        return False

    def _stop_reason(self, finish: str) -> str:
        """Map the provider's finish reason (no tool calls) onto end_turn / max_tokens / refusal."""
        return "end_turn"

    def _served_by(self, meta: dict) -> str:
        """Who served the call, for the reports."""
        return meta.get("model_name") or self.model

    def _extra_usage(self, meta: dict) -> dict:
        """Usage fields beyond tokens, such as the call's actual cost."""
        return {}

    def _bind(self, tools: list[dict], mode: str) -> Any:
        """The chat model to call: with the tools attached (mode "auto"), or barred from using them ("none")."""
        return self.chat.bind_tools([self._tool_spec(t) for t in tools], tool_choice=mode)

    @staticmethod
    def _strip_additional(schema: Any) -> Any:
        if isinstance(schema, dict):
            return {k: LangChainLLM._strip_additional(v) for k, v in schema.items() if k != "additionalProperties"}
        if isinstance(schema, list):
            return [LangChainLLM._strip_additional(v) for v in schema]
        return schema

    @staticmethod
    def _tool_spec(tool: dict) -> dict:
        return {"name": tool["name"], "description": tool["description"],
                "parameters": LangChainLLM._strip_additional(tool["input_schema"])}

    # ---- shared
    def user_message(self, text: str) -> list[Any]:
        from langchain_core.messages import HumanMessage
        return [HumanMessage(content=text)]

    def tool_results(self, results: list[dict]) -> list[Any]:
        from langchain_core.messages import ToolMessage
        return [ToolMessage(content=r["content"], tool_call_id=r["id"],
                            status="error" if r["is_error"] else "success") for r in results]

    def call(self, system_text: str, messages: list[Any], tool: dict | list[dict], allow_tools: bool) -> Turn:
        from langchain_core.messages import SystemMessage
        tools = tool if isinstance(tool, list) else [tool]
        mode = "auto" if allow_tools else "none"
        key = (mode, tuple(t["name"] for t in tools))
        if key not in self._bound:
            self._bound[key] = self._bind(tools, mode)
        llm = self._bound[key]
        stats: dict = {}
        try:
            msg = call_with_rate_limit_retry(
                lambda: llm.invoke([SystemMessage(content=system_text), *messages]),
                is_retryable, label=self.label, stats=stats)
        except Exception as e:
            if self._is_auth_error(e):
                var = KEY_VARS[self.name]
                raise AuthError(f"{self.label} rejected the API key: check {var} in .env") from None
            raise

        blocks: list[Any] = []
        reasoning = (msg.additional_kwargs or {}).get("reasoning_content")
        if isinstance(reasoning, str) and reasoning.strip():
            blocks.append(NS(type="thinking", thinking=reasoning.strip()))
        parts = msg.content if isinstance(msg.content, list) else [msg.content]
        for p in parts:
            if isinstance(p, str):
                if p.strip():
                    blocks.append(NS(type="text", text=p))
            elif isinstance(p, dict) and p.get("type") == "text" and p.get("text", "").strip():
                blocks.append(NS(type="text", text=p["text"]))
            elif isinstance(p, dict) and p.get("type") in ("thinking", "reasoning"):
                t = p.get("thinking") or p.get("reasoning") or ""
                if t:
                    blocks.append(NS(type="thinking", thinking=t))
        for tc in msg.tool_calls or []:
            blocks.append(NS(type="tool_use", id=tc["id"], name=tc["name"], input=tc.get("args") or {}))

        meta = msg.response_metadata or {}
        finish = str(meta.get("finish_reason") or "").upper()
        stop = "tool_use" if msg.tool_calls else self._stop_reason(finish)

        served = self._served_by(meta)          # before anything else: a wrong company stops here
        um = msg.usage_metadata or {}
        cache_read = (um.get("input_token_details") or {}).get("cache_read", 0) or 0
        return Turn(
            content=blocks, stop_reason=stop, model=served,
            usage={"input_tokens": (um.get("input_tokens", 0) or 0) - cache_read,   # uncached input only
                   "output_tokens": um.get("output_tokens", 0) or 0,
                   "cache_creation_input_tokens": 0, "cache_read_input_tokens": cache_read,
                   **self._extra_usage(meta)},
            messages=[msg],                     # keep the native message (Gemini's carries thought signatures)
            refusal_category=finish.lower() if stop == "refusal" else None,
            service_tier=meta.get("service_tier"),
            retries=stats.get("retries", 0), waited_s=round(stats.get("waited_s", 0.0), 1),
        )


class GeminiLLM(LangChainLLM):
    """Gemini through langchain-google-genai. Gemini caches repeated prompt prefixes on its own."""
    name, label = "gemini", "Gemini"

    def _make_chat(self) -> Any:
        from langchain_google_genai import ChatGoogleGenerativeAI
        from pydantic import SecretStr
        return ChatGoogleGenerativeAI(
            model=self.model,
            google_api_key=SecretStr(_key("gemini")),
            max_output_tokens=MAX_TOKENS,
            include_thoughts=True,
            max_retries=1,      # 1 = no SDK retries (0 means "SDK default"); we pause and retry ourselves
            timeout=120,
        )

    def _is_auth_error(self, e: BaseException) -> bool:
        return type(e).__name__ in ("GoogleAuthenticationError", "GooglePermissionDeniedError")

    def _stop_reason(self, finish: str) -> str:
        if finish == "MAX_TOKENS":
            return "max_tokens"
        if finish in ("SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST", "SPII", "RECITATION"):
            return "refusal"
        return "end_turn"


class NvidiaLLM(LangChainLLM):
    """Models hosted on NVIDIA NIM (build.nvidia.com) through langchain-nvidia-ai-endpoints."""
    name, label = "nvidia", "NVIDIA NIM"

    def _make_chat(self) -> Any:
        import warnings
        from langchain_nvidia_ai_endpoints import ChatNVIDIA
        with warnings.catch_warnings():         # it warns about models missing from its local catalog
            warnings.simplefilter("ignore")
            return ChatNVIDIA(model=self.model, api_key=_key("nvidia"), max_tokens=MAX_TOKENS, temperature=0,
                              timeout=TIMEOUT_S)  # seconds

    def _is_auth_error(self, e: BaseException) -> bool:
        return _status(e) in (401, 403)

    def _bind(self, tools: list[dict], mode: str) -> Any:
        # NIM rejects tool_choice="none" with a bare 400, so the final no-tools call (query budget used up)
        # goes out with no tools attached; the conversation's earlier tool calls and results are still sent.
        return self.chat if mode == "none" else super()._bind(tools, mode)

    def _stop_reason(self, finish: str) -> str:
        if finish == "LENGTH":
            return "max_tokens"
        if finish == "CONTENT_FILTER":
            return "refusal"
        return "end_turn"

    def _served_by(self, meta: dict) -> str:
        return f"{meta.get('model_name') or self.model} · NVIDIA NIM"


def _openrouter_chat_class() -> Any:
    from langchain_openrouter import ChatOpenRouter
    from openrouter.utils import BackoffStrategy, RetryConfig

    class NoRetryChatOpenRouter(ChatOpenRouter):
        """ChatOpenRouter with two fixes.

        Retries really off: max_retries=0 alone leaves the SDK's retry setting unset, and the SDK then retries
        server errors with backoff for up to an hour. We pause and retry ourselves (call_with_rate_limit_retry).

        The serving company kept: the SDK's reply model has no top-level `provider` field, so ChatOpenRouter
        never sees it. With routing metadata requested (x_open_router_metadata="enabled"), the reply's
        `openrouter_metadata.endpoints.available` lists the eligible endpoints with a `selected` flag (checked
        against a real reply on 2026-12-24), and `attempts`, when present, lists each company tried and its
        status. response_metadata gets "companies_selected" (every selected endpoint's company),
        "companies_tried" and "company_succeeded" (from attempts), and "provider" (the one selected company)."""

        def _build_client(self) -> Any:
            client = super()._build_client()
            client.sdk_configuration.retry_config = RetryConfig("none", BackoffStrategy(0, 0, 1, 0), False)
            return client

        def _create_chat_result(self, response: Any) -> Any:
            if not isinstance(response, dict):
                response = response.model_dump(by_alias=True)
            md = response.get("openrouter_metadata") or {}
            selected = [e.get("provider") for e in ((md.get("endpoints") or {}).get("available") or [])
                        if e.get("selected") is True]
            attempts = md.get("attempts")
            ok = [a.get("provider") for a in attempts or [] if a.get("status") == 200]
            response = {**response, "provider": selected[0] if len(selected) == 1 else None}
            result = super()._create_chat_result(response)
            for g in result.generations:
                g.message.response_metadata.update({
                    "service_tier": response.get("service_tier"),      # the SDK keeps it; ChatOpenRouter drops it

                    "routing_metadata": bool(md), "companies_selected": selected,
                    "companies_tried": None if attempts is None else [a.get("provider") for a in attempts],
                    "company_succeeded": ok[-1] if ok else None})
            return result

    return NoRetryChatOpenRouter


class OpenRouterLLM(NvidiaLLM):
    """The NVIDIA model through OpenRouter (langchain-openrouter), pinned to one company. Same settings as
    NvidiaLLM: temperature 0, MAX_TOKENS, TIMEOUT_S, reasoning on at its default level, and the final
    no-tools call sent with no tools attached."""
    name, label = "openrouter", "OpenRouter"

    def __init__(self, model: str, chat: Any = None):
        super().__init__(check_model("openrouter", model), chat)

    def _make_chat(self) -> Any:
        from pydantic import SecretStr
        return _openrouter_chat_class()(
            model=self.model, openrouter_api_key=SecretStr(_key("openrouter")),
            temperature=0, max_tokens=MAX_TOKENS,
            timeout=TIMEOUT_S * 1000,           # this client's timeout is in milliseconds
            max_retries=0, reasoning=dict(OPENROUTER_REASONING), openrouter_provider=dict(OPENROUTER_ROUTING),
            model_kwargs={"x_open_router_metadata": "enabled",       # the reply then names the serving company
                          "service_tier": OPENROUTER_SERVICE_TIER})  # sent as the top-level service_tier field

    def _served_by(self, meta: dict) -> str:
        def same(c: Any) -> bool:
            return re.sub(r"[^a-z0-9]", "", str(c or "").lower()) == OPENROUTER_COMPANY.lower()
        stop = "Stopping rather than accept an answer from an unknown or other company."
        selected = meta.get("companies_selected") or []
        if not meta.get("routing_metadata"):
            raise RoutingError(f"OpenRouter's reply had no routing metadata, so it didn't say which company served "
                               f"it; expected {OPENROUTER_COMPANY}. {stop}")
        if not selected:
            raise RoutingError(f"OpenRouter's reply didn't say which company served it (no selected endpoint); "
                               f"expected {OPENROUTER_COMPANY}. {stop}")
        if len(selected) > 1:
            raise RoutingError(f"OpenRouter's reply marked {len(selected)} endpoints as selected "
                               f"({sorted(set(map(str, selected)))}), not exactly one {OPENROUTER_COMPANY}. {stop}")
        if not same(selected[0]):
            raise RoutingError(f"OpenRouter's reply was served by {selected[0]!r}, not {OPENROUTER_COMPANY}. "
                               f"Fallbacks are off, so this shouldn't happen. {stop}")
        tried = meta.get("companies_tried")
        if tried is not None:              # a second check, when the reply lists its attempts
            others = sorted({str(c) for c in tried if not same(c)})
            ok = meta.get("company_succeeded")
            if others or not same(ok):
                raise RoutingError(f"OpenRouter's attempts (tried: {sorted(set(map(str, tried)))}, succeeded: {ok!r}) "
                                   f"disagree with the selected endpoint {selected[0]!r} or include another company. {stop}")
        return f"{meta.get('model_name') or self.model} · OpenRouter / {OPENROUTER_COMPANY}"

    def _extra_usage(self, meta: dict) -> dict:
        cost = meta.get("cost")
        return {"cost_usd": float(cost)} if isinstance(cost, (int, float)) else {}


def make_llm(provider: str | None = None, model: str | None = None, effort: str | None = None) -> Any:
    provider = provider or provider_name()
    model = model or model_name(provider)
    if provider == "anthropic":
        return AnthropicLLM(model=model, effort=effort or os.environ.get("CITYLENS_EFFORT", "high"))
    if provider == "nvidia":
        return NvidiaLLM(model=model)
    if provider == "openrouter":
        return OpenRouterLLM(model=model)
    return GeminiLLM(model=model)
