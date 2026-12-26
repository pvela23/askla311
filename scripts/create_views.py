"""Create (or replace) the CityLens views in data/citylens.duckdb. Doesn't reload or change the `cases` table.

Usage:  .venv/bin/python scripts/create_views.py

The views and their rules live in citylens/views.py. This is an offline step, like the load: it opens the
database for writing, so run it while nothing else has the file open. The app's executor stays read-only.
"""
from __future__ import annotations

import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from citylens.views import create_views  # noqa: E402

DB = ROOT / "data" / "citylens.duckdb"


def main(db: Path = DB) -> None:
    if not db.exists():
        raise SystemExit(f"missing {db}: run scripts/load_duckdb.py first")
    con = duckdb.connect(str(db))
    try:
        before = con.execute("SELECT count(*) FROM cases").fetchone()[0]
        names = create_views(con)
        after = con.execute("SELECT count(*) FROM cases").fetchone()[0]
        if after != before:
            raise SystemExit(f"cases row count changed: {before:,} -> {after:,}")
        for v in names:
            n = con.execute(f"SELECT count(*) FROM {v}").fetchone()[0]
            print(f"view {v}: {n:,} rows")
        print(f"cases unchanged: {after:,} rows")
    finally:
        con.close()


if __name__ == "__main__":
    main()
