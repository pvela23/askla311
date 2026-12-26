"""Offline tests for the Analyst + Reviewer crew: scripted fake models, real guarded executor."""
from types import SimpleNamespace as NS

import pytest

from citylens import baseline, llm, reviewer
from citylens.executor import DEFAULT_DB, Executor

pytestmark = pytest.mark.skipif(not DEFAULT_DB.exists(), reason="data/citylens.duckdb not built")

CARD = "**Answer:** {n} requests.\n\n**Caveats:**\n- None\n\n**Date range used:** 2025-03-28 to 2025-12-31\n**Badge:** ✅ Verified"


class FakeLLM:
    """Provider stand-in: replays scripted turns and records every call (system, messages, tool names)."""
    name, model = "fake", "fake-model"

    def __init__(self, turns):
        self.turns, self.calls = list(turns), []

    def user_message(self, text):
        return [{"role": "user", "content": text}]

    def tool_results(self, results):
        return [{"role": "user", "content": results}]

    def call(self, system, messages, tool, allow_tools):
        tools = tool if isinstance(tool, list) else [tool]
        self.calls.append({"system": system, "messages": list(messages), "tools": [t["name"] for t in tools],
                           "allow_tools": allow_tools})
        content, stop = self.turns.pop(0)
        return llm.Turn(content=content, stop_reason=stop, model=self.model,
                        usage={"input_tokens": 10, "output_tokens": 5}, messages=[{"role": "assistant", "content": content}])


def text(t):
    return ([NS(type="text", text=t)], "end_turn")


def sql(q, id_="s1"):
    return ([NS(type="tool_use", id=id_, name="run_sql", input={"sql": q, "purpose": "check"})], "tool_use")


def verdict(v, issues=(), feedback=""):
    return ([NS(type="tool_use", id="v1", name="submit_review",
                input={"verdict": v, "issues": list(issues), "feedback": feedback})], "tool_use")


ISSUE = {"check": 2, "problem": "Answer says 99 but the query returned 42.", "fix": "Use 42."}


@pytest.fixture(scope="module")
def ex():
    with Executor() as e:
        yield e


def run(ex, analyst_turns, reviewer_turns, q="how many?"):
    a, r = FakeLLM(analyst_turns), FakeLLM(reviewer_turns)
    s = reviewer.answer_with_review(q, crew=reviewer.build_crew(executor=ex, analyst_llm=a, reviewer_llm=r,
                                                                    version="v1"))
    return s, a, r


def test_approved_first_time(ex):
    s, a, r = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=42))], [verdict("APPROVED")])
    assert s["outcome"] == "approved_first" and s["final_text"] == CARD.format(n=42)
    assert len(s["reviews"]) == 1 and len(s["rounds"]) == 1
    # Analyst runs on the dated v2 prompt with the guides; Reviewer sees SQL, result, draft and the guides
    assert "Today's date is 2026-12-21." in a.calls[0]["system"] and "# data/quirks.md" in a.calls[0]["system"]
    review_in = r.calls[0]["messages"][0]["content"]
    assert "SELECT 42 AS n" in review_in and "42" in review_in and "## Draft answer" in review_in
    assert "# data/quirks.md" in r.calls[0]["system"] and "# data/plain_words.md" in r.calls[0]["system"]
    assert r.calls[0]["tools"] == ["run_sql", "submit_review"]


def test_revise_then_approve(ex):
    s, a, r = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=99)), text(CARD.format(n=42))],
                  [verdict("REVISE", [ISSUE], "Number mismatch."), verdict("APPROVED")])
    assert s["outcome"] == "revised" and s["final_text"] == CARD.format(n=42)
    assert [rv["verdict"] for rv in s["reviews"]] == ["REVISE", "APPROVED"]
    # the feedback reaches the Analyst as a new turn in its own conversation, after its earlier answer
    fb = a.calls[2]["messages"][-1]["content"]
    assert "Answer says 99 but the query returned 42." in fb and "Fix: Use 42." in fb
    assert any(m.get("content") == "how many?" for m in a.calls[2]["messages"] if isinstance(m, dict))
    # the second review sees the revised draft and the round-0 SQL
    assert CARD.format(n=42) in r.calls[1]["messages"][0]["content"] and "SELECT 42" in r.calls[1]["messages"][0]["content"]


def test_unresolved_after_two_revisions(ex):
    bad = verdict("REVISE", [ISSUE], "Still wrong.")
    s, a, r = run(ex, [text(CARD.format(n=99))] * 3, [bad, bad, bad])
    assert s["outcome"] == "unresolved" and len(s["reviews"]) == 3 and len(s["rounds"]) == 3
    assert "**Badge:** ⚠️ Answered with caveats" in s["final_text"] and "✅ Verified" not in s["final_text"]
    assert "Not fully verified" in s["final_text"] and "query returned 42" in s["final_text"]
    assert s["final_text"].index("Not fully verified") < s["final_text"].index("**Date range used:**")


def test_spot_check_budget(ex):
    s, a, r = run(ex, [text(CARD.format(n=1))],
                  [sql("SELECT 1 AS a", "c1"), sql("SELECT 2 AS b", "c2"), sql("SELECT 3 AS c", "c3"),
                   verdict("APPROVED")])
    rv = s["reviews"][0]
    assert [c["sql"] for c in rv["spot_checks"]] == ["SELECT 1 AS a", "SELECT 2 AS b"]
    assert r.calls[2]["tools"] == ["submit_review"]                  # run_sql no longer offered
    assert "BUDGET" in r.calls[3]["messages"][-1]["content"][0]["content"]
    assert s["outcome"] == "approved_first"


def test_spot_checks_are_guarded(ex):
    s, a, r = run(ex, [text(CARD.format(n=1))], [sql("DELETE FROM cases"), verdict("APPROVED")])
    sc = s["reviews"][0]["spot_checks"][0]
    assert not sc["ok"] and sc["error_type"] == "NOT_SELECT"


def test_empty_answer_caught_in_code(ex):
    s, a, r = run(ex, [text(""), text(CARD.format(n=5))], [verdict("APPROVED")])
    first = s["reviews"][0]
    assert first["verdict"] == "REVISE" and first["source"] == "code check 1" and first["issues"][0]["check"] == 1
    assert len(r.calls) == 1                                          # only the second draft reached the Reviewer
    assert s["outcome"] == "revised" and s["final_text"] == CARD.format(n=5)


def test_text_verdict_after_nudge(ex):
    s, a, r = run(ex, [text(CARD.format(n=1))], [text("Looks fine."), text("APPROVED")])
    assert s["reviews"][0]["verdict"] == "APPROVED" and "submit_review" in r.calls[1]["messages"][-1]["content"]


def test_missing_verdict_fails_politely_and_hides_the_draft(ex):
    s, a, r = run(ex, [text(CARD.format(n=1))], [text("hmm")] * reviewer.MAX_REVIEW_TURNS)
    assert s["reviews"][0]["verdict"] == "ERROR" and s["outcome"] == "failed"
    assert s["final_text"] == baseline.COULDNT_FINISH and "Verified" not in s["final_text"]
    assert "1 requests" not in s["final_text"]                       # the unreviewed draft isn't shown


def test_mark_unresolved_without_card():
    out = reviewer.mark_unresolved("Just some text.", "date range missing")
    assert out.endswith("**Badge:** ⚠️ Answered with caveats") and "date range missing" in out


def test_langchain_tool_list_strips_nested_schema_keys():
    spec = llm.LangChainLLM._tool_spec(reviewer.SUBMIT_REVIEW_TOOL)
    assert "additionalProperties" not in str(spec["parameters"])
    assert spec["parameters"]["properties"]["verdict"]["enum"] == ["APPROVED", "REVISE"]


def test_report_review_log_and_header(ex):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
    import run_reviewer as rr

    s, a, r = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=99)), text(CARD.format(n=42))],
                  [sql("SELECT 42 AS check_n", "c1"), verdict("REVISE", [ISSUE], "Number mismatch."), verdict("APPROVED")])
    q = {"n": 2, "question": "how many?", "section": "A. x"}
    md = rr.render_question(q, s)
    assert "**Outcome:** 🔁 Approved after revision (1 revision round)" in md
    assert "#### Review 1 (of draft 1): **REVISE**" in md and "#### Review 2 (of draft 2): **APPROVED**" in md
    assert "**Feedback:** Number mismatch." in md and "*Check 2:* Answer says 99" in md
    assert "Spot-check 1: check" in md and "SELECT 42 AS check_n" in md
    assert "#### Revision 1: what changed" in md and "-**Answer:** 99 requests." in md and "+**Answer:** 42 requests." in md
    assert md.index("### Answer") < md.index("### Review log") < md.index("### Show your work")

    meta = {"day": "2026-12-21", "started": "s", "updated": "u", "provider": "fake", "analyst_model": "m",
            "reviewer_model": "m", "today": "2026-12-21", "spot_checks": 2, "max_revisions": 2, "code_version": "abc"}
    qs = [q, {"n": 3, "question": "three", "section": "A. x"}, {"n": 4, "question": "four", "section": "A. x"}]
    done = {"2": {"md": md, "outcome": "revised"}, "3": {"md": "## Q3.", "outcome": "approved_first"},
            "4": {"md": "## Q4.", "outcome": "unresolved"}}
    rep = rr.render_report(meta, qs, done)
    assert ("**Review outcome:** 1 approved first time · 1 approved after revision · 1 left unresolved "
            "(3 of 3 questions run)") in rep


def test_report_keeps_scores():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
    import run_reviewer as rr
    meta = {"day": "d", "started": "s", "updated": "u", "provider": "p", "analyst_model": "m", "reviewer_model": "m",
            "today": "t", "spot_checks": 2, "max_revisions": 2, "code_version": "c", "scores": {"7": ["⚠️", "Note."]}}
    qs = [{"n": 7, "question": "seven", "section": "C"}, {"n": 8, "question": "eight", "section": "C"}]
    rep = rr.render_report(meta, qs, {"7": {"md": "## Q7.", "outcome": "approved_first"}})
    assert "| 7 | seven | ✅ Approved first time | ⚠️ | Note. |" in rep and "| 8 | eight | _not run yet_ | | |" in rep
    assert "## Scorecard (fill in)" in rep                     # only partly scored


MIXED = "SELECT count(*) AS n FROM cases WHERE CD = 1 AND CD = 2 OR CD = 3"


def test_guard_rejection_limit_covers_the_whole_question_and_is_reported(ex):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
    import run_reviewer as rr

    # draft 1: two rejections, then a good query; draft 2: one more rejection reaches the limit of 3
    s, a, r = run(ex, [sql(MIXED, "m1"), sql(MIXED, "m2"), sql("SELECT 42 AS n"), text(CARD.format(n=99)),
                       sql(MIXED, "m3"), text(CARD.format(n=42))],
                  [verdict("REVISE", [ISSUE], "Number mismatch."), verdict("APPROVED")])
    assert [rd["sql_runs"][i]["error_type"] for rd, i in ((s["rounds"][0], 0), (s["rounds"][0], 1), (s["rounds"][1], 0))] \
        == ["AMBIGUOUS_LOGIC"] * 3
    assert a.calls[-1]["allow_tools"] is False                         # third rejection: no more queries
    assert a.calls[3]["allow_tools"] is True                           # rejections didn't use up the budget
    md = rr.render_question({"n": 8, "question": "q", "section": "C. x"}, s)
    assert "rejected by the AND/OR check: 3 Analyst, 0 spot-check" in md
    assert md.count("ERROR AMBIGUOUS_LOGIC") == 3
