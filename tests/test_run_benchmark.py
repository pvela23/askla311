"""Offline tests for the resumable benchmark report (no API calls)."""
import re
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import run_benchmark as rb  # noqa: E402

QS = [{"n": 1, "question": "one", "section": "A. x"}, {"n": 2, "question": "two", "section": "A. x"},
      {"n": 3, "question": "three", "section": "B. y"}]
META = {"day": "2026-12-21", "started": "s", "updated": "u", "model_label": "Provider / model",
        "model_value": "`gemini` / `m`", "code_version": "abc"}


def section(n, answer="**Answer:** 5.", err=None):
    return rb.render_question(QS[n - 1], {"final_text": answer, "error": err, "sql_runs": [], "usage": {}})


def test_seed_round_trip():
    done = {"1": {"md": section(1), "error": None, "cost_usd": 0.01},
            "2": {"md": section(2, answer=None, err="boom"), "error": "boom", "cost_usd": None}}
    seeded = rb.seed_from_report(rb.render_report(META, QS, done))
    assert set(seeded) == {"1", "2"}
    assert rb.is_answered(seeded["1"]) and not rb.is_answered(seeded["2"])
    assert seeded["1"]["md"] == section(1).strip()


def test_report_marks_pending_and_errors():
    done = {"1": {"md": section(1), "error": None, "cost_usd": None},
            "2": {"md": section(2, err="x"), "error": "x", "cost_usd": None}}
    md = rb.render_report(META, QS, done)
    assert "| Questions answered | 1 of 3 |" in md
    assert "| 2 | two | _error — will retry on resume_ | |" in md
    assert "| 3 | three | _not run yet_ | |" in md
    assert "| Est. total cost | unknown (no price on file for this model) |" in md


def test_cost_partly_priced():
    done = {"1": {"md": section(1), "error": None, "cost_usd": 0.25},
            "2": {"md": section(2), "error": None, "cost_usd": None}}
    md = rb.render_report(META, QS, done)
    assert "| Est. total cost | $0.25 + unknown for 1 question(s) with no price on file |" in md


def test_scores_survive_rerender():
    meta = dict(META, scores={"1": ["✅", "Exact match."]}, totals="✅ 1 · ⚠️ 0 · 🚫 0 · ❌ 0")
    md = rb.render_report(meta, QS, {"1": {"md": section(1), "error": None, "cost_usd": None}})
    assert "| 1 | one | ✅ | Exact match. |" in md and "**Totals:** ✅ 1 · ⚠️ 0 · 🚫 0 · ❌ 0" in md
    assert "## Scorecard\n" in md and "(fill in)" not in md


# ---------------------------------------------------------------- scored reports are never resumed or overwritten

def _scored_report(tmp_path, body):
    p = tmp_path / "run.md"
    p.write_text(body, encoding="utf-8")
    return p


def test_scored_reason_reads_score_lines_totals_and_json(tmp_path):
    import run_benchmark as rb
    blank = "**Score:** ____  (✅ Correct · ⚠️ Correct with caveat)\n**Totals:** ✅ __ · ⚠️ __ · 🚫 __ · ❌ __\n"
    assert rb.scored_reason(_scored_report(tmp_path, blank)) is None
    assert "Score:" in rb.scored_reason(_scored_report(tmp_path, blank + "**Score:** ⚠️  \n"))
    assert "Totals" in rb.scored_reason(_scored_report(tmp_path, "**Totals:** ✅ 7 · ⚠️ 4 · 🚫 3 · ❌ 1\n"))
    p = _scored_report(tmp_path, blank)
    p.with_suffix(".json").write_text('{"meta": {"scores": {"7": ["⚠️", "x"]}}, "done": {}}', encoding="utf-8")
    assert "holds scores" in rb.scored_reason(p)
    assert rb.scored_reason(tmp_path / "new.md") is None              # a new report is fine


@pytest.mark.parametrize("runner", ["run_benchmark", "run_reviewer"])
def test_runners_refuse_a_scored_report_before_any_api_call(tmp_path, monkeypatch, runner):
    import importlib
    mod = importlib.import_module(runner)
    body = "# run\n\n**Totals:** ✅ 9 · ⚠️ 3 · 🚫 3 · ❌ 0\n\n## Q1. \"x\"\n**Score:** ✅  \n"
    p = _scored_report(tmp_path, body)
    monkeypatch.setattr(sys, "argv", [runner, "--out", str(p), "--pause", "0"])
    with pytest.raises(SystemExit) as e:
        mod.main()
    assert "Refusing to resume or overwrite" in str(e.value)
    assert p.read_text(encoding="utf-8") == body                       # untouched
    assert not p.with_suffix(".json").exists()


# ---------------------------------------------------------------- views in "Show your work" and the notes version

def test_report_shows_views_used_and_notes_version():
    s = {"final_text": "**Answer:** 6.2 days.", "usage": {},
         "sql_runs": [{"sql": "SELECT median(wait_days) FROM wait_cases", "ok": True, "purpose": "wait",
                       "row_count": 1, "result_text": "1 row(s) returned in 0.01s\nm\n6.2"},
                      {"sql": "SELECT count(*) FROM cases", "ok": True, "purpose": "all", "row_count": 1,
                       "result_text": "1 row(s) returned in 0.01s\nn\n5"}]}
    md = rb.render_question(QS[0], s)
    assert md.count("Views used (the full rule each one applies):") == 1     # only the query that used one
    assert "CREATE VIEW wait_cases AS" in md and "CREATE VIEW resident_cases AS" in md
    rep = rb.render_report(dict(META, notes_version="`abc1234` · views in the database: `1a2b3c4d`"), QS[:1],
                           {"1": {"md": md}})
    assert "| Notes and views (data/quirks.md, data/plain_words.md, citylens/views.py) | `abc1234`" in rep
    assert "Notes and views" not in rb.render_report(META, QS[:1], {"1": {"md": md}})   # older reports unchanged


def _notes_history() -> bool:
    """True when git can name the last commit that changed the notes files (not so in a copy with no history)."""
    try:
        r = subprocess.run(["git", "-C", str(rb.ROOT), "log", "-1", "--format=%h", "--", *rb.NOTES_FILES],
                           capture_output=True, text=True)
    except OSError:
        return False
    return r.returncode == 0 and bool(r.stdout.strip())


def test_notes_version_names_a_commit_and_the_live_views():
    from citylens.executor import DEFAULT_DB
    if not DEFAULT_DB.is_file():
        pytest.skip("data/citylens.duckdb not built")
    if not _notes_history():
        pytest.skip("no git history for the notes files")
    v = rb.notes_version()
    assert re.match(r"`[0-9a-f]{7,}`( \(uncommitted changes\))? · views in the database: `[0-9a-f]{8}`$", v), v


def test_report_counts_and_or_rejections():
    s = {"final_text": "**Answer:** 5.", "usage": {},
         "sql_runs": [{"sql": "SELECT 1 WHERE 1=1 AND 2=2 OR 3=3", "ok": False, "purpose": "mixed",
                       "error_type": "AMBIGUOUS_LOGIC", "result_text": "ERROR [AMBIGUOUS_LOGIC]: add parentheses"},
                      {"sql": "SELECT 1", "ok": True, "purpose": "ok", "row_count": 1, "result_text": "1"}]}
    md = rb.render_question(QS[0], s)
    assert "SQL calls: 2 · rejected by the AND/OR check: 1 ·" in md
    assert "SQL 1: mixed — ERROR AMBIGUOUS_LOGIC" in md
