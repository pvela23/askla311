"""Reviewer v2: the v1 Reviewer loop plus code checks (citylens/review_checks.py) and a stricter verdict.

Same limits as v1: up to SPOT_CHECKS read-only spot-checks per review and MAX_REVISIONS revision rounds,
through the same guarded Executor. Select it with reviewer.build_crew(version="v2").

What v2 adds:
- Code checks run first and their findings go into the Reviewer's input: numbers with no support in a
  query result (value and scope), related request types the answer doesn't name, date filters vs the
  stated range, and ranked tables that skip rows.
- The verdict must say where each headline or summary number came from, judge every caveat separately
  (true or false, and why), and confirm or reject each number the code couldn't support.
- Blocking vs minor: each issue is marked blocking or minor. Only blocking issues send the draft back;
  a REVISE whose issues are all minor becomes APPROVED, and the minor issues are logged in the report.
- Caveat override: an APPROVED verdict that marks one of the answer's caveats as false is turned into
  REVISE, with each false caveat as a blocking issue. Nothing else can change the verdict.
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

from . import review_checks as rc
from .executor import Executor
from .reviewer import SPOT_CHECKS, TODAY, build_review_input, review_once
from .schema import build_schema_text

ROOT = Path(__file__).resolve().parent.parent

SUBMIT_REVIEW_V2_TOOL = {
    "name": "submit_review",
    "description": "Submit the verdict on the draft answer. Call this exactly once, as the last step of the review.",
    "strict": True,
    "input_schema": {
        "type": "object",
        "properties": {
            "verdict": {"type": "string", "enum": ["APPROVED", "REVISE"]},
            "number_sources": {
                "type": "array",
                "description": "Every headline or summary number in the answer, and where it came from.",
                "items": {"type": "object", "properties": {
                    "number": {"type": "string"},
                    "source": {"type": "string", "description": "Query, row and column it came from, or how it "
                                                                "was calculated from them. 'none' if nothing supports it."}},
                    "required": ["number", "source"], "additionalProperties": False},
            },
            "caveat_checks": {
                "type": "array",
                "description": "One entry per caveat in the answer, in order.",
                "items": {"type": "object", "properties": {
                    "caveat": {"type": "string", "description": "The caveat, shortened."},
                    "holds": {"type": "boolean", "description": "True only if its facts and its reasoning are both right."},
                    "reason": {"type": "string"}},
                    "required": ["caveat", "holds", "reason"], "additionalProperties": False},
            },
            "flagged_numbers": {
                "type": "array",
                "description": "One entry per number listed under 'Numbers without support' in the code findings.",
                "items": {"type": "object", "properties": {
                    "number": {"type": "string"},
                    "supported": {"type": "boolean"},
                    "explanation": {"type": "string", "description": "Where it really comes from, or why it's unsupported."}},
                    "required": ["number", "supported", "explanation"], "additionalProperties": False},
            },
            "issues": {
                "type": "array",
                "description": "One entry per problem, blocking or minor. Use REVISE only if at least one is blocking.",
                "items": {"type": "object", "properties": {
                    "check": {"type": "integer", "description": "Which check failed (1-7)."},
                    "severity": {"type": "string", "enum": ["blocking", "minor"],
                                 "description": "blocking: changes what the answer tells the resident; minor: everything else."},
                    "problem": {"type": "string", "description": "What is wrong, with the exact numbers or text."},
                    "fix": {"type": "string", "description": "What the Analyst should do to fix it."}},
                    "required": ["check", "severity", "problem", "fix"], "additionalProperties": False},
            },
            "feedback": {"type": "string", "description": "Short summary for the Analyst. Empty when APPROVED."},
        },
        "required": ["verdict", "number_sources", "caveat_checks", "flagged_numbers", "issues", "feedback"],
        "additionalProperties": False,
    },
}

REVIEWER_V2_INSTRUCTIONS = f"""You are the Reviewer for CityLens LA. An Analyst answered a resident's question about MyLA311 service requests by running SQL on the DuckDB table described below. Check the Analyst's draft answer against the SQL it actually ran and the results it got. You don't write the answer yourself; you approve it or send it back with feedback the Analyst can act on.

Today's date is {TODAY}.

Before you, automatic code checks compared the answer with the query results. Their findings are in the input under "Code check findings". They can be wrong in either direction: confirm or dismiss each one, and look for problems they can't see.

Run these checks:
1. The answer is not empty.
2. Every number in the answer is supported. A number is supported only if it appears in a query result shown, or is simple arithmetic or rounding from values in one result. Support must be at the same level as the claim: a number described as citywide, overall or a total must come from a result computed at that level, not from one group's row. A number must also match a value with the same kind of unit: a percent can't be supported by a number of days, or days by a count. A number found only in the notes files or in the SQL text doesn't support a measured claim about the data. For every headline or summary number, name the query, row and column it came from, or how it was calculated.
   Numbers from the notes files: if the number matches the notes and describes the same thing, with the same period, area or group, mark it supported in flagged_numbers; a missing "per the data notes" source is only a minor issue. It is blocking if the number is wrong, if nothing supports it, or if a notes number is presented as if it were measured for a different period, area or group in a way that changes the meaning.
3. Every caveat is true, both its facts and its reasoning. Check the direction of each causal or comparative claim: for example, newer requests have had less time to close than older ones, not more, so recent periods look faster and have more requests still open. A caveat must also match what the SQL actually did (for example, it can't say crew reports are included when the query excludes them).
4. The relevant rules from data/quirks.md were applied:
   - questions about what residents report or complain about exclude crew sources (Driver Self Reported, recycLA Service Provider);
   - wait times follow the wait-time rule and are computed with date_diff('second', …) / 86400.0, never date_diff('day');
   - year-over-year comparisons use the same months in both years;
   - non-complaint types are excluded when the question is about complaints;
   - "still open" means ClosedDate IS NULL (Reported, Cancelled and Referred aren't open).
5. The stated date range matches the SQL filters exactly, including the last day; a date-only `<=` or `BETWEEN` end on the timestamp CreatedDate drops that day and is a problem even if the count barely changes. The answer states its area definition when it talks about an area, and doesn't claim causes or make forecasts.
6. Nothing a resident would need is left out: when data/plain_words.md or data/quirks.md says a phrase maps to more than one request type, or another type is easily confused with the one used, the answer names it (with its count, or a short note on how it differs).
7. A table that looks like a ranking includes every row the query returned above its last row, unless the answer says why rows were left out (for example, partial months).

Declines and clarifying questions: when the draft declines a question that is out of scope (forecasts, causes, individuals or addresses, crime, other datasets) or asks one short clarifying question that is really needed, check only that it is polite, offers alternatives or says what detail is needed, and states no numbers it didn't query. Don't ask it to answer anyway.

How to work:
- Use run_sql for at most {SPOT_CHECKS} spot-checks, only when a number or filter can't be verified from the results shown.
- Then call submit_review once. Fill in number_sources, caveat_checks (one per caveat) and flagged_numbers (one per number the code flagged).
- Mark each issue blocking or minor. Blocking: a wrong or unsupported number, a caveat that isn't true, a date range that doesn't match the filters, a missing related request type a resident needs, a ranking that skips rows, a broken quirks rule, or anything else that changes what the answer tells the resident. Minor: a missing source for a correct number, wording, or small presentation points. Use REVISE only if at least one issue is blocking, and APPROVED otherwise (list minor issues anyway). For each issue give the check number, the exact numbers or text involved, and a concrete fix. Don't raise wording or style alone as blocking.
"""


def build_reviewer_system(ex: Executor) -> str:
    read = lambda p: (ROOT / p).read_text(encoding="utf-8")          # noqa: E731
    return "\n\n".join([
        REVIEWER_V2_INSTRUCTIONS,
        "# Schema\n\n" + build_schema_text(ex),
        "# data/quirks.md\n\n" + read("data/quirks.md"),
        "# data/plain_words.md\n\n" + read("data/plain_words.md"),
    ])


def data_coverage(ex: Executor) -> tuple[dt.date, dt.date]:
    """First and last CreatedDate day in the snapshot (one metadata query, not a Reviewer spot-check)."""
    r = ex.run("SELECT min(CreatedDate)::DATE AS first_day, max(CreatedDate)::DATE AS last_day FROM cases")
    if not r.ok or not r.rows:
        raise RuntimeError(f"couldn't read the data's date coverage: {r.error}")
    a, b = r.rows[0]
    return (a if isinstance(a, dt.date) else dt.date.fromisoformat(str(a)),
            b if isinstance(b, dt.date) else dt.date.fromisoformat(str(b)))


def build_review_input_v2(question: str, sql_runs: list[dict], draft: str, findings: dict) -> str:
    return build_review_input(question, sql_runs, draft) + "\n\n" + rc.format_findings(findings)


def _apply_severity(rv: dict) -> list[str]:
    """Only blocking issues send a draft back: minor ones move to rv['minor_issues'] (logged, not sent).

    An issue without a severity counts as blocking. A REVISE whose issues are all minor becomes APPROVED."""
    if rv.get("source") != "reviewer":                   # code check 1 or a missing verdict: leave as is
        rv.setdefault("minor_issues", [])
        return []
    issues = list(rv.get("issues") or [])
    rv["minor_issues"] = [i for i in issues if i.get("severity") == "minor"]
    rv["issues"] = [i for i in issues if i.get("severity") != "minor"]
    if rv.get("verdict") == "REVISE" and rv["minor_issues"] and not rv["issues"]:
        rv["verdict"] = "APPROVED"
        return [f"REVISE changed to APPROVED: all {len(rv['minor_issues'])} issue(s) were minor"]
    return []


def _override(rv: dict) -> list[str]:
    """Caveat override: turn an APPROVED that marks one of the answer's caveats as false into REVISE."""
    sub = rv.get("submitted") or {}
    issues = [{"check": 3, "severity": "blocking",
               "problem": f"Caveat doesn't hold: {c.get('caveat', '')}. {c.get('reason', '')}".strip(),
               "fix": "Correct the caveat or remove it."}
              for c in sub.get("caveat_checks") or [] if c.get("holds") is False]
    if rv.get("verdict") == "APPROVED" and issues:
        rv["verdict"] = "REVISE"
        rv["issues"] = list(rv.get("issues") or []) + issues
        rv["feedback"] = (rv.get("feedback") or "").strip() or "The review marked these caveats as false."
        return [f"APPROVED changed to REVISE: the review itself marked {len(issues)} caveat(s) as false"]
    return []


def review_once_v2(reviewer: Any, system: str, ex: Executor, question: str, sql_runs: list[dict], draft: str,
                   coverage: tuple[dt.date, dt.date]) -> dict:
    """One v2 review: code checks, then the Reviewer model with the findings, then the consistency override."""
    findings = rc.run_all(question, draft or "", sql_runs, coverage)
    rv = review_once(reviewer, system, ex, question, sql_runs, draft,
                     input_text=build_review_input_v2(question, sql_runs, draft or "", findings),
                     submit_tool=SUBMIT_REVIEW_V2_TOOL)
    rv["code_findings"] = findings
    sub = rv.get("submitted") or {}
    rv["number_sources"] = sub.get("number_sources") or []
    rv["caveat_checks"] = sub.get("caveat_checks") or []
    rv["flagged_numbers"] = sub.get("flagged_numbers") or []
    rv["overrides"] = _apply_severity(rv) + _override(rv)
    return rv
