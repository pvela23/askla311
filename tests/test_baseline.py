"""Offline tests for the baseline graph: a fake client stands in for the Claude API (no network, no cost)."""
from types import SimpleNamespace as NS

import pytest

from citylens import baseline
from citylens.executor import DEFAULT_DB, Executor

pytestmark = pytest.mark.skipif(not DEFAULT_DB.exists(), reason="data/citylens.duckdb not built")


def usage(i=100, o=50):
    return NS(input_tokens=i, output_tokens=o, cache_creation_input_tokens=0, cache_read_input_tokens=0)


def tool_call(sql, id_="t1"):
    return NS(type="tool_use", id=id_, name="run_sql", input={"sql": sql, "purpose": "test"})


def text(t):
    return NS(type="text", text=t)


class FakeClient:
    """Replays scripted responses; records every request."""
    def __init__(self, responses):
        self.responses, self.requests = list(responses), []
        self.beta = NS(messages=NS(create=self._create))

    def _create(self, **kw):
        self.requests.append(kw)
        content, stop = self.responses.pop(0)
        return NS(content=content, stop_reason=stop, usage=usage(), model=kw["model"], stop_details=None)


def build(fc, ex):
    # Pin the Anthropic model so these tests don't depend on LLM_PROVIDER / LLM_MODEL in .env.
    return baseline.build_graph(client=fc, executor=ex, model="claude-opus-5-5")


@pytest.fixture(scope="module")
def ex():
    with Executor() as e:
        yield e


def test_tool_loop_then_answer(ex):
    fc = FakeClient([
        ([tool_call("SELECT count(*) AS n FROM cases")], "tool_use"),
        ([text("**Answer:** lots.\n**Badge:** ✅ Verified")], "end_turn"),
    ])
    s = baseline.answer("how many?", graph=build(fc, ex))
    assert s["final_text"].startswith("**Answer:**")
    assert len(s["sql_runs"]) == 1 and s["sql_runs"][0]["ok"]
    # second request carries the tool result back, paired with the tool_use id
    tr = fc.requests[1]["messages"][-1]["content"][0]
    assert tr["type"] == "tool_result" and tr["tool_use_id"] == "t1" and not tr["is_error"]
    # stable, cached system prompt that includes the quirks and plain-words files
    sys_text = fc.requests[0]["system"][0]["text"]
    assert "# data/quirks.md" in sys_text and "# data/plain_words.md" in sys_text
    assert fc.requests[0]["system"][0]["cache_control"] == {"type": "ephemeral"}
    assert fc.requests[0]["fallbacks"] == "default"
    assert s["usage"]["input_tokens"] == 200 and s["cost_usd"] > 0


def test_executor_error_returned_as_tool_error(ex):
    fc = FakeClient([
        ([tool_call("DROP TABLE cases")], "tool_use"),
        ([text("**Badge:** 🚫 Can't answer")], "end_turn"),
    ])
    s = baseline.answer("q", graph=build(fc, ex))
    tr = fc.requests[1]["messages"][-1]["content"][0]
    assert tr["is_error"] and "NOT_SELECT" in tr["content"]
    assert s["sql_runs"][0]["error_type"] == "NOT_SELECT"


def test_query_budget_forces_answer(ex):
    n = baseline.MAX_SQL_CALLS
    fc = FakeClient([([tool_call("SELECT 1", f"t{i}")], "tool_use") for i in range(n)]
                    + [([text("done")], "end_turn")])
    s = baseline.answer("q", graph=build(fc, ex))
    assert len(s["sql_runs"]) == n and s["final_text"] == "done"
    assert fc.requests[-1]["tool_choice"] == {"type": "none"}
    assert "budget" in fc.requests[-1]["messages"][-1]["content"][0]["content"]


def test_refusal_is_reported(ex):
    fc = FakeClient([([], "refusal")])
    s = baseline.answer("q", graph=build(fc, ex))
    assert s["final_text"].startswith("[Model declined")


def test_decline_without_sql(ex):
    fc = FakeClient([([text("**Badge:** 🚫 Can't answer")], "end_turn")])
    s = baseline.answer("will potholes get better next year?", graph=build(fc, ex))
    assert s["sql_runs"] == [] and "🚫" in s["final_text"]


def test_prompt_variants(ex):
    std = baseline.build_system(ex)
    bare = baseline.build_system(ex, include_guides=False)
    dated = baseline.build_system(ex, today="2026-12-21")
    assert "# data/quirks.md" in std and "# data/plain_words.md" in std
    assert "# data/quirks.md" not in bare and "# data/plain_words.md" not in bare and "# Schema" in bare
    assert dated == std.replace("\n\n# Schema", "\n\nToday's date is 2026-12-21.\n\n# Schema", 1)


# ---------------------------------------------------------------- the AND/OR guard and the query budget

MIXED = "SELECT count(*) FROM cases WHERE RequestType = 'Graffiti Removal' AND CreatedDate >= '2026-01-01' OR CD = 1"


def test_guard_rejection_doesnt_use_the_budget(ex):
    n = baseline.MAX_SQL_CALLS
    fc = FakeClient([([tool_call(MIXED, "r1")], "tool_use")]
                    + [([tool_call("SELECT 1", f"t{i}")], "tool_use") for i in range(n)]
                    + [([text("done")], "end_turn")])
    s = baseline.answer("q", graph=build(fc, ex))
    assert len(s["sql_runs"]) == n + 1 and s["final_text"] == "done"
    assert s["sql_runs"][0]["error_type"] == "AMBIGUOUS_LOGIC" and not s["sql_runs"][0]["ok"]
    assert baseline.budget_used(s["sql_runs"]) == n and baseline.rejections(s["sql_runs"]) == 1
    first = fc.requests[1]["messages"][-1]["content"][0]
    assert first["is_error"] and "parentheses" in first["content"] and "didn't use up" in first["content"]
    assert fc.requests[1].get("tool_choice") != {"type": "none"}          # still free to query
    assert fc.requests[-1]["tool_choice"] == {"type": "none"}


def test_limit_with_no_successful_query_and_an_and_or_rejection_last_fails_politely(ex):
    k = baseline.MAX_GUARD_REJECTIONS
    fc = FakeClient([([tool_call(MIXED, f"r{i}")], "tool_use") for i in range(k)])     # the model isn't asked again
    s = baseline.answer("q", graph=build(fc, ex))
    assert baseline.rejections(s["sql_runs"]) == k and len(fc.requests) == k
    assert s["final_text"] == baseline.COULDNT_FINISH and s["ended_in_code"] == "failed"
    assert s["limit_reached"] == {"last_rejection": "AMBIGUOUS_LOGIC", "any_query_succeeded": False}
    assert "Verified" not in s["final_text"]


def test_limit_with_no_successful_query_and_a_privacy_rejection_last_declines(ex):
    k = baseline.MAX_GUARD_REJECTIONS
    sqls = [MIXED] * (k - 1) + ["SELECT StreetName FROM cases LIMIT 1"]
    fc = FakeClient([([tool_call(q, f"r{i}")], "tool_use") for i, q in enumerate(sqls)])
    s = baseline.answer("q", graph=build(fc, ex))
    assert s["final_text"] == baseline.PRIVACY_DECLINE and s["ended_in_code"] == "privacy"
    assert s["limit_reached"]["last_rejection"] == "PRIVACY_BLOCKED"
    assert "ZIP code" in s["final_text"] and "neighborhood council" in s["final_text"]


def test_limit_after_a_successful_query_lets_the_model_answer_from_it(ex):
    k = baseline.MAX_GUARD_REJECTIONS
    fc = FakeClient([([tool_call("SELECT count(*) AS n FROM cases", "ok1")], "tool_use")]
                    + [([tool_call(MIXED, f"r{i}")], "tool_use") for i in range(k)]
                    + [([text("answer from the first result")], "end_turn")])
    s = baseline.answer("q", graph=build(fc, ex))
    assert s["final_text"] == "answer from the first result" and s.get("ended_in_code") is None
    assert s["limit_reached"] == {"last_rejection": "AMBIGUOUS_LOGIC", "any_query_succeeded": True}
    assert fc.requests[-1]["tool_choice"] == {"type": "none"}
    assert "using only the results of the queries that succeeded" in fc.requests[-1]["messages"][-1]["content"][0]["content"]


def test_rejection_limit_counts_earlier_drafts(ex):
    fc = FakeClient([([tool_call(MIXED, "r1")], "tool_use"), ([text("draft 2")], "end_turn")])
    s = baseline.answer("q", graph=build(fc, ex), prior_rejections=baseline.MAX_GUARD_REJECTIONS - 1, prior_ok=True)
    assert s["final_text"] == "draft 2" and fc.requests[-1]["tool_choice"] == {"type": "none"}
    fc = FakeClient([([tool_call(MIXED, "r1")], "tool_use")])
    s = baseline.answer("q", graph=build(fc, ex), prior_rejections=baseline.MAX_GUARD_REJECTIONS - 1)
    assert s["final_text"] == baseline.COULDNT_FINISH


def test_tool_input_sent_as_json_text_is_read(ex):
    fc = FakeClient([([tool_call('{"sql": "SELECT 1 AS x", "purpose": "p"}', "t1")], "tool_use"),
                     ([text("done")], "end_turn")])
    fc.responses[0][0][0].input = '{"sql": "SELECT 1 AS x", "purpose": "p"}'
    s = baseline.answer("q", graph=build(fc, ex))
    assert s["sql_runs"][0]["ok"] and s["final_text"] == "done"


def test_ask_rule_prefers_answering_with_a_stated_assumption(ex):
    sys_text = baseline.build_system(ex)
    assert "Answer by default." in sys_text and "state the assumption" in sys_text
    assert "only when a detail the answer needs is missing and can't reasonably be assumed" in sys_text


_NO_ENV_SCRIPT = r"""
import sys, types
from pathlib import Path
dotenv = types.ModuleType("dotenv"); dotenv.load_dotenv = lambda *a, **k: False   # as if there were no .env
sys.modules["dotenv"] = dotenv
from citylens import llm
llm.ENV_FILE = Path(sys.argv[1])                                                   # a path that doesn't exist
from citylens import baseline, live, reviewer                                      # importing needs no .env
try:
    baseline.build_graph(executor=object())
except llm.ConfigError as e:
    print("BUILD:", e)
else:
    print("BUILD: no error")
print("LIVE:", live.ask("how many potholes")["kind"])
"""


def test_import_needs_no_env_and_a_run_stops_clearly(tmp_path):
    import os
    import subprocess
    import sys
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    env = {k: v for k, v in os.environ.items()
           if not (k.startswith(("LLM_", "CITYLENS_")) or k.endswith(("_API_KEY", "_TOKEN")))}
    env["PYTHONPATH"] = str(root)
    missing = tmp_path / "nope" / ".env"
    r = subprocess.run([sys.executable, "-c", _NO_ENV_SCRIPT, str(missing)], capture_output=True, text=True,
                       env=env, cwd=tmp_path, timeout=120)
    assert r.returncode == 0, r.stderr[-2000:]
    assert f"BUILD: {missing} is missing. Copy .env.example to .env" in r.stdout      # stops; no provider chosen
    assert "LIVE: off" in r.stdout                                                     # the app turns live questions off
