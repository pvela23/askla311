"""Single-agent baseline (no Planner, no Reviewer).

One model with one prompt — the schema, data/quirks.md and data/plain_words.md — writes SQL,
runs it through the guarded Executor via a `run_sql` tool, reads the results and answers.
LangGraph runs the loop:

    START → agent ──(tool_use)──→ run_sql ──→ agent → … → END
              └────(anything else)──────────────────────→ END

FOR THE BENCHMARK ONLY. Answers from this module are not reviewed, and the Analyst's own badge (which
may say ✅ Verified) is shown as it is. The app must never call answer() or build_graph() directly to
answer a resident: it must go through citylens.reviewer.answer_with_review(), which reviews every answer.

When the query checks reach MAX_GUARD_REJECTIONS for a question and no query has succeeded, the loop ends
in code without asking the model: a privacy decline if the last rejection was a privacy one, otherwise
COULDNT_FINISH. If a query had succeeded, the model must answer from those results only.

Configuration (.env at the repo root, required to call a model; importing this module doesn't need it) —
see citylens/llm.py:
    LLM_PROVIDER        required, no default: anthropic | gemini | nvidia | openrouter
    LLM_MODEL           optional; each provider has a default (openrouter allows only the approved model)
    ANTHROPIC_API_KEY / GOOGLE_API_KEY / NVIDIA_API_KEY / OPENROUTER_API_KEY, for the chosen provider
    CITYLENS_EFFORT     Anthropic only; default high (low | medium | high | xhigh | max)
"""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path
from typing import Any, TypedDict

from dotenv import load_dotenv
from langgraph.graph import END, START, StateGraph

from .executor import Executor
from .schema import build_schema_text

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

from . import llm as llm_mod  # noqa: E402  (reads its settings after .env is loaded)

# The provider and model are read from .env only when a model is built (llm_mod.make_llm), so importing this
# module needs no .env. A run without .env, or without LLM_PROVIDER, stops there with ConfigError; there is
# no default provider.
EFFORT = os.environ.get("CITYLENS_EFFORT", "high")
MAX_SQL_CALLS = 6          # per question; after this the model must answer
MAX_GUARD_REJECTIONS = 3   # query-check rejections per question (AND/OR and privacy); they don't use the
                           # budget, but after this many the model must answer
GUARD_ERRORS = {"AMBIGUOUS_LOGIC": "the AND/OR check", "PRIVACY_BLOCKED": "the privacy check"}

# Written in code, never by the model, so they hold no data.
COULDNT_FINISH = ("**Answer:** Sorry, I couldn't finish this one. Please try again, or ask it a different way.\n\n"
                  "**Caveats:** None\n\n**Badge:** 🚫 Can't answer")
PRIVACY_DECLINE = ("**Answer:** I can't share street addresses, exact locations or anything about a single property. "
                   "I can give counts by ZIP code, neighborhood council or council district instead: for example, how "
                   "many requests of this kind there were in your ZIP code, or which neighborhood councils had the "
                   "most.\n\n**Caveats:** None\n\n**Badge:** 🚫 Can't answer")

# $ per million tokens: input, output, 5-minute cache write, cache read. Used for a cost *estimate* only.
PRICING = {
    "claude-opus-5-5": (4.00, 20.00, 5.00, 0.20),
}

RUN_SQL_TOOL = {
    "name": "run_sql",
    "description": (
        "Run ONE read-only DuckDB SELECT against the `cases` table and get the rows back. "
        "Limits: SELECT only, one statement, 30-second timeout, at most 1,000 rows returned "
        "(aggregate in SQL rather than pulling raw rows). Errors come back as text you can fix and retry."
    ),
    "strict": True,
    "input_schema": {
        "type": "object",
        "properties": {
            "sql": {"type": "string", "description": "A single DuckDB SELECT statement."},
            "purpose": {"type": "string", "description": "One short line: what this query checks."},
        },
        "required": ["sql", "purpose"],
        "additionalProperties": False,
    },
}

INSTRUCTIONS = """You are AskLA311, an honest data analyst for Los Angeles residents. You answer everyday-English questions about MyLA311 service requests using the DuckDB table described below, and you say plainly when the data can't support an answer.

How to work:
- Read the data quirks and plain-words map below before writing SQL; they describe real traps in this data (coverage gaps, duplicates, "Reported" close dates, crew self-reports, and more) and the exact request-type names. Apply them.
- Use the run_sql tool to get every number you state. Never state a number you didn't query. Check the date range and the request types you used.
- Out of scope — decline politely without running SQL, and offer 2–3 related questions you can answer: predictions or forecasts, cause-and-effect ("why is X worse"), anything about individual people or specific addresses, crime (not in CityLens), other datasets.
- Never give a street address, coordinates or any other exact location, and never single out one property. Decline such requests without running SQL, and offer counts by ZIP code, neighborhood council or council district instead.
- Answer by default. If a question has a reasonable most likely reading (the usual meaning of its words, the request types that fit, the period to use), answer that reading and state the assumption in one short line of the answer. If another reading would give a clearly different answer, say so briefly or show both.
- Ask one short clarifying question, and don't run SQL, only when a detail the answer needs is missing and can't reasonably be assumed: for example the area, when the question is about the resident's own area but names none, or the issue, when the words could mean several unrelated problems.
- When you decline, make the first line of your reply exactly [CANT_ANSWER]. When you ask a clarifying question, make it exactly [NEED_DETAIL]. Otherwise don't write either marker.

How to answer (the reader is a resident, not an analyst):
- Plain words. Say "typical wait", not "median"; "requests still open", not "null"; "your area" or the neighborhood name, not "CD 7". No SQL in the answer.
- In the text the user reads, never name views, columns or status codes, and don't say median or null. Use everyday words, such as 'resident reports', 'neighborhood council area', 'nothing to pick up' and 'typical wait'.
- The answer is one or two short sentences, with the main number first.
- Give at most three short notes, most important first. Always include any note the rules require.
- A clarifying question is one or two short sentences. Offer the choices, but give no counts and run no query first.
- Never give a typical wait based on fewer than 10 finished requests. Say there are too few to tell.
- End with exactly this card:

**Answer:** one or two sentences with the key number(s).
**Details:** optional short list or table if a ranking or breakdown was asked for.
**Caveats:** bullet points in everyday words (what's missing, what's included, which way the bias likely runs). Write "None" if there are none.
**Date range used:** the exact dates the numbers cover.
**Badge:** one of ✅ Verified · ⚠️ Answered with caveats · 🚫 Can't answer · ❓ Need one detail
"""


# Markers the Analyst puts on the first line of a decline or a clarifying question. Code reads and removes
# them (split_marker) before the Reviewer or the resident sees the answer; the app sets the badge from them.
MARKERS = {"[CANT_ANSWER]": "cant_answer", "[NEED_DETAIL]": "need_detail"}
_MARKER = re.compile(r"`?\[(CANT_ANSWER|NEED_DETAIL)\]`?")


def split_marker(text: str | None) -> tuple[str | None, str]:
    """(marker, text without it). The marker is "cant_answer", "need_detail" or None. A marker is found
    wherever the model put it: the first one counts, every one is removed, and so is a line left empty."""
    text = text or ""
    found = _MARKER.findall(text)
    if not found:
        return None, text
    lines = [ln.rstrip() for ln in _MARKER.sub("", text).split("\n")]
    kept = [ln for ln in lines if ln.strip(" \t*_") or not ln.strip()]
    return MARKERS[f"[{found[0]}]"], "\n".join(kept).strip()


def _read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def build_system(ex: Executor, include_guides: bool = True, today: str | None = None) -> str:
    """Stable system prompt (same bytes for every question, so it is cached).

    Benchmark variants: include_guides=False drops data/quirks.md and data/plain_words.md;
    today="YYYY-MM-DD" adds today's date right after the instructions."""
    parts = [INSTRUCTIONS]
    if today:
        parts.append(f"Today's date is {today}.")
    parts.append("# Schema\n\n" + build_schema_text(ex))
    if include_guides:
        parts += ["# data/quirks.md\n\n" + _read(ROOT / "data" / "quirks.md"),
                  "# data/plain_words.md\n\n" + _read(ROOT / "data" / "plain_words.md")]
    return "\n\n".join(parts)


class State(TypedDict, total=False):
    question: str
    messages: list[Any]          # provider-native messages
    sql_runs: list[dict]          # one entry per run_sql call
    prior_rejections: int         # query-check rejections (AND/OR, privacy) in earlier drafts of this question
    prior_ok: bool                # a query succeeded in an earlier draft of this question
    limit_reached: dict | None    # set when the query checks hit MAX_GUARD_REJECTIONS: last_rejection, any_query_succeeded
    ended_in_code: str | None     # "privacy" | "failed": the limit ended the question before any query succeeded
    usage: dict[str, int]
    model_turns: int
    served_by: list[str]          # response.model per turn (shows fallbacks)
    stop_reason: str | None
    final_text: str | None
    thinking_summaries: list[str]
    last_content: list[Any]       # normalized blocks of the latest model turn


def _add_usage(acc: dict[str, int], u: dict[str, int]) -> dict[str, int]:
    out = dict(acc)
    for k, v in u.items():
        out[k] = out.get(k, 0) + (v or 0)
    return out


def estimate_cost(usage: dict[str, int], model: str) -> float | None:
    p = PRICING.get(model)
    if not p:
        return None
    i, o, cw, cr = p
    return (usage.get("input_tokens", 0) * i + usage.get("output_tokens", 0) * o
            + usage.get("cache_creation_input_tokens", 0) * cw
            + usage.get("cache_read_input_tokens", 0) * cr) / 1e6


def build_graph(client: Any | None = None, executor: Executor | None = None,
                model: str | None = None, effort: str = EFFORT, llm: Any | None = None,
                include_guides: bool = True, today: str | None = None):
    """`llm`: a provider from citylens.llm (default: the one in .env).
    `client`: an Anthropic-style client to use instead (tests pass a fake one)."""
    if llm is None:
        llm = (llm_mod.AnthropicLLM(model=model or llm_mod.model_name("anthropic"), effort=effort, client=client) if client is not None
               else llm_mod.make_llm(model=model, effort=effort))
    ex = executor or Executor()
    system = build_system(ex, include_guides=include_guides, today=today)

    def agent(state: State) -> State:
        out_of_budget = _out_of_budget(state.get("sql_runs", []), state.get("prior_rejections", 0))
        turn = llm.call(system, state["messages"], RUN_SQL_TOOL, allow_tools=not out_of_budget)
        thinking = [b.thinking for b in turn.content if b.type == "thinking" and getattr(b, "thinking", "")]
        new: State = {
            "messages": state["messages"] + turn.messages,
            "last_content": turn.content,
            "usage": _add_usage(state.get("usage", {}), turn.usage),
            "model_turns": state.get("model_turns", 0) + 1,
            "served_by": state.get("served_by", []) + [turn.model],
            "stop_reason": turn.stop_reason,
            "thinking_summaries": state.get("thinking_summaries", []) + thinking,
        }
        if turn.stop_reason == "refusal":
            new["final_text"] = f"[Model declined the request: {turn.refusal_category or 'no category'}]"
        elif turn.stop_reason != "tool_use":
            text = "\n".join(b.text for b in turn.content if b.type == "text").strip()
            if turn.stop_reason == "max_tokens":
                text += "\n\n[Answer cut off: max_tokens reached]"
            new["final_text"] = text
        return new

    def run_sql(state: State) -> State:
        last = state.get("last_content", [])
        runs = list(state.get("sql_runs", []))
        results = []
        for block in last:
            if block.type != "tool_use":
                continue
            inp = as_dict(block.input)
            sql, purpose = inp.get("sql"), inp.get("purpose", "")
            if block.name != "run_sql" or not isinstance(sql, str):
                content, is_error = f"ERROR [BAD_TOOL_CALL]: unknown tool or missing 'sql' string ({block.name}).", True
                runs.append({"purpose": purpose, "sql": str(sql), "ok": False, "error_type": "BAD_TOOL_CALL",
                             "result_text": content})
            else:
                r = ex.run(sql)
                content, is_error = r.to_text(), not r.ok
                runs.append({"purpose": purpose, "sql": sql, "ok": r.ok, "error_type": r.error_type,
                             "row_count": r.row_count, "truncated": r.truncated,
                             "elapsed_s": round(r.elapsed_s, 3), "result_text": content})
            if runs[-1].get("error_type") in GUARD_ERRORS:
                n = rejections(runs) + state.get("prior_rejections", 0)
                content += (f"\n\n(Rejected by {GUARD_ERRORS[runs[-1]['error_type']]}. Query checks have rejected "
                            f"{n} of {MAX_GUARD_REJECTIONS} allowed for this question. This didn't use up one of "
                            "your queries.)")
            if rejections(runs) + state.get("prior_rejections", 0) >= MAX_GUARD_REJECTIONS:
                content += (f"\n\n(The query checks have rejected {MAX_GUARD_REJECTIONS} queries for this question. "
                            "No more queries. Write the final answer card now, using only the results of the "
                            "queries that succeeded.)")
            elif budget_used(runs) >= MAX_SQL_CALLS:
                content += f"\n\n(Query budget of {MAX_SQL_CALLS} used up. Write the final answer card now.)"
            results.append({"id": block.id, "content": content, "is_error": is_error})
        out: State = {"messages": state["messages"] + llm.tool_results(results), "sql_runs": runs}
        if rejections(runs) + state.get("prior_rejections", 0) >= MAX_GUARD_REJECTIONS:
            any_ok = bool(state.get("prior_ok")) or any(r.get("ok") for r in runs)
            last = next((r["error_type"] for r in reversed(runs) if r.get("error_type") in GUARD_ERRORS), None)
            out["limit_reached"] = {"last_rejection": last, "any_query_succeeded": any_ok}
            if not any_ok:                      # no data to answer from: end here, in code
                kind = "privacy" if last == "PRIVACY_BLOCKED" else "failed"
                out.update(ended_in_code=kind, stop_reason="query_check_limit",
                           final_text=PRIVACY_DECLINE if kind == "privacy" else COULDNT_FINISH)
        return out

    def route(state: State) -> str:
        if state.get("stop_reason") == "tool_use" and state.get("model_turns", 0) <= MAX_SQL_CALLS + MAX_GUARD_REJECTIONS + 1:
            return "run_sql"
        return END

    g = StateGraph(State)
    g.add_node("agent", agent)
    g.add_node("run_sql", run_sql)
    g.add_edge(START, "agent")
    g.add_conditional_edges("agent", route, {"run_sql": "run_sql", END: END})
    g.add_conditional_edges("run_sql", lambda s: END if s.get("ended_in_code") else "agent",
                            {"agent": "agent", END: END})
    graph = g.compile()
    graph.llm = llm                     # so answer() can seed the first message in the provider's format
    return graph


def as_dict(value: Any) -> dict:
    """A model's tool input as a dict: a JSON object sent as text is parsed; anything else gives {}."""
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
        except ValueError:
            return {}
        return parsed if isinstance(parsed, dict) else {}
    return {}


def rejections(runs: list[dict]) -> int:
    """Queries the executor's checks rejected (AND/OR or privacy)."""
    return sum(r.get("error_type") in GUARD_ERRORS for r in runs)


def budget_used(runs: list[dict]) -> int:
    """Queries that count against MAX_SQL_CALLS: every run_sql call except query-check rejections."""
    return len(runs) - rejections(runs)


def _out_of_budget(runs: list[dict], prior_rejections: int = 0) -> bool:
    return budget_used(runs) >= MAX_SQL_CALLS or rejections(runs) + prior_rejections >= MAX_GUARD_REJECTIONS


def answer(question: str, graph=None, messages: list | None = None, prior_rejections: int = 0,
           prior_ok: bool = False) -> dict:
    """Run one question end to end. Returns the final state plus latency and cost.

    `messages`: continue an earlier conversation instead of starting from the question (the Reviewer
    crew passes the Analyst's previous turns plus the review feedback). SQL budget and usage are per call.
    `prior_rejections`: query-check rejections in earlier drafts of the same question; the limit of
    MAX_GUARD_REJECTIONS covers the whole question. `prior_ok`: a query succeeded in an earlier draft.

    Benchmark and crew use only: the app answers residents through reviewer.answer_with_review()."""
    graph = graph or build_graph()
    t0 = time.perf_counter()
    state = graph.invoke(
        {"question": question, "messages": messages if messages is not None else graph.llm.user_message(question),
         "sql_runs": [], "usage": {}, "model_turns": 0, "served_by": [], "thinking_summaries": [],
         "prior_rejections": prior_rejections, "prior_ok": prior_ok, "limit_reached": None, "ended_in_code": None},
        {"recursion_limit": 4 * (MAX_SQL_CALLS + MAX_GUARD_REJECTIONS) + 10},
    )
    state = dict(state)
    state["latency_s"] = round(time.perf_counter() - t0, 1)
    u = state.get("usage", {})
    # Actual cost when the provider reports it (OpenRouter), else an estimate from PRICING (None if no price).
    state["cost_usd"] = round(u["cost_usd"], 6) if "cost_usd" in u else estimate_cost(u, graph.llm.model)
    state["cost_source"] = "reported" if "cost_usd" in u else ("estimate" if state["cost_usd"] is not None else None)
    if state.get("final_text") is None:
        state["final_text"] = "[No final answer: the loop stopped before the model answered]"
    return state


if __name__ == "__main__":
    import sys
    q = " ".join(sys.argv[1:]) or "how many 311 requests were made in 2025 total"
    try:
        s = answer(q)
    except (llm_mod.ConfigError, llm_mod.AuthError, llm_mod.RateLimited) as e:
        sys.exit(llm_mod.redact(str(e)))
    print(s["final_text"])
    print(f"\n-- {len(s['sql_runs'])} SQL call(s), {s['latency_s']}s, ~${s['cost_usd'] or 0:.3f}")
