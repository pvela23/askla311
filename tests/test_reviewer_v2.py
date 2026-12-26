"""Offline tests for Reviewer v2 in the crew: scripted fake models, real guarded executor."""
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

from citylens import reviewer, reviewer_v2
from citylens.executor import DEFAULT_DB, Executor
from tests.test_reviewer import CARD, FakeLLM, sql, text

pytestmark = pytest.mark.skipif(not DEFAULT_DB.exists(), reason="data/citylens.duckdb not built")
ROOT = Path(__file__).resolve().parent.parent


def verdict2(v, caveats=(), flagged=(), issues=(), feedback=""):
    return ([NS(type="tool_use", id="v1", name="submit_review",
                input={"verdict": v, "number_sources": [{"number": "42", "source": "Draft 1 SQL 1, row 1, n"}],
                       "caveat_checks": list(caveats), "flagged_numbers": list(flagged),
                       "issues": list(issues), "feedback": feedback})], "tool_use")


@pytest.fixture(scope="module")
def ex():
    with Executor() as e:
        yield e


def run(ex, analyst_turns, reviewer_turns, q="how many?"):
    a, r = FakeLLM(analyst_turns), FakeLLM(reviewer_turns)
    crew = reviewer.build_crew(executor=ex, analyst_llm=a, reviewer_llm=r, version="v2")
    return reviewer.answer_with_review(q, crew=crew), a, r, crew


def test_v1_still_selectable_and_unknown_version_refused(ex):
    crew = reviewer.build_crew(executor=ex, analyst_llm=FakeLLM([]), reviewer_llm=FakeLLM([]), version="v1")
    assert crew.reviewer_version == "v1"
    with pytest.raises(ValueError):
        reviewer.build_crew(executor=ex, analyst_llm=FakeLLM([]), reviewer_llm=FakeLLM([]), version="v9")


def test_v2_end_to_end_approved(ex):
    s, a, r, crew = run(ex, [sql("SELECT 42 AS n FROM cases LIMIT 1"), text(CARD.format(n=42))], [verdict2("APPROVED")])
    assert crew.reviewer_version == "v2"
    assert s["outcome"] == "approved_first" and s["final_text"] == CARD.format(n=42)
    rv = s["reviews"][0]
    assert rv["number_sources"][0]["number"] == "42" and rv["overrides"] == []
    assert set(rv["code_findings"]) == {"numbers", "omissions", "dates", "rankings"}
    review_in = r.calls[0]["messages"][0]["content"]
    assert "## Code check findings" in review_in and "### Date filters vs the stated date range" in review_in
    assert r.calls[0]["tools"] == ["run_sql", "submit_review"]
    # the v2 tool asks for sources, caveat checks and flagged numbers
    sub = next(t for t in [reviewer_v2.SUBMIT_REVIEW_V2_TOOL])
    assert {"number_sources", "caveat_checks", "flagged_numbers"} <= set(sub["input_schema"]["required"])


def test_unsupported_number_reaches_the_reviewer(ex):
    s, a, r, _ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=4217))], [verdict2("APPROVED")])
    review_in = r.calls[0]["messages"][0]["content"]
    assert "**4,217**" in review_in or "**4217**" in review_in


def test_approved_with_false_caveat_becomes_revise(ex):
    bad = {"caveat": "Newer requests had more time to close", "holds": False, "reason": "They had less time."}
    s, a, r, _ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=42)), text(CARD.format(n=42))],
                     [verdict2("APPROVED", caveats=[bad]), verdict2("APPROVED")])
    first = s["reviews"][0]
    assert first["verdict"] == "REVISE" and first["overrides"] and first["issues"][0]["check"] == 3
    assert "They had less time." in a.calls[2]["messages"][-1]["content"]          # feedback reached the Analyst
    assert s["outcome"] == "revised"


def test_flagged_number_no_longer_overrides_an_approval(ex):
    f = {"number": "10", "supported": False, "explanation": "Only area rows have 10; no citywide query."}
    s, a, r, _ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=42))], [verdict2("APPROVED", flagged=[f])])
    assert s["outcome"] == "approved_first" and s["reviews"][0]["overrides"] == []


MINOR = {"check": 2, "severity": "minor", "problem": "5.7% comes from the data notes but isn't attributed.",
         "fix": "Add 'per the data notes'."}
BLOCK = {"check": 2, "severity": "blocking", "problem": "The answer says 9% of rows lack a ZIP; the notes say 5.7%.",
         "fix": "Use 5.7% and say it's from the data notes."}


def test_only_minor_issues_approve_and_are_logged(ex):
    s, a, r, _ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=42))], [verdict2("REVISE", issues=[MINOR])])
    rv = s["reviews"][0]
    assert s["outcome"] == "approved_first" and len(a.calls) == 2           # the Analyst wasn't asked again
    assert rv["verdict"] == "APPROVED" and rv["issues"] == [] and rv["minor_issues"] == [MINOR]
    assert "all 1 issue(s) were minor" in rv["overrides"][0]


def test_wrong_notes_number_still_blocks(ex):
    s, a, r, _ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=42)), text(CARD.format(n=42))],
                     [verdict2("REVISE", issues=[BLOCK, MINOR]), verdict2("APPROVED")])
    first = s["reviews"][0]
    assert first["verdict"] == "REVISE" and first["issues"] == [BLOCK] and first["minor_issues"] == [MINOR]
    fb = a.calls[2]["messages"][-1]["content"]
    assert "notes say 5.7%" in fb and "isn't attributed" not in fb          # minor points aren't sent back
    assert s["outcome"] == "revised"


def test_issue_without_severity_counts_as_blocking(ex):
    plain = {"check": 2, "problem": "Says 99, query returned 42.", "fix": "Use 42."}
    s, *_ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=99)), text(CARD.format(n=42))],
                [verdict2("REVISE", issues=[plain]), verdict2("APPROVED")])
    assert s["reviews"][0]["verdict"] == "REVISE" and s["reviews"][0]["issues"] == [plain]


def test_false_caveat_overrides_even_when_its_issue_was_marked_minor(ex):
    bad = {"caveat": "Newer requests had more time to close", "holds": False, "reason": "They had less time."}
    s, *_ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=42)), text(CARD.format(n=42))],
                [verdict2("REVISE", caveats=[bad], issues=[dict(MINOR, check=3)]), verdict2("APPROVED")])
    rv = s["reviews"][0]
    assert rv["verdict"] == "REVISE" and rv["issues"][0]["severity"] == "blocking" and len(rv["overrides"]) == 2


def test_limits_unchanged(ex):
    s, a, r, _ = run(ex, [text(CARD.format(n=1))],
                     [sql("SELECT 1 AS a", "c1"), sql("SELECT 2 AS b", "c2"), sql("SELECT 3 AS c", "c3"),
                      verdict2("APPROVED")])
    assert len(s["reviews"][0]["spot_checks"]) == reviewer.SPOT_CHECKS == 2
    assert r.calls[2]["tools"] == ["submit_review"]
    assert reviewer.MAX_REVISIONS == 2


def test_prompts_hold_no_benchmark_content(ex):
    """Neither agent's prompt may contain benchmark questions, verified answers or scoring rules."""
    bench = (ROOT / "BENCHMARK.md").read_text(encoding="utf-8")
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    from run_benchmark import parse_questions
    questions = [q["question"] for q in parse_questions(bench)]
    assert len(questions) == 15, "couldn't parse BENCHMARK.md questions"
    s, a, r, _ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=42))], [verdict2("APPROVED")])
    for system in (a.calls[0]["system"], r.calls[0]["system"], reviewer_v2.REVIEWER_V2_INSTRUCTIONS):
        for q in questions:
            assert q not in system, f"benchmark question in a prompt: {q[:60]}"
        for marker in ("Verified answer", "✅ Correct", "Correctly declined", "Scoring", "BENCHMARK"):
            assert marker not in system, marker


def test_report_shows_v2_log_and_label(ex):
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    import run_reviewer as rr
    bad = {"caveat": "Newer requests had more time", "holds": False, "reason": "Less time."}
    s, *_ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=42)), text(CARD.format(n=42))],
                [verdict2("APPROVED", caveats=[bad]), verdict2("APPROVED")])
    md = rr.render_question({"n": 8, "question": "q", "section": "C"}, s)
    assert "**Verdict changed in code:** APPROVED changed to REVISE" in md and "✗ Newer requests had more time — Less time." in md
    assert "Code check findings given to the Reviewer" in md and "- 42: Draft 1 SQL 1, row 1, n" in md
    meta = {"day": "d", "started": "s", "updated": "u", "provider": "p", "analyst_model": "m", "reviewer_model": "m",
            "today": "t", "spot_checks": 2, "max_revisions": 2, "code_version": "c", "reviewer_version": "v2"}
    rep = rr.render_report(meta, [{"n": 8, "question": "q", "section": "C"}], {"8": {"md": md, "outcome": "revised"}})
    assert rep.startswith("# Reviewer v2 + date rule run — d") and "Two things changed" in rep and "· v2 |" in rep
    assert "**Totals:** ✅ __ · ⚠️ __ · 🚫 __ · ❌ __" in rep          # scores left blank


def test_report_logs_minor_issues(ex):
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    import run_reviewer as rr
    s, *_ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=42))], [verdict2("REVISE", issues=[MINOR])])
    md = rr.render_question({"n": 5, "question": "q", "section": "B"}, s)
    assert "**Minor issues (logged, not sent to the Analyst):**" in md and "isn't attributed" in md
    assert "#### Review 1 (of draft 1): **APPROVED**" in md
