"""The 'str' object has no attribute 'get' crash, and the rules for questions that can't be finished.

Fake model replies only (no network). The crash came from the Reviewer's verdict: the tool asks for lists
of objects, but a model can send a list of plain strings (or the list, or the whole input, as JSON text),
and the code called .get() on each entry."""
import json
import logging
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

from citylens import baseline, llm, reviewer, reviewer_v2
from citylens.executor import DEFAULT_DB, Executor
from tests.test_reviewer import CARD, FakeLLM, sql, text, verdict
from tests.test_reviewer_v2 import verdict2

pytestmark = pytest.mark.skipif(not DEFAULT_DB.exists(), reason="data/citylens.duckdb not built")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import run_reviewer as rr  # noqa: E402

MIXED = "SELECT count(*) FROM cases WHERE RequestType = 'Graffiti Removal' AND CreatedDate >= '2026-01-01' OR CD = 1"
GOOD_ISSUE = {"check": 2, "severity": "blocking", "problem": "Total is wrong.", "fix": "Use 42."}


@pytest.fixture(scope="module")
def ex():
    with Executor() as e:
        yield e


def crew_run(ex, analyst_turns, reviewer_turns, version="v2"):
    a, r = FakeLLM(analyst_turns), FakeLLM(reviewer_turns)
    crew = reviewer.build_crew(executor=ex, analyst_llm=a, reviewer_llm=r, version=version)
    return reviewer.answer_with_review("how many?", crew=crew), a, r


def with_input(turn, **changes):
    (block,), stop = turn
    block.input = dict(block.input, **changes)
    return turn


# ---------------------------------------------------------------- the reproduction

def test_reproduction_the_old_code_crashed_on_a_list_of_strings(ex):
    """What the code did before the fix: _apply_severity calls .get() on every issue."""
    rv = {"source": "reviewer", "verdict": "REVISE", "issues": ["The total is wrong"]}
    with pytest.raises(AttributeError, match="'str' object has no attribute 'get'"):
        reviewer_v2._apply_severity(rv)


@pytest.mark.parametrize("field,bad", [
    ("issues", ["The total is wrong"]),                                   # the crash
    ("caveat_checks", ["None of the caveats hold"]),
    ("number_sources", ["42 from query 1"]),
    ("flagged_numbers", [42]),
    ("issues", "not a list at all"),
])
def test_bad_verdict_is_asked_for_again_once_then_works(ex, field, bad):
    s, a, r = crew_run(ex, [text(CARD.format(n=42))],
                       [with_input(verdict2("REVISE"), **{field: bad}), verdict2("APPROVED")])
    assert s["outcome"] == "approved_first" and s["final_text"] == CARD.format(n=42) and not s["crashes"]
    reply = r.calls[1]["messages"][-1]["content"][0]
    assert reply["is_error"] and "BAD_VERDICT" in reply["content"] and f"`{field}`" in reply["content"]
    assert s["reviews"][0]["bad_verdicts"] == 1


def test_lists_and_whole_input_sent_as_json_text_are_read(ex):
    turn = with_input(verdict2("REVISE"), issues=json.dumps([GOOD_ISSUE]))
    s, a, r = crew_run(ex, [text(CARD.format(n=99)), text(CARD.format(n=42))], [turn, verdict2("APPROVED")])
    assert s["outcome"] == "revised" and s["reviews"][0]["issues"] == [GOOD_ISSUE]
    (block,), _ = whole = verdict2("APPROVED")
    block.input = json.dumps(block.input)
    s, a, r = crew_run(ex, [text(CARD.format(n=42))], [whole])
    assert s["outcome"] == "approved_first" and len(r.calls) == 1


def test_non_text_fields_are_turned_into_text(ex):
    turn = with_input(verdict2("REVISE"), issues=[dict(GOOD_ISSUE, problem=None, fix=42)], feedback=7)
    s, a, r = crew_run(ex, [text(CARD.format(n=99)), text(CARD.format(n=42))], [turn, verdict2("APPROVED")])
    assert s["outcome"] == "revised" and s["reviews"][0]["feedback"] == "7" and not s["crashes"]
    assert s["reviews"][0]["issues"][0]["problem"] == "" and s["reviews"][0]["issues"][0]["fix"] == "42"


def test_bad_verdict_twice_fails_politely_and_never_shows_the_draft(ex):
    bad = lambda: with_input(verdict2("APPROVED"), issues=["looks fine"])  # noqa: E731
    s, a, r = crew_run(ex, [text(CARD.format(n=42))], [bad(), bad()])
    assert len(r.calls) == 2 and s["reviews"][0]["verdict"] == "ERROR"
    assert s["outcome"] == "failed" and s["final_text"] == baseline.COULDNT_FINISH
    assert "Verified" not in s["final_text"] and "42 requests" not in s["final_text"]


def test_v1_reviewer_is_covered_too(ex):
    s, a, r = crew_run(ex, [text(CARD.format(n=42))],
                       [verdict("REVISE", issues=["plain text issue"]), verdict("APPROVED")], version="v1")
    assert s["outcome"] == "approved_first" and "BAD_VERDICT" in r.calls[1]["messages"][-1]["content"][0]["content"]


# ---------------------------------------------------------------- the safety net

class Exploding(FakeLLM):
    """Raises a data-shape error on the first `n` calls, then replays its turns."""
    def __init__(self, turns, n, exc=AttributeError("'str' object has no attribute 'get'")):
        super().__init__(turns)
        self.n, self.exc, self.raised = n, exc, 0

    def call(self, *a, **k):
        if self.raised < self.n:
            self.raised += 1
            raise self.exc
        return super().call(*a, **k)


def test_safety_net_retries_once_and_logs_the_full_error(ex, caplog):
    a, r = FakeLLM([text(CARD.format(n=42))] * 2), Exploding([verdict2("APPROVED")], n=1)
    crew = reviewer.build_crew(executor=ex, analyst_llm=a, reviewer_llm=r, version="v2")
    with caplog.at_level(logging.ERROR, logger="citylens"):
        s = reviewer.answer_with_review("q", crew=crew)
    assert s["outcome"] == "approved_first" and s["final_text"] == CARD.format(n=42)
    assert len(s["crashes"]) == 1 and s["crashes"][0]["error"].startswith("AttributeError")
    assert "Traceback" in s["crashes"][0]["traceback"] and "Traceback" in caplog.text


def test_safety_net_gives_up_after_one_retry(ex):
    a, r = FakeLLM([text(CARD.format(n=42))] * 5), Exploding([verdict2("APPROVED")] * 5, n=99)
    crew = reviewer.build_crew(executor=ex, analyst_llm=a, reviewer_llm=r, version="v2")
    s = reviewer.answer_with_review("q", crew=crew)
    assert r.raised == reviewer.QUESTION_ATTEMPTS == 2                    # one retry, no loop
    assert s["outcome"] == "failed" and s["final_text"] == baseline.COULDNT_FINISH and len(s["crashes"]) == 2


def test_provider_errors_are_not_swallowed(ex):
    a, r = FakeLLM([text(CARD.format(n=42))]), Exploding([], n=1, exc=llm.RateLimited("still limited"))
    crew = reviewer.build_crew(executor=ex, analyst_llm=a, reviewer_llm=r, version="v2")
    with pytest.raises(llm.RateLimited):
        reviewer.answer_with_review("q", crew=crew)


# ---------------------------------------------------------------- the query-check limit in the crew

def test_limit_with_no_success_and_privacy_last_declines_without_review(ex):
    k = baseline.MAX_GUARD_REJECTIONS
    turns = [sql(MIXED, "m1"), sql(MIXED, "m2"), sql("SELECT Address FROM cases LIMIT 3", "p1")]
    assert len(turns) == k
    s, a, r = crew_run(ex, turns, [])
    assert s["outcome"] == "declined" and s["final_text"] == baseline.PRIVACY_DECLINE and r.calls == []
    assert s["rounds"][0]["limit_reached"] == {"last_rejection": "PRIVACY_BLOCKED", "any_query_succeeded": False}


def test_limit_with_no_success_and_and_or_last_fails(ex):
    s, a, r = crew_run(ex, [sql(MIXED, f"m{i}") for i in range(baseline.MAX_GUARD_REJECTIONS)], [])
    assert s["outcome"] == "failed" and s["final_text"] == baseline.COULDNT_FINISH and r.calls == []


def test_limit_after_a_success_is_answered_and_reviewed_as_usual(ex):
    turns = ([sql("SELECT 42 AS n", "ok")] + [sql(MIXED, f"m{i}") for i in range(baseline.MAX_GUARD_REJECTIONS)]
             + [text(CARD.format(n=42))])
    s, a, r = crew_run(ex, turns, [verdict2("APPROVED")])
    assert s["outcome"] == "approved_first" and s["final_text"] == CARD.format(n=42) and len(r.calls) == 1
    assert s["rounds"][0]["limit_reached"]["any_query_succeeded"] is True


def test_success_in_an_earlier_draft_counts(ex):
    turns = ([sql("SELECT 42 AS n", "ok"), sql(MIXED, "m1"), sql(MIXED, "m2"), text(CARD.format(n=99))]
             + [sql(MIXED, "m3"), text(CARD.format(n=42))])
    s, a, r = crew_run(ex, turns, [verdict2("REVISE", issues=[GOOD_ISSUE]), verdict2("APPROVED")])
    assert s["outcome"] == "revised" and s["rounds"][1]["limit_reached"]["any_query_succeeded"] is True


# ---------------------------------------------------------------- run reports

META = {"day": "d", "started": "s", "updated": "u", "provider": "p", "analyst_model": "m", "reviewer_model": "m",
        "today": "t", "spot_checks": 2, "max_revisions": 2, "code_version": "c"}


def test_report_counts_failed_as_failed_and_shows_the_crash_log_and_limit(ex):
    a, r = FakeLLM([text(CARD.format(n=42))] * 5), Exploding([], n=99)
    s = reviewer.answer_with_review("q", crew=reviewer.build_crew(executor=ex, analyst_llm=a, reviewer_llm=r,
                                                                  version="v2"))
    q = {"n": 1, "question": "one", "section": "A"}
    md = rr.render_question(q, s)
    assert "❌ Failed" in md and "**Crash log:** 2 unexpected error(s)" in md and "Traceback" in md
    s2, _, _ = crew_run(ex, [sql(MIXED, f"m{i}") for i in range(baseline.MAX_GUARD_REJECTIONS)], [])
    md2 = rr.render_question({"n": 2, "question": "two", "section": "A"}, s2)
    assert "**Query-check limit reached** in draft 1" in md2 and "ended in code" in md2
    done = {"1": {"md": md, "outcome": "failed"}, "2": {"md": md2, "outcome": "failed"},
            "3": {"md": "## Q3.", "outcome": "approved_first"}}
    qs = [q, {"n": 2, "question": "two", "section": "A"}, {"n": 3, "question": "three", "section": "A"}]
    rep = rr.render_report(META, qs, done)
    assert "1 approved first time" in rep and "· 2 failed" in rep and "| 1 | one | ❌ Failed" in rep
    assert not rr.is_answered(done["1"]) and rr.is_done(done["1"])         # not answered, and not run again


def test_no_reviewer_report_shows_the_limit():
    import run_benchmark as rb
    s = {"final_text": baseline.COULDNT_FINISH, "sql_runs": [], "usage": {}, "ended_in_code": "failed",
         "limit_reached": {"last_rejection": "AMBIGUOUS_LOGIC", "any_query_succeeded": False}}
    md = rb.render_question({"n": 1, "question": "one", "section": "A"}, s)
    assert "**Query-check limit reached:** last rejection AMBIGUOUS_LOGIC" in md and "ended in code (failed)" in md
