"""Build the schema text the model sees, from the live DuckDB file (deterministic, so it caches well)."""
from __future__ import annotations

from .executor import Executor
from .privacy import ALLOWED_COLUMNS, COUNT_ONLY_COLUMNS
from .views import VIEWS, live_definitions

# One-line notes for columns whose meaning isn't obvious from the name.
COLUMN_NOTES = {
    "CaseNumber": "unique request ID; it can only be counted: count(CaseNumber) or count(DISTINCT CaseNumber)",
    "CreatedDate": "when the request was made — use this for counts and trends",
    "UpdatedDate": "last modified; not a request date",
    "ClosedDate": "when it was closed; empty if still open (see quirks: 'Reported' rows have it set at logging)",
    "ServiceDate": "mostly empty",
    "DateServiceRendered": "always empty",
    "RequestType": "what the request is about (63 values; see plain_words.md)",
    "Status": "lifecycle status",
    "ResolutionCode": "how it was closed (duplicate / referral / item-not-out codes: see quirks §8)",
    "ReasonCode": "mostly empty work-reason code",
    "RequestSource": "how it was reported (channel)",
    "ZipCode": "5-digit ZIP as text; match with left(trim(ZipCode), 5)",
    "CD": "council district number",
    "NC": "neighborhood council number",
    "NCName": "neighborhood council name, upper case, e.g. 'VAN NUYS NC'",
    "SourceDataset": "which export the row came from (cases_2025_mar_dec | cases_2026)",
}

# Low-cardinality columns whose full value list is worth showing.
ENUM_COLUMNS = ["Status", "RequestSource"]


def build_schema_text(ex: Executor) -> str:
    cols = ex.run(
        "SELECT column_name, data_type FROM information_schema.columns "
        "WHERE table_name = 'cases' ORDER BY ordinal_position"
    )
    meta = ex.run(
        "SELECT count(*), min(CreatedDate)::VARCHAR, max(CreatedDate)::VARCHAR FROM cases"
    )
    if not (cols.ok and meta.ok):
        raise RuntimeError(f"could not read schema: {cols.error or meta.error}")
    n, lo, hi = meta.rows[0]

    lines = [
        "Database: DuckDB. One table, `cases` (MyLA311 service requests), and the views below, which apply "
        "rules from data/quirks.md so queries don't have to repeat them.",
        f"Rows: {n:,}. CreatedDate range: {lo} → {hi}.",
        "",
        "Columns (name, type, note):",
    ]
    for name, typ in cols.rows:
        if name.lower() not in ALLOWED_COLUMNS | COUNT_ONLY_COLUMNS:   # the privacy guard blocks the rest
            continue
        note = COLUMN_NOTES.get(name, "")
        lines.append(f"- {name} {typ}" + (f" — {note}" if note else ""))
    lines += ["", "Only the columns above can be read. Columns that locate a property or an exact point, or that "
                  "name a person, are blocked, and `*` isn't allowed anywhere: name the columns you need.",
              "Columns with street addresses, coordinates and other exact locations do exist in the source data, but CityLens "
              "blocks them for privacy. When declining a request for them, say that; never say the data doesn't "
              "have them."]

    for c in ENUM_COLUMNS:
        r = ex.run(f'SELECT "{c}", count(*) AS n FROM cases GROUP BY 1 ORDER BY n DESC, 1')
        vals = ", ".join(f"{'NULL' if v is None else repr(v)} ({k:,})" for v, k in r.rows)
        lines += ["", f"All values of {c} (row count): {vals}"]

    live = live_definitions(ex)
    missing = [v for v in VIEWS if v not in live]
    if missing:
        raise RuntimeError(f"views missing from the database: {', '.join(missing)}. Run scripts/create_views.py.")
    lines += ["", "Views (query them like tables; each definition below is the full rule it applies):"]
    for name, (desc, _) in VIEWS.items():
        lines += ["", f"- {name}: {desc}", live[name].strip().rstrip(";")]
    return "\n".join(lines)
