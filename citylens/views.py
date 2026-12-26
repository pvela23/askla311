"""DuckDB views that hold the rules the Analyst used to copy into every query.

One place for each rule (data/quirks.md explains why it exists):
  resident_cases       cases without crew and contractor sources (quirks §6); blank sources kept
  resident_complaints  resident_cases without the non-complaint types (quirks §4)
  wait_cases           resident_cases that are usable for wait times (quirks §8), with wait_days

The views are created by scripts/create_views.py (also run at the end of scripts/load_duckdb.py) on a
write connection. The app's executor is read-only and only reads them. The schema text the agents see,
and "Show your work" in run reports, show each view's definition.
"""
from __future__ import annotations

import re
from typing import Any

CREW_SOURCES = ("Driver Self Reported", "Driver Self Report", "recycLA Service Provider")
NOT_COMPLAINTS = ("Information-Only", "Service Not Complete", "Item Pickups", "Program Research", "Feedback", "Other")
WAIT_EXCLUDED_CODES = (
    # duplicates
    "DUP-Duplicate", "B-Duplicated Request", "CDR-Cancelled - Duplicate Request", "DUP-Duplicate SR",
    "IPR-Issue Previously Resolved by a previous SR", "DUP-Duplicated Request",
    "CA10-CA - Cancelled - Resubmittal of the same barrier by the same individual.", "BD-Duplicated Request",
    "D-Close SR due to duplicate request. Company provides duplicate request Ref no in comment area.",
    # another request or visit already covered it
    "ASG-Already Serviced", "ASD-Already Serviced",
    # referred elsewhere
    "1003-Referral to External Department", "C-Report has been referred out.",
    # crew arrived, item gone: nothing was done
    "QC-Item Not Out",
)


def _list(values: tuple[str, ...], indent: str = "    ") -> str:
    return (",\n" + indent).join("'" + v.replace("'", "''") + "'" for v in values)


# name -> (one-line description for the schema text, SELECT that defines it). Order matters: later views
# are built on earlier ones.
VIEWS: dict[str, tuple[str, str]] = {
    "resident_cases": (
        "every request except crew and contractor self-reports (quirks §6); rows with a blank source are kept. "
        "Same columns as cases.",
        "SELECT *\nFROM cases\nWHERE coalesce(RequestSource, '') NOT IN (\n    " + _list(CREW_SOURCES) + "\n)",
    ),
    "resident_complaints": (
        "resident_cases without the six types that aren't complaints (quirks §4): Information-Only, "
        "Service Not Complete, Item Pickups, Program Research, Feedback and Other. Same columns as cases.",
        "SELECT *\nFROM resident_cases\nWHERE RequestType NOT IN (\n    " + _list(NOT_COMPLAINTS) + "\n)",
    ),
    "wait_cases": (
        "one row per resident request usable for wait times under the wait-time rule (quirks §8): Closed, "
        "with a ClosedDate, and not closed as a duplicate, already serviced, referred or item not out. "
        "Same columns as cases plus wait_days (DOUBLE, days from CreatedDate to ClosedDate). Still-open and "
        "item-not-out requests are NOT in it: count those from resident_cases.",
        "SELECT *, date_diff('second', CreatedDate, ClosedDate) / 86400.0 AS wait_days\nFROM resident_cases\n"
        "WHERE Status = 'Closed'\n  AND ClosedDate IS NOT NULL\n  AND coalesce(ResolutionCode, '') NOT IN (\n    "
        + _list(WAIT_EXCLUDED_CODES) + "\n  )",
    ),
}

_NAME_RE = re.compile(r"\b(" + "|".join(VIEWS) + r")\b", re.I)
_FROM_RE = {name: set(re.findall(r"\b(" + "|".join(VIEWS) + r")\b", sql)) - {name} for name, (_, sql) in VIEWS.items()}


def create_views(con: Any) -> list[str]:
    """CREATE OR REPLACE every view on a write connection. Touches no table. Returns the names."""
    for name, (_, sql) in VIEWS.items():
        con.execute(f"CREATE OR REPLACE VIEW {name} AS\n{sql}")
    return list(VIEWS)


def _strip_strings_and_comments(sql: str) -> str:
    sql = re.sub(r"--[^\n]*", " ", sql)
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.S)
    return re.sub(r"'(?:[^']|'')*'", "''", sql)


def views_used(sql: str) -> list[str]:
    """Views a query reads, plus the views those are built on, in definition order."""
    found = {m.group(1).lower() for m in _NAME_RE.finditer(_strip_strings_and_comments(sql or ""))}
    todo = list(found)
    while todo:
        for dep in _FROM_RE[todo.pop()]:
            if dep not in found:
                found.add(dep)
                todo.append(dep)
    return [v for v in VIEWS if v in found]


def show_your_work(sql: str) -> list[str]:
    """Markdown lines with the full rule behind every view a query used (empty if it used none)."""
    used = views_used(sql)
    if not used:
        return []
    out = ["", "Views used (the full rule each one applies):"]
    for v in used:
        out += ["", f"`{v}`: {VIEWS[v][0]}", "", "```sql", f"CREATE VIEW {v} AS", VIEWS[v][1], "```"]
    return out


def live_definitions(ex: Any) -> dict[str, str]:
    """View name -> the SQL DuckDB has stored for it, read through the (read-only) executor."""
    r = ex.run("SELECT view_name, sql FROM duckdb_views() WHERE NOT internal ORDER BY view_name")
    return dict(r.rows) if r.ok else {}
