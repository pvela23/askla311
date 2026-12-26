"""Run the BENCHMARK.md questions through the single-agent baseline and save a markdown report to score by hand.

Benchmark only: these answers are never reviewed (see citylens/baseline.py). The app must not use this path.

Usage:
    .venv/bin/python scripts/run_benchmark.py              # all 15 questions
    .venv/bin/python scripts/run_benchmark.py --only 1,6,9 # a subset
    .venv/bin/python scripts/run_benchmark.py --list       # print the parsed questions, no API calls
    .venv/bin/python scripts/run_benchmark.py --out benchmark/runs/baseline_2026-12-21.md --pause 30
                                                           # resumable run (see below)

Output: benchmark/runs/baseline_<YYYY-MM-DD>.md (a _2, _3 … suffix is added rather than overwriting).

Resumable runs (--out): questions already answered in that report are skipped, the report (plus a
<name>.json progress file beside it) is rewritten after every question, and if the provider is still
rate limited after every retry (e.g. the daily quota is used up) the run stops. Rerun the same
command later to continue. Questions that ended in an error are not counted as answered.
Each question calls the LLM set by LLM_PROVIDER / LLM_MODEL in .env (cost is estimated where prices are known).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

QUESTION_RE = re.compile(r'^### (\d+)\. "(.+)"\s*$', re.M)
SECTION_RE = re.compile(r"^## ([A-F])\. (.+)$", re.M)


def parse_questions(md: str) -> list[dict]:
    sections = [(m.start(), f"{m.group(1)}. {m.group(2)}") for m in SECTION_RE.finditer(md)]
    out = []
    for m in QUESTION_RE.finditer(md):
        sec = next((name for pos, name in reversed(sections) if pos < m.start()), "")
        out.append({"n": int(m.group(1)), "question": m.group(2), "section": sec})
    return out


def out_path(day: str) -> Path:
    d = ROOT / "benchmark" / "runs"
    d.mkdir(parents=True, exist_ok=True)
    p, k = d / f"baseline_{day}.md", 2
    while p.exists():
        p, k = d / f"baseline_{day}_{k}.md", k + 1
    return p


def git_rev() -> str:
    try:
        rev = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, check=True).stdout.strip()
        # Run reports themselves (benchmark/runs/) don't count as code changes.
        dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", ".", ":(exclude)benchmark/runs"],
                               capture_output=True, text=True).stdout.strip()
        return rev + (" (uncommitted changes)" if dirty else "")
    except Exception:
        return "unknown"


NOTES_FILES = ("data/quirks.md", "data/plain_words.md", "citylens/views.py")


def notes_version() -> str:
    """Which notes and views a run used: the last commit that changed them, whether they have uncommitted
    edits, and a fingerprint of the view definitions stored in the database."""
    import hashlib
    try:
        rev = subprocess.run(["git", "-C", str(ROOT), "log", "-1", "--format=%h", "--", *NOTES_FILES],
                             capture_output=True, text=True, check=True).stdout.strip() or "uncommitted"
        dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", *NOTES_FILES],
                               capture_output=True, text=True).stdout.strip()
    except Exception:
        rev, dirty = "unknown", ""
    try:
        from citylens.executor import Executor
        from citylens.views import live_definitions
        with Executor() as ex:
            live = live_definitions(ex)
        views = hashlib.sha256(json.dumps(live, sort_keys=True).encode()).hexdigest()[:8] if live else "none"
    except Exception:
        views = "unknown"
    return (f"`{rev}`" + (" (uncommitted changes)" if dirty else "")
            + f" · views in the database: `{views}`")


def fence(text: str, lang: str = "") -> str:
    ticks = "````" if "```" in text else "```"
    return f"{ticks}{lang}\n{text.rstrip()}\n{ticks}"


def preview(result_text: str, max_lines: int = 25) -> str:
    lines = result_text.splitlines()
    if len(lines) > max_lines:
        lines = lines[:max_lines] + [f"… ({len(lines) - max_lines} more lines)"]
    return "\n".join(lines)


def _rejected(runs: list[dict], error_type: str = "AMBIGUOUS_LOGIC") -> int:
    """Queries one of the executor's checks rejected: AMBIGUOUS_LOGIC (the AND/OR check) or PRIVACY_BLOCKED
    (the privacy check). Each is also listed below as ERROR <type>."""
    return sum(r.get("error_type") == error_type for r in runs)


def cost_text(cost, source) -> str:
    """Per-answer cost: actual when the provider reported it, else an estimate."""
    if cost is None:
        return "est. cost: n/a"
    return f"cost: ${cost:.4f} (reported by OpenRouter)" if source == "reported" else f"est. cost: ${cost:.3f}"


def total_cost_row(entries: list[dict]) -> str:
    """The report's total-cost row, from the answered questions' stored cost and cost source."""
    costs = [(e.get("cost_usd"), e.get("cost_source")) for e in entries]
    known = [c for c, _ in costs if c is not None]
    if not entries or not known:
        return "| Est. total cost | unknown (no price on file for this model) |"
    if all(src == "reported" for c, src in costs):
        return f"| Total cost (reported by OpenRouter) | ${sum(known):.4f} for {len(entries)} questions |"
    gap = len(entries) - len(known)
    return f"| Est. total cost | ${sum(known):.2f}" + (f" + unknown for {gap} question(s) with no price on file" if gap else "") + " |"


def render_question(q: dict, s: dict) -> str:
    from citylens.views import show_your_work
    u = s.get("usage", {})
    cost = s.get("cost_usd")
    served = sorted(set(s.get("served_by", [])))
    parts = [
        f"## Q{q['n']}. \"{q['question']}\"",
        f"*Section {q['section']}*",
        "",
        "**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  ",
        "**Scorer notes:** ",
        "",
        "### Answer",
        "",
        s.get("final_text") or "_(none)_",
        "",
        "### Show your work",
        "",
        f"- SQL calls: {len(s.get('sql_runs', []))} · rejected by the AND/OR check: {_rejected(s.get('sql_runs', []))} · "
        f"by the privacy check: {_rejected(s.get('sql_runs', []), 'PRIVACY_BLOCKED')} · "
        f"model turns: {s.get('model_turns', 0)} · "
        f"stop reason: `{s.get('stop_reason')}` · served by: {', '.join(served) or '—'}",
        f"- Latency: {s.get('latency_s', '?')} s · tokens in/out: {u.get('input_tokens', 0):,}/{u.get('output_tokens', 0):,} · "
        f"cache write/read: {u.get('cache_creation_input_tokens', 0):,}/{u.get('cache_read_input_tokens', 0):,} · "
        + cost_text(cost, s.get("cost_source")),
    ]
    lim = s.get("limit_reached")
    if lim:
        parts += [f"- **Query-check limit reached:** last rejection {lim.get('last_rejection')}; "
                  + ("a query had succeeded, so the model answered from those results only."
                     if lim.get("any_query_succeeded") else
                     f"no query had succeeded, so the question ended in code ({s.get('ended_in_code')}).")]
    if s.get("error"):
        parts += ["", f"**Run error:** `{s['error']}`"]
    for i, r in enumerate(s.get("sql_runs", []), 1):
        status = "ok" if r.get("ok") else f"ERROR {r.get('error_type')}"
        extra = f", {r.get('row_count', 0)} rows" + (" (truncated)" if r.get("truncated") else "") if r.get("ok") else ""
        parts += ["", f"<details><summary>SQL {i}: {r.get('purpose') or '(no purpose given)'} — {status}{extra}</summary>",
                  "", fence(r.get("sql", ""), "sql"), *show_your_work(r.get("sql", "")),
                  "", fence(preview(r.get("result_text", ""))), "", "</details>"]
    if s.get("thinking_summaries"):
        parts += ["", "<details><summary>Reasoning summary</summary>", "",
                  "\n\n".join(s["thinking_summaries"]), "", "</details>"]
    return "\n".join(parts)


def _rel(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def _write_atomic(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def is_answered(entry: dict) -> bool:
    return bool(entry) and not entry.get("error") and bool(entry.get("md"))


_SCORE_MARK = "(✅|⚠️|🚫|❌)"


def scored_reason(path: Path) -> str | None:
    """Why the report at path (or its .json progress file) counts as scored, or None if it doesn't.

    Scores are filled in by hand in the markdown, and re-rendering a report from its progress file
    would wipe them, so a scored report must never be resumed or overwritten."""
    if path.exists():
        md = path.read_text(encoding="utf-8")
        if re.search(rf"^\*\*Score:\*\*\s*{_SCORE_MARK}", md, re.M):
            return "it has per-question **Score:** lines filled in"
        if re.search(rf"^\*\*Totals:\*\*\s*{_SCORE_MARK}\s*\d", md, re.M):
            return "its **Totals:** line is filled in"
    progress = path.with_suffix(".json")
    if progress.exists():
        try:
            meta = json.loads(progress.read_text(encoding="utf-8")).get("meta") or {}
        except (json.JSONDecodeError, AttributeError):
            meta = {}
        if meta.get("scores") or meta.get("totals"):
            return f"{progress.name} holds scores"
    return None


def refuse_if_scored(path: Path) -> None:
    why = scored_reason(path)
    if why:
        sys.exit(f"Refusing to resume or overwrite {_rel(path)}: {why}. Scored reports are final; "
                 f"pick a new --out for a new run.")


def seed_from_report(md: str) -> dict[str, dict]:
    """Pick up already-answered questions from a report written before progress files existed."""
    out = {}
    for sec in re.split(r"\n\n---\n\n(?=## Q\d+\.)", md):
        m = re.search(r"^## Q(\d+)\. ", sec, re.M)
        if not m:
            continue
        sec = sec[m.start():].strip()
        answer = sec.split("### Answer", 1)[-1].split("### Show your work", 1)[0].strip()
        failed = "**Run error:**" in sec or not answer or answer == "_(none)_"
        cost = re.search(r"(est\. )?cost: \$([\d.]+)", sec)
        out[m.group(1)] = {"md": sec, "error": "unknown error (seeded from report)" if failed else None,
                           "cost_usd": float(cost.group(2)) if cost else None,
                           "cost_source": ("estimate" if cost.group(1) else "reported") if cost else None, "seeded": True}
    return out


def render_report(meta: dict, questions: list[dict], done: dict[str, dict]) -> str:
    answered = [q for q in questions if is_answered(done.get(str(q["n"]), {}))]
    served = sorted({m for q in answered for m in done[str(q["n"])].get("served_by") or []})
    rows = []
    for q in questions:
        e = done.get(str(q["n"]), {})
        score, note = (meta.get("scores") or {}).get(str(q["n"]), ("", ""))
        status = score if is_answered(e) else ("_error — will retry on resume_" if e else "_not run yet_")
        rows.append(f"| {q['n']} | {q['question']} | {status} |" + (f" {note} |" if note else " |"))
    head = [
        f"# Baseline run — {meta['day']}",
        "",
        "Single agent (no Planner, no Reviewer): one model + schema + `data/quirks.md` + `data/plain_words.md`, "
        "SQL through the guarded executor.",
        "",
        "| | |", "|---|---|",
        f"| Started | {meta['started']} |",
        f"| Last updated | {meta['updated']} |",
        f"| Prompt | {meta.get('prompt') or 'standard (schema + `data/quirks.md` + `data/plain_words.md`)'} |",
        f"| {meta['model_label']} | {meta['model_value']} |",
        f"| Served by (exact model) | {', '.join(f'`{m}`' for m in served) or '—'} |",
        f"| Code version | `{meta['code_version']}` |",
        *([f"| Notes and views ({', '.join(NOTES_FILES)}) | {meta['notes_version']} |"] if meta.get("notes_version") else []),
        "| Data snapshot | 2026-12-21 (`data/citylens.duckdb`) |",
        f"| Questions answered | {len(answered)} of {len(questions)} |",
        total_cost_row([done[str(q["n"])] for q in answered]),
        "",
        "## Scorecard" + ("" if meta.get("scores") else " (fill in)"),
        "",
        "| Q | Question | Score | Notes |", "|---|---|---|---|",
        *rows,
        "",
        f"**Totals:** {meta['totals']}" if meta.get("totals") else "**Totals:** ✅ __ · ⚠️ __ · 🚫 __ · ❌ __",
        "",
        "---",
        "",
    ]
    body = "\n\n---\n\n".join(done[str(q["n"])]["md"] for q in questions if done.get(str(q["n"]), {}).get("md"))
    return "\n".join(head) + body + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated question numbers, e.g. 1,6,9")
    ap.add_argument("--list", action="store_true", help="list parsed questions and exit (no API calls)")
    ap.add_argument("--out", help="report path; if it exists, answered questions are kept and skipped (resume)")
    ap.add_argument("--pause", type=float, default=0, help="seconds to wait between questions (default 0)")
    ap.add_argument("--no-guides", action="store_true",
                    help="variant: leave data/quirks.md and data/plain_words.md out of the prompt")
    ap.add_argument("--today", help="variant: add today's date (YYYY-MM-DD) to the prompt")
    args = ap.parse_args()

    all_questions = parse_questions((ROOT / "BENCHMARK.md").read_text(encoding="utf-8"))
    questions = all_questions
    if args.only:
        want = {int(x) for x in args.only.split(",")}
        questions = [q for q in questions if q["n"] in want]
    if args.list:
        for q in questions:
            print(f"Q{q['n']:>2} [{q['section']}] {q['question']}")
        return
    if not questions:
        sys.exit("no questions matched")

    day = dt.date.today().isoformat()
    path = (ROOT / args.out) if args.out else out_path(day)
    path = path.resolve()
    refuse_if_scored(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    progress = path.with_suffix(".json")
    if progress.exists():
        state = json.loads(progress.read_text(encoding="utf-8"))
    elif path.exists():
        state = {"meta": {}, "done": seed_from_report(path.read_text(encoding="utf-8"))}
    else:
        state = {"meta": {}, "done": {}}
    done: dict[str, dict] = state["done"]

    todo = [q for q in questions if not is_answered(done.get(str(q["n"]), {}))]
    skipped = [q["n"] for q in questions if q not in todo]
    if skipped:
        print(f"Already answered, skipping: {', '.join(f'Q{n}' for n in skipped)}")
    if not todo:
        print(f"Nothing to run: every selected question is answered in {_rel(path)}")
        return

    from citylens import baseline, llm

    variant = []
    if args.no_guides:
        variant.append("without `data/quirks.md` and `data/plain_words.md`")
    if args.today:
        dt.date.fromisoformat(args.today)                 # fail fast on a bad date
        variant.append(f"with today's date ({args.today})")
    variant_txt = "standard (schema + `data/quirks.md` + `data/plain_words.md`)" if not variant else \
        "standard, " + " and ".join(variant)
    meta = state["meta"]
    if meta.get("prompt") and meta["prompt"] != variant_txt:
        sys.exit(f"{_rel(path)} was started with a different prompt ({meta['prompt']}); use another --out")

    try:
        graph = baseline.build_graph(include_guides=not args.no_guides, today=args.today)
    except llm.ConfigError as e:
        sys.exit(str(e))

    meta["prompt"] = variant_txt
    meta.setdefault("day", day)
    meta.setdefault("started", dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
    if graph.llm.name == "anthropic":
        meta["model_label"], meta["model_value"] = (
            "Model / effort", f"`{graph.llm.model}` / `{baseline.EFFORT}` (server-side fallback on)")
    else:
        meta["model_label"], meta["model_value"] = "Provider / model", f"`{graph.llm.name}` / `{graph.llm.model}`"

    nv = notes_version()                        # a resumed run that changed notes shows both versions
    meta["notes_version"] = nv if meta.get("notes_version") in (None, nv) else f"{meta['notes_version']}, then {nv}"
    report_questions = sorted({q["n"]: q for q in all_questions if str(q["n"]) in done or q in questions}.values(),
                              key=lambda q: q["n"])

    def save() -> None:
        meta["code_version"] = git_rev()
        meta["updated"] = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
        _write_atomic(progress, json.dumps(state, ensure_ascii=False, indent=1))
        _write_atomic(path, render_report(meta, report_questions, done))

    stopped = None
    for i, q in enumerate(todo):
        if i and args.pause:
            print(f"   (pausing {args.pause:.0f}s)", flush=True)
            time.sleep(args.pause)
        print(f"Q{q['n']}: {q['question']} …", flush=True)
        try:
            s = baseline.answer(q["question"], graph=graph)
        except llm.AuthError as e:
            sys.exit(str(e))
        except (llm.RoutingError, llm.ConfigError) as e:   # wrong or unnamed company, bad settings: stop the run
            save()
            sys.exit(llm.redact(f"Stopped: {e}"))
        except llm.RateLimited as e:
            stopped = str(e)
            print(f"   → stopped: {e}", flush=True)
            break
        except Exception as e:                       # noqa: BLE001 — record and move on to the next question
            s = {"error": llm.redact(f"{type(e).__name__}: {e}")[:500]}
        done[str(q["n"])] = {"md": render_question(q, s), "error": s.get("error"), "cost_usd": s.get("cost_usd"),
                             "cost_source": s.get("cost_source"), "served_by": sorted(set(s.get("served_by", []))),
                             "saved_at": dt.datetime.now().isoformat(timespec="seconds")}
        save()
        print(f"   → {len(s.get('sql_runs', []))} SQL, {s.get('latency_s', '?')}s"
              + (f", ERROR {s['error']}" if s.get("error") else ", saved"), flush=True)

    save()
    left = [q["n"] for q in questions if not is_answered(done.get(str(q["n"]), {}))]
    print(f"\nSaved {_rel(path)}  ({len(questions) - len(left)} of {len(questions)} answered)")
    if left:
        print(f"Not answered yet: {', '.join(f'Q{n}' for n in left)}. "
              "Rerun the same command to continue" + (" once the quota resets." if stopped else "."))


if __name__ == "__main__":
    main()
