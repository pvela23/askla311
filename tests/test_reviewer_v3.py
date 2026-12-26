"""Offline tests for Reviewer v3 (v2 plus checks 8-11) and the CITYLENS_REVIEWER setting. No model calls."""
import hashlib
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

from citylens import llm, reviewer, reviewer_v2, reviewer_v3 as v3
from citylens.executor import DEFAULT_DB, Executor
from tests.test_reviewer import CARD, FakeLLM, sql, text

pytestmark = pytest.mark.skipif(not DEFAULT_DB.exists(), reason="data/citylens.duckdb not built")
ROOT = Path(__file__).resolve().parent.parent
V2_SHA256 = "59cdcbfc9961f85c2adf3da50a5508f9dd666ea70f1b032744c047257e03a126"   # reviewer_v2.py when v3 was added

OPENING = "**Answer:** 42 requests."
FIT = {"check": 8, "severity": "minor", "problem": "The opening gives the request count; the question asks for the median wait.",
       "fix": f"Replace '{OPENING}' with 'The median wait was 3.2 days.'"}
TOP10 = {"check": 10, "severity": "blocking", "problem": "'Waits are long across LA' rests on a top 10 list only.",
         "fix": "Replace 'Waits are long across LA.' with 'Among the 10 slowest areas, waits are long.'"}
STYLE = {"check": 12, "severity": "blocking", "problem": "The table would read better sorted.", "fix": "Sort the table."}
MINOR7 = {"check": 7, "severity": "minor", "problem": "A ranking note could be clearer.", "fix": "Reword it."}


def verdict3(v, issues=(), required=(), caveats=(), asks="How many requests were made?", feedback=""):
    return ([NS(type="tool_use", id="v1", name="submit_review",
                input={"verdict": v, "question_asks": asks,
                       "number_sources": [{"number": "42", "source": "Draft 1 SQL 1, row 1, n"}],
                       "caveat_checks": list(caveats), "flagged_numbers": [], "issues": list(issues),
                       "feedback": feedback, "required_caveats": list(required)})], "tool_use")


@pytest.fixture(scope="module")
def ex():
    with Executor() as e:
        yield e


def run(ex, analyst_turns, reviewer_turns, q="how many?"):
    a, r = FakeLLM(analyst_turns), FakeLLM(reviewer_turns)
    crew = reviewer.build_crew(executor=ex, analyst_llm=a, reviewer_llm=r, version="v3")
    return reviewer.answer_with_review(q, crew=crew), a, r, crew


# --- the one setting -------------------------------------------------------------------------------------

def test_default_is_v3_when_unset(ex, monkeypatch):
    monkeypatch.delenv("CITYLENS_REVIEWER", raising=False)
    assert reviewer.DEFAULT_REVIEWER == "v3" and reviewer.reviewer_version() == "v3"
    crew = reviewer.build_crew(executor=ex, analyst_llm=FakeLLM([]), reviewer_llm=FakeLLM([]))
    assert crew.reviewer_version == "v3"


@pytest.mark.parametrize("value, expected", [("v3", "v3"), (" V3 ", "v3"), ("v1", "v1"), ("v2", "v2"), ("", "v3")])
def test_setting_picks_the_version(ex, monkeypatch, value, expected):
    monkeypatch.setenv("CITYLENS_REVIEWER", value)
    assert reviewer.reviewer_version() == expected
    crew = reviewer.build_crew(executor=ex, analyst_llm=FakeLLM([]), reviewer_llm=FakeLLM([]))
    assert crew.reviewer_version == expected


def test_explicit_version_beats_the_setting(ex, monkeypatch):
    monkeypatch.setenv("CITYLENS_REVIEWER", "v2")
    crew = reviewer.build_crew(executor=ex, analyst_llm=FakeLLM([]), reviewer_llm=FakeLLM([]), version="v3")
    assert crew.reviewer_version == "v3"


def test_unknown_setting_is_a_config_error(monkeypatch):
    monkeypatch.setenv("CITYLENS_REVIEWER", "v4")
    with pytest.raises(llm.ConfigError, match="CITYLENS_REVIEWER"):
        reviewer.reviewer_version()


def test_runner_offers_v3_and_defaults_to_the_setting():
    src = (ROOT / "scripts" / "run_reviewer.py").read_text(encoding="utf-8")
    assert 'choices=["v1", "v2", "v3"]' in src and "reviewer.reviewer_version()" in src


# --- v2 stays exactly as it is -----------------------------------------------------------------------------

def test_v2_file_unchanged():
    assert hashlib.sha256((ROOT / "citylens" / "reviewer_v2.py").read_bytes()).hexdigest() == V2_SHA256


def test_v3_tool_does_not_touch_v2_tool():
    v2s = reviewer_v2.SUBMIT_REVIEW_V2_TOOL["input_schema"]
    assert "question_asks" not in v2s["properties"] and "required_caveats" not in v2s["properties"]
    assert v2s["properties"]["issues"]["items"]["properties"]["check"]["description"] == "Which check failed (1-7)."
    v3s = v3.SUBMIT_REVIEW_V3_TOOL["input_schema"]
    assert {"question_asks", "required_caveats"} <= set(v3s["required"])
    assert set(v2s["required"]) < set(v3s["required"])


# --- the v3 prompt ---------------------------------------------------------------------------------------------

def test_v3_prompt_is_v2_plus_four_checks():
    t = v3.REVIEWER_V3_INSTRUCTIONS
    for line in reviewer_v2.REVIEWER_V2_INSTRUCTIONS.splitlines():      # every v2 check line is kept as it was
        if line[:2] in {f"{n}." for n in range(1, 8)} or line.startswith("   - "):
            assert line in t
    assert v3.NEW_CHECKS_TEXT.strip() in t
    pos = [t.index(s) for s in ("\n7. A table", "\n8. Fit.", "\n9. Fair comparison.", "\n10. Backed claims.",
                                "\n11. Required caveats.", "Declines and clarifying questions:", "How to work:")]
    assert pos == sorted(pos)
    for phrase in ("question_asks", "not a nearby one", "like with like", "comparison rule in data/quirks.md",
                   "declining since", '"all"', '"most"', '"across LA"', "top 10 or top 20",
                   "exact sentence", "check 12 (Presentation)"):
        assert phrase in t, phrase


def _check(n):
    t = v3.NEW_CHECKS_TEXT
    start = t.index(f"\n{n}. ")
    return t[start:t.index("\n", start + 1)]


def test_check_10_accepts_the_notes_and_allows_only_notes_causes():
    c = _check(10)
    assert "the query results show it, or data/quirks.md or data/plain_words.md states it" in c
    assert "A cause or explanation is allowed only if data/quirks.md or data/plain_words.md states it" in c
    assert "query results alone never back one" in c and "not a claimed cause under check 5" in c


def test_check_8_passes_a_decline_or_clarifying_question():
    c = _check(8)
    assert "decline the question or to ask one short clarifying question" in c
    assert "an opening that declines or asks it passes this check" in c
    assert ("If the data can't measure exactly what was asked, an opening that gives the closest available count "
            "passes, as long as the answer says plainly what can't be separated.") in c


def test_check_10_wider_statement_blocks():
    assert ("A statement that is wider than the results is blocking even if a careful reader could work out what "
            "it means. Never log it as minor.") in _check(10)


def _dedupe(own, required, verdict="REVISE"):
    rv = {"source": "reviewer", "verdict": verdict, "issues": [dict(i) for i in own],
          "submitted": {"required_caveats": required}}
    v3._required_caveat_override(rv)
    return rv


def test_reworded_check_11_issue_is_not_added_again():
    # the Reviewer quotes the rule in its own words; the code must not add a second copy of the same fix
    req = {"rule": "plain_words.md: Illegal Dumping Item Pickup note: when counting a dumped item such as a mattress, "
                   "say that scheduled bulky-item pickups (Item Pickups) are a separate type and aren't included",
           "present": False, "sentence_to_add": "Scheduled bulky-item pickups (Item Pickups) are a separate category "
                                                "and are not included in this count."}
    own = {"check": 11, "severity": "blocking",
           "problem": "Missing required caveat from plain_words.md: for a dumped mattress, the notes say to say that "
                      "scheduled bulky-item pickups (Item Pickups) are a separate type and aren't included.",
           "fix": "Add: 'Scheduled bulky-item pickups (Item Pickups) are a separate category and are not included.'"}
    assert _dedupe([own], [req])["issues"] == [own]


def test_one_issue_covering_two_caveats_adds_nothing():
    reqs = [{"rule": "Compare the same calendar months in each year", "present": False, "sentence_to_add": ""},
            {"rule": "Fewer reports doesn't prove there's less of the problem", "present": False, "sentence_to_add": ""}]
    own = {"check": 11, "severity": "blocking",
           "problem": "Two caveats missing: compare the same calendar months in each year; fewer reports doesn't "
                      "prove there's less of the problem.", "fix": "Add both."}
    assert _dedupe([own], reqs)["issues"] == [own]


def test_uncovered_caveat_still_added_once():
    reqs = [{"rule": "Compare the same calendar months in each year", "present": False, "sentence_to_add": "Say A."},
            {"rule": "Seasonal swings make single months unreliable", "present": False, "sentence_to_add": "Say B."}]
    own = {"check": 11, "severity": "blocking", "problem": "Missing: compare the same calendar months in each year.",
           "fix": "Say A."}
    rv = _dedupe([own], reqs + [dict(reqs[1])])                 # the same rule listed twice is still added once
    assert rv["issues"] == [own, {"check": 11, "severity": "blocking",
                                  "problem": "Required caveat missing: Seasonal swings make single months unreliable",
                                  "fix": "Add this sentence: Say B."}]


def test_check_11_counts_should_say_that_and_always():
    c = _check(11)
    for word in ('"must"', '"should"', '"say that"', '"always"'):
        assert word in c, word
    assert "what an answer tells the reader" in c
    desc = v3.SUBMIT_REVIEW_V3_TOOL["input_schema"]["properties"]["required_caveats"]["description"]
    assert all(w in desc for w in ("'must'", "'should'", "'say that'", "'always'"))


def test_v3_prompt_has_no_benchmark_material():
    t = v3.NEW_CHECKS_TEXT.lower()                     # general rules only: no request types, areas or questions
    for word in ("graffiti", "mattress", "pothole", "dumping", "council district", "cd 1", "zip", "benchmark"):
        assert word not in t, word


def test_v3_system_has_notes(ex):
    s = v3.build_reviewer_system(ex)
    assert s.startswith(v3.REVIEWER_V3_INSTRUCTIONS)
    assert "# data/quirks.md" in s and "# data/plain_words.md" in s and "# Schema" in s


# --- verdict handling ------------------------------------------------------------------------------------------

def test_v3_end_to_end_approved(ex):
    s, a, r, crew = run(ex, [sql("SELECT 42 AS n FROM cases LIMIT 1"), text(CARD.format(n=42))],
                        [verdict3("APPROVED", issues=[MINOR7], required=[{"rule": "§1 x", "present": True, "sentence_to_add": ""}])])
    assert crew.reviewer_version == "v3" and s["outcome"] == "approved_first"
    rv = s["reviews"][0]
    assert rv["question_asks"] == "How many requests were made?" and rv["required_caveats"][0]["present"] is True
    assert rv["minor_issues"] == [MINOR7] and rv["issues"] == [] and rv["overrides"] == []
    assert "code_findings" in rv
    assert r.calls[0]["system"].startswith(v3.REVIEWER_V3_INSTRUCTIONS)
    assert "Code check findings" in r.calls[0]["messages"][0]["content"]


def test_check_8_marked_minor_still_blocks_and_sends_the_sentence(ex):
    s, a, r, _ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=42)), text(CARD.format(n=42))],
                     [verdict3("APPROVED", issues=[dict(FIT)]), verdict3("APPROVED")])
    first = s["reviews"][0]
    assert first["verdict"] == "REVISE" and first["issues"][0]["severity"] == "blocking"
    assert any("made blocking" in o for o in first["overrides"])
    assert any("APPROVED changed to REVISE" in o for o in first["overrides"])
    fb = a.calls[2]["messages"][-1]["content"]                     # the revision request the Analyst got
    assert "[check 8]" in fb and f"Replace '{OPENING}'" in fb
    assert s["outcome"] == "revised"


def test_check_as_text_still_counts(ex):
    s, *_ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=42)), text(CARD.format(n=42))],
                [verdict3("REVISE", issues=[dict(FIT, check="8")]), verdict3("APPROVED")])
    assert s["reviews"][0]["verdict"] == "REVISE" and s["outcome"] == "revised"


def test_backed_claims_issue_blocks(ex):
    s, *_ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=42)), text(CARD.format(n=42))],
                [verdict3("REVISE", issues=[TOP10]), verdict3("APPROVED")])
    assert s["reviews"][0]["verdict"] == "REVISE" and s["reviews"][0]["issues"] == [TOP10]


def test_style_never_blocks(ex):
    s, a, *_ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=42))], [verdict3("REVISE", issues=[dict(STYLE), MINOR7])])
    rv = s["reviews"][0]
    assert s["outcome"] == "approved_first" and rv["verdict"] == "APPROVED" and rv["issues"] == []
    assert [i["check"] for i in rv["minor_issues"]] == [12, 7]
    assert len(a.calls) == 2                                       # the Analyst was never asked to revise


def test_missing_required_caveat_turns_approved_into_revise(ex):
    req = {"rule": "plain_words.md, Illegal Dumping row", "present": False,
           "sentence_to_add": "Item Pickups is a separate request type and isn't included."}
    s, a, *_ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=42)), text(CARD.format(n=42))],
                   [verdict3("APPROVED", required=[req]), verdict3("APPROVED")])
    first = s["reviews"][0]
    assert first["verdict"] == "REVISE"
    assert first["issues"] == [{"check": 11, "severity": "blocking",
                                "problem": "Required caveat missing: plain_words.md, Illegal Dumping row",
                                "fix": "Add this sentence: Item Pickups is a separate request type and isn't included."}]
    assert "Add this sentence: Item Pickups" in a.calls[2]["messages"][-1]["content"]


def test_required_caveat_not_listed_twice(ex):
    req = {"rule": "§3 rule", "present": False, "sentence_to_add": "Say X."}
    own = {"check": 11, "severity": "blocking", "problem": "Missing §3 rule caveat.", "fix": "Add: 'Say X.'"}
    s, *_ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=42)), text(CARD.format(n=42))],
                [verdict3("REVISE", issues=[own], required=[req]), verdict3("APPROVED")])
    assert s["reviews"][0]["issues"] == [own]


def test_v2_caveat_override_still_applies(ex):
    bad = {"caveat": "Newer requests had more time", "holds": False, "reason": "Less time."}
    s, *_ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=42)), text(CARD.format(n=42))],
                [verdict3("APPROVED", caveats=[bad]), verdict3("APPROVED")])
    assert s["reviews"][0]["verdict"] == "REVISE" and s["reviews"][0]["issues"][0]["check"] == 3


def test_empty_answer_left_to_code_check_1():
    rv = {"verdict": "REVISE", "source": "code check 1", "issues": [{"check": 1, "problem": "empty", "fix": "x"}]}
    assert v3._force_blocking(rv) == [] and v3._required_caveat_override(rv) == [] and rv["verdict"] == "REVISE"


def test_unresolved_after_two_revisions(ex):
    s, *_ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=42)), text(CARD.format(n=42)), text(CARD.format(n=42))],
                [verdict3("APPROVED", issues=[dict(FIT)]) for _ in range(3)])
    assert s["outcome"] == "unresolved" and len(s["reviews"]) == 3


def test_report_shows_v3_log_and_label(ex):
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    import run_reviewer as rr
    req = {"rule": "§3 rule", "present": False, "sentence_to_add": "Say X."}
    s, *_ = run(ex, [sql("SELECT 42 AS n"), text(CARD.format(n=42)), text(CARD.format(n=42))],
                [verdict3("APPROVED", required=[req]), verdict3("APPROVED")])
    md = rr.render_question({"n": 3, "question": "q", "section": "A"}, s)
    assert "**What the question asks (Reviewer, check 8):** How many requests were made?" in md
    assert "✗ missing §3 rule — add: Say X." in md and "*Check 11:* Required caveat missing" in md
    meta = {"day": "d", "started": "s", "updated": "u", "provider": "p", "analyst_model": "m", "reviewer_model": "m",
            "today": "t", "spot_checks": 2, "max_revisions": 2, "code_version": "c", "reviewer_version": "v3"}
    rep = rr.render_report(meta, [{"n": 3, "question": "q", "section": "A"}], {"3": {"md": md, "outcome": "revised"}})
    assert rep.startswith("# Reviewer v3 run — d") and "Two things changed" not in rep and "· v3 |" in rep
