"""Profile the raw 311 CSVs and the loaded `cases` table.

Usage:  .venv/bin/python scripts/profile_data.py
"""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
DB = ROOT / "data" / "citylens.duckdb"
TS = "'%Y %b %d %I:%M:%S %p'"      # Cases exports: "2026 Jan 01 12:00:31 AM"
TS_OLD = "'%m/%d/%Y %I:%M:%S %p'"  # old SR export: "01/01/2025 12:03:10 AM"

FILES = {
    "h73f-gn57  old SR system 2025 (not loaded)": (RAW / "h73f-gn57.csv", "SRNumber", TS_OLD),
    "73a2-6ar5  Cases Mar-Dec 2025": (RAW / "73a2-6ar5.csv", "CaseNumber", TS),
    "2cy6-i7zn  Cases 2026": (RAW / "2cy6-i7zn.csv", "CaseNumber", TS),
}


def show(con, title, sql):
    print(f"\n### {title}")
    rel = con.sql(sql)
    cols = rel.columns
    rows = rel.fetchall()
    widths = [max(len(str(c)), *(len(str(r[i])) for r in rows)) if rows else len(c) for i, c in enumerate(cols)]
    print(" | ".join(str(c).ljust(w) for c, w in zip(cols, widths)))
    print("-|-".join("-" * w for w in widths))
    for r in rows:
        print(" | ".join(str(v).ljust(w) for v, w in zip(r, widths)))


def main() -> None:
    con = duckdb.connect(str(DB), read_only=True)

    # 1. Raw files: row counts, date range, unparseable dates
    parts = []
    for label, (path, idcol, fmt) in FILES.items():
        parts.append(f"""
            SELECT '{label}' AS file, count(*) AS rows,
                   count(DISTINCT {idcol}) AS distinct_ids,
                   min(try_strptime(CreatedDate, {fmt})) AS min_created,
                   max(try_strptime(CreatedDate, {fmt})) AS max_created,
                   count(*) FILTER (WHERE CreatedDate IS NOT NULL
                                      AND try_strptime(CreatedDate, {fmt}) IS NULL) AS unparsed_dates
            FROM read_csv('{path}', header=true, all_varchar=true)""")
    show(con, "Raw files", " UNION ALL ".join(parts))

    # 2. Overlap between old 2025 and new Cases Mar-Dec 2025
    old, new = RAW / "h73f-gn57.csv", RAW / "73a2-6ar5.csv"
    show(con, "Old vs new 2025: rows per month by system", f"""
        WITH o AS (SELECT date_trunc('month', try_strptime(CreatedDate, {TS_OLD})) m FROM read_csv('{old}', header=true, all_varchar=true)),
             n AS (SELECT date_trunc('month', try_strptime(CreatedDate, {TS})) m FROM read_csv('{new}', header=true, all_varchar=true))
        SELECT coalesce(o.m, n.m)::DATE AS month, o.c AS old_rows, n.c AS new_rows
        FROM (SELECT m, count(*) c FROM o GROUP BY m) o
        FULL JOIN (SELECT m, count(*) c FROM n GROUP BY m) n ON o.m = n.m
        ORDER BY month""")
    show(con, "Old vs new 2025: overlapping date window and shared IDs", f"""
        WITH o AS (SELECT SRNumber id, try_strptime(CreatedDate, {TS_OLD}) d FROM read_csv('{old}', header=true, all_varchar=true)),
             n AS (SELECT CaseNumber id, try_strptime(CreatedDate, {TS}) d FROM read_csv('{new}', header=true, all_varchar=true))
        SELECT (SELECT min(d) FROM n) AS new_starts, (SELECT max(d) FROM o) AS old_ends,
               (SELECT count(*) FROM o WHERE d >= (SELECT min(d) FROM n)) AS old_rows_after_new_start,
               (SELECT count(*) FROM n WHERE d <= (SELECT max(d) FROM o)) AS new_rows_before_old_end,
               (SELECT count(*) FROM o JOIN n USING (id)) AS shared_ids""")

    # 3. Loaded table
    show(con, "cases: rows by source dataset", """
        SELECT SourceDataset, count(*) rows, count(DISTINCT CaseNumber) distinct_case_numbers,
               min(CreatedDate) min_created, max(CreatedDate) max_created
        FROM cases GROUP BY 1 ORDER BY 1""")
    show(con, "cases: duplicate CaseNumbers across the table", """
        SELECT count(*) AS case_numbers_appearing_more_than_once
        FROM (SELECT CaseNumber FROM cases GROUP BY 1 HAVING count(*) > 1)""")

    cols = [r[0] for r in con.execute("SELECT column_name FROM information_schema.columns WHERE table_name='cases' ORDER BY ordinal_position").fetchall()]
    types = dict(con.execute("SELECT column_name, data_type FROM information_schema.columns WHERE table_name='cases'").fetchall())
    empty_expr = ", ".join(
        f"round(100.0 * count(*) FILTER (WHERE \"{c}\" IS NULL"
        + (f" OR trim(\"{c}\") = ''" if types[c] == "VARCHAR" else "")
        + (f" OR \"{c}\" = 0" if c in ("Latitude", "Longitude") else "")
        + f") / count(*), 2) AS \"{c}\""
        for c in cols
    )
    row = con.execute(f"SELECT {empty_expr} FROM cases").fetchall()[0]
    print("\n### cases: columns, type, % empty (Latitude/Longitude: empty or 0)")
    for c, v in zip(cols, row):
        print(f"{c:28} {types[c]:10} {v:6.2f}%")

    show(con, "Top 30 RequestType (API field: type)", """
        SELECT RequestType, count(*) n, round(100.0*count(*)/sum(count(*)) OVER (), 2) pct
        FROM cases GROUP BY 1 ORDER BY n DESC LIMIT 30""")
    show(con, "Distinct RequestType count", "SELECT count(DISTINCT RequestType) FROM cases")
    for col, api in [("Status", "status"), ("RequestSource", "origin"),
                     ("ResolutionCode", "resolution_code__c"), ("ReasonCode", "reason_code__c")]:
        show(con, f"Distinct {col} (API field: {api})", f"""
            SELECT {col}, count(*) n, round(100.0*count(*)/sum(count(*)) OVER (), 2) pct
            FROM cases GROUP BY 1 ORDER BY n DESC""")


if __name__ == "__main__":
    main()
