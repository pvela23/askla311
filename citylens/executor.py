"""Guarded SQL executor: a tool, not an agent.

Guarantees, in layers:
  1. The DuckDB file is opened read-only, with external access (files, network,
     extensions) disabled and the configuration locked, so a query can't
     write, read other files, ATTACH, COPY, INSTALL or change settings.
  2. Only one statement per call, and it must be a SELECT (WITH … SELECT,
     DESCRIBE and SUMMARIZE parse as SELECT too).
  2b. A condition that mixes AND and OR at the same level without parentheses
     is rejected (AMBIGUOUS_LOGIC): `a AND b OR c` runs as `(a AND b) OR c`,
     which is rarely what was meant. See mixed_and_or().
  2c. The privacy guard (citylens/privacy.py) rejects any query that would read a column that locates
     a property or an exact point, or names a person (PRIVACY_BLOCKED). It is an allowlist and fails
     closed.
  3. A wall-clock timeout (default 30 s) interrupts the query.
  4. At most `max_rows` rows (default 1,000) are returned; `truncated`
     says whether more existed.

Every failure comes back as a QueryResult with ok=False, an `error_type`
code and a plain-language `error`; run() never raises for a bad query.
"""
from __future__ import annotations

import datetime as dt
import decimal
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

import duckdb

from . import privacy

DEFAULT_DB = Path(__file__).resolve().parent.parent / "data" / "citylens.duckdb"


@dataclass
class QueryResult:
    ok: bool
    sql: str
    columns: list[str] = field(default_factory=list)
    rows: list[tuple] = field(default_factory=list)
    row_count: int = 0          # rows returned (≤ max_rows)
    truncated: bool = False     # True if the query produced more than max_rows
    elapsed_s: float = 0.0
    error_type: str | None = None   # EMPTY_QUERY | PARSE_ERROR | MULTIPLE_STATEMENTS | NOT_SELECT | AMBIGUOUS_LOGIC | PRIVACY_BLOCKED | TIMEOUT | SQL_ERROR | PERMISSION_DENIED
    error: str | None = None

    def to_text(self, max_cell_chars: int = 200) -> str:
        """Compact text for an LLM: a header line, then pipe-separated rows."""
        if not self.ok:
            return f"ERROR [{self.error_type}]: {self.error}"
        head = f"{self.row_count} row(s) returned in {self.elapsed_s:.2f}s"
        if self.truncated:
            head += f" — TRUNCATED: the query produced more than {self.row_count} rows; aggregate or add LIMIT"
        lines = [head, " | ".join(self.columns)]
        for r in self.rows:
            lines.append(" | ".join(_cell(v, max_cell_chars) for v in r))
        return "\n".join(lines)


def _cell(v, n: int) -> str:
    if v is None:
        return "NULL"
    if isinstance(v, float):
        s = f"{v:.6g}"
    elif isinstance(v, (dt.datetime, dt.date)):
        s = v.isoformat(sep=" ") if isinstance(v, dt.datetime) else v.isoformat()
    elif isinstance(v, decimal.Decimal):
        s = str(v)
    else:
        s = str(v)
    return s if len(s) <= n else s[: n - 1] + "…"


class Executor:
    def __init__(self, db_path: str | Path = DEFAULT_DB, timeout_s: float = 30.0, max_rows: int = 1000):
        self.db_path = Path(db_path)
        self.timeout_s = timeout_s
        self.max_rows = max_rows
        if not self.db_path.exists():
            raise FileNotFoundError(f"DuckDB file not found: {self.db_path}. Run scripts/load_duckdb.py first.")
        self.con = duckdb.connect(
            str(self.db_path),
            read_only=True,
            config={
                "enable_external_access": False,
                "autoinstall_known_extensions": False,
                "autoload_known_extensions": False,
                "lock_configuration": True,  # last: nothing can be changed after this
            },
        )
        self._check_locked()
        self._lock = threading.Lock()  # one query at a time per connection
        # Every column of `cases`, so the privacy guard knows a column a later load adds (and blocks it).
        self.catalog = self.con.execute("SELECT current_database()").fetchone()[0]
        self.table_columns = frozenset(c.lower() for (c,) in self.con.execute(
            "SELECT column_name FROM duckdb_columns() WHERE schema_name = 'main' AND table_name = 'cases'").fetchall())

    def _check_locked(self) -> None:
        """Fail loudly if a DuckDB version ignored any of the settings above."""
        want = {"enable_external_access": "false", "autoinstall_known_extensions": "false",
                "autoload_known_extensions": "false", "lock_configuration": "true"}
        got = dict(self.con.execute("SELECT name, value FROM duckdb_settings() WHERE name IN "
                                    "('enable_external_access', 'autoinstall_known_extensions', "
                                    "'autoload_known_extensions', 'lock_configuration')").fetchall())
        if {k: str(got.get(k)).lower() for k in want} != want:
            self.con.close()
            raise RuntimeError(f"DuckDB didn't apply the executor's safety settings: {got}")

    def close(self) -> None:
        self.con.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    # -- validation ---------------------------------------------------------
    def _validate(self, sql: str) -> QueryResult | None:
        if not sql or not sql.strip().strip(";").strip():
            return QueryResult(False, sql, error_type="EMPTY_QUERY", error="The query is empty.")
        try:
            stmts = self.con.extract_statements(sql)
        except duckdb.Error as e:
            return QueryResult(False, sql, error_type="PARSE_ERROR", error=f"The SQL could not be parsed: {_first_line(e)}")
        if len(stmts) != 1:
            return QueryResult(False, sql, error_type="MULTIPLE_STATEMENTS",
                               error=f"Send exactly one statement per call; got {len(stmts)}.")
        if stmts[0].type != duckdb.StatementType.SELECT:
            return QueryResult(False, sql, error_type="NOT_SELECT",
                               error=f"Only SELECT queries are allowed; this is a {stmts[0].type.name} statement.")
        near = mixed_and_or(sql)
        if near:
            return QueryResult(False, sql, error_type="AMBIGUOUS_LOGIC",
                               error=f"This query mixes AND and OR at the same level without parentheses, near: {near}  "
                                     "SQL runs AND before OR, so `a AND b OR c` means `(a AND b) OR c`. Add parentheses "
                                     "to show which conditions go together, e.g. `a AND (b OR c)`, and run it again.")
        try:
            privacy.check(self.con, sql, self.table_columns, self.catalog)
        except privacy.Blocked as e:
            return QueryResult(False, sql, error_type="PRIVACY_BLOCKED", error=str(e))
        except duckdb.Error as e:        # the plan couldn't be built: the query is wrong; it is not run
            msg = str(e).strip()
            return QueryResult(False, sql, error_type="SQL_ERROR", error=msg if len(msg) <= 1500 else msg[:1499] + "…")
        except Exception as e:           # noqa: BLE001 — anything else: fail closed
            return QueryResult(False, sql, error_type="PRIVACY_BLOCKED",
                               error=f"This query couldn't be checked for privacy, so it wasn't run ({type(e).__name__}).")
        return None

    # -- execution ----------------------------------------------------------
    def run(self, sql: str) -> QueryResult:
        bad = self._validate(sql)
        if bad:
            return bad
        timed_out = threading.Event()

        def _interrupt():
            timed_out.set()
            self.con.interrupt()

        with self._lock:
            timer = threading.Timer(self.timeout_s, _interrupt)
            t0 = time.perf_counter()
            timer.start()
            try:
                cur = self.con.execute(sql)
                columns = [d[0] for d in cur.description] if cur.description else []
                rows = cur.fetchmany(self.max_rows + 1)
            except duckdb.PermissionException as e:
                return QueryResult(False, sql, elapsed_s=time.perf_counter() - t0, error_type="PERMISSION_DENIED",
                                   error=f"Not allowed: only the database's tables and views can be read. ({_first_line(e)})")
            except duckdb.Error as e:
                elapsed = time.perf_counter() - t0
                if timed_out.is_set():
                    return QueryResult(False, sql, elapsed_s=elapsed, error_type="TIMEOUT",
                                       error=f"The query took longer than {self.timeout_s:g} seconds and was stopped. "
                                             "Filter earlier, aggregate, or avoid large self-joins.")
                # Keep DuckDB's full message (it carries "Candidate bindings" / "Did you mean" hints).
                msg = str(e).strip()
                return QueryResult(False, sql, elapsed_s=elapsed, error_type="SQL_ERROR",
                                   error=msg if len(msg) <= 1500 else msg[:1499] + "…")
            finally:
                timer.cancel()
            elapsed = time.perf_counter() - t0
        truncated = len(rows) > self.max_rows
        rows = rows[: self.max_rows]
        return QueryResult(True, sql, columns=columns, rows=rows, row_count=len(rows),
                           truncated=truncated, elapsed_s=elapsed)


# Keywords that end one condition and start another at the same bracket level. AND/OR on either side
# of one of these aren't mixed with each other.
_CLAUSE_BREAKS = {"SELECT", "FROM", "WHERE", "HAVING", "QUALIFY", "ON", "USING", "JOIN", "GROUP", "ORDER",
                  "LIMIT", "OFFSET", "UNION", "INTERSECT", "EXCEPT", "WINDOW", "WITH", "VALUES", "RETURNING",
                  "FILTER", "OVER", "PARTITION", "WHEN", "THEN", "ELSE"}


def mixed_and_or(sql: str) -> str | None:
    """Where one condition mixes AND and OR at the same level without parentheses, else None.

    Works on DuckDB's own tokens, so text in quotes, quoted names and comments are never read as
    keywords. Each bracket level, and each CASE … END, is checked on its own. The AND of
    BETWEEN … AND doesn't count. Commas and clause keywords (WHERE, ON, HAVING, WHEN, THEN, …) start a
    new condition. Returns a short excerpt of the mixed condition for the error message."""
    try:
        toks = duckdb.tokenize(sql)
    except Exception:                                  # the parser already accepted it; don't block on this
        return None
    spans = [(p, toks[i + 1][0] if i + 1 < len(toks) else len(sql), t) for i, (p, t) in enumerate(toks)]
    new = lambda start: {"seen": set(), "between": 0, "start": start}
    stack = [new(0)]
    for start, end, kind in spans:
        text = sql[start:end].strip()
        if kind == duckdb.token_type.operator:
            for ch in text:
                if ch == "(":
                    stack.append(new(end))
                elif ch == ")" and len(stack) > 1:
                    stack.pop()
                elif ch == ",":
                    stack[-1] = new(end)
            continue
        if kind != duckdb.token_type.keyword:
            continue
        word, top = text.upper(), stack[-1]
        if word == "CASE":
            stack.append(new(end))
        elif word == "END" and len(stack) > 1:
            stack.pop()
        elif word in _CLAUSE_BREAKS:
            stack[-1] = new(end)
        elif word == "BETWEEN":
            top["between"] += 1
        elif word == "AND" and top["between"]:
            top["between"] -= 1
        elif word in ("AND", "OR"):
            top["seen"].add(word)
            if len(top["seen"]) == 2:
                excerpt = " ".join(sql[top["start"]:min(len(sql), end + 40)].split())
                return excerpt if len(excerpt) <= 160 else "…" + excerpt[-159:]
    return None


def _first_line(e: Exception) -> str:
    msg = str(e).strip()
    return msg.splitlines()[0] if msg else type(e).__name__
