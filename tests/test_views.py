"""Tests for the DuckDB views (citylens/views.py). Needs data/citylens.duckdb with the views
(scripts/create_views.py). The verified queries in benchmark/answers.sql are the independent check:
written against the raw `cases` table, they must give the same results as the same questions on the views."""
import re
from pathlib import Path

import duckdb
import pytest

from citylens import views
from citylens.executor import DEFAULT_DB, Executor
from citylens.schema import build_schema_text

pytestmark = pytest.mark.skipif(not DEFAULT_DB.exists(), reason="data/citylens.duckdb not built")
ROOT = Path(__file__).resolve().parent.parent
CREW = "('Driver Self Reported', 'Driver Self Report', 'recycLA Service Provider')"


@pytest.fixture(scope="module")
def ex():
    with Executor() as e:
        yield e


@pytest.fixture(scope="module")
def verified():
    """Verified answers.sql statements by question number (Q1–Q11, in file order; Q9b follows Q9)."""
    sql = (ROOT / "benchmark" / "answers.sql").read_text(encoding="utf-8")
    stmts = [s.query for s in duckdb.connect(":memory:").extract_statements(sql)]
    assert len(stmts) == 12
    keys = [1, 2, 3, 4, 5, 6, 7, 8, 9, "9b", 10, 11]
    return dict(zip(keys, stmts))


def one(ex, sql):
    r = ex.run(sql)
    assert r.ok, r.error
    return r.rows


def same(ex, sql_a, sql_b):
    a, b = ex.run(sql_a), ex.run(sql_b)
    assert a.ok and b.ok, (a.error, b.error)
    assert not a.truncated and not b.truncated
    assert a.rows == b.rows


# ---------------------------------------------------------------- the views themselves

def test_views_exist_and_the_locked_executor_reads_them(ex):
    assert set(views.live_definitions(ex)) == set(views.VIEWS)
    assert one(ex, "SELECT count(*) FROM cases") == [(4038274,)]          # the table itself is unchanged


def test_live_definitions_match_views_py(ex):
    """The database holds exactly what citylens/views.py says (compared in DuckDB's own normalized form)."""
    con = duckdb.connect(":memory:")
    con.execute("CREATE TABLE cases (RequestSource VARCHAR, RequestType VARCHAR, Status VARCHAR, "
                "CreatedDate TIMESTAMP, ClosedDate TIMESTAMP, ResolutionCode VARCHAR)")
    views.create_views(con)
    expected = dict(con.execute("SELECT view_name, sql FROM duckdb_views() WHERE NOT internal").fetchall())
    assert views.live_definitions(ex) == expected


def test_resident_cases_drops_only_crew_and_keeps_blank_sources(ex):
    (total, crew, blank), = one(ex, f"SELECT count(*), count(*) FILTER (WHERE RequestSource IN {CREW}), "
                                    "count(*) FILTER (WHERE coalesce(RequestSource, '') = '') FROM cases")
    (res, res_crew, res_blank), = one(ex, f"SELECT count(*), count(*) FILTER (WHERE RequestSource IN {CREW}), "
                                          "count(*) FILTER (WHERE coalesce(RequestSource, '') = '') FROM resident_cases")
    assert crew == 78614 and blank == 1727
    assert res == total - crew and res_crew == 0 and res_blank == blank


def test_resident_complaints_drops_only_the_six_types(ex):
    six = "(" + ", ".join(f"'{v}'" for v in views.NOT_COMPLAINTS) + ")"
    assert set(views.NOT_COMPLAINTS) == {"Information-Only", "Service Not Complete", "Item Pickups",
                                         "Program Research", "Feedback", "Other"}
    (n, bad), = one(ex, f"SELECT count(*), count(*) FILTER (WHERE RequestType IN {six}) FROM resident_complaints")
    (expected,), = one(ex, f"SELECT count(*) FROM resident_cases WHERE RequestType NOT IN {six}")
    assert bad == 0 and n == expected == 1966352


def test_notes_list_the_same_non_complaint_types_as_the_view():
    quirks = (ROOT / "data" / "quirks.md").read_text(encoding="utf-8")
    sec4 = quirks[quirks.index("## 4."):quirks.index("## 5.")]
    in_quirks = set(re.findall(r"^- `([^`]+)` \(", sec4, re.M))
    plain = (ROOT / "data" / "plain_words.md").read_text(encoding="utf-8")
    table = plain[plain.index("## Not complaints"):plain.index("## Other types")]
    in_plain = set(re.findall(r"^\| \*\*([^*]+)\*\*", table, re.M))
    assert in_quirks == in_plain == set(views.NOT_COMPLAINTS)


def test_wait_cases_applies_the_whole_wait_rule(ex):
    codes = ", ".join("'" + c.replace("'", "''") + "'" for c in views.WAIT_EXCLUDED_CODES)
    (n, not_closed, no_date, bad_code, crew, bad_wait), = one(ex, f"""
        SELECT count(*),
               count(*) FILTER (WHERE Status <> 'Closed'),
               count(*) FILTER (WHERE ClosedDate IS NULL),
               count(*) FILTER (WHERE coalesce(ResolutionCode, '') IN ({codes})),
               count(*) FILTER (WHERE RequestSource IN {CREW}),
               count(*) FILTER (WHERE abs(wait_days - date_diff('second', CreatedDate, ClosedDate) / 86400.0) > 1e-9)
        FROM wait_cases""")
    assert n > 0 and not_closed == no_date == bad_code == crew == bad_wait == 0
    (expected,), = one(ex, f"SELECT count(*) FROM resident_cases WHERE Status = 'Closed' AND ClosedDate IS NOT NULL "
                           f"AND coalesce(ResolutionCode, '') NOT IN ({codes})")
    assert n == expected


def test_views_cannot_be_changed_through_the_executor(ex):
    for sql in ("CREATE OR REPLACE VIEW resident_cases AS SELECT * FROM cases", "DROP VIEW wait_cases"):
        r = ex.run(sql)
        assert not r.ok and r.error_type == "NOT_SELECT"
    with pytest.raises(duckdb.Error):                       # read-only even past the SELECT check
        ex.con.execute("CREATE OR REPLACE VIEW resident_cases AS SELECT * FROM cases")


# ---------------------------------------------------------------- the verified answers, on the views

def test_q1_complaints_this_year(ex, verified):
    same(ex, verified[1], """
        WITH c AS (SELECT RequestType FROM resident_complaints
                   WHERE CreatedDate >= TIMESTAMP '2026-01-01' AND CreatedDate < TIMESTAMP '2027-01-01')
        SELECT row_number() OVER (ORDER BY count(*) DESC) AS rank, RequestType, count(*) AS requests,
               round(100.0 * count(*) / (SELECT count(*) FROM c), 1) AS pct_of_complaints
        FROM c GROUP BY RequestType ORDER BY requests DESC LIMIT 10""")


def test_q4_both_pickup_types_last_year(ex, verified):
    same(ex, verified[4], """
        SELECT RequestType, count(*) AS requests_2025_mar28_to_dec31 FROM resident_cases
        WHERE CreatedDate >= TIMESTAMP '2025-01-01' AND CreatedDate < TIMESTAMP '2026-01-01'
          AND RequestType IN ('Illegal Dumping Item Pickup', 'Item Pickups')
        GROUP BY RequestType ORDER BY RequestType""")


def test_q5_streetlights_in_a_zip(ex, verified):
    same(ex, verified[5], """
        SELECT count(*) FILTER (WHERE left(trim(ZipCode), 5) = '90026') AS requests,
               count(*) FILTER (WHERE left(trim(ZipCode), 5) = '90026'
                     AND COALESCE(ResolutionCode, '') IN ('DUP-Duplicate', 'B-Duplicated Request',
                         'CDR-Cancelled - Duplicate Request', 'DUP-Duplicate SR', 'DUP-Duplicated Request',
                         'BD-Duplicated Request')) AS of_which_duplicates
        FROM resident_cases WHERE RequestType = 'Streetlight Repair Services'
          AND CreatedDate >= TIMESTAMP '2026-01-01' AND CreatedDate < TIMESTAMP '2027-01-01'""")


def test_q6_typical_wait_with_open_and_excluded_counts(ex, verified):
    same(ex, verified[6], """
        WITH t AS (SELECT count(*) AS all_requests, count(*) FILTER (WHERE ClosedDate IS NULL) AS still_open
                   FROM resident_cases WHERE RequestType = 'Street Pavement Issues'),
             w AS (SELECT count(*) AS used_for_wait, round(median(wait_days), 1) AS typical_wait_days,
                          round(quantile_cont(wait_days, 0.25), 1) AS p25_days,
                          round(quantile_cont(wait_days, 0.75), 1) AS p75_days
                   FROM wait_cases WHERE RequestType = 'Street Pavement Issues')
        SELECT all_requests, used_for_wait, typical_wait_days, p25_days, p75_days, still_open,
               round(100.0 * still_open / all_requests, 1) AS pct_still_open,
               all_requests - used_for_wait - still_open AS excluded_closed_rows
        FROM t, w""")


def test_q7_wait_by_area_with_separate_totals(ex, verified):
    """Same rows for every area. The verified query orders ties (equal medians) arbitrarily, so compare all
    areas without its LIMIT 20 as a set, plus the order of the ranking key."""
    q7 = verified[7].rstrip().rstrip(";").rstrip()
    assert q7.endswith("LIMIT 20")
    old = ex.run(q7[: -len("LIMIT 20")])
    new = ex.run("""
        WITH w AS (SELECT coalesce(NCName, '(no neighborhood)') AS area, count(*) AS used_for_wait,
                          round(median(wait_days), 1) AS typical_wait_days
                   FROM wait_cases WHERE RequestType = 'Street Pavement Issues' GROUP BY 1),
             t AS (SELECT coalesce(NCName, '(no neighborhood)') AS area, count(*) AS all_requests,
                          count(*) FILTER (WHERE ClosedDate IS NULL) AS still_open
                   FROM resident_cases WHERE RequestType = 'Street Pavement Issues' GROUP BY 1)
        SELECT t.area, coalesce(w.used_for_wait, 0) AS used_for_wait, w.typical_wait_days, t.still_open,
               round(100.0 * t.still_open / t.all_requests, 1) AS pct_still_open,
               coalesce(w.used_for_wait, 0) < 100 AS small_sample
        FROM t LEFT JOIN w USING (area)
        ORDER BY t.area = '(no neighborhood)', small_sample, typical_wait_days DESC NULLS LAST""")
    assert old.ok and new.ok and not old.truncated and not new.truncated
    assert sorted(old.rows) == sorted(new.rows) and len(new.rows) > 20
    key = lambda r: (r[0] == "(no neighborhood)", r[5], r[2])           # noqa: E731
    assert [key(r) for r in old.rows] == [key(r) for r in new.rows]


def test_q8_differs_only_by_the_crew_rows_the_verified_run_kept(ex, verified):
    """The verified Q8 run didn't exclude crew sources; the views do. Same medians and percentages; the
    2026 counts are lower by exactly the crew rows (11 requests, 4 usable waits), 2025 is unchanged."""
    old = {r[0]: r for r in one(ex, verified[8])}
    new = {r[0]: r for r in one(ex, """
        WITH t AS (SELECT year(CreatedDate) AS yr, count(*) AS all_requests,
                          count(*) FILTER (WHERE ClosedDate IS NULL) AS still_open,
                          count(*) FILTER (WHERE ResolutionCode = 'QC-Item Not Out') AS item_not_out
                   FROM resident_cases WHERE RequestType = 'Illegal Dumping Item Pickup'
                     AND month(CreatedDate) BETWEEN 4 AND 11 AND year(CreatedDate) IN (2025, 2026) GROUP BY 1),
             w AS (SELECT year(CreatedDate) AS yr, count(*) AS used_for_wait, median(wait_days) AS m
                   FROM wait_cases WHERE RequestType = 'Illegal Dumping Item Pickup'
                     AND month(CreatedDate) BETWEEN 4 AND 11 AND year(CreatedDate) IN (2025, 2026) GROUP BY 1)
        SELECT t.yr, t.all_requests, w.used_for_wait, round(w.m, 2),
               round(100.0 * t.still_open / t.all_requests, 2), round(100.0 * t.item_not_out / t.all_requests, 1)
        FROM t JOIN w USING (yr) ORDER BY t.yr""")}
    assert set(old) == set(new) == {2025, 2026}
    for yr, (d_req, d_wait) in {2025: (0, 0), 2026: (11, 4)}.items():
        o, n = old[yr], new[yr]
        assert (o[1] - n[1], o[2] - n[2]) == (d_req, d_wait)
        assert o[3:] == n[3:]                                  # median, % still open, % item not out


def test_q9_resident_graffiti_trend(ex, verified):
    same(ex, verified[9], """
        WITH a AS (SELECT year(CreatedDate) AS y, count(*) AS n FROM cases
                   WHERE RequestType = 'Graffiti Removal' AND month(CreatedDate) BETWEEN 4 AND 11 GROUP BY 1),
             r AS (SELECT year(CreatedDate) AS y, count(*) AS n FROM resident_cases
                   WHERE RequestType = 'Graffiti Removal' AND month(CreatedDate) BETWEEN 4 AND 11 GROUP BY 1)
        SELECT a.y AS year_apr_to_nov, a.n AS all_graffiti, coalesce(r.n, 0) AS resident_reports
        FROM a LEFT JOIN r USING (y) ORDER BY 1""")


def test_q10_complaints_in_an_area(ex, verified):
    same(ex, verified[10], """
        WITH c AS (SELECT RequestType FROM resident_complaints WHERE NCName = 'VAN NUYS NC')
        SELECT row_number() OVER (ORDER BY count(*) DESC) AS rank, RequestType, count(*) AS requests,
               round(100.0 * count(*) / (SELECT count(*) FROM c), 1) AS pct
        FROM c GROUP BY RequestType ORDER BY requests DESC LIMIT 10""")


# ---------------------------------------------------------------- the quirks.md §8 pattern

def _quirks_sql_blocks():
    text = (ROOT / "data" / "quirks.md").read_text(encoding="utf-8")
    sec = text[text.index("## 8."):text.index("## 9.")]
    return re.findall(r"```sql\n(.*?)```", sec, re.S)


def test_quirks_wait_examples_run_as_written(ex):
    blocks = _quirks_sql_blocks()
    assert len(blocks) == 2 and all("<request type>" in b for b in blocks)
    for b in blocks:
        r = ex.run(b)
        assert r.ok, r.error                                   # the placeholder matches no rows, but it runs


def test_quirks_area_pattern_does_not_double_count(ex):
    area = _quirks_sql_blocks()[1].replace("<request type>", "Dead Animal Removal")
    r = ex.run(area)
    assert r.ok and r.row_count > 10 and not r.truncated
    cols = r.columns
    total_requests = sum(row[cols.index("all_requests")] for row in r.rows)
    total_waits = sum(row[cols.index("used_for_wait")] for row in r.rows)
    assert [(total_requests,)] == one(ex, "SELECT count(*) FROM resident_cases WHERE RequestType = 'Dead Animal Removal'")
    assert [(total_waits,)] == one(ex, "SELECT count(*) FROM wait_cases WHERE RequestType = 'Dead Animal Removal'")


def test_quirks_no_longer_repeats_the_lists_in_sql():
    for b in _quirks_sql_blocks():
        assert "Driver Self" not in b and "DUP-Duplicate" not in b and "Information-Only" not in b


# ---------------------------------------------------------------- what the agents and readers see

def test_schema_text_shows_every_view_with_its_live_definition(ex):
    text = build_schema_text(ex)
    live = views.live_definitions(ex)
    for name in views.VIEWS:
        assert f"- {name}: " in text and live[name].strip().rstrip(";") in text


def test_views_used_finds_names_and_their_dependencies():
    assert views.views_used("SELECT median(wait_days) FROM wait_cases") == ["resident_cases", "wait_cases"]
    assert views.views_used("select * from RESIDENT_COMPLAINTS") == ["resident_cases", "resident_complaints"]
    assert views.views_used("SELECT * FROM cases WHERE x = 'wait_cases' -- resident_cases") == []
    assert views.views_used("SELECT resident_cases_x, my_wait_cases FROM cases") == []


def test_show_your_work_prints_the_full_rule():
    lines = "\n".join(views.show_your_work("SELECT count(*) FROM wait_cases"))
    assert "CREATE VIEW wait_cases AS" in lines and "CREATE VIEW resident_cases AS" in lines
    assert "'QC-Item Not Out'" in lines and "'recycLA Service Provider'" in lines
    assert views.show_your_work("SELECT count(*) FROM cases") == []
