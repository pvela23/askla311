"""Live questions for the AskLA311 app: one question through the Analyst + Reviewer v3 crew, turned into
what the app shows (badge, answer, chart or table, "Good to know", "Show your work").

Nothing here prints or saves the question. The app imports this module only when someone presses Ask,
so the saved cards keep working with no .env, key or database.

Limits
- TIME_LIMIT_S: after this, no new model call starts (a call already running is allowed to finish) and the
  answer is "This took too long". The cost so far is kept when the provider reported it.
- Errors become a plain message. Never an error dump, a key or an unreviewed draft: only the crew's final
  text (reviewed, or written in code) is ever shown.

Badges (set in code, never taken on trust from the model)
- The review ended unresolved: always "warn" (Answered with caveats), with the open issue in plain words.
- The Analyst's [CANT_ANSWER] / [NEED_DETAIL] marker: "no" / "ask".
- Otherwise the card's Badge line: ✅ gives "ok" only when the Reviewer approved; ⚠️ gives "warn".
  A missing marker or badge line is never "ok": it gives "warn".
"""
from __future__ import annotations

import re
import time
from typing import Any, Callable

from . import baseline, reviewer
from . import llm as llm_mod
from .executor import Executor

TIME_LIMIT_S = 180
MAX_BARS = 10              # a ranking longer than this is shown as a table
MAX_CHARS = 300
REVIEWER = "v3"

TOO_LONG = "This took too long. Try a narrower question."
TURNED_OFF = "Live questions are turned off here. Pick an example question to see a full answer."
BUSY = "The AI service is busy right now. Try again in a few minutes."
BROKEN = "Live questions aren't working right now. Try again later."
FAILED = "Something went wrong, so there's no answer. Try again, or ask it a different way."

CLARIFY_NOT_CHECKED = "This is a question back to you, so there was nothing to check."
WRITING, CHECKING, REVISING = "Writing the query…", "Checking the answer…", "Revising the answer…"


class TookTooLong(Exception):
    """Raised before a model call once the time limit has passed. Not one of the crew's safety-net errors,
    so the question is not retried."""


class Meter:
    """Shared by the Analyst and Reviewer models of one question: the deadline, the cost so far, the progress
    lines, and one record per model call (`log`): who called, seconds, output tokens, the service tier the
    response reported, cost, retries and seconds waited, or the error type. Never the question or the answer."""

    def __init__(self, time_limit_s: float, on_progress: Callable[[str], None] | None):
        self.deadline = time.monotonic() + time_limit_s
        self.on_progress = on_progress or (lambda line: None)
        self.cost: float | None = None
        self.calls = 0
        self.phase: str | None = None
        self.reviewed = False
        self.timed_out = False
        self.log: list[dict] = []

    def before(self, role: str) -> None:
        if time.monotonic() >= self.deadline:
            self.timed_out = True
            self.log.append({"role": "Analyst" if role == "analyst" else "Reviewer", "not_started": "time limit"})
            raise TookTooLong()
        if role == "reviewer":
            self.reviewed = True
            phase = CHECKING
        else:
            phase = REVISING if self.reviewed else WRITING
        if phase != self.phase:
            self.phase = phase
            self.on_progress(phase)

    def after(self, usage: dict) -> None:
        self.calls += 1
        if "cost_usd" in (usage or {}):
            self.cost = (self.cost or 0.0) + float(usage["cost_usd"])


class Metered:
    """A provider model that checks the deadline before each call and adds up the reported cost."""

    def __init__(self, inner: Any, role: str, meter: Meter):
        self._inner, self._role, self._meter = inner, role, meter

    def __getattr__(self, name: str) -> Any:
        return getattr(self._inner, name)

    def call(self, *args: Any, **kwargs: Any) -> Any:
        self._meter.before(self._role)
        t0 = time.monotonic()
        rec = {"role": "Analyst" if self._role == "analyst" else "Reviewer"}
        try:
            turn = self._inner.call(*args, **kwargs)
        except Exception as e:
            rec.update(seconds=round(time.monotonic() - t0, 1), error=type(e).__name__)
            self._meter.log.append(rec)
            raise
        usage = getattr(turn, "usage", {}) or {}
        cost = usage.get("cost_usd")
        rec.update(seconds=round(time.monotonic() - t0, 1), output_tokens=usage.get("output_tokens"),
                   service_tier=getattr(turn, "service_tier", None),
                   cost=float(cost) if isinstance(cost, (int, float)) else None,
                   retries=getattr(turn, "retries", 0) or 0, waited_s=getattr(turn, "waited_s", 0.0) or 0.0)
        self._meter.log.append(rec)
        self._meter.after(usage)
        return turn


# ---------------------------------------------------------------- reading the answer card

_SECTION = re.compile(r"^\*\*(Answer|Details|Caveats|Date range used|Badge):\*\*[ \t]*", re.M)
_CHECK_REF = re.compile(r"\s*\((?:check|checks) [\d, and]+\)", re.I)


_BULLET = re.compile(r"^\s*[-*•]\s+")
_PLACEHOLDER = re.compile(r"^(?:none|n/?a|[-–—]+)$", re.I)


def is_placeholder(line: str) -> bool:
    """A details or notes line that says nothing: empty, or only "None", "N/A" or a dash, with or without a
    bullet, bold, backticks or a final period. Real text that merely contains "none" is kept."""
    s = _BULLET.sub("", line or "").strip().strip("*_`").strip().rstrip(".").strip()
    return not s or bool(_PLACEHOLDER.match(s))


def parse_card(text: str) -> dict:
    """The answer card's parts: answer, details (lines), caveats (list), dates, badge (the raw line).
    Details and notes that are only a placeholder ("None", "N/A", "-") are left out, so they aren't shown."""
    parts = _SECTION.split(text or "")
    pre, sections = parts[0].strip(), {}
    for name, body in zip(parts[1::2], parts[2::2]):
        sections.setdefault(name, body.strip())
    caveats = []
    for line in sections.get("Caveats", "").splitlines():
        line = re.sub(r"^\s*[-*•]\s*", "", line).strip()
        if not is_placeholder(line):
            caveats.append(_CHECK_REF.sub("", line))
    return {"answer": sections.get("Answer") or pre,
            "details": [ln for ln in sections.get("Details", "").splitlines() if not is_placeholder(ln)],
            "caveats": caveats,
            "dates": sections.get("Date range used", ""),
            "badge_line": sections.get("Badge")}


def pick_badge(outcome: str, marker: str | None, badge_line: str | None) -> str:
    if outcome == "unresolved":
        return "warn"
    if outcome in ("declined", "failed"):
        return "no"
    if marker == "cant_answer":
        return "no"
    if marker == "need_detail":
        return "ask"
    line = badge_line or ""
    if "✅" in line or "Verified" in line:
        return "ok" if outcome in ("approved_first", "revised") else "warn"
    return "warn"                       # ⚠️, a 🚫/❓ line with no marker, or no badge line at all


# ---------------------------------------------------------------- chart or table

_NUM = re.compile(r"-?\d[\d,]*(?:\.\d+)?")
_MONTHS = ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
           "november", "december")


def _split_table(lines: list[str]) -> tuple[list[str], str]:
    """The first block of table lines, and the other lines joined as its caption (e.g. "Top 20 areas:")."""
    rows = [ln.strip() for ln in lines]
    start = next((i for i, r in enumerate(rows) if r.startswith("|")), None)
    if start is None:
        return [], ""
    end = start
    while end < len(rows) and rows[end].startswith("|"):
        end += 1
    caption = " ".join(r for r in rows[:start] + rows[end:]).strip()
    return rows[start:end], re.sub(r"^\*+|\*+$", "", caption).strip().rstrip(":").strip()


def _table(lines: list[str]) -> list[list[str]] | None:
    rows = [ln.strip() for ln in lines]
    if len(rows) < 3 or not all(r.startswith("|") for r in rows):
        return None
    cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
    if not all(set(c) <= set("-: ") for c in cells[1]):
        return None
    return [cells[0]] + cells[2:]


def _value(cell: str) -> tuple[float, int, str] | None:
    """A table cell that is one number, maybe with % or "days": (value, decimals, unit)."""
    m = re.fullmatch(r"\s*\**(-?\d[\d,]*(?:\.\d+)?)\s*(%|days?)?\**\s*", cell)
    if not m:
        return None
    num = m.group(1).replace(",", "")
    unit = {"%": "%", "day": "days", "days": "days"}.get(m.group(2) or "", "count")
    return float(num), len(num.split(".")[1]) if "." in num else 0, unit


def _query_numbers(sql_runs: list[dict]) -> list[float]:
    out = []
    for r in sql_runs:
        if r.get("ok"):
            for tok in _NUM.findall(r.get("result_text", "")):
                try:
                    out.append(float(tok.replace(",", "")))
                except ValueError:
                    pass
    return out


def _backed(value: float, decimals: int, numbers: list[float]) -> bool:
    return any(round(x, decimals) == value for x in numbers)


def _period(label: str) -> bool:
    low = label.lower()
    return bool(re.search(r"\b(19|20)\d\d\b", low)) or any(m in low for m in _MONTHS)


_NO_AREA = re.compile(r"\b(no|not|without)\b.*\b(area|neighbou?rhood|council|district|zip|assigned|listed|given|known)\b"
                      r"|\bunassigned\b|\bunknown\b|^\W*(none|null|blank|missing|n/?a)\W*$", re.I)


def _no_area(label: str) -> bool:
    """A row for requests with no area assigned, e.g. "(no neighborhood council)" or "Unknown"."""
    return bool(_NO_AREA.search(label.strip("* ")))


def chart_or_table(details: list[str], sql_runs: list[dict]) -> dict:
    """{"chart": …, "table": rows} only for a simple ranking or a two-period comparison whose every value appears
    in a query result (the table then goes under "Show your work"); otherwise {"table": rows} for a table,
    {"lines": …} for anything else, or {}. A row for requests with no area assigned is never a bar: its count
    goes in the chart's notes, and it stays in the table."""
    if not details:
        return {}
    table_lines, caption = _split_table(details)
    rows = _table(table_lines)
    if rows is None:
        return {"lines": [re.sub(r"^\s*[-*•]\s*", "", ln).strip() for ln in details]}
    head, body = rows[0], rows[1:]
    if len(head) == 2 and all(len(r) == 2 for r in body):
        vals = [_value(r[1]) for r in body]
        units = {v[2] for v in vals if v}
        if all(vals) and len(units) == 1:
            numbers = _query_numbers(sql_runs)
            xs = [v[0] for v in vals]
            monotonic = xs == sorted(xs) or xs == sorted(xs, reverse=True)
            if not all(_backed(v[0], v[1], numbers) for v in vals) or min(xs) < 0:
                return {"table": rows, "caption": caption}
            missing = [(r, v) for r, v in zip(body, vals) if _no_area(r[0])]       # shown in a note, never a bar
            body, vals = [r for r in body if not _no_area(r[0])], [v for r, v in zip(body, vals) if not _no_area(r[0])]
            xs = [v[0] for v in vals]
            monotonic = xs == sorted(xs) or xs == sorted(xs, reverse=True)
            ranking = 3 <= len(body) <= MAX_BARS and monotonic
            two_periods = len(body) == 2 and all(_period(r[0]) for r in body)
            two_counts = len(body) == 2 and units == {"count"}          # two plain counts: a bar chart too
            if (ranking or two_periods or two_counts) and xs and max(xs) > 0:
                older = None
                if two_periods:
                    years = [re.findall(r"\b(?:19|20)\d\d\b", r[0]) for r in body]
                    if all(years) and years[0] != years[1]:
                        older = 0 if min(years[0]) < min(years[1]) else 1
                bars = [{"name": r[0].strip("* "), "value": v[0], "text": r[1].strip("* "), "older": i == older}
                        for i, (r, v) in enumerate(zip(body, vals))]
                notes = [f"Not shown as a bar: {r[1].strip('* ')} requests with no area assigned." for r, _ in missing]
                title = caption or (f"{head[1]}, by {head[0].lower()}" if head[0] else head[1])
                return {"chart": {"title": title, "bars": bars, "notes": notes}, "table": rows}
    return {"table": rows, "caption": caption}


# ---------------------------------------------------------------- one question

def rename(text: str) -> str:
    """The app's name in text the resident reads (never in SQL): the notes still use the project's first name."""
    return (text or "").replace("CityLens LA", "AskLA311").replace("CityLens", "AskLA311")


def _rename_shown(shown: dict) -> dict:
    out = dict(shown)
    if "lines" in out:
        out["lines"] = [rename(x) for x in out["lines"]]
    if "table" in out:
        out["table"] = [[rename(c) for c in row] for row in out["table"]]
    if out.get("caption"):
        out["caption"] = rename(out["caption"])
    if "chart" in out:
        c = out["chart"]
        out["chart"] = dict(c, title=rename(c["title"]), notes=[rename(x) for x in c.get("notes", [])],
                            bars=[dict(b, name=rename(b["name"])) for b in c["bars"]])
    return out


MAX_EXCHANGES = 3          # earlier exchanges sent with a follow-up message
EARLIER_CHARS = 400        # each earlier message or answer is shortened to this; the new message never is
EARLIER_HEAD = "Earlier conversation (context only):"
FOLLOW_UP_NOTE = ("This new message may continue the earlier conversation or be a new question. If it accepts an "
                  "offer that needs a detail, such as a ZIP code, ask for that detail. The earlier answers are "
                  "context, not data: get every number from a new query.")
NEW_MESSAGE = "My new message:"


def _shorten(text: str, limit: int = EARLIER_CHARS) -> str:
    text = " ".join((text or "").replace("**", "").split())
    return text if len(text) <= limit else text[:limit - 1].rstrip() + "…"


def follow_up_message(exchanges: list[tuple[str, str]], new: str) -> str:
    """A message typed in a conversation that already has an answer: the last MAX_EXCHANGES exchanges (the
    resident's message and the answer sentence only), labeled as earlier conversation, then one instruction, then
    the new message, last and whole. The first message of a conversation is sent as it is, without this."""
    parts = [EARLIER_HEAD]
    for mine, answer in exchanges[-MAX_EXCHANGES:]:
        parts += [f"Me: {_shorten(mine)}", f"You: {_shorten(answer)}"]
    parts += [FOLLOW_UP_NOTE, f"{NEW_MESSAGE} {new.strip()}"]
    return "\n\n".join(parts)


def _review_text(state: dict) -> tuple[str, str | None]:
    outcome, reviews = state.get("outcome"), state.get("reviews") or []
    against = " against the query results" if any(x.get("ok") for rd in state.get("rounds") or []
                                                    for x in rd.get("sql_runs", [])) else ""
    if outcome == "clarifying":
        return CLARIFY_NOT_CHECKED, None
    if outcome == "approved_first":
        return f"The AI reviewer checked the answer{against} and approved it.", None
    if outcome == "revised":
        n = len(state.get("rounds") or []) - 1
        return (f"The AI reviewer checked the answer{against}. It was revised "
                f"{n} time{'s' if n != 1 else ''}, then approved."), None
    if outcome == "unresolved":
        issue = _CHECK_REF.sub("", reviewer._issue_summary(reviews[-1])).strip() if reviews else ""
        return ("The AI reviewer checked the answer and still found a problem after the last revision.",
                issue or "The reviewer gave no details.")
    if outcome == "declined":
        return "Stopped by the privacy check before any data was read.", None
    return "", None


def _result(kind: str, message: str, meter: Meter | None, started: float) -> dict:
    return {"kind": kind, "message": message, "cost": meter.cost if meter else None,
            "seconds": round(time.monotonic() - started, 1), "calls": list(meter.log) if meter else []}


def ask(question: str, on_progress: Callable[[str], None] | None = None, *, time_limit_s: float = TIME_LIMIT_S,
        analyst_llm: Any = None, reviewer_llm: Any = None, executor: Executor | None = None) -> dict:
    """Answer one question. Returns {"kind": "answer" | "too_long" | "off" | "busy" | "error", …}.
    Tests pass fake models and an executor; the app passes neither."""
    started = time.monotonic()
    question = (question or "").strip()    # MAX_CHARS limits what the resident types (the app); a follow-up
                                            # also carries the earlier conversation, so it's longer
    meter = Meter(time_limit_s, on_progress)
    own_ex = executor is None
    try:
        a = Metered(analyst_llm or llm_mod.make_llm(), "analyst", meter)
        r = Metered(reviewer_llm or llm_mod.make_llm(), "reviewer", meter)
        ex = executor or Executor()
    except (llm_mod.ConfigError, FileNotFoundError):
        return _result("off", TURNED_OFF, None, started)
    try:
        crew = reviewer.build_crew(executor=ex, analyst_llm=a, reviewer_llm=r, version=REVIEWER,
                                   clarify_without_review=True)
        state = reviewer.answer_with_review(question, crew=crew)
    except TookTooLong:
        return _result("too_long", TOO_LONG, meter, started)
    except llm_mod.RateLimited:
        return _result("busy", BUSY, meter, started)
    except (llm_mod.ConfigError, llm_mod.AuthError, llm_mod.RoutingError):
        return _result("error", BROKEN, meter, started)
    except Exception:                                   # noqa: BLE001 — never show an error dump
        return _result("too_long" if meter.timed_out else "error", TOO_LONG if meter.timed_out else FAILED,
                       meter, started)
    finally:
        if own_ex:
            try:
                ex.close()
            except Exception:                           # noqa: BLE001
                pass
    if meter.timed_out:                                 # a review that hit the limit inside the crew
        return _result("too_long", TOO_LONG, meter, started)

    outcome = state.get("outcome") or "failed"
    rounds = state.get("rounds") or []
    marker = rounds[-1].get("marker") if rounds else None
    card = parse_card(state.get("final_text") or baseline.COULDNT_FINISH)
    review, issue = _review_text(state)
    runs = [x for rd in rounds for x in rd.get("sql_runs", [])]
    sql, seen = [], set()
    for x in runs:
        if x.get("ok") and x["sql"].strip() not in seen:
            seen.add(x["sql"].strip())
            sql.append(x["sql"].strip())
    badge = pick_badge(outcome, marker, card["badge_line"])
    out = _result("answer", "", meter, started)
    caveats = [c for c in card["caveats"] if not c.startswith("Not fully verified:")]   # shown as open_issue
    shown = chart_or_table(card["details"], runs) if outcome not in ("declined", "failed") else {}
    out.update(question=question, badge=badge, answer=rename(card["answer"]), caveats=[rename(c) for c in caveats],
               dates=rename(card["dates"]), review=review, open_issue=rename(issue) if issue else None, sql=sql,
               outcome=outcome, shown=_rename_shown(shown))
    if outcome == "failed":
        out.update(kind="error", message=FAILED)
    return out
