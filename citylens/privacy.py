"""Privacy guard: no query may read a column that locates a property or exact point, or names a person.

It is an allowlist. Only the columns in ALLOWED_COLUMNS can be read; CaseNumber can only be counted.
Every other column of `cases`, including any column a later data load adds, is blocked. Table
functions are allowlisted the same way. The Executor calls check() before it runs a query, so it
covers the Analyst's queries and the Reviewer's spot-checks alike.

Two layers, and a query must pass both:
  A. The query plan (EXPLAIN): every scan of `cases` may read only allowed columns, both the columns it
     returns and the ones it filters on. Views, SELECT *, aliases, subqueries, CTEs, joins, GROUP BY and
     query_table() are all expanded by then. Only known plan operators and allowlisted table functions
     may appear.
  B. The parsed SQL (json_serialize_sql): catches references the optimizer drops from the plan (a
     max() answered from stored statistics, a folded filter), rejects every * (SELECT *, t.*,
     COLUMNS(…), DESCRIBE, SUMMARIZE, SHOW), whole-row references (`SELECT c FROM cases c`), table
     functions not on the list (query(), pragma_storage_info(), …) and any use of CaseNumber other than
     count(CaseNumber) or count(DISTINCT CaseNumber).

It fails closed: if the plan or the parsed SQL can't be read, or holds anything unexpected, the query
is rejected.
"""
from __future__ import annotations

import json
from typing import Any

import duckdb

# The only columns of `cases` a query may read. Each was checked for addresses, coordinates, phone
# numbers, emails and people's names (see the commit that added this file).
ALLOWED_COLUMNS = frozenset(c.lower() for c in (
    "CreatedDate", "UpdatedDate", "ServiceDate", "ClosedDate", "DateServiceRendered",  # times
    "RequestType", "Status", "ActionTaken", "ReasonCode", "ResolutionCode",            # what and how
    "RequestSource", "CreatedByUserOrganization", "Anonymous", "SourceDataset",         # channel
    "ZipCode", "NC", "NCName", "CD", "CDMember", "APC", "PolicePrecinct",               # areas
))
# Readable only as the bare argument of count(…) or count(DISTINCT …): a case number can be looked up
# on the public MyLA311 site, which shows the address.
COUNT_ONLY_COLUMNS = frozenset({"casenumber"})

# Table functions a query may use: catalog listings (they hold names, not row data) and generators.
ALLOWED_TABLE_FUNCTIONS = frozenset({
    "duckdb_columns", "duckdb_views", "duckdb_tables", "duckdb_schemas", "duckdb_databases",
    "duckdb_types", "duckdb_constraints", "range", "generate_series", "unnest",
})

# Plan operators that may appear. None of them reads stored data except SEQ_SCAN (checked column by
# column) and the table-function nodes (checked against ALLOWED_TABLE_FUNCTIONS).
_PLAN_OPERATORS = frozenset({
    "PROJECTION", "FILTER", "SEQ_SCAN", "TOP_N", "ORDER_BY", "LIMIT", "STREAMING_LIMIT", "LIMIT_PERCENT",
    "HASH_GROUP_BY", "PERFECT_HASH_GROUP_BY", "UNGROUPED_AGGREGATE", "SIMPLE_AGGREGATE", "PARTITIONED_AGGREGATE",
    "WINDOW", "STREAMING_WINDOW", "CTE", "CTE_SCAN", "REC_CTE", "REC_CTE_SCAN", "HASH_JOIN",
    "NESTED_LOOP_JOIN", "PIECEWISE_MERGE_JOIN", "BLOCKWISE_NL_JOIN", "IE_JOIN", "ASOF_JOIN",
    "CROSS_PRODUCT", "POSITIONAL_SCAN", "LEFT_DELIM_JOIN", "RIGHT_DELIM_JOIN", "DELIM_SCAN", "UNION",
    "EMPTY_RESULT", "DUMMY_SCAN", "COLUMN_DATA_SCAN", "CHUNK_SCAN", "EXPRESSION_SCAN", "UNNEST",
    "STREAMING_SAMPLE", "RESERVOIR_SAMPLE",
})

SUGGEST = "Count by ZipCode, NCName / NC (neighborhood council) or CD (council district) instead."


class Blocked(Exception):
    """A query the privacy guard won't run. The message is shown to the model."""


def check(con: Any, sql: str, table_columns: frozenset[str], catalog: str) -> None:
    """Raise Blocked if `sql` would read a blocked column or can't be checked.

    `table_columns`: every column of `cases`, lower case (read from the database at start-up, so a
    column added later is known and, not being allowed, blocked). `catalog`: the database name, as it
    appears in the plan's scan nodes."""
    check_parsed(con, sql, table_columns)
    check_plan(con, sql, table_columns, catalog)


# ---------------------------------------------------------------- layer B: the parsed SQL

def check_parsed(con: Any, sql: str, table_columns: frozenset[str]) -> None:
    try:
        tree = json.loads(con.execute("SELECT json_serialize_sql(?::VARCHAR)", [sql]).fetchone()[0])
    except Exception as e:                                         # noqa: BLE001 — fail closed
        raise Blocked(_unchecked(f"the SQL couldn't be read ({type(e).__name__})")) from None
    if not isinstance(tree, dict) or tree.get("error") or not tree.get("statements"):
        raise Blocked(_unchecked("the SQL couldn't be read"))
    blocked = table_columns - ALLOWED_COLUMNS - COUNT_ONLY_COLUMNS
    row_names = _row_names(tree) - table_columns - ALLOWED_COLUMNS
    counted: set[int] = set()                                      # id() of CaseNumber refs inside count(…)
    _mark_counted(tree, counted)
    _walk_parsed(tree, blocked, row_names, counted)


def _row_names(o: Any) -> set[str]:
    """Names a bare column reference could use to mean a whole row: tables, views, CTEs and aliases."""
    out: set[str] = set()
    if isinstance(o, dict):
        # Table references only: expressions (a scalar subquery `(SELECT …) AS n`, say) carry a "class".
        if "class" not in o and o.get("type") in ("BASE_TABLE", "SUBQUERY", "TABLE_FUNCTION", "JOIN"):
            for k in ("alias", "table_name"):
                if isinstance(o.get(k), str) and o[k]:
                    out.add(o[k].lower())
        if isinstance(o.get("cte_map"), dict):
            for entry in o["cte_map"].get("map") or []:
                if isinstance(entry, dict) and isinstance(entry.get("key"), str):
                    out.add(entry["key"].lower())
        for v in o.values():
            out |= _row_names(v)
    elif isinstance(o, list):
        for v in o:
            out |= _row_names(v)
    return out


def _mark_counted(o: Any, counted: set[int]) -> None:
    """Find count(CaseNumber) / count(DISTINCT CaseNumber): the bare column as the only argument."""
    if isinstance(o, dict):
        if (o.get("class") == "FUNCTION" and str(o.get("function_name", "")).lower() == "count"
                and isinstance(o.get("arguments"), list) and len(o["arguments"]) == 1
                and not (o.get("order_bys") or {}).get("orders")):
            arg = o["arguments"][0]
            expr = arg.get("expression") if isinstance(arg, dict) else None
            if (isinstance(expr, dict) and expr.get("class") == "COLUMN_REF"
                    and _col(expr) in COUNT_ONLY_COLUMNS and not expr.get("alias")):
                counted.add(id(expr))
        for v in o.values():
            _mark_counted(v, counted)
    elif isinstance(o, list):
        for v in o:
            _mark_counted(v, counted)


def _col(ref: dict) -> str:
    names = ref.get("column_names")
    if not (isinstance(names, list) and names and all(isinstance(n, str) for n in names)):
        raise Blocked(_unchecked("a column reference couldn't be read"))
    return names[-1].lower()


def _walk_parsed(o: Any, blocked: frozenset[str] | set[str], row_names: set[str], counted: set[int]) -> None:
    if isinstance(o, list):
        for v in o:
            _walk_parsed(v, blocked, row_names, counted)
        return
    if not isinstance(o, dict):
        return
    cls = o.get("class")
    if cls == "STAR":
        raise Blocked("`*` isn't allowed anywhere, even when selecting from your own CTE or subquery "
                      "(SELECT *, t.*, COLUMNS(…), DESCRIBE, SUMMARIZE and SHOW all use it). To fix it: "
                      "List the columns by name instead of `*`, including in the final SELECT from a CTE. For "
                      "example, write `WITH t AS (SELECT RequestType, CreatedDate FROM cases …) "
                      "SELECT RequestType, count(*) AS n FROM t GROUP BY RequestType`, not `SELECT * FROM t`.")
    if cls == "COLUMN_REF":
        name = _col(o)
        if name in blocked:
            raise Blocked(_blocked_msg(o["column_names"][-1]))
        if name in COUNT_ONLY_COLUMNS and id(o) not in counted:
            raise Blocked(f"{o['column_names'][-1]} can only be counted: count({o['column_names'][-1]}) or "
                          f"count(DISTINCT {o['column_names'][-1]}), with nothing else around or inside it.")
        if len(o["column_names"]) == 1 and name in row_names:
            raise Blocked(f"`{o['column_names'][0]}` is also the name of a table, CTE or alias in this query, so "
                          "it's read as a whole row, which includes location columns. To fix it: if it's "
                          "meant to be a column, give the column a different name from the CTE (for example "
                          f"`WITH {o['column_names'][0]} AS (SELECT CD, count(*) AS n …)`, then use `n`). If you "
                          "meant the whole row, name the columns you need instead.")
    if o.get("type") == "TABLE_FUNCTION":
        fn = o.get("function")
        fname = str(fn.get("function_name", "")).lower() if isinstance(fn, dict) else ""
        if fname not in ALLOWED_TABLE_FUNCTIONS:
            raise Blocked(f"The table function {fname or '(unknown)'}() isn't allowed. Query `cases` or the views.")
    for name in o.get("using_columns") or []:
        if not isinstance(name, str):
            raise Blocked(_unchecked("a join's column list couldn't be read"))
        if name.lower() in blocked:
            raise Blocked(_blocked_msg(name))
        if name.lower() in COUNT_ONLY_COLUMNS:
            raise Blocked(f"Joining on {name} isn't allowed: it can only be counted.")
    for v in o.values():
        _walk_parsed(v, blocked, row_names, counted)


# ---------------------------------------------------------------- layer A: the query plan

def check_plan(con: Any, sql: str, table_columns: frozenset[str], catalog: str) -> None:
    rows = con.execute("EXPLAIN (FORMAT json) " + sql).fetchall()     # duckdb.Error (a bad query) propagates
    try:
        plans = [json.loads(r[1]) for r in rows]
    except Exception:                                                  # noqa: BLE001 — fail closed
        raise Blocked(_unchecked("the query plan couldn't be read")) from None
    if not plans:
        raise Blocked(_unchecked("the query plan was empty"))
    readable = ALLOWED_COLUMNS | COUNT_ONLY_COLUMNS
    for p in plans:
        nodes = p if isinstance(p, list) else [p]
        if not nodes:
            raise Blocked(_unchecked("the query plan was empty"))
        for node in nodes:
            _walk_plan(node, table_columns, readable, catalog)


def _walk_plan(n: Any, table_columns: frozenset[str], readable: frozenset[str], catalog: str) -> None:
    if not isinstance(n, dict) or not isinstance(n.get("name"), str):
        raise Blocked(_unchecked("the query plan had an unexpected shape"))
    name, info = n["name"], n.get("extra_info") or {}
    if not isinstance(info, dict):
        raise Blocked(_unchecked("the query plan had an unexpected shape"))
    if "Function" in info:
        if str(info["Function"]).lower() not in ALLOWED_TABLE_FUNCTIONS:
            raise Blocked(f"The table function {str(info['Function']).lower()}() isn't allowed. "
                          "Query `cases` or the views.")
    elif name not in _PLAN_OPERATORS:
        raise Blocked(_unchecked(f"its plan uses an operator the guard doesn't know ({name})"))
    if "Table" in info or name == "SEQ_SCAN":
        if str(info.get("Table", "")).lower() != f"{catalog}.main.cases".lower():
            raise Blocked(_unchecked(f"it reads a table the guard doesn't know ({info.get('Table')})"))
        proj = info.get("Projections", "")
        proj = [proj] if isinstance(proj, str) else proj
        if not isinstance(proj, list):
            raise Blocked(_unchecked("a scan's column list couldn't be read"))
        for col in proj:
            if not isinstance(col, str):
                raise Blocked(_unchecked("a scan's column list couldn't be read"))
            if col and col.lower() not in readable:
                raise Blocked(_blocked_msg(col))
        for key, value in info.items():                    # Filters, Dynamic Filters, anything else
            if key in ("Table", "Type", "Projections", "Estimated Cardinality"):
                continue
            for ident in _identifiers(value):
                if ident in table_columns and ident not in readable:
                    raise Blocked(_blocked_msg(ident))
    children = n.get("children", [])
    if not isinstance(children, list):
        raise Blocked(_unchecked("the query plan had an unexpected shape"))
    for ch in children:
        _walk_plan(ch, table_columns, readable, catalog)


def _identifiers(value: Any) -> set[str]:
    """Lower-case identifiers in a plan detail (a filter expression, or a list of them)."""
    if isinstance(value, list):
        return set().union(*(_identifiers(v) for v in value)) if value else set()
    text = str(value)
    try:
        toks = duckdb.tokenize(text)
    except Exception:                                                  # noqa: BLE001 — fail closed
        raise Blocked(_unchecked("a filter in the plan couldn't be read")) from None
    out = set()
    for i, (pos, kind) in enumerate(toks):
        if kind == duckdb.token_type.identifier:
            end = toks[i + 1][0] if i + 1 < len(toks) else len(text)
            out.add(text[pos:end].strip().strip('"').lower())
    return out


def _blocked_msg(col: str) -> str:
    return (f"CityLens doesn't read {col}: columns that locate a property or an exact point, or that name a "
            f"person, are off limits. {SUGGEST}")


def _unchecked(why: str) -> str:
    return f"This query couldn't be checked for privacy, so it wasn't run: {why}. Write it more simply."
