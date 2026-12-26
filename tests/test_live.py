"""Offline tests for live questions (citylens/live.py): fake models, real guarded executor. No model calls."""
import time
from types import SimpleNamespace as NS

import pytest

from citylens import baseline, live, llm
from citylens.executor import DEFAULT_DB, Executor
from tests.test_reviewer import FakeLLM, sql, text
from tests.test_reviewer_v3 import verdict3

pytestmark = pytest.mark.skipif(not DEFAULT_DB.exists(), reason="data/citylens.duckdb not built")

CARD = ("**Answer:** {answer}\n\n{details}**Caveats:**\n- Only complete months are counted (check 10).\n\n"
        "**Date range used:** 2025-04-01 to 2026-11-30\n**Badge:** {badge}")
YEARS = "**Details:**\n| Year | Requests |\n|---|---|\n| 2025 | 42 |\n| 2026 | 50 |\n\n"
ISSUE = {"check": 10, "severity": "blocking", "problem": "The answer says 'everywhere' but the query covers one area.",
         "fix": "Say which area."}


class CostLLM(FakeLLM):
    """FakeLLM whose calls report a cost, can be slow, or can fail."""

    def __init__(self, turns, cost=0.01, sleep=0.0, error=None):
        super().__init__(turns)
        self.cost, self.sleep, self.error = cost, sleep, error

    def call(self, *a, **k):
        if self.error:
            raise self.error
        time.sleep(self.sleep)
        turn = super().call(*a, **k)
        turn.usage = dict(turn.usage, cost_usd=self.cost)
        return turn


@pytest.fixture(scope="module")
def ex():
    with Executor() as e:
        yield e


def ask(ex, analyst_turns, reviewer_turns, q="how many?", **kw):
    a = kw.pop("a", None) or CostLLM(analyst_turns)
    r = kw.pop("r", None) or CostLLM(reviewer_turns)
    lines = []
    out = live.ask(q, lines.append, analyst_llm=a, reviewer_llm=r, executor=ex, **kw)
    return out, a, r, lines


# --- the four badges ---------------------------------------------------------------------------------------

def test_verified_with_a_two_period_chart(ex):
    out, a, r, lines = ask(ex, [sql("SELECT 42 AS y2025, 50 AS y2026"),
                                text(CARD.format(answer="Up from 42 to 50.", details=YEARS, badge="✅ Verified"))],
                           [verdict3("APPROVED")])
    assert out["kind"] == "answer" and out["badge"] == "ok" and out["answer"] == "Up from 42 to 50."
    bars = out["shown"]["chart"]["bars"]
    assert [b["value"] for b in bars] == [42, 50] and bars[0]["older"] and not bars[1]["older"]
    assert out["caveats"] == ["Only complete months are counted."]            # no "(check 10)"
    assert out["dates"] == "2025-04-01 to 2026-11-30" and out["sql"] == ["SELECT 42 AS y2025, 50 AS y2026"]
    assert out["cost"] == pytest.approx(0.03) and "approved" in out["review"]
    assert lines == [live.WRITING, live.CHECKING]


def test_caveats_badge(ex):
    out, *_ = ask(ex, [sql("SELECT 42 AS n"), text(CARD.format(answer="42.", details="", badge="⚠️ Answered with caveats"))],
                  [verdict3("APPROVED")])
    assert out["badge"] == "warn"


def test_need_one_detail_marker_is_removed_before_review(ex):
    reply = "[NEED_DETAIL]\nWhich area should I check?\n\n**Badge:** ❓ Need one detail"
    out, a, r, _ = ask(ex, [text(reply)], [verdict3("APPROVED")])
    assert out["badge"] == "ask" and out["answer"] == "Which area should I check?"
    assert r.calls == [] and out["outcome"] == "clarifying"                    # no query ran: no review needed
    assert out["review"] == "This is a question back to you, so there was nothing to check."
    assert "NEED_DETAIL" not in str(out)


def test_clarifying_question_after_a_query_is_still_reviewed_without_the_marker(ex):
    reply = "[NEED_DETAIL]\nWhich area should I check?\n\n**Badge:** ❓ Need one detail"
    out, a, r, _ = ask(ex, [sql("SELECT 42 AS n"), text(reply)], [verdict3("APPROVED")])
    assert out["badge"] == "ask" and len(r.calls) == 1
    assert "NEED_DETAIL" not in r.calls[0]["messages"][0]["content"]          # the Reviewer never saw it


def test_cant_answer_marker(ex):
    out, *_ = ask(ex, [text("[CANT_ANSWER]\n**Answer:** I can't predict rents.\n\n**Badge:** 🚫 Can't answer")],
                  [verdict3("APPROVED")])
    assert out["badge"] == "no" and out["answer"] == "I can't predict rents." and out["sql"] == []


# --- never Verified without its evidence -------------------------------------------------------------------

def test_missing_marker_or_badge_is_never_verified(ex):
    out, *_ = ask(ex, [text("**Answer:** Which area should I check?\n\n**Badge:** ❓ Need one detail")],
                  [verdict3("APPROVED")])
    assert out["badge"] == "warn"
    out, *_ = ask(ex, [sql("SELECT 42 AS n"), text("**Answer:** 42 requests.")], [verdict3("APPROVED")])
    assert out["badge"] == "warn"


def test_unresolved_is_always_caveats_with_the_issue_in_plain_words(ex):
    card = CARD.format(answer="42.", details="", badge="✅ Verified")
    out, *_ = ask(ex, [sql("SELECT 42 AS n"), text(card), text(card), text(card)],
                  [verdict3("REVISE", issues=[ISSUE])] * 3)
    assert out["outcome"] == "unresolved" and out["badge"] == "warn"
    assert out["open_issue"] == ISSUE["problem"] and "check" not in out["open_issue"]
    assert not any(c.startswith("Not fully verified") for c in out["caveats"])
    assert pick_badge_cases()


def pick_badge_cases():
    p = live.pick_badge
    return (p("unresolved", "need_detail", "❓") == "warn" and p("unresolved", None, "✅ Verified") == "warn"
            and p("approved_first", None, None) == "warn" and p("failed", None, "✅") == "no")


# --- limits and errors ---------------------------------------------------------------------------------------

def test_time_limit_starts_no_more_model_calls(ex):
    a = CostLLM([sql("SELECT 42 AS n"), text("never sent")], sleep=3.0)
    r = CostLLM([verdict3("APPROVED")])
    out, *_ = ask(ex, [], [], a=a, r=r, time_limit_s=2.0)
    assert out["kind"] == "too_long" and out["message"] == "This took too long. Try a narrower question."
    assert len(a.calls) == 1 and r.calls == [] and out["cost"] == pytest.approx(0.01)


def test_errors_are_plain_and_hold_no_key_or_draft(ex):
    boom = RuntimeError("upstream said sk-or-v1-abcdef1234567890 and a traceback")
    out, *_ = ask(ex, [], [], a=CostLLM([], error=boom))
    assert out["kind"] == "error" and out["message"] == live.FAILED and "sk-or" not in str(out)
    out, *_ = ask(ex, [], [], a=CostLLM([], error=llm.AuthError("bad key sk-or-v1-zzz")))
    assert out["message"] == live.BROKEN and "sk-or" not in str(out)
    out, *_ = ask(ex, [], [], a=CostLLM([], error=llm.RateLimited("429")))
    assert out["kind"] == "busy"


class TierLLM(CostLLM):
    """CostLLM whose replies report a service tier and one retry."""

    def call(self, *a, **k):
        turn = super().call(*a, **k)
        turn.service_tier, turn.retries, turn.waited_s = "default", 1, 6.2
        return turn


CALL_KEYS = {"role", "seconds", "output_tokens", "service_tier", "cost", "retries", "waited_s"}


def test_each_model_call_is_recorded_with_facts_only(ex):
    q = "how many dead animals SECRET-QUESTION"
    a = TierLLM([sql("SELECT 42 AS n"), text(CARD.format(answer="SECRET-ANSWER 42.", details="", badge="✅ Verified"))])
    r = TierLLM([verdict3("APPROVED")])
    out, *_ = ask(ex, [], [], q=q, a=a, r=r)
    assert [c["role"] for c in out["calls"]] == ["Analyst", "Analyst", "Reviewer"]
    for c in out["calls"]:
        assert set(c) == CALL_KEYS
        assert c["service_tier"] == "default" and c["cost"] == pytest.approx(0.01) and c["retries"] == 1
        assert c["waited_s"] == 6.2 and isinstance(c["seconds"], float) and isinstance(c["output_tokens"], int)
    assert "SECRET" not in str(out["calls"])                                   # never the question or the answer


def test_calls_are_kept_when_the_time_limit_stops_a_run(ex):
    a = CostLLM([sql("SELECT 42 AS n"), text("never sent")], sleep=3.0)
    out, *_ = ask(ex, [], [], a=a, r=CostLLM([verdict3("APPROVED")]), time_limit_s=2.0)
    assert out["kind"] == "too_long"
    assert out["calls"][0]["role"] == "Analyst" and out["calls"][0]["seconds"] >= 3.0
    assert out["calls"][-1] == {"role": "Analyst", "not_started": "time limit"}


def test_a_failed_call_is_recorded_with_its_error_type(ex):
    out, *_ = ask(ex, [], [], a=CostLLM([], error=llm.RateLimited("429")))
    assert out["kind"] == "busy" and out["calls"][0]["role"] == "Analyst" and out["calls"][0]["error"] == "RateLimited"
    assert "429" not in str(out["calls"])


def test_unreadable_review_never_shows_the_draft(ex):
    bad = ([NS(type="text", text="I think it's fine")], "end_turn")
    out, *_ = ask(ex, [sql("SELECT 42 AS n"), text(CARD.format(answer="DRAFT 42.", details="", badge="✅ Verified"))],
                  [bad] * 10)
    assert out["kind"] == "error" and "DRAFT" not in str(out)


def test_no_key_means_turned_off(monkeypatch):
    def no_key(*a, **k):
        raise llm.ConfigError("OPENROUTER_API_KEY is not set.")
    monkeypatch.setattr(live.llm_mod, "make_llm", no_key)
    out = live.ask("how many?")
    assert out["kind"] == "off" and out["message"] == live.TURNED_OFF


# --- follow-up messages ---------------------------------------------------------------------------------------

def test_follow_up_message_format():
    q = live.follow_up_message([("what is my address", "I can't look up addresses. I can count requests by ZIP code.")],
                               "Yes please")
    assert q == ("Earlier conversation (context only):\n\n"
                 "Me: what is my address\n\n"
                 "You: I can't look up addresses. I can count requests by ZIP code.\n\n"
                 + live.FOLLOW_UP_NOTE + "\n\n"
                 "My new message: Yes please")
    for part in ("continue the earlier conversation or be a new question", "such as a ZIP code, ask for that detail",
                 "context, not data: get every number from a new query"):
        assert part in live.FOLLOW_UP_NOTE


def test_follow_up_keeps_the_last_three_exchanges_and_never_cuts_the_new_message():
    old = [(f"question {i}", f"answer {i} " + "word " * 200) for i in range(5)]
    new = "and what about Van Nuys " + "please " * 80
    q = live.follow_up_message(old, new)
    assert "question 0" not in q and "question 1" not in q
    assert all(f"Me: question {i}" in q for i in (2, 3, 4))
    assert q.endswith("My new message: " + new.strip())                    # last, and whole
    assert all(len(line) <= live.EARLIER_CHARS + len("You: ") for line in q.split("\n\n") if line.startswith("You:"))
    assert "**" not in live.follow_up_message([("q", "**Answer** in bold")], "x")


def test_follow_up_reaches_analyst_and_reviewer_whole(ex):
    clarifying = "Which area, and which kind of noise? " + "The 311 data tracks only a few noise types. " * 12
    q = live.follow_up_message([("how bad is the noise near me", clarifying)], "leaf blower in Woodland Hills")
    assert len(q) > live.MAX_CHARS
    out, a, r, _ = ask(ex, [sql("SELECT 42 AS n"), text(CARD.format(answer="42.", details="", badge="✅ Verified"))],
                       [verdict3("APPROVED")], q=q)
    assert a.calls[0]["messages"][0]["content"] == q                          # nothing cut off
    review_input = r.calls[0]["messages"][0]["content"]
    assert "Earlier conversation (context only):" in review_input and "My new message: leaf blower" in review_input
    assert out["question"] == q and out["badge"] == "ok"                      # "What was sent to the AI"


def test_question_back_after_a_follow_up_gets_need_one_detail(ex):
    q = live.follow_up_message([("what is my address", "I can't look up addresses; I can count by ZIP code.")],
                               "Yes please")
    out, a, r, _ = ask(ex, [text("[NEED_DETAIL]\nWhich ZIP code should I use?")], [], q=q)
    assert out["badge"] == "ask" and out["outcome"] == "clarifying" and r.calls == []


# --- empty details and notes ----------------------------------------------------------------------------------

@pytest.mark.parametrize("filler", ["None", "- None.", "**None**", "N/A", "- n/a", "-", "—", "- –"])
def test_placeholder_details_and_notes_are_not_shown(ex, filler):
    card = (f"**Answer:** 42 requests.\n\n**Details:**\n{filler}\n\n**Caveats:**\n{filler}\n\n"
            "**Date range used:** 2026-01-01 to 2026-12-21\n**Badge:** ✅ Verified")
    out, *_ = ask(ex, [sql("SELECT 42 AS n"), text(card)], [verdict3("APPROVED")])
    assert out["shown"] == {} and out["caveats"] == []
    assert out["answer"] == "42 requests." and out["badge"] == "ok"


def test_real_text_with_none_in_it_is_kept(ex):
    card = ("**Answer:** 12 requests.\n\n**Details:**\n- None of the 12 requests are still open.\n- N/A rows: 0\n\n"
            "**Caveats:**\n- None of these requests came from crews.\n- None\n\n"
            "**Date range used:** 2026-01-01 to 2026-12-21\n**Badge:** ✅ Verified")
    out, *_ = ask(ex, [sql("SELECT 12 AS n"), text(card)], [verdict3("APPROVED")])
    assert out["shown"] == {"lines": ["None of the 12 requests are still open.", "N/A rows: 0"]}
    assert out["caveats"] == ["None of these requests came from crews."]          # the bare "None" is dropped


# --- chart or table ------------------------------------------------------------------------------------------

RUNS = [{"ok": True, "result_text": "area | n\nA | 30\nB | 20\nC | 10"}]


def test_ranking_chart_only_when_every_value_is_in_a_query_result():
    rank = ["| Area | Requests |", "|---|---|", "| A | 30 |", "| B | 20 |", "| C | 10 |"]
    assert "chart" in live.chart_or_table(rank, RUNS)
    assert "table" in live.chart_or_table(rank[:-1] + ["| C | 11 |"], RUNS)            # 11 isn't in any result
    assert "table" in live.chart_or_table(rank[:2] + ["| A | 30 |", "| C | 10 |", "| B | 20 |"], RUNS)  # not ranked
    wide = ["| Area | 2025 | 2026 |", "|---|---|---|", "| A | 30 | 20 |", "| B | 20 | 10 |"]
    assert "table" in live.chart_or_table(wide, RUNS)
    assert "chart" in live.chart_or_table(["| Area | Requests |", "|---|---|", "| A | 30 |", "| B | 20 |"], RUNS)  # two counts
    assert "table" in live.chart_or_table(["| Area | Share |", "|---|---|", "| A | 30% |", "| B | 20% |"], RUNS)
    assert live.chart_or_table(["- one", "- two"], RUNS) == {"lines": ["one", "two"]}


def test_marker_parsing():
    assert baseline.split_marker("[NEED_DETAIL] Which area?") == ("need_detail", "Which area?")
    assert baseline.split_marker("**[CANT_ANSWER]**\n**Answer:** no.") == ("cant_answer", "**Answer:** no.")
    assert baseline.split_marker("**Answer:** 5") == (None, "**Answer:** 5")
    assert "[CANT_ANSWER]" in baseline.INSTRUCTIONS and "[NEED_DETAIL]" in baseline.INSTRUCTIONS
    assert baseline.INSTRUCTIONS.startswith("You are AskLA311,")


# --- the app's name, plain words, rows with no area ------------------------------------------------------------

def test_old_name_replaced_in_text_but_not_in_sql(ex):
    card = ("**Answer:** CityLens LA counted 42.\n\n**Details:**\n- From the CityLens snapshot\n\n**Caveats:**\n"
            "- The CityLens data starts in March 2025.\n\n**Date range used:** the full CityLens snapshot\n"
            "**Badge:** ✅ Verified")
    q = "SELECT 42 AS n, 'CityLens' AS label"
    out, *_ = ask(ex, [sql(q), text(card)], [verdict3("APPROVED")])
    assert out["answer"] == "AskLA311 counted 42."
    assert out["caveats"] == ["The AskLA311 data starts in March 2025."]
    assert out["dates"] == "the full AskLA311 snapshot" and out["shown"]["lines"] == ["From the AskLA311 snapshot"]
    assert out["sql"] == [q]                                                   # SQL is never changed
    assert "CityLens" not in str({k: v for k, v in out.items() if k != "sql"})


def test_plain_words_rule_in_the_analyst_prompt():
    rule = ("- In the text the user reads, never name views, columns or status codes, and don't say median or null. "
            "Use everyday words, such as 'resident reports', 'neighborhood council area', 'nothing to pick up' and "
            "'typical wait'.")
    assert rule in baseline.INSTRUCTIONS


def test_no_area_row_is_a_note_not_a_bar():
    runs = [{"ok": True, "result_text": "nc | n\nA | 2054\n(no neighborhood) | 1664\nB | 1411\nC | 1337"}]
    rows = ["| Neighborhood council | Reports |", "|---|---|", "| A | 2,054 |", "| (no neighborhood council) | 1,664 |",
            "| B | 1,411 |", "| C | 1,337 |"]
    shown = live.chart_or_table(rows, runs)
    assert [b["name"] for b in shown["chart"]["bars"]] == ["A", "B", "C"]
    assert shown["chart"]["notes"] == ["Not shown as a bar: 1,664 requests with no area assigned."]
    assert ["(no neighborhood council)", "1,664"] in shown["table"]           # kept for "Show your work"
    for label in ("Unknown", "Not assigned", "No council district", "(blank)", "None"):
        assert live._no_area(label), label
    for label in ("Empowerment Congress North Area NC", "Van Nuys NC", "Council District 1", "Other"):
        assert not live._no_area(label), label


def test_caption_above_the_table_and_ten_bars():
    names = [f"Area {i}" for i in range(10)]
    values = list(range(2000, 1000, -100))
    runs = [{"ok": True, "result_text": "\n".join(f"{n} | {v}" for n, v in zip(names, values))}]
    rows = (["Top 20 areas for dead animal requests (late March 2025 – December 21, 2026):",
             "| Area | Requests |", "|---|---|"] + [f"| {n} | {v:,} |" for n, v in zip(names, values)])
    shown = live.chart_or_table(rows, runs)
    assert len(shown["chart"]["bars"]) == 10
    assert shown["chart"]["title"] == "Top 20 areas for dead animal requests (late March 2025 – December 21, 2026)"
    rows21 = rows + ["| Area 20 | 50 |"]                                      # 11 rows: a table
    runs21 = [{"ok": True, "result_text": runs[0]["result_text"] + "\nArea 20 | 50"}]
    assert "chart" not in live.chart_or_table(rows21, runs21) and live.chart_or_table(rows21, runs21)["caption"]


def test_four_compact_rules_in_the_analyst_prompt():
    for rule in ("- The answer is one or two short sentences, with the main number first.",
                 "- Give at most three short notes, most important first. Always include any note the rules require.",
                 "- A clarifying question is one or two short sentences. Offer the choices, but give no counts and run "
                 "no query first.",
                 "- Never give a typical wait based on fewer than 10 finished requests. Say there are too few to tell."):
        assert rule in baseline.INSTRUCTIONS, rule


def test_benchmark_crew_still_reviews_clarifying_questions(ex):
    from citylens import reviewer
    a = CostLLM([text("[NEED_DETAIL]\nWhich area?\n\n**Badge:** ❓ Need one detail")])
    r = CostLLM([verdict3("APPROVED")])
    s = reviewer.answer_with_review("how bad?", crew=reviewer.build_crew(executor=ex, analyst_llm=a, reviewer_llm=r,
                                                                         version="v3"))
    assert len(r.calls) == 1 and s["outcome"] == "approved_first"            # the option is off by default
