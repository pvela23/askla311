"""Load the MyLA311 "Cases" exports (new system, Mar 2025 onward) into one DuckDB table.

Usage:  .venv/bin/python scripts/load_duckdb.py

Inputs  (data/raw, from https://data.lacity.org/api/v3/views/<id>/export.csv):
  73a2-6ar5.csv  MyLA311 Cases March 2025 to December 2025
  2cy6-i7zn.csv  MyLA311 Cases 2026
  (h73f-gn57.csv, the old-schema 2025 file, is kept in data/raw but NOT loaded.)

Output: data/citylens.duckdb, table `cases`, plus the views from citylens/views.py
(scripts/create_views.py, run at the end).
Every CSV column is read as text first, then cast explicitly, so nothing is silently
mangled by type sniffing (e.g. ZIPs exported as "90,027", case numbers with leading zeros).
"""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
DB = ROOT / "data" / "citylens.duckdb"

SOURCES = {
    "cases_2025_mar_dec": RAW / "73a2-6ar5.csv",
    "cases_2026": RAW / "2cy6-i7zn.csv",
}

# Export date format, e.g. "2026 Jan 01 12:00:31 AM"
TS = "'%Y %b %d %I:%M:%S %p'"


def ts(col: str) -> str:
    return f"try_strptime({col}, {TS}) AS {col}"


def main() -> None:
    for p in SOURCES.values():
        if not p.exists():
            raise SystemExit(f"missing {p}")

    con = duckdb.connect(str(DB))
    union = " UNION ALL BY NAME ".join(
        f"SELECT *, '{name}' AS SourceDataset FROM read_csv('{path}', header=true, all_varchar=true)"
        for name, path in SOURCES.items()
    )
    con.execute(f"""
        CREATE OR REPLACE TABLE cases AS
        WITH raw AS ({union})
        SELECT
            CaseNumber,
            {ts('CreatedDate')},
            {ts('UpdatedDate')},
            {ts('ServiceDate')},
            {ts('ClosedDate')},
            {ts('DateServiceRendered')},
            RequestType, Status, ActionTaken, ReasonCode, ResolutionCode,
            Owner, AssignTo, RequestSource, CreatedByUserOrganization,
            try_cast(Anonymous AS BOOLEAN) AS Anonymous,
            -- ZIP is exported as a formatted number ("90,027"): strip separators, keep as text
            nullif(trim(replace(ZipCode, ',', '')), '') AS ZipCode,
            Address, HouseNumber, Direction, StreetName, Suffix,
            try_cast(Latitude AS DOUBLE)  AS Latitude,
            try_cast(Longitude AS DOUBLE) AS Longitude,
            Location, TBMPage, TBMColumn, TBMRow,
            APC,
            try_cast(replace(CD, ',', '') AS INTEGER) AS CD,
            CDMember,
            try_cast(replace(NC, ',', '') AS INTEGER) AS NC,
            NCName,
            PolicePrecinct,
            SourceDataset
        FROM raw
    """)
    n = con.execute("SELECT count(*) FROM cases").fetchone()[0]
    print(f"loaded {n:,} rows into {DB} :: cases")
    con.close()
    import create_views                      # the views are rebuilt with every load
    create_views.main(DB)


if __name__ == "__main__":
    main()
