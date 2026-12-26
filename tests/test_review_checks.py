"""Unit tests for the Reviewer v2 code checks (no database, no API)."""
import datetime as dt

from citylens import review_checks as rc

COV = (dt.date(2025, 3, 28), dt.date(2026, 12, 21))


def run(sql, cols, *rows, ok=True):
    lines = [f"{len(rows)} row(s) returned in 0.01s", " | ".join(cols)] + [" | ".join(map(str, r)) for r in rows]
    return {"sql": sql, "ok": ok, "result_text": "\n".join(lines), "purpose": "t"}


AREAS = run("SELECT NCName, median(w) AS typical_wait_days FROM t GROUP BY 1", ["NCName", "typical_wait_days"],
            ["MID CITY NC", 15.0], ["PICO NC", 11.1], ["WESTLAKE NC", 10.2], ["VENICE NC", 8.4])


def unmatched(answer, runs, q="question"):
    return [u["number"] for u in rc.check_numbers(answer, q, runs)["unmatched"]]


# ---------------------------------------------------------------- check 1: numbers

def test_q7_style_citywide_claim_from_area_rows_is_flagged():
    a = "**Answer:** Mid City NC waits longest (15 days). Citywide, the typical wait is about 10–11 days."
    res = rc.check_numbers(a, "q", [AREAS])
    flagged = {u["number"]: u["reason"] for u in res["unmatched"]}
    assert set(flagged) == {"10", "11"}
    assert all("citywide" in r and "no query computed that level" in r for r in flagged.values())


def test_same_citywide_claim_passes_when_a_citywide_query_returned_it():
    city = run("SELECT median(w) AS typical_wait_days FROM t", ["typical_wait_days"], [10.6])
    a = "**Answer:** Mid City NC waits longest (15 days). Citywide, the typical wait is about 10–11 days."
    assert unmatched(a, [AREAS, city]) == []
    assert unmatched("Citywide, the typical wait is 10.6 days.", [AREAS, city]) == []


def test_number_in_no_result_is_flagged_even_with_a_unit():
    assert unmatched("The typical wait is 6 days.", [AREAS]) == ["6"]


def test_scope_clause_ends_at_but():
    a = "Citywide, the wait is 10.6 days, but 15 days in Mid City NC."
    city = run("SELECT median(w) AS w FROM t", ["w"], [10.6])
    assert unmatched(a, [AREAS, city]) == []


def test_overall_claim_that_names_its_row_passes():
    months = run("SELECT month, n FROM t", ["month_start", "total_requests"],
                 ["2025-07-01", 219736], ["2026-03-01", 218736])
    assert unmatched("July 2025 was the busiest month overall (219,736 requests).", [months]) == []


def test_rounding_scales_and_percent_forms_pass():
    r = run("SELECT …", ["channel", "n", "share"], ["App or website", 1884246, 0.629], ["Phone", 1097238, 0.366])
    a = ("About 1.88 million reports came by app or website (62.9%), against 1.1 million calls (36.6%). "
         "App or website is roughly 1.9M.")
    assert unmatched(a, [r]) == []


def test_trailing_zero_rounding_passes():
    r = run("SELECT …", ["src", "n"], ["crew", 44171], ["residents", 128199])
    assert unmatched("Crews added 44,000 entries; residents filed 128,000.", [r]) == []


def test_same_column_arithmetic_passes():
    yoy = run("SELECT yr, n, wait FROM t", ["yr", "resident_reports", "median_wait"],
              [2025, 143411, 2.9], [2026, 128199, 1.8])
    a = "Resident reports fell 10.6% (143,411 → 128,199), and the wait fell by 1.1 days."
    assert unmatched(a, [yoy]) == []


def test_same_row_share_passes():
    r = run("SELECT …", ["yr", "total", "still_open"], [2025, 318609, 7169])
    assert unmatched("7,169 requests (2.2%) are still open.", [r]) == []


def test_arithmetic_across_two_queries_is_not_supported():
    a = run("SELECT …", ["wait"], [2.9])
    b = run("SELECT …", ["wait"], [1.8])
    assert unmatched("The wait improved by 38%.", [a, b]) == ["38%"]


def test_other_row_as_total_minus_rows_shown_passes():
    r = run("SELECT …", ["src", "n"], ["Self Service", 1000], ["Call", 600], ["Email", 30], ["Chat", 20])
    a = "| Channel | Reports |\n|---|---|\n| App or website | 1,000 |\n| Phone | 600 |\n| Other | 50 |"
    assert unmatched(a, [r]) == []


def test_non_measurements_are_skipped():
    r = run("SELECT count(*) AS n FROM t", ["n"], [714])
    a = ("**Answer:** 714 streetlight reports in ZIP 90026 from Mar 28, 2025 to 2026‑12‑21 (#1 type, top 10 list). "
         "The first 3 months are missing.\n1. Streetlight Repair Services\n\n**Date range used:** 2026-01-01 to 2026-12-21")
    res = rc.check_numbers(a, "streetlights near 90026 this yr", [r])
    assert res["unmatched"] == []
    reasons = {x[1] for x in res["skipped"]}
    assert {"ZIP", "date", "day of month", "year", "top N", "calendar span", "list rank"} <= reasons | {"from the question"}


def test_rank_column_numbers_are_skipped():
    r = run("SELECT …", ["type", "n"], ["A", 500], ["B", 400], ["C", 300])
    a = "| Rank | Type | Requests |\n|---|---|---|\n| 1 | A | 500 |\n| 2 | B | 400 |\n| 3 | C | 300 |"
    assert unmatched(a, [r]) == []


def test_numbers_only_in_notes_or_sql_are_passed_on():
    r = run("SELECT n FROM t WHERE x >= 100", ["n"], [5])
    res = rc.check_numbers("About 369,031 requests are missing. Areas need at least 100 requests.", "q", [r])
    reasons = {u["number"]: u["reason"] for u in res["unmatched"]}
    assert "notes files" in reasons["369,031"] and "SQL text" in reasons["100"]


def test_question_numbers_and_headline_marking():
    r = run("SELECT …", ["n"], [361667])
    res = rc.check_numbers("**Answer:** 361,667 reports in 2025.\n\n**Details:** 42 more.", "q", [r])
    assert [s["number"] for s in res["supported"] if s["headline"]] == ["361,667"]
    assert [u["number"] for u in res["unmatched"]] == ["42"]


# ---------------------------------------------------------------- units

def test_unit_kinds_of_headers_and_columns():
    assert rc.unit_kind("pct_still_open") == "percent" and rc.unit_kind("Median wait (days)") == "duration"
    assert rc.unit_kind("typical_wait_days") == "duration" and rc.unit_kind("total_requests") == "count"
    assert rc.unit_kind("Closed requests used for wait time") is None          # names two kinds: unclear
    assert rc.unit_kind("year") is None


def test_percent_matching_only_a_days_column_is_flagged():
    a = "In Mid City NC, 15% of requests are still open."
    res = rc.check_numbers(a, "q", [AREAS])                     # 15.0 exists, but as typical_wait_days
    assert [u["number"] for u in res["unmatched"]] == ["15%"]
    assert "different kind of unit" in res["unmatched"][0]["reason"] and "typical_wait_days" in res["unmatched"][0]["reason"]


def test_days_matching_only_a_count_column_is_flagged_and_right_column_passes():
    r = run("SELECT …", ["NCName", "still_open", "typical_wait_days"], ["MID CITY NC", 12, 15.0], ["PICO NC", 9, 11.1])
    assert unmatched("Mid City NC waits 12 days.", [r]) == ["12"]               # 12 is a count of open requests
    assert unmatched("Mid City NC waits 15 days, with 12 requests still open.", [r]) == []


def test_percent_range_needs_a_percent_column():
    pct = run("SELECT …", ["NCName", "pct_still_open"], ["MID CITY NC", 14.5], ["PICO NC", 5.3])
    assert unmatched("In these areas, 5–15% of requests are still open.", [pct]) == []
    assert unmatched("In these areas, 12–16% of requests are still open.", [AREAS]) == ["12", "16%"]          # the low end is shown as written


def test_bare_number_takes_the_column_kind_and_unknown_column_is_unclear():
    assert unmatched("Mid City NC: 15.", [AREAS]) == []                          # nothing contradicts days
    r = run("SELECT …", ["label", "v"], ["a", 388])
    res = rc.check_numbers("388 rows were left out.", "q", [r])
    assert res["unmatched"] == [] and [u["number"] for u in res["unit_unclear"]] == ["388"]
    assert "kind of unit is unclear" in rc.format_findings(
        {"numbers": res, "omissions": [], "dates": [], "rankings": []})


def test_answer_table_header_sets_the_unit():
    a = "| Area | Still open (%) |\n|---|---|\n| Mid City NC | 15 |"
    assert unmatched(a, [AREAS]) == ["15"]
    a = "| Area | Median wait (days) |\n|---|---|\n| Mid City NC | 15 |"
    assert unmatched(a, [AREAS]) == []


# ---------------------------------------------------------------- check 2: omissions

DUMP = run("SELECT count(*) FROM cases WHERE RequestType = 'Illegal Dumping Item Pickup'", ["n"], [361667])


def test_related_type_left_out_is_flagged():
    q = "how many times did someone report a mattress dumped on the street"
    found = rc.check_omissions(q, "There were 361,667 Illegal Dumping Item Pickup reports.", [DUMP])
    assert [f["type"] for f in found] == ["Item Pickups"] and "mattress" in found[0]["phrase"]


def test_related_type_named_passes():
    q = "how many times did someone report a mattress dumped on the street"
    a = "361,667 Illegal Dumping Item Pickup reports. Scheduled bulky pickups (Item Pickups) are separate."
    assert rc.check_omissions(q, a, [DUMP]) == []


def test_single_mapping_and_paraphrase_pass():
    pothole = run("SELECT … WHERE RequestType = 'Street Pavement Issues'", ["n"], [5])
    assert rc.check_omissions("how long does it take to fix a pothole", "Pavement repairs take 6 days.", [pothole]) == []


def test_declines_are_not_checked():
    assert rc.check_omissions("mattress dumped on the street", "I can't answer that.", []) == []


# ---------------------------------------------------------------- check 4: dates

def dates(sql, stated):
    return rc.check_dates(f"**Answer:** x\n\n**Date range used:** {stated}", [run(sql, ["n"], [1])], COV)


def test_date_only_inclusive_end_is_flagged():
    f = dates("SELECT count(*) FROM cases WHERE CreatedDate >= '2026-01-01' AND CreatedDate <= '2026-12-21'",
              "2026-01-01 to 2026-12-21")
    assert any("drops 2026-12-21" in x for x in f) and any("doesn't match" in x for x in f)


def test_between_with_date_only_end_is_flagged():
    f = dates("SELECT 1 FROM cases WHERE CreatedDate BETWEEN '2026-01-01' AND '2026-12-21'", "Jan 1 – Dec 21, 2026")
    assert any("BETWEEN" in x for x in f)


def test_half_open_filter_matching_stated_range_passes():
    assert dates("SELECT 1 FROM cases WHERE CreatedDate >= '2026-01-01' AND CreatedDate < '2026-12-22'",
                 "Jan 1 – Dec 21, 2026") == []
    assert dates("SELECT 1 FROM cases WHERE CreatedDate >= '2025-01-01' AND CreatedDate < '2026-01-01'",
                 "March 28, 2025 – December 31, 2025") == []          # capped to the data's first day


def test_stated_range_that_differs_from_filter_is_flagged():
    f = dates("SELECT 1 FROM cases WHERE CreatedDate >= '2026-01-01' AND CreatedDate < '2026-12-22'",
              "2025-03-28 to 2026-12-21")
    assert len(f) == 1 and "doesn't match" in f[0]


def test_same_months_by_extract_matches_two_stated_ranges():
    sql = ("SELECT 1 FROM cases WHERE EXTRACT(MONTH FROM CreatedDate) BETWEEN 4 AND 11 "
           "AND EXTRACT(YEAR FROM CreatedDate) IN (2025, 2026)")
    assert dates(sql, "April 1 – November 30, 2025 and April 1 – November 30, 2026") == []
    assert dates(sql, "April–November 2025 and April–November 2026") == []


def test_cast_to_date_and_unreadable_filters_stay_silent():
    assert dates("SELECT 1 FROM cases WHERE CAST(CreatedDate AS DATE) <= '2026-12-21'", "Jan 1 – Dec 21, 2026") == []
    assert dates("SELECT 1 FROM cases WHERE date_trunc('week', CreatedDate) = '2026-12-14'", "Dec 14 – Dec 20, 2026") == []


def test_unfiltered_query_matches_full_coverage():
    assert dates("SELECT date_trunc('month', CreatedDate) AS m, count(*) FROM cases GROUP BY 1",
                 "2025-03-28 to 2026-12-21") == []


# ---------------------------------------------------------------- check 5: rankings

MONTHS = run("SELECT …", ["month_start", "total_requests"],
             ["2025-07-01", 219736], ["2026-03-01", 218736], ["2026-06-01", 202377], ["2025-08-01", 200910],
             ["2026-07-01", 195202], ["2025-11-01", 161708])


def test_table_skipping_higher_rows_is_flagged():
    a = "| Month | Requests |\n|---|---|\n| Jul 2025 | 219,736 |\n| Mar 2026 | 218,736 |\n| Aug 2025 | 200,910 |"
    f = rc.check_rankings(a, [MONTHS])
    assert len(f) == 1 and "1 more row(s)" in f[0] and "2026-06-01" in f[0] and "202377" in f[0]


def test_complete_top_rows_pass():
    a = "| Month | Requests |\n|---|---|\n| Jul 2025 | 219,736 |\n| Mar 2026 | 218,736 |\n| Jun 2026 | 202,377 |"
    assert rc.check_rankings(a, [MONTHS]) == []


def test_time_series_and_short_tables_are_not_rankings():
    series = "| Month | Requests |\n|---|---|\n| Jul 2025 | 219,736 |\n| Aug 2025 | 200,910 |\n| Nov 2025 | 161,708 |"
    two = "| Month | Requests |\n|---|---|\n| Jul 2025 | 219,736 |\n| Jul 2026 | 195,202 |"
    assert rc.check_rankings(series, [MONTHS]) == [] and rc.check_rankings(two, [MONTHS]) == []


def test_findings_text_lists_every_section():
    text = rc.format_findings(rc.run_all("q", "**Answer:** 6 days.", [AREAS], COV))
    for h in ("Numbers without support", "Related request types", "Date filters", "Ranked tables"):
        assert h in text


# ---------------------------------------------------------------- queries on the views (citylens/views.py)
# The checks read date filters, result numbers and answer tables, never the table name, so a query on
# resident_cases / resident_complaints / wait_cases is checked exactly like one on cases.

def test_dates_on_views_are_checked_like_cases():
    ok = "SELECT median(wait_days) FROM wait_cases WHERE CreatedDate >= '2026-01-01' AND CreatedDate < '2026-12-22'"
    assert dates(ok, "Jan 1 – Dec 21, 2026") == []
    bad = "SELECT count(*) FROM resident_complaints WHERE CreatedDate >= '2026-01-01' AND CreatedDate <= '2026-12-21'"
    f = dates(bad, "2026-01-01 to 2026-12-21")
    assert any("drops 2026-12-21" in x for x in f) and any("doesn't match" in x for x in f)


def test_citywide_vs_area_numbers_on_views():
    areas = run("SELECT coalesce(NCName, '(no neighborhood)') AS area, median(wait_days) AS typical_wait_days "
                "FROM wait_cases WHERE RequestType = 'X' GROUP BY 1", ["area", "typical_wait_days"],
                ["MID CITY NC", 15.0], ["PICO NC", 11.1], ["WESTLAKE NC", 10.2])
    city = run("SELECT median(wait_days) AS typical_wait_days FROM wait_cases WHERE RequestType = 'X'",
               ["typical_wait_days"], [6.2])
    a = "**Answer:** Mid City NC waits longest (15 days). Citywide, the typical wait is about 10–11 days."
    assert set(unmatched(a, [areas])) == {"10", "11"}                    # area rows can't back a citywide claim
    assert unmatched("**Answer:** Citywide, the typical wait is 6.2 days.", [areas, city]) == []


def test_rankings_on_views():
    top = run("SELECT RequestType, count(*) AS requests FROM resident_complaints GROUP BY 1 ORDER BY 2 DESC",
              ["RequestType", "requests"], ["Illegal Dumping Item Pickup", 465720], ["Graffiti Removal", 189306],
              ["Homeless Encampment", 98296], ["Street Pavement Issues", 46522])
    skip = ("| Type | Requests |\n|---|---|\n| Illegal Dumping Item Pickup | 465,720 |\n| Graffiti Removal | 189,306 |"
            "\n| Street Pavement Issues | 46,522 |")
    f = rc.check_rankings(skip, [top])
    assert len(f) == 1 and "98296" in f[0]
    full = ("| Type | Requests |\n|---|---|\n| Illegal Dumping Item Pickup | 465,720 |\n| Graffiti Removal | 189,306 |"
            "\n| Homeless Encampment | 98,296 |")
    assert rc.check_rankings(full, [top]) == []


def test_omissions_are_stricter_when_a_view_hides_the_excluded_types():
    """A pasted exclusion list names 'Item Pickups' in the SQL, which used to count as naming it; a view
    doesn't, so the answer itself must name the related type."""
    q = "how many times did someone report a mattress dumped on the street"
    a = "There were 361,667 Illegal Dumping Item Pickup reports."
    pasted = run("SELECT count(*) AS n FROM cases WHERE RequestType NOT IN "
                 "('Information-Only', 'Service Not Complete', 'Item Pickups') AND RequestType = "
                 "'Illegal Dumping Item Pickup'", ["n"], [361667])
    view = run("SELECT count(*) AS n FROM resident_complaints WHERE RequestType = 'Illegal Dumping Item Pickup'",
               ["n"], [361667])
    assert rc.check_omissions(q, a, [pasted]) == []
    assert [f["type"] for f in rc.check_omissions(q, a, [view])] == ["Item Pickups"]


def test_omission_check_ignores_the_not_complaints_table():
    rows = rc.load_plain_words()
    assert not any(set(r["types"]) & {"Program Research", "Feedback", "Other", "Information-Only"} for r in rows)
    found = rc.check_omissions("how many times did someone report a mattress dumped on the street last year",
                               "Illegal Dumping Item Pickup: 1,234", [{"sql": "SELECT 1"}])
    assert [f["type"] for f in found] == ["Item Pickups"]
