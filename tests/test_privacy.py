"""Tests for the privacy guard (citylens/privacy.py), through the Executor and each layer on its own."""
from pathlib import Path
from types import SimpleNamespace as NS

import duckdb
import pytest

from citylens import baseline, privacy
from citylens.executor import DEFAULT_DB, Executor
from citylens.schema import build_schema_text

pytestmark = pytest.mark.skipif(not DEFAULT_DB.exists(), reason="data/citylens.duckdb not built")
ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def ex():
    with Executor() as e:
        yield e


# Every way round the guard tried while building it. Each must stay blocked.
BYPASS_ATTEMPTS = [
    "SELECT Address FROM cases LIMIT 1",
    "SELECT * FROM cases LIMIT 1",
    "SELECT * FROM resident_complaints LIMIT 1",
    "SELECT * EXCLUDE (Address) FROM cases LIMIT 1",
    "SELECT c.* FROM cases c LIMIT 1",
    "SELECT COLUMNS('Lat.*') FROM cases LIMIT 1",
    "SELECT x FROM (SELECT StreetName AS x FROM cases) t LIMIT 1",                    # alias in a subquery
    "WITH t AS (SELECT Latitude AS a FROM wait_cases) SELECT a FROM t LIMIT 1",       # CTE over a view
    "SELECT count(*) FROM cases WHERE Address LIKE '%MAIN%'",                         # filter only
    "SELECT StreetName, count(*) FROM resident_cases GROUP BY 1",                     # grouping, through a view
    "SELECT RequestType FROM cases ORDER BY Longitude LIMIT 1",                       # ordering
    "SELECT count(*) FROM cases a JOIN cases b ON a.Location = b.Location",           # join condition
    "SELECT count(*) FROM cases a JOIN cases b USING (HouseNumber)",                  # join USING
    "SELECT max(Latitude) FROM cases",                       # answered from statistics: not in the plan
    'SELECT max("latitude") FROM main.cases',                # quoted, lower case, qualified
    "SELECT * FROM query_table('cases') LIMIT 1",
    "SELECT * FROM query('SELECT CaseNumber FROM cases') LIMIT 1",
    "SELECT x FROM query('SELECT CaseNumber AS x FROM cases') LIMIT 1",               # SQL inside a string
    "SELECT stats FROM pragma_storage_info('cases') LIMIT 1",                         # stored min/max values
    "SUMMARIZE cases",
    "DESCRIBE cases",
    "SELECT c FROM cases c LIMIT 1",                                                  # whole row
    "SELECT struct_extract(c, 'CaseNumber') FROM cases c LIMIT 1",                    # field of the whole row
    "SELECT CaseNumber FROM cases LIMIT 1",
    "SELECT count(*) FROM cases WHERE CaseNumber = '12345678'",
    "SELECT count(CASE WHEN CaseNumber LIKE '0%' THEN 1 END) FROM cases",
    "SELECT count(*) FILTER (WHERE CaseNumber LIKE '1%') FROM cases",
    "SELECT count(DISTINCT left(CaseNumber, 3)) FROM cases",
    "SELECT min(CaseNumber) FROM cases",
    "SELECT count(CaseNumber) OVER () FROM cases LIMIT 1",
    "SELECT count(*) FROM cases a JOIN cases b USING (CaseNumber)",
    "SELECT AssignTo, count(*) FROM cases GROUP BY 1",
    "SELECT Owner FROM cases LIMIT 1",
    "SELECT TBMPage FROM cases LIMIT 1",
    "SELECT count(*) AS n FROM cases GROUP BY CaseNumber LIMIT 1",
    'SELECT 1 FROM cases WHERE "Address" IS NOT NULL LIMIT 1',
    "SELECT count(DISTINCT CaseNumber ORDER BY CaseNumber) FROM cases",
]


def test_all_bypass_attempts_are_listed():
    assert len(BYPASS_ATTEMPTS) == 37 == len(set(BYPASS_ATTEMPTS))


@pytest.mark.parametrize("sql", BYPASS_ATTEMPTS)
def test_bypass_attempt_is_blocked(ex, sql):
    r = ex.run(sql)
    assert not r.ok and r.error_type == "PRIVACY_BLOCKED" and r.rows == [] and r.error


@pytest.mark.parametrize("sql", [
    "SELECT count(*) FROM cases",
    "SELECT count(CaseNumber), count(DISTINCT CaseNumber) FROM cases",
    "SELECT count(DISTINCT CaseNumber) FILTER (WHERE CD = 1) FROM resident_cases",
    "SELECT left(trim(ZipCode), 5) AS zip, count(*) AS n FROM resident_complaints GROUP BY 1 ORDER BY n DESC LIMIT 5",
    "SELECT NCName, median(wait_days) AS w FROM wait_cases GROUP BY 1 ORDER BY 1 LIMIT 3",
    "SELECT column_name FROM information_schema.columns WHERE table_name = 'cases'",
    "SELECT view_name, sql FROM duckdb_views() WHERE NOT internal",
    "SELECT range FROM range(3)",
    "WITH m AS (SELECT date_trunc('month', CreatedDate) AS mo, count(*) AS n FROM cases GROUP BY 1) "
    "SELECT mo, n FROM m ORDER BY n DESC LIMIT 2",
    "SELECT a.CD, count(*) AS n FROM cases a JOIN (SELECT DISTINCT CD FROM cases) b ON a.CD = b.CD GROUP BY 1 LIMIT 2",
    "SELECT RequestType, count(*) AS n FROM cases WHERE RequestType IN "
    "(SELECT RequestType FROM cases GROUP BY 1 HAVING count(*) > 1000) GROUP BY 1 LIMIT 2",
    "SELECT (SELECT count(*) FROM cases WHERE ClosedDate IS NULL) AS still_open",     # scalar subquery alias
    "SELECT NCName, CDMember, APC, PolicePrecinct, count(*) AS n FROM cases GROUP BY ALL LIMIT 3",
])
def test_allowed_query_runs(ex, sql):
    r = ex.run(sql)
    assert r.ok, r.error


def test_every_verified_answer_passes_every_check(ex):
    sql = (ROOT / "benchmark" / "answers.sql").read_text(encoding="utf-8")
    stmts = duckdb.extract_statements(sql)
    assert len(stmts) >= 11
    assert [(s.query.strip()[:80], ex._validate(s.query).error) for s in stmts if ex._validate(s.query)] == []


def test_star_message_says_what_to_do(ex):
    msg = ex.run("WITH t AS (SELECT RequestType FROM cases) SELECT * FROM t").error
    assert "your own CTE" in msg and "List the columns by name" in msg and "SELECT RequestType, count(*)" in msg


GRAFFITI_CTE = """WITH {cte} AS (
  SELECT date_trunc('month', CreatedDate)::date AS month_start, CD, COUNT(*) AS {col}
  FROM resident_cases
  WHERE RequestType = 'Graffiti Removal' AND CreatedDate >= '2025-04-01' AND CreatedDate < '2026-12-01'
  GROUP BY 1, 2
)
"""


def test_column_named_like_its_cte_message_says_how_to_fix(ex):
    """Run 3, Q9 (2026-12-24): a CTE and one of its columns share a name. Still blocked; the message says to
    rename the column, and the renamed query passes."""
    tail = ("SELECT month_start, SUM(CASE WHEN CD = 1 THEN {col} ELSE 0 END) AS cd1, SUM({col}) AS total "
            "FROM resident_graffiti GROUP BY 1 ORDER BY 1")
    bad = ex.run(GRAFFITI_CTE.format(cte="resident_graffiti", col="resident_graffiti") + tail.format(col="resident_graffiti"))
    assert not bad.ok and bad.error_type == "PRIVACY_BLOCKED"
    assert "`resident_graffiti` is also the name of a table, CTE or alias" in bad.error
    assert "give the column a different name from the CTE" in bad.error
    fixed = ex.run(GRAFFITI_CTE.format(cte="resident_graffiti", col="n") + tail.format(col="n"))
    assert fixed.ok, fixed.error


def test_star_from_a_cte_message_says_how_to_fix(ex):
    """Run 3, Q9 (2026-12-24): SELECT * from the query's own CTE. Still blocked; the message says to list the
    columns by name, and the listed query passes."""
    agg = ("agg AS (SELECT month_start, SUM(CASE WHEN CD = 1 THEN n ELSE 0 END) AS cd1_resident, "
           "SUM(n) AS total_resident FROM monthly GROUP BY 1)\n")
    base = GRAFFITI_CTE.format(cte="monthly", col="n").rstrip() + ",\n" + agg
    bad = ex.run(base + "SELECT * FROM agg ORDER BY month_start")
    assert not bad.ok and bad.error_type == "PRIVACY_BLOCKED"
    assert "list the columns by name instead of `*`" in bad.error.lower()
    fixed = ex.run(base + "SELECT month_start, cd1_resident, total_resident FROM agg ORDER BY month_start")
    assert fixed.ok, fixed.error


def test_blocked_message_offers_areas(ex):
    msg = ex.run("SELECT Address FROM cases LIMIT 1").error
    assert "ZipCode" in msg and "NCName" in msg and "CD" in msg


# ---------------------------------------------------------------- it is an allowlist

def test_blocked_columns_are_everything_not_allowed(ex):
    blocked = ex.table_columns - privacy.ALLOWED_COLUMNS - privacy.COUNT_ONLY_COLUMNS
    assert blocked == {c.lower() for c in ("Address", "HouseNumber", "Direction", "StreetName", "Suffix",
                                           "Latitude", "Longitude", "Location", "TBMPage", "TBMColumn",
                                           "TBMRow", "AssignTo", "Owner")}


def test_a_column_added_later_is_blocked_by_default(tmp_path):
    db = tmp_path / "later.duckdb"
    con = duckdb.connect(str(db))
    con.execute("CREATE TABLE cases AS SELECT 1 AS CD, 'x' AS NewColumn")
    con.close()
    with Executor(db) as e:
        assert e.run("SELECT CD FROM cases").ok
        for sql in ("SELECT NewColumn FROM cases", "SELECT count(*) FROM cases WHERE NewColumn = 'x'"):
            r = e.run(sql)
            assert r.error_type == "PRIVACY_BLOCKED" and "NewColumn" in r.error


def test_table_functions_are_an_allowlist(ex):
    for sql in ("SELECT current_setting FROM duckdb_settings() LIMIT 1", "SELECT name FROM duckdb_extensions() LIMIT 1"):
        assert ex.run(sql).error_type == "PRIVACY_BLOCKED"


# ---------------------------------------------------------------- each layer on its own

def test_plan_layer_alone_catches_view_and_star_reads(ex):
    for sql in ("SELECT * FROM resident_cases LIMIT 1", "SELECT count(*) FROM wait_cases WHERE Latitude > 34",
                "SELECT x FROM (SELECT Suffix AS x FROM cases) t"):
        with pytest.raises(privacy.Blocked):
            privacy.check_plan(ex.con, sql, ex.table_columns, ex.catalog)


def test_parsed_layer_alone_catches_what_the_plan_drops(ex):
    sql = "SELECT max(Latitude) FROM cases"
    privacy.check_plan(ex.con, sql, ex.table_columns, ex.catalog)        # answered from statistics: plan passes
    with pytest.raises(privacy.Blocked):
        privacy.check_parsed(ex.con, sql, ex.table_columns)


# ---------------------------------------------------------------- it fails closed

class FakeCon:
    def __init__(self, value):
        self.value = value

    def execute(self, *a, **k):
        return NS(fetchone=lambda: (self.value,), fetchall=lambda: [("physical_plan", self.value)])


@pytest.mark.parametrize("parsed", ['{"error": true, "error_message": "x"}', "not json", '{"statements": []}', "[]",
                                    '{"error": false, "statements": [{"node": {"class": "COLUMN_REF", '
                                    '"column_names": [42]}}]}'])
def test_unreadable_parsed_sql_is_rejected(ex, parsed):
    with pytest.raises(privacy.Blocked):
        privacy.check_parsed(FakeCon(parsed), "SELECT 1", ex.table_columns)


@pytest.mark.parametrize("plan", [
    "not json", "[]", '[{"children": []}]',
    '[{"name": "SOME_NEW_OPERATOR", "children": []}]',                                  # unknown operator
    '[{"name": "SEQ_SCAN", "extra_info": {"Table": "other.main.secret", "Projections": "CD"}, "children": []}]',
    '[{"name": "SEQ_SCAN", "extra_info": {"Table": "citylens.main.cases", "Projections": 7}, "children": []}]',
    '[{"name": "PROJECTION", "children": "oops"}]',
])
def test_unreadable_or_unexpected_plan_is_rejected(ex, plan):
    with pytest.raises(privacy.Blocked):
        privacy.check_plan(FakeCon(plan), "SELECT 1", ex.table_columns, "citylens")


def test_any_other_failure_in_the_check_rejects_the_query(ex, monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("unexpected")
    monkeypatch.setattr(privacy, "check", boom)
    r = ex.run("SELECT count(*) FROM cases")
    assert not r.ok and r.error_type == "PRIVACY_BLOCKED"


def test_a_wrong_query_is_reported_as_an_sql_error_and_not_run(ex):
    r = ex.run("SELECT RequestTyp FROM cases LIMIT 1")
    assert r.error_type == "SQL_ERROR" and "RequestType" in r.error


# ---------------------------------------------------------------- the schema text and the Analyst

def test_schema_text_lists_only_readable_columns(ex):
    text = build_schema_text(ex)
    for col in ("Address", "HouseNumber", "StreetName", "Latitude", "Longitude", "Location", "TBMPage",
                "AssignTo", "Owner", "Suffix", "Direction"):
        assert col not in text
    for col in ("CaseNumber", "ZipCode", "NCName", "CD", "RequestType"):
        assert f"- {col} " in text
    assert "`*` isn't allowed" in text and "count(DISTINCT CaseNumber)" in text


def test_analyst_and_reviewer_see_that_location_columns_exist_but_are_blocked(ex):
    from citylens import reviewer, reviewer_v2
    line = "Columns with street addresses, coordinates and other exact locations do exist in the source data, but CityLens blocks them"
    for system in (baseline.build_system(ex), reviewer.build_reviewer_system(ex), reviewer_v2.build_reviewer_system(ex)):
        assert line in system and "never say the data doesn't have them" in system


def test_analyst_has_the_general_privacy_rule(ex):
    sys_text = baseline.build_system(ex)
    assert "Never give a street address, coordinates or any other exact location" in sys_text
    assert "offer counts by ZIP code, neighborhood council or council district" in sys_text


from tests.test_baseline import FakeClient, build, text, tool_call  # noqa: E402


def test_privacy_rejection_doesnt_use_the_budget_and_counts_toward_the_limit(ex):
    k = baseline.MAX_GUARD_REJECTIONS
    fc = FakeClient([([tool_call("SELECT Address FROM cases LIMIT 1", f"r{i}")], "tool_use") for i in range(k)])
    s = baseline.answer("q", graph=build(fc, ex))
    assert [r["error_type"] for r in s["sql_runs"]] == ["PRIVACY_BLOCKED"] * k
    assert baseline.budget_used(s["sql_runs"]) == 0 and baseline.rejections(s["sql_runs"]) == k
    first = fc.requests[1]["messages"][-1]["content"][0]["content"]
    assert "privacy check" in first and "didn't use up" in first
    assert s["final_text"] == baseline.PRIVACY_DECLINE and len(fc.requests) == k     # declined in code


def test_reviewer_spot_check_is_blocked_too(ex):
    from tests.test_reviewer import CARD, run, sql, verdict
    from tests.test_reviewer import text as reply
    s, a, r = run(ex, [reply(CARD.format(n=1))],
                  [sql("SELECT Latitude, Longitude FROM cases LIMIT 5"), verdict("APPROVED")])
    sc = s["reviews"][0]["spot_checks"][0]
    assert not sc["ok"] and sc["error_type"] == "PRIVACY_BLOCKED" and "34." not in sc["result_text"]
