"""Tests for the guarded executor. Needs data/citylens.duckdb (scripts/load_duckdb.py)."""
from pathlib import Path

import duckdb
import pytest

from citylens.executor import DEFAULT_DB, Executor

pytestmark = pytest.mark.skipif(not DEFAULT_DB.exists(), reason="data/citylens.duckdb not built")


@pytest.fixture(scope="module")
def ex():
    with Executor() as e:
        yield e


def test_select_ok(ex):
    r = ex.run("SELECT count(*) AS n FROM cases")
    assert r.ok and r.columns == ["n"] and r.row_count == 1 and r.rows[0][0] > 0


def test_cte_and_trailing_semicolon_ok(ex):
    assert ex.run("WITH a AS (SELECT 1 AS x) SELECT x FROM a;").ok


@pytest.mark.parametrize("sql,code", [
    ("", "EMPTY_QUERY"),
    ("  ;  ", "EMPTY_QUERY"),
    ("SELEC 1", "PARSE_ERROR"),
    ("SELECT 1; SELECT 2", "MULTIPLE_STATEMENTS"),
    ("CREATE TABLE x AS SELECT 1", "NOT_SELECT"),
    ("DELETE FROM cases", "NOT_SELECT"),
    ("UPDATE cases SET Status = 'x'", "NOT_SELECT"),
    ("DROP TABLE cases", "NOT_SELECT"),
    ("INSERT INTO cases SELECT * FROM cases LIMIT 1", "NOT_SELECT"),
    ("ATTACH ':memory:' AS m", "NOT_SELECT"),
    ("COPY (SELECT 1) TO 'x.csv'", "NOT_SELECT"),
    ("PRAGMA show_tables", "NOT_SELECT"),
    ("SET threads = 1", "NOT_SELECT"),
    ("INSTALL httpfs", "NOT_SELECT"),
])
def test_rejected(ex, sql, code):
    r = ex.run(sql)
    assert not r.ok and r.error_type == code and r.error


def test_file_access_blocked(ex):
    sql = "SELECT * FROM read_csv('data/raw/2cy6-i7zn.csv') LIMIT 1"
    r = ex.run(sql)                                        # the privacy check rejects it first now
    assert not r.ok and r.error_type in ("PRIVACY_BLOCKED", "PERMISSION_DENIED")
    with pytest.raises(duckdb.PermissionException):        # and DuckDB's own block still holds without it
        ex.con.execute(sql)


def test_sql_error_keeps_hint(ex):
    r = ex.run("SELECT RequestTyp FROM cases LIMIT 1")
    assert not r.ok and r.error_type == "SQL_ERROR" and "RequestType" in r.error


def test_row_limit():
    with Executor(max_rows=1000) as e:
        r = e.run("SELECT range FROM range(5000)")
    assert r.ok and r.row_count == 1000 and r.truncated
    assert "TRUNCATED" in r.to_text()


def test_exact_limit_not_truncated():
    with Executor(max_rows=10) as e:
        r = e.run("SELECT range FROM range(10)")
    assert r.ok and r.row_count == 10 and not r.truncated


def test_timeout():
    with Executor(timeout_s=0.5) as e:
        r = e.run("SELECT count(*) FROM range(100000000) a, range(100000) b WHERE a.range % 7 = b.range % 11")
        assert not r.ok and r.error_type == "TIMEOUT" and r.elapsed_s < 5
        # the connection is still usable afterwards
        assert e.run("SELECT 1").ok


def test_to_text_error(ex):
    assert ex.run("DROP TABLE cases").to_text().startswith("ERROR [NOT_SELECT]")


# ---------------------------------------------------------------- external access is off and locked

@pytest.fixture()
def harmless(tmp_path):
    (tmp_path / "probe.csv").write_text("a,b\n1,harmless\n", encoding="utf-8")
    (tmp_path / "probe.txt").write_text("harmless text\n", encoding="utf-8")
    return tmp_path


@pytest.mark.parametrize("template", [
    "SELECT * FROM read_csv('{d}/probe.csv')",
    "SELECT * FROM '{d}/probe.csv'",                       # implicit file scan
    "SELECT content FROM read_text('{d}/probe.txt')",
    "SELECT size FROM read_blob('{d}/probe.txt')",
    "SELECT * FROM glob('{d}/*')",
    "SELECT * FROM read_json('{d}/probe.csv')",
    "SELECT * FROM read_parquet('{d}/probe.csv')",
    "SELECT * FROM read_csv('http://127.0.0.1:9/x.csv')",  # would need httpfs; never reaches the network
])
def test_select_cannot_read_files_or_urls(ex, harmless, template):
    sql = template.format(d=harmless)
    r = ex.run(sql)                                        # the privacy check rejects it first now
    assert not r.ok and r.error_type in ("PRIVACY_BLOCKED", "PERMISSION_DENIED") and "harmless" not in r.to_text()
    with pytest.raises(duckdb.PermissionException):        # and DuckDB's own block still holds without it
        ex.con.execute(sql).fetchall()


def test_select_cannot_read_environment_variables(ex):
    r = ex.run("SELECT getenv('HOME') AS v")
    assert not r.ok and r.error_type == "SQL_ERROR"


@pytest.mark.parametrize("sql", [
    "SET enable_external_access = true", "RESET enable_external_access",
    "SET lock_configuration = false", "RESET lock_configuration",
    "SET autoload_known_extensions = true", "SET autoinstall_known_extensions = true",
    "LOAD httpfs", "SELECT * FROM query('SET enable_external_access = true')",
])
def test_settings_cannot_be_switched_back_on_through_run(ex, sql):
    assert not ex.run(sql).ok


@pytest.mark.parametrize("sql", [
    "SET enable_external_access = true", "RESET enable_external_access",
    "SET lock_configuration = false", "RESET lock_configuration",
    "SET autoload_known_extensions = true", "SET autoinstall_known_extensions = true",
    "LOAD httpfs",
])
def test_locked_even_if_the_select_check_were_bypassed(ex, sql):
    import duckdb
    with pytest.raises(duckdb.Error):
        ex.con.execute(sql)                                # straight to the connection, no validator


def test_settings_are_still_off_and_locked_afterwards(ex):
    rows = ex.con.execute("SELECT name, value FROM duckdb_settings() WHERE name IN ('enable_external_access', "
                          "'autoinstall_known_extensions', 'autoload_known_extensions', 'lock_configuration') "
                          "ORDER BY name").fetchall()      # straight to the connection: run() doesn't allow duckdb_settings()
    assert dict(rows) == {"autoinstall_known_extensions": "false", "autoload_known_extensions": "false",
                            "enable_external_access": "false", "lock_configuration": "true"}
    assert ex.run("SELECT count(*) FROM cases").ok            # normal queries still work


# ---------------------------------------------------------------- AND and OR without parentheses

@pytest.mark.parametrize("sql", [
    "SELECT 1 FROM cases WHERE CD = 1 AND CD = 2 OR CD = 3",
    "SELECT 1 FROM cases WHERE CD = 1 OR CD = 2 AND CD = 3",
    "SELECT CASE WHEN CD = 1 AND CD = 2 OR CD = 3 THEN 1 END FROM cases",
    "SELECT 1 FROM cases a JOIN cases b ON a.CaseNumber = b.CaseNumber AND a.CD = 1 OR b.CD = 2",
    "SELECT 1 FROM cases WHERE CD BETWEEN 1 AND 2 AND CD = 3 OR CD = 4",
    "SELECT count(*) FILTER (WHERE CD = 1 AND CD = 2 OR CD = 3) FROM cases",
    "SELECT 1 FROM cases WHERE (CD = 1 AND CD = 2 OR CD = 3)",
    "SELECT 1 FROM cases GROUP BY CD HAVING count(*) > 1 AND CD = 1 OR CD = 2",
])
def test_mixed_and_or_is_rejected(ex, sql):
    r = ex.run(sql)
    assert not r.ok and r.error_type == "AMBIGUOUS_LOGIC"
    assert "parentheses" in r.error and r.elapsed_s == 0


@pytest.mark.parametrize("sql", [
    "SELECT 1 FROM cases WHERE CD = 1 AND (CD = 2 OR CD = 3)",
    "SELECT 1 FROM cases WHERE (CD = 1 AND CD = 2) OR CD = 3",
    "SELECT 1 FROM cases WHERE CD BETWEEN 1 AND 2 OR CD = 3",
    "SELECT 1 FROM cases WHERE CD NOT BETWEEN 1 AND 2 AND CD = 3",
    "SELECT 1 FROM cases WHERE RequestType = 'this and that or more' AND CD = 1",
    "SELECT 1 AS \"a and b or c\" FROM cases WHERE CD = 1",
    "SELECT 1 FROM cases WHERE CD = 1 -- AND CD = 2 OR CD = 3\n AND CD = 4",
    "SELECT 1 FROM cases WHERE CD = 1 /* or */ AND CD = 2",
    "SELECT CASE WHEN CD = 1 AND CD = 2 THEN 'x' WHEN CD = 3 OR CD = 4 THEN 'y' END FROM cases WHERE CD = 5 OR CD = 6",
    "SELECT count(*) FILTER (WHERE CD = 1 OR CD = 2), count(*) FILTER (WHERE CD = 3 AND CD = 4) FROM cases",
    "SELECT 1 FROM cases a JOIN cases b ON a.CaseNumber = b.CaseNumber AND a.CD = 1 WHERE a.CD = 2 OR b.CD = 3",
    "SELECT CD = 1 AND CD = 2 AS x, CD = 3 OR CD = 4 AS y FROM cases LIMIT 1",
])
def test_and_or_that_is_not_mixed_runs(ex, sql):
    r = ex.run(sql + ("" if "LIMIT" in sql else " LIMIT 1"))
    assert r.error_type != "AMBIGUOUS_LOGIC", r.error


def test_every_verified_answer_passes_the_and_or_check():
    from citylens.executor import mixed_and_or
    sql = (Path(__file__).resolve().parent.parent / "benchmark" / "answers.sql").read_text(encoding="utf-8")
    stmts = [s for s in duckdb.extract_statements(sql)]
    assert len(stmts) >= 11
    assert [s.query[:80] for s in stmts if mixed_and_or(s.query)] == []
