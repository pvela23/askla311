"""Analyst + Reviewer crew (v2 baseline plus a Reviewer).

The Analyst is the baseline loop from baseline.py, unchanged: same model, same prompt (the dated
variant: schema + quirks.md + plain_words.md + today's date). A Reviewer then checks its answer
against the SQL that was actually run:

    START → analyst → review ──APPROVED──────────────────────────→ finalize → END
               ↑         └──REVISE (≤ MAX_REVISIONS rounds)──┐
               └──────────── feedback to the Analyst ←───────┘
                         └──REVISE after the last round──────→ finalize (⚠️ + caveat)

Reviewer
- Sees: the question, every Analyst SQL query with its result, the draft answer, the schema,
  data/quirks.md and data/plain_words.md.
- May run up to SPOT_CHECKS read-only queries per review through the same guarded Executor.
- Answers with the submit_review tool: APPROVED, or REVISE with feedback the Analyst can act on.
- Check 1 ("the answer is not empty") is done in code, before any model call.

On REVISE the feedback is added to the Analyst's own conversation as a new user turn, and the
Analyst may run more SQL (a fresh query budget each round) before writing a new answer card.
"""
from __future__ import annotations

import difflib
import json
import logging
import os
import re
import time
import traceback
from pathlib import Path
from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from . import baseline
from . import llm as llm_mod
from .executor import Executor
from .schema import build_schema_text

ROOT = Path(__file__).resolve().parent.parent
TODAY = "2026-12-21"
MAX_REVISIONS = 2          # revision rounds after the first draft (so at most 3 reviews)
SPOT_CHECKS = 2            # read-only queries the Reviewer may run per review
MAX_REVIEW_TURNS = 6       # model calls per review, including nudges for a missing verdict
RESULT_LINES = 150         # lines of each SQL result shown to the Reviewer
MAX_BAD_VERDICTS = 2       # a verdict whose shape can't be read is asked for again once; the second ends the review
QUESTION_ATTEMPTS = 2      # the safety net retries a question once, at most, after an unexpected error
REVIEWER_VERSIONS = ("v1", "v2", "v3")
DEFAULT_REVIEWER = "v3"    # used when CITYLENS_REVIEWER isn't set

# Errors from model data in a shape the code didn't expect. The safety net catches these; provider errors
# (auth, rate limits, the network) are left to the caller.
SAFETY_NET_ERRORS = (AttributeError, TypeError, KeyError, ValueError, IndexError)
log = logging.getLogger("citylens")

SPOT_CHECK_TOOL = {
    "name": "run_sql",
    "description": (
        "Spot-check: run ONE read-only DuckDB SELECT against the `cases` table to verify a number or a filter "
        f"in the draft answer. At most {SPOT_CHECKS} per review. SELECT only, 30-second timeout, at most "
        "1,000 rows; aggregate in SQL."
    ),
    "strict": True,
    "input_schema": {
        "type": "object",
        "properties": {
            "sql": {"type": "string", "description": "A single DuckDB SELECT statement."},
            "purpose": {"type": "string", "description": "One short line: what this spot-check verifies."},
        },
        "required": ["sql", "purpose"],
        "additionalProperties": False,
    },
}

SUBMIT_REVIEW_TOOL = {
    "name": "submit_review",
    "description": "Submit the verdict on the draft answer. Call this exactly once, as the last step of the review.",
    "strict": True,
    "input_schema": {
        "type": "object",
        "properties": {
            "verdict": {"type": "string", "enum": ["APPROVED", "REVISE"]},
            "issues": {
                "type": "array",
                "description": "Empty when APPROVED. One entry per problem when REVISE.",
                "items": {
                    "type": "object",
                    "properties": {
                        "check": {"type": "integer", "description": "Which check failed (1-5)."},
                        "problem": {"type": "string", "description": "What is wrong, with the exact numbers or text."},
                        "fix": {"type": "string", "description": "What the Analyst should do to fix it."},
                    },
                    "required": ["check", "problem", "fix"],
                    "additionalProperties": False,
                },
            },
            "feedback": {"type": "string",
                         "description": "Short summary for the Analyst. Empty when APPROVED."},
        },
        "required": ["verdict", "issues", "feedback"],
        "additionalProperties": False,
    },
}

REVIEWER_INSTRUCTIONS = f"""You are the Reviewer for CityLens LA. An Analyst answered a resident's question about MyLA311 service requests by running SQL on the DuckDB table described below. Check the Analyst's draft answer against the SQL it actually ran and the results it got. You don't write the answer yourself; you approve it or send it back with feedback the Analyst can act on.

Today's date is {TODAY}.

Run these checks:
1. The answer is not empty.
2. Every number in the answer matches the SQL results shown (allow normal rounding). A number with no query behind it is a problem.
3. No caveat contradicts what the SQL actually did (for example, claiming crew reports are included when the query excludes them, or the reverse).
4. The relevant rules from data/quirks.md were applied:
   - questions about what residents report or complain about exclude crew sources (Driver Self Reported, recycLA Service Provider);
   - wait times follow the wait-time rule and are computed with date_diff('second', …) / 86400.0, never date_diff('day');
   - year-over-year comparisons use the same months in both years;
   - non-complaint types are excluded when the question is about complaints;
   - "still open" means ClosedDate IS NULL (Reported, Cancelled and Referred aren't open).
5. The answer states its date range and its area definition (when it talks about an area), and doesn't claim causes or make forecasts.

Declines and clarifying questions: when the draft declines a question that is out of scope (forecasts, causes, individuals or addresses, crime, other datasets) or asks one short clarifying question that is really needed, check only that it is polite, offers alternatives or says what detail is needed, and states no numbers it didn't query. Don't ask it to answer anyway.

How to work:
- Use run_sql for at most {SPOT_CHECKS} spot-checks, only when a number or filter can't be verified from the results shown. Not every review needs one.
- Then call submit_review once. Use APPROVED only if every check passes. For REVISE, list each problem with the check number, the exact numbers or text involved, and a concrete fix. Don't send it back for wording or style alone.
"""

ANALYST_REVISION_PROMPT = """A reviewer checked your answer against the SQL you ran and asks for a revision.

{feedback}

Fix these issues. You may run more SQL if you need it. Then write the full answer card again (Answer, Details, Caveats, Date range used, Badge)."""


def build_reviewer_system(ex: Executor) -> str:
    read = lambda p: (ROOT / p).read_text(encoding="utf-8")          # noqa: E731
    return "\n\n".join([
        REVIEWER_INSTRUCTIONS,
        "# Schema\n\n" + build_schema_text(ex),
        "# data/quirks.md\n\n" + read("data/quirks.md"),
        "# data/plain_words.md\n\n" + read("data/plain_words.md"),
    ])


def _clip(text: str, max_lines: int = RESULT_LINES) -> str:
    lines = text.splitlines()
    if len(lines) > max_lines:
        lines = lines[:max_lines] + [f"… ({len(lines) - max_lines} more lines not shown)"]
    return "\n".join(lines)


def build_review_input(question: str, sql_runs: list[dict], draft: str) -> str:
    parts = [f"## Question\n\n{question}", "## SQL the Analyst ran (all rounds, in order)"]
    if not sql_runs:
        parts.append("(none — the Analyst ran no SQL)")
    for i, r in enumerate(sql_runs, 1):
        status = "ok" if r.get("ok") else f"ERROR {r.get('error_type')}"
        parts.append(f"### Query {i} (round {r.get('round', 0)}): {r.get('purpose') or '(no purpose given)'} — {status}\n\n"
                     f"```sql\n{r.get('sql', '').strip()}\n```\n\nResult:\n```\n{_clip(r.get('result_text', ''))}\n```")
    parts.append(f"## Draft answer\n\n{draft}")
    return "\n\n".join(parts)


def format_feedback(review: dict) -> str:
    lines = []
    if review.get("feedback"):
        lines.append(review["feedback"].strip())
    for k, iss in enumerate(review.get("issues") or [], 1):
        lines.append(f"{k}. [check {iss.get('check', '?')}] {iss.get('problem', '').strip()}\n   Fix: {iss.get('fix', '').strip()}")
    return "\n".join(lines) or "(no details given)"


_VERDICT_RE = re.compile(r"\b(APPROVED|REVISE)\b")


def _parse_text_verdict(text: str) -> dict | None:
    """Fallback when the model writes its verdict as text instead of calling submit_review."""
    m = _VERDICT_RE.search(text or "")
    if not m:
        return None
    return {"verdict": m.group(1), "issues": [], "feedback": text.strip() if m.group(1) == "REVISE" else ""}


def review_once(reviewer: Any, system: str, ex: Executor, question: str, sql_runs: list[dict], draft: str,
                input_text: str | None = None, submit_tool: dict | None = None) -> dict:
    """One review. Returns verdict, issues, feedback, spot_checks, usage, served_by, source.

    `input_text` / `submit_tool` let Reviewer v2 send its own input and verdict tool; v1 uses the defaults.
    The full submit_review input is kept under "submitted"."""
    submit_tool = submit_tool or SUBMIT_REVIEW_TOOL
    out: dict = {"spot_checks": [], "usage": {}, "served_by": [], "issues": [], "feedback": ""}
    if not (draft or "").strip() or draft.startswith("[No final answer"):
        out.update(verdict="REVISE", source="code check 1",
                   issues=[{"check": 1, "problem": "The answer is empty.",
                            "fix": "Write the final answer card from the query results you have."}],
                   feedback="Your reply had no answer text.")
        return out

    messages = reviewer.user_message(input_text if input_text is not None else
                                     build_review_input(question, sql_runs, draft))
    nudged = 0
    for _ in range(MAX_REVIEW_TURNS):
        budget_left = SPOT_CHECKS - len(out["spot_checks"])
        tools = [SPOT_CHECK_TOOL, submit_tool] if budget_left > 0 else [submit_tool]
        turn = reviewer.call(system, messages, tools, allow_tools=True)
        out["usage"] = baseline._add_usage(out["usage"], turn.usage)
        out["served_by"].append(turn.model)
        messages = messages + turn.messages
        uses = [b for b in turn.content if b.type == "tool_use"]
        submit = next((b for b in uses if b.name == "submit_review"), None)
        bad_shape = None
        if submit is not None:
            inp, bad_shape = normalize_submission(submit.input, submit_tool)
            verdict = str(inp.get("verdict", "")).upper()
            if bad_shape is None and verdict in ("APPROVED", "REVISE"):
                out.update(verdict=verdict, issues=list(inp.get("issues") or []),
                           feedback=str(inp.get("feedback") or ""), source="reviewer", submitted=inp)
                return out
            if bad_shape is not None:
                out["bad_verdicts"] = out.get("bad_verdicts", 0) + 1
                out.setdefault("bad_verdict_problems", []).append(bad_shape)
                if out["bad_verdicts"] >= MAX_BAD_VERDICTS:
                    out.update(verdict="ERROR", source="reviewer (verdict unreadable twice)", issues=[],
                               feedback=f"The Reviewer's verdict couldn't be read twice: {bad_shape}")
                    return out
        if uses:                                    # spot-checks (or a malformed submit_review): answer every call
            results = []
            for b in uses:
                inp = baseline.as_dict(b.input)
                sql, purpose = inp.get("sql"), inp.get("purpose", "")
                if b.name == "submit_review" and b is submit and bad_shape is not None:
                    content, is_error = (f"ERROR [BAD_VERDICT]: {bad_shape} Call submit_review again with every "
                                         "field in the shape the tool describes."), True
                elif b.name == "submit_review":
                    content, is_error = "ERROR [BAD_VERDICT]: verdict must be APPROVED or REVISE.", True
                elif b.name != "run_sql" or not isinstance(sql, str):
                    content, is_error = f"ERROR [BAD_TOOL_CALL]: unknown tool or missing 'sql' ({b.name}).", True
                elif len(out["spot_checks"]) >= SPOT_CHECKS:
                    content, is_error = (f"ERROR [BUDGET]: the {SPOT_CHECKS} spot-checks are used up. "
                                         "Call submit_review now."), True
                else:
                    r = ex.run(sql)
                    content, is_error = r.to_text(), not r.ok
                    out["spot_checks"].append({"purpose": purpose, "sql": sql, "ok": r.ok,
                                               "error_type": r.error_type, "result_text": content})
                results.append({"id": b.id, "content": content, "is_error": is_error})
            messages = messages + reviewer.tool_results(results)
            continue
        text = "\n".join(b.text for b in turn.content if b.type == "text")
        parsed = _parse_text_verdict(text)
        if parsed and nudged:
            out.update(parsed, source="reviewer (text, no tool call)")
            return out
        nudged += 1
        messages = messages + reviewer.user_message(
            "Call the submit_review tool now with your verdict (APPROVED or REVISE) and any issues.")
    out.update(verdict="ERROR", source="reviewer",
               feedback="The Reviewer didn't return a verdict.", issues=[])
    return out


def normalize_submission(raw: Any, tool: dict) -> tuple[dict, str | None]:
    """The verdict tool's input in the shape the code reads, or what is wrong with it.

    Text that holds a JSON object or list is parsed. Every list field must hold objects (a list of plain
    strings is what crashed reviews); string fields, there and at the top, are turned into text if they
    aren't (None becomes "").
    Missing fields are left out (the code reads them with defaults). Returns (input, problem or None)."""
    inp = baseline.as_dict(raw)
    if not inp:
        return {}, "The verdict wasn't a JSON object."
    inp = dict(inp)
    for key, spec in (tool.get("input_schema") or {}).get("properties", {}).items():
        if key not in inp:
            continue
        if spec.get("type") == "string" and not isinstance(inp[key], str):
            inp[key] = "" if inp[key] is None else str(inp[key])
        if inp[key] is None:
            continue
        if spec.get("type") != "array":
            continue
        value = inp[key]
        if isinstance(value, str):
            try:
                value = json.loads(value)
            except ValueError:
                return inp, f"`{key}` must be a list, not text."
        if not isinstance(value, list):
            return inp, f"`{key}` must be a list."
        item_props = (spec.get("items") or {}).get("properties", {})
        items = []
        for item in value:
            if not isinstance(item, dict):
                example = ", ".join(f'"{k}": …' for k in item_props) or "…"
                return inp, f"Each entry of `{key}` must be an object like {{{example}}}, not {type(item).__name__}."
            item = dict(item)
            for k, p in item_props.items():
                if p.get("type") == "string" and k in item and not isinstance(item[k], str):
                    item[k] = "" if item[k] is None else str(item[k])
            items.append(item)
        inp[key] = items
    return inp, None


def mark_unresolved(answer: str, issue: str) -> str:
    """Set the badge to ⚠️ and add a caveat naming the unresolved review issue."""
    caveat = f"- Not fully verified: a review found an unresolved problem: {issue}"
    text = answer.rstrip()
    if re.search(r"^\*\*Date range used:\*\*", text, re.M):
        text = re.sub(r"^(\*\*Date range used:\*\*)", caveat + "\n\n\\1", text, count=1, flags=re.M)
    elif re.search(r"^\*\*Badge:\*\*", text, re.M):
        text = re.sub(r"^(\*\*Badge:\*\*)", caveat + "\n\n\\1", text, count=1, flags=re.M)
    else:
        text += "\n\n**Caveats:**\n" + caveat
    if re.search(r"^\*\*Badge:\*\*.*$", text, re.M):
        text = re.sub(r"^\*\*Badge:\*\*.*$", "**Badge:** ⚠️ Answered with caveats", text, count=1, flags=re.M)
    else:
        text += "\n**Badge:** ⚠️ Answered with caveats"
    return text


def _issue_summary(review: dict) -> str:
    iss = review.get("issues") or []
    if iss:
        return "; ".join(f"{i.get('problem', '').strip()} (check {i.get('check', '?')})" for i in iss)[:600]
    return (review.get("feedback") or "the Reviewer gave no details").strip()[:600]


def answer_diff(old: str, new: str, max_lines: int = 60) -> str:
    d = list(difflib.unified_diff(old.splitlines(), new.splitlines(), "previous answer", "revised answer", lineterm="", n=0))
    if len(d) > max_lines:
        d = d[:max_lines] + [f"… ({len(d) - max_lines} more diff lines)"]
    return "\n".join(d)


class CrewState(TypedDict, total=False):
    question: str
    analyst_messages: list[Any]
    rounds: list[dict]          # one per Analyst round: answer, sql_runs, usage, latency, …
    reviews: list[dict]         # one per review
    final_text: str
    outcome: str                # approved_first | revised | unresolved
    usage: dict[str, int]


def reviewer_version() -> str:
    """The Reviewer the app uses: the one setting CITYLENS_REVIEWER in .env (v1, v2 or v3), DEFAULT_REVIEWER if unset."""
    v = os.environ.get("CITYLENS_REVIEWER", "").strip().lower() or DEFAULT_REVIEWER
    if v not in REVIEWER_VERSIONS:
        raise llm_mod.ConfigError(f"CITYLENS_REVIEWER={v!r} is not a Reviewer version; use one of: "
                                  f"{', '.join(REVIEWER_VERSIONS)}")
    return v


def build_crew(executor: Executor | None = None, analyst_llm: Any = None, reviewer_llm: Any = None,
               today: str = TODAY, max_revisions: int = MAX_REVISIONS, version: str | None = None,
               clarify_without_review: bool = False):
    """Analyst (baseline, dated prompt) + Reviewer, same provider/model from .env unless llms are passed.

    version="v1" is the original Reviewer; "v2" adds the code checks in citylens/review_checks.py; "v3" is v2
    plus checks 8-11 (citylens/reviewer_v3.py). None means the CITYLENS_REVIEWER setting (reviewer_version()).

    clarify_without_review=True (the app): a [NEED_DETAIL] question asked before any query ran skips the Reviewer and
    ends with outcome "clarifying". Off by default, so the benchmark and the run reports are unchanged."""
    version = version or reviewer_version()
    ex = executor or Executor()
    analyst_llm = analyst_llm or llm_mod.make_llm()
    reviewer_llm = reviewer_llm or llm_mod.make_llm()
    analyst = baseline.build_graph(executor=ex, llm=analyst_llm, include_guides=True, today=today)
    if version == "v2":
        from . import reviewer_v2 as v2
        reviewer_system = v2.build_reviewer_system(ex)
        coverage = v2.data_coverage(ex)
        review_fn = lambda llm_, sys_, ex_, q, runs, draft: v2.review_once_v2(llm_, sys_, ex_, q, runs, draft, coverage)  # noqa: E731
    elif version == "v3":
        from . import reviewer_v3 as v3
        reviewer_system = v3.build_reviewer_system(ex)
        coverage = v3.data_coverage(ex)
        review_fn = lambda llm_, sys_, ex_, q, runs, draft: v3.review_once_v3(llm_, sys_, ex_, q, runs, draft, coverage)  # noqa: E731
    elif version == "v1":
        reviewer_system = build_reviewer_system(ex)
        review_fn = review_once
    else:
        raise ValueError(f"unknown reviewer version {version!r}")

    def analyst_node(state: CrewState) -> CrewState:
        rounds = list(state.get("rounds", []))
        k = len(rounds)
        msgs = state.get("analyst_messages")
        if k > 0:                                   # revision: add the latest feedback to the conversation
            fb = format_feedback(state["reviews"][-1])
            msgs = msgs + analyst_llm.user_message(ANALYST_REVISION_PROMPT.format(feedback=fb))
        prior = sum(baseline.rejections(rd["sql_runs"]) for rd in rounds)
        prior_ok = any(r.get("ok") for rd in rounds for r in rd["sql_runs"])
        s = baseline.answer(state["question"], graph=analyst, messages=msgs, prior_rejections=prior,
                            prior_ok=prior_ok)
        runs = [dict(r, round=k) for r in s.get("sql_runs", [])]
        marker, text = baseline.split_marker(s.get("final_text"))   # removed before the Reviewer sees it
        rounds.append({"round": k, "answer": text, "marker": marker, "sql_runs": runs,
                       "usage": s.get("usage", {}), "latency_s": s.get("latency_s"),
                       "served_by": s.get("served_by", []), "stop_reason": s.get("stop_reason"),
                       "thinking_summaries": s.get("thinking_summaries", []),
                       "limit_reached": s.get("limit_reached"), "ended_in_code": s.get("ended_in_code")})
        return {"rounds": rounds, "analyst_messages": s["messages"],
                "usage": baseline._add_usage(state.get("usage", {}), s.get("usage", {}))}

    def review_node(state: CrewState) -> CrewState:
        rounds = state["rounds"]
        all_runs = [r for rd in rounds for r in rd["sql_runs"]]
        t0 = time.perf_counter()
        rv = review_fn(reviewer_llm, reviewer_system, ex, state["question"], all_runs, rounds[-1]["answer"])
        rv["latency_s"] = round(time.perf_counter() - t0, 1)
        rv["after_round"] = len(rounds) - 1
        return {"reviews": state.get("reviews", []) + [rv],
                "usage": baseline._add_usage(state.get("usage", {}), rv.get("usage", {}))}

    def route(state: CrewState) -> str:
        last = state["reviews"][-1]
        if last["verdict"] == "REVISE" and len(state["rounds"]) - 1 < max_revisions:
            return "analyst"
        return "finalize"

    def asks_first(state: CrewState) -> bool:
        rounds = state["rounds"]
        return (clarify_without_review and rounds[-1].get("marker") == "need_detail"
                and not any(rd["sql_runs"] for rd in rounds))

    def finalize(state: CrewState) -> CrewState:
        if asks_first(state):                       # a question back to the resident: nothing to check
            return {"final_text": state["rounds"][-1]["answer"], "outcome": "clarifying"}
        ended = state["rounds"][-1].get("ended_in_code")
        if ended:                                   # the query-check limit, before any query succeeded
            return {"final_text": state["rounds"][-1]["answer"], "outcome": "declined" if ended == "privacy" else "failed"}
        last = state["reviews"][-1]
        answer = state["rounds"][-1]["answer"]
        if last["verdict"] == "ERROR":              # no usable review: never show the unreviewed draft
            return {"final_text": baseline.COULDNT_FINISH, "outcome": "failed"}
        if last["verdict"] == "APPROVED":
            outcome = "approved_first" if len(state["rounds"]) == 1 else "revised"
        else:
            outcome = "unresolved"
            answer = mark_unresolved(answer, _issue_summary(last))
        return {"final_text": answer, "outcome": outcome}

    g = StateGraph(CrewState)
    g.add_node("analyst", analyst_node)
    g.add_node("review", review_node)
    g.add_node("finalize", finalize)
    g.add_edge(START, "analyst")
    g.add_conditional_edges("analyst", lambda s: "finalize" if s["rounds"][-1].get("ended_in_code") or asks_first(s)
                            else "review",
                            {"review": "review", "finalize": "finalize"})
    g.add_conditional_edges("review", route, {"analyst": "analyst", "finalize": "finalize"})
    g.add_edge("finalize", END)
    graph = g.compile()
    graph.analyst_llm, graph.reviewer_llm, graph.reviewer_version = analyst_llm, reviewer_llm, version
    return graph


def answer_with_review(question: str, crew=None) -> dict:
    """The one way the app answers a resident: Analyst, then Reviewer.

    Safety net: an unexpected error from model data in a shape the code didn't expect (SAFETY_NET_ERRORS)
    is logged in full and the question is run again, once. If it fails again, the answer is
    baseline.COULDNT_FINISH and the outcome "failed". Every crash is kept under "crashes" (with its
    traceback, keys redacted) for the run report."""
    crew = crew or build_crew()
    t0 = time.perf_counter()
    crashes: list[dict] = []
    state: dict | None = None
    for attempt in range(1, QUESTION_ATTEMPTS + 1):
        try:
            state = dict(crew.invoke({"question": question, "rounds": [], "reviews": [], "usage": {},
                                      "analyst_messages": None},
                                     {"recursion_limit": 50}))
            break
        except SAFETY_NET_ERRORS as e:
            tb = llm_mod.redact(traceback.format_exc())
            log.error("Question failed on attempt %d of %d: %s", attempt, QUESTION_ATTEMPTS, tb)
            crashes.append({"attempt": attempt, "error": llm_mod.redact(f"{type(e).__name__}: {e}"), "traceback": tb})
    if state is None:
        state = {"question": question, "rounds": [], "reviews": [], "usage": {},
                 "final_text": baseline.COULDNT_FINISH, "outcome": "failed"}
    state["crashes"] = crashes
    state["latency_s"] = round(time.perf_counter() - t0, 1)
    state.pop("analyst_messages", None)            # provider objects; not needed in the report
    return state


if __name__ == "__main__":
    import sys
    q = " ".join(sys.argv[1:]) or "how many 311 requests were made in 2025 total"
    try:
        s = answer_with_review(q)
    except (llm_mod.ConfigError, llm_mod.AuthError, llm_mod.RateLimited) as e:
        sys.exit(llm_mod.redact(str(e)))
    print(s["final_text"])
    print(f"\n-- outcome: {s['outcome']} · {len(s['reviews'])} review(s) · {s['latency_s']}s")
    print(json.dumps([{k: r.get(k) for k in ('verdict', 'feedback')} for r in s["reviews"]], indent=1))
