"""Run the BENCHMARK.md questions through the Analyst + Reviewer crew and save a markdown report.

Usage:
    .venv/bin/python scripts/run_reviewer.py --out benchmark/runs/reviewer_nvidia_2026-12-21.md --pause 10
    .venv/bin/python scripts/run_reviewer.py --only 6,7 --out …      # a subset
    .venv/bin/python scripts/run_reviewer.py --list                   # parsed questions, no API calls
    .venv/bin/python scripts/run_reviewer.py --reviewer v2 --out benchmark/runs/reviewer_v2_nvidia_2026-12-22.md

--reviewer picks the Reviewer: v1 (the original), v2 (code checks in citylens/review_checks.py, stricter
verdict) or v3 (v2 plus checks 8-11: fit, fair comparison, backed claims, required caveats). Without it, the
CITYLENS_REVIEWER setting in .env is used (default v3). A report keeps the version it was started with:
resuming it with another one is refused.

Resumable like run_benchmark.py: finished questions in --out are skipped (answered, declined in code, or
failed after the safety net's one retry; a failed question counts as failed, not answered), the report and a .json
progress file are rewritten after every question, and the run stops cleanly if the provider is still
rate limited after every retry. The Analyst uses the v2 prompt (dated, today = reviewer.TODAY).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from run_benchmark import (NOTES_FILES, _rel, _rejected, _write_atomic, cost_text, fence, total_cost_row, git_rev, notes_version,  # noqa: E402
                           parse_questions, preview, refuse_if_scored)

OUTCOME_TEXT = {"approved_first": "✅ Approved first time", "revised": "🔁 Approved after revision",
                "unresolved": "⚠️ Unresolved after the last revision",
                "declined": "🚫 Declined in code: the privacy check rejected the queries before any succeeded",
                "failed": "❌ Failed: couldn't finish (polite message shown, no answer)"}


def _sql_block(i: int, r: dict, label: str = "SQL") -> list[str]:
    from citylens.views import show_your_work
    status = "ok" if r.get("ok") else f"ERROR {r.get('error_type')}"
    extra = f", {r.get('row_count', 0)} rows" + (" (truncated)" if r.get("truncated") else "") if r.get("ok") and "row_count" in r else ""
    return ["", f"<details><summary>{label} {i}: {r.get('purpose') or '(no purpose given)'} — {status}{extra}</summary>",
            "", fence(r.get("sql", ""), "sql"), *show_your_work(r.get("sql", "")),
            "", fence(preview(r.get("result_text", ""))), "", "</details>"]


def _v2_log(rv: dict) -> list[str]:
    """Reviewer v2 extras for one review: overrides, code findings, number sources, caveat and number checks."""
    if "code_findings" not in rv:
        return []
    from citylens.review_checks import format_findings
    out = [f"- **Verdict changed in code:** {o}" for o in rv.get("overrides") or []]
    if rv.get("question_asks"):                          # Reviewer v3 only
        out += ["", f"**What the question asks (Reviewer, check 8):** {rv['question_asks'].strip()}"]
    if rv.get("minor_issues"):
        out += ["", "**Minor issues (logged, not sent to the Analyst):**"]
        out += [f"- *Check {i.get('check', '?')}:* {i.get('problem', '').strip()} — **Fix:** {i.get('fix', '').strip()}"
                for i in rv["minor_issues"]]
    if rv.get("number_sources"):
        out += ["", "**Where the headline numbers came from (Reviewer):**"]
        out += [f"- {n.get('number', '?')}: {n.get('source', '')}" for n in rv["number_sources"]]
    if rv.get("caveat_checks"):
        out += ["", "**Caveat checks:**"]
        out += [f"- {'✓' if c.get('holds') else '✗'} {c.get('caveat', '')} — {c.get('reason', '')}" for c in rv["caveat_checks"]]
    if rv.get("flagged_numbers"):
        out += ["", "**Flagged numbers (Reviewer's judgement):**"]
        out += [f"- {'supported' if f.get('supported') else 'NOT supported'}: {f.get('number', '?')} — {f.get('explanation', '')}"
                for f in rv["flagged_numbers"]]
    if rv.get("required_caveats"):                       # Reviewer v3 only
        out += ["", "**Required caveats (check 11):**"]
        out += [f"- {'✓' if c.get('present') else '✗ missing'} {c.get('rule', '')}"
                + ("" if c.get("present") or not c.get("sentence_to_add") else f" — add: {c['sentence_to_add']}")
                for c in rv["required_caveats"]]
    findings = format_findings(rv["code_findings"]).replace("## Code check findings", "").strip()
    out += ["", "<details><summary>Code check findings given to the Reviewer</summary>", "",
            findings.replace("### ", "##### "), "", "</details>"]
    return out


def render_question(q: dict, s: dict) -> str:
    from citylens.reviewer import answer_diff

    parts = [f"## Q{q['n']}. \"{q['question']}\"", f"*Section {q['section']}*", "",
             "**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  ",
             "**Scorer notes:** ", ""]
    if s.get("error"):
        return "\n".join(parts + [f"**Run error:** `{s['error']}`"])
    rounds, reviews = s.get("rounds", []), s.get("reviews", [])
    n_rev = len(rounds) - 1
    parts += [f"**Outcome:** {OUTCOME_TEXT.get(s.get('outcome'), s.get('outcome'))}"
              + (f" ({n_rev} revision round{'s' if n_rev != 1 else ''})" if n_rev else ""), "",
              "### Answer", "", s.get("final_text") or "_(none)_", "", "### Review log"]
    for i, rv in enumerate(reviews):
        k = rv.get("after_round", i)
        parts += ["", f"#### Review {i + 1} (of draft {k + 1}): **{rv.get('verdict')}**"
                  + (f" · {rv['source']}" if rv.get("source") and rv["source"] != "reviewer" else "")
                  + f" · spot-checks: {len(rv.get('spot_checks', []))} · {rv.get('latency_s', '?')} s"]
        if rv.get("feedback"):
            parts += ["", f"**Feedback:** {rv['feedback'].strip()}"]
        for iss in rv.get("issues") or []:
            parts += [f"- *Check {iss.get('check', '?')}:* {iss.get('problem', '').strip()} — **Fix:** {iss.get('fix', '').strip()}"]
        parts += _v2_log(rv)
        for j, sc in enumerate(rv.get("spot_checks", []), 1):
            parts += _sql_block(j, sc, "Spot-check")
        if k + 1 < len(rounds):                          # a revision followed this review
            nxt, prev = rounds[k + 1], rounds[k]
            parts += ["", f"#### Revision {k + 1}: what changed", "",
                      f"- New Analyst SQL in this round: {len(nxt['sql_runs'])} · {nxt.get('latency_s', '?')} s"]
            d = answer_diff(prev["answer"], nxt["answer"])
            parts += ["", "<details><summary>Answer diff</summary>", "",
                      fence(d or "(no change in the answer text)", "diff"), "", "</details>"]
    for rd in rounds:
        lim = rd.get("limit_reached")
        if lim:
            parts += ["", f"**Query-check limit reached** in draft {rd['round'] + 1}: last rejection "
                          f"{lim.get('last_rejection')}; "
                          + ("a query had succeeded, so the Analyst answered from those results only."
                             if lim.get("any_query_succeeded") else "no query had succeeded, so the question ended in code.")]
    if s.get("crashes"):
        parts += ["", f"**Crash log:** {len(s['crashes'])} unexpected error(s); the question was retried at most once."]
        for c in s["crashes"]:
            parts += ["", f"<details><summary>Attempt {c['attempt']}: {c['error']}</summary>", "",
                      fence(c["traceback"]), "", "</details>"]
    if s.get("outcome") == "unresolved":
        parts += ["", "_Not approved after the last revision: the latest answer is shown with a ⚠️ badge and a caveat "
                      "naming the unresolved issue._"]
    u = s.get("usage", {})
    n_sql = sum(len(rd["sql_runs"]) for rd in rounds)
    served = sorted({m for rd in rounds for m in rd.get("served_by", [])} | {m for rv in reviews for m in rv.get("served_by", [])})
    parts += ["", "### Show your work", "",
              f"- Analyst SQL calls: {n_sql} over {len(rounds)} draft(s) · rejected by the AND/OR check: "
              f"{_rejected([r for rd in rounds for r in rd['sql_runs']])} Analyst, "
              f"{_rejected([sc for rv in reviews for sc in rv.get('spot_checks', [])])} spot-check · "
              f"by the privacy check: {_rejected([r for rd in rounds for r in rd['sql_runs']], 'PRIVACY_BLOCKED')} Analyst, "
              f"{_rejected([sc for rv in reviews for sc in rv.get('spot_checks', [])], 'PRIVACY_BLOCKED')} spot-check · "
              f"reviews: {len(reviews)} · "
              f"spot-checks: {sum(len(rv.get('spot_checks', [])) for rv in reviews)} · served by: {', '.join(served) or '—'}",
              f"- Latency: {s.get('latency_s', '?')} s · tokens in/out: {u.get('input_tokens', 0):,}/{u.get('output_tokens', 0):,}"
              + (f" · {cost_text(u['cost_usd'], 'reported')}" if "cost_usd" in u else "")]
    for rd in rounds:
        for i, r in enumerate(rd["sql_runs"], 1):
            parts += _sql_block(i, r, f"Draft {rd['round'] + 1} SQL")
    return "\n".join(parts)


def is_done(e: dict) -> bool:
    """Finished, so not run again on resume: answered, declined in code, or failed after its one retry."""
    return bool(e) and not e.get("error") and bool(e.get("md"))


def is_answered(e: dict) -> bool:
    """Finished with an answer. A failed question doesn't count as answered."""
    return is_done(e) and e.get("outcome") != "failed"


def render_report(meta: dict, questions: list[dict], done: dict[str, dict]) -> str:
    answered = [q for q in questions if is_answered(done.get(str(q["n"]), {}))]
    finished = [q for q in questions if is_done(done.get(str(q["n"]), {}))]
    counts = {k: sum(1 for q in finished if done[str(q["n"])].get("outcome") == k)
              for k in ("approved_first", "revised", "unresolved", "declined", "failed")}
    served = sorted({m for q in answered for m in done[str(q["n"])].get("served_by") or []})
    rows = []
    for q in questions:
        e = done.get(str(q["n"]), {})
        status = OUTCOME_TEXT.get(e.get("outcome"), "") if is_done(e) else (
            "_error — will retry on resume_" if e else "_not run yet_")
        score, note = (meta.get("scores") or {}).get(str(q["n"]), ("", ""))
        rows.append(f"| {q['n']} | {q['question']} | {status} |" + (f" {score} |" if score else " |")
                    + (f" {note} |" if note else " |"))
    v2 = meta.get("reviewer_version") == "v2"
    v3 = meta.get("reviewer_version") == "v3"
    head = [
        f"# {'Reviewer v2 + date rule run' if v2 else 'Reviewer v3 run' if v3 else 'Reviewer run'} — {meta['day']}",
        "",
        "Analyst (v2 baseline: schema + `data/quirks.md` + `data/plain_words.md` + today's date) checked by a "
        f"Reviewer{' v2' if v2 else ' v3 (v2 plus checks 8-11: fit, fair comparison, backed claims, required caveats)' if v3 else ''} (up to {meta['spot_checks']} spot-check queries per review, up to "
        f"{meta['max_revisions']} revision rounds).",
        "",
        *(["**Two things changed since the v1 Reviewer run**, so a score change can't be put down to either alone:",
           "1. The Reviewer: code checks (unsupported numbers by value and scope, omitted related request types, "
           "date filter vs stated range, ranked tables that skip rows) feed it, it must name each headline number's "
           "source and judge each caveat, and an APPROVED that contradicts its own checks becomes REVISE.",
           "2. The Analyst's notes: `data/quirks.md` §11 now says to filter dates half-open "
           "(`>= start AND < next day`), never `<= 'YYYY-MM-DD'`.", ""] if v2 else []),
        f"**Review outcome:** {counts['approved_first']} approved first time · {counts['revised']} approved after "
        f"revision · {counts['unresolved']} left unresolved"
        + (f" · {counts['declined']} declined in code" if counts["declined"] else "")
        + (f" · {counts['failed']} failed" if counts["failed"] else "")
        + f" ({len(finished)} of {len(questions)} questions run)",
        "",
        "| | |", "|---|---|",
        f"| Started | {meta['started']} |",
        f"| Last updated | {meta['updated']} |",
        f"| Analyst | `{meta['provider']}` / `{meta['analyst_model']}`, prompt: standard + today's date ({meta['today']}) |",
        f"| Reviewer | `{meta['provider']}` / `{meta['reviewer_model']}` · {meta.get('reviewer_version', 'v1')} |",
        f"| Served by (exact model) | {', '.join(f'`{m}`' for m in served) or '—'} |",
        f"| Code version | `{meta['code_version']}` |",
        *([f"| Notes and views ({', '.join(NOTES_FILES)}) | {meta['notes_version']} |"] if meta.get("notes_version") else []),
        "| Data snapshot | 2026-12-21 (`data/citylens.duckdb`) |",
        total_cost_row([done[str(q["n"])] for q in answered]),
        "",
        "## Scorecard" + ("" if len(meta.get("scores") or {}) >= len(questions) else " (fill in)"),
        "",
        "| Q | Question | Review outcome | Score | Notes |", "|---|---|---|---|---|",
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
    ap.add_argument("--only", help="comma-separated question numbers")
    ap.add_argument("--list", action="store_true", help="list parsed questions and exit (no API calls)")
    ap.add_argument("--out", default="benchmark/runs/reviewer_nvidia_2026-12-21.md")
    ap.add_argument("--pause", type=float, default=10, help="seconds between questions (default 10)")
    ap.add_argument("--reviewer", choices=["v1", "v2", "v3"],
                    help="Reviewer version (default: CITYLENS_REVIEWER in .env, else v3)")
    args = ap.parse_args()

    all_q = parse_questions((ROOT / "BENCHMARK.md").read_text(encoding="utf-8"))
    questions = [q for q in all_q if not args.only or q["n"] in {int(x) for x in args.only.split(",")}]
    if args.list:
        for q in questions:
            print(f"Q{q['n']:>2} [{q['section']}] {q['question']}")
        return

    path = (ROOT / args.out).resolve()
    refuse_if_scored(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    progress = path.with_suffix(".json")
    state = json.loads(progress.read_text(encoding="utf-8")) if progress.exists() else {"meta": {}, "done": {}}
    done = state["done"]
    from citylens import llm, reviewer
    try:
        args.reviewer = args.reviewer or reviewer.reviewer_version()
    except llm.ConfigError as e:
        sys.exit(str(e))
    started_with = state["meta"].get("reviewer_version", "v1" if done else None)
    if started_with and started_with != args.reviewer:
        sys.exit(f"{_rel(path)} was run with Reviewer {started_with}; resume it with --reviewer {started_with} "
                 f"or pick a new --out.")
    todo = [q for q in questions if not is_done(done.get(str(q["n"]), {}))]
    if len(todo) < len(questions):
        print("Already finished, skipping: " + ", ".join(f"Q{q['n']}" for q in questions if q not in todo))
    if not todo:
        print(f"Nothing to run: every selected question is finished in {_rel(path)}")
        return

    try:
        crew = reviewer.build_crew(version=args.reviewer)
    except llm.ConfigError as e:
        sys.exit(str(e))

    meta = state["meta"]
    meta.setdefault("day", dt.date.today().isoformat())
    meta.setdefault("started", dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
    meta.update(reviewer_version=args.reviewer, provider=crew.analyst_llm.name, analyst_model=crew.analyst_llm.model,
                reviewer_model=crew.reviewer_llm.model, today=reviewer.TODAY,
                spot_checks=reviewer.SPOT_CHECKS, max_revisions=reviewer.MAX_REVISIONS)
    nv = notes_version()                        # a resumed run that changed notes shows both versions
    meta["notes_version"] = nv if meta.get("notes_version") in (None, nv) else f"{meta['notes_version']}, then {nv}"
    report_q = [q for q in all_q if str(q["n"]) in done or q in questions]

    def save() -> None:
        meta["code_version"] = git_rev()
        meta["updated"] = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
        _write_atomic(progress, json.dumps(state, ensure_ascii=False, indent=1, default=str))
        _write_atomic(path, render_report(meta, report_q, done))

    stopped = None
    for i, q in enumerate(todo):
        if i and args.pause:
            print(f"   (pausing {args.pause:.0f}s)", flush=True)
            time.sleep(args.pause)
        print(f"Q{q['n']}: {q['question']} …", flush=True)
        try:
            s = reviewer.answer_with_review(q["question"], crew=crew)
        except llm.AuthError as e:
            sys.exit(str(e))
        except (llm.RoutingError, llm.ConfigError) as e:   # wrong or unnamed company, bad settings: stop the run
            save()
            sys.exit(llm.redact(f"Stopped: {e}"))
        except llm.RateLimited as e:
            stopped = str(e)
            print(f"   → stopped: {e}", flush=True)
            break
        except Exception as e:                       # noqa: BLE001 — record and continue
            s = {"error": llm.redact(f"{type(e).__name__}: {e}")[:500]}
        served = sorted({m for rd in s.get("rounds", []) for m in rd.get("served_by", [])}
                        | {m for rv in s.get("reviews", []) for m in rv.get("served_by", [])})
        done[str(q["n"])] = {"md": render_question(q, s), "error": s.get("error"), "outcome": s.get("outcome"),
                             "verdicts": [rv.get("verdict") for rv in s.get("reviews", [])], "served_by": served,
                             "cost_usd": (s.get("usage") or {}).get("cost_usd"),
                             "cost_source": "reported" if "cost_usd" in (s.get("usage") or {}) else None,
                             "saved_at": dt.datetime.now().isoformat(timespec="seconds")}
        save()
        print(f"   → {s.get('outcome') or 'ERROR ' + str(s.get('error'))}"
              f" · reviews: {' → '.join(rv.get('verdict', '?') for rv in s.get('reviews', [])) or '—'}"
              f" · {s.get('latency_s', '?')}s", flush=True)

    save()
    left = [q["n"] for q in questions if not is_done(done.get(str(q["n"]), {}))]
    n_failed = sum(1 for q in questions if is_done(done.get(str(q["n"]), {})) and not is_answered(done[str(q["n"])]))
    print(f"\nSaved {_rel(path)}  ({len(questions) - len(left) - n_failed} of {len(questions)} answered"
          + (f", {n_failed} failed" if n_failed else "") + ")")
    if left:
        print(f"Not answered yet: {', '.join(f'Q{n}' for n in left)}. Rerun the same command to continue"
              + (" once the quota resets." if stopped else "."))


if __name__ == "__main__":
    main()
