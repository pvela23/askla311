"""Code checks for Reviewer v2. They run before the Reviewer model and pass findings to it.

None of these checks decides a verdict. Each one reports what it found; the Reviewer judges.
Where a check can't parse something with confidence it stays silent rather than raise a false alarm.

    check_numbers   numbers in the answer that no query result supports (value and scope)
    check_omissions request types the resident phrases point to that the answer never names
    check_dates     CreatedDate filters vs the stated "Date range used", and date-only `<=` ends
    check_rankings  ranked tables that skip higher rows the query returned
"""
from __future__ import annotations

import bisect
import calendar
import functools
import datetime as dt
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- query results

@dataclass
class Table:
    query: int                       # 1-based index into the run list
    columns: list[str]
    rows: list[list[str]]
    nums: list[list[float | None]] = field(default_factory=list)   # numeric value per cell, or None

    def label(self, i: int) -> str:
        """A short label for row i: its non-numeric cells, or its first cell."""
        texts = [c for c, v in zip(self.rows[i], self.nums[i]) if v is None and c not in ("", "NULL")]
        return " · ".join(texts[:2]) or (self.rows[i][0] if self.rows[i] else f"row {i + 1}")


_DATE_CELL = re.compile(r"^\d{4}-\d{2}(-\d{2})?([ T]\d{2}:\d{2}(:\d{2})?)?$")


def _cell_num(c: str) -> float | None:
    c = c.strip()
    if not c or c == "NULL" or _DATE_CELL.match(c):
        return None
    try:
        return float(c.replace(",", ""))
    except ValueError:
        return None


def parse_result(result_text: str, query: int) -> Table | None:
    """Parse the Executor's text format: '<n> row(s) returned …', a header line, then ' | ' rows."""
    lines = (result_text or "").splitlines()
    if len(lines) < 2 or not re.match(r"^\d+ row\(s\) returned", lines[0]):
        return None
    cols = [c.strip() for c in lines[1].split(" | ")]
    rows = []
    for ln in lines[2:]:
        if ln.startswith("…"):
            break
        cells = [c.strip() for c in ln.split(" | ")]
        if len(cells) == len(cols):
            rows.append(cells)
    t = Table(query, cols, rows)
    t.nums = [[_cell_num(c) for c in r] for r in rows]
    return t


def result_tables(sql_runs: list[dict]) -> list[Table]:
    out = []
    for i, r in enumerate(sql_runs, 1):
        if r.get("ok"):
            t = parse_result(r.get("result_text", ""), i)
            if t is not None:
                out.append(t)
    return out


# ---------------------------------------------------------------- numbers in text

MONTHS = {m.lower(): i for i, m in enumerate(calendar.month_name) if m}
MONTHS.update({m.lower(): i for i, m in enumerate(calendar.month_abbr) if m})
MONTHS["sept"] = 9
_MONTH_RE = "|".join(sorted(MONTHS, key=len, reverse=True))

UNIT_WORDS = (r"%|percent|days?|hours?|weeks?|requests?|reports?|calls?|times|pickups?|cases?|rows?|"
              r"complaints?|items?|entries|submissions?|people|residents?|tickets?|x\b")
SCALE = {"k": 1e3, "thousand": 1e3, "m": 1e6, "million": 1e6, "billion": 1e9}
APPROX = re.compile(r"(about|around|roughly|approximately|nearly|almost|~|≈|some|close to|over|more than|"
                    r"at least|under|less than|fewer than|up to)\s*$", re.I)
SCOPE_WORDS = re.compile(r"\b(city-?wide|overall|across (the city|la|los angeles)|all of (la|los angeles)|"
                         r"whole city|entire city|in total|altogether)\b", re.I)
PROPER_NUMBERS = {"311"}

# Kinds of unit. A number can only be supported by a value of the same kind; None means unclear.
_UNIT_KIND_WORDS = [
    ("percent", r"%|percent|pct|share|rate|percentage"),
    ("duration", r"days?|hours?|weeks?|wait|duration|time_to|turnaround"),
    ("count", r"requests?|reports?|calls?|times|pickups?|cases?|rows?|complaints?|items?|entries|submissions?|"
              r"people|residents?|tickets?|count|cnt|n|num|number|total|open|closed|volume"),
]


def unit_kind(text: str) -> str | None:
    """Kind of unit named by a unit word, an answer-table header or a result column name.

    A percent word wins ("pct_still_open" is a percent). A unit in parentheses wins next ("Median wait (days)").
    Otherwise exactly one kind must be named: "Closed requests used for wait time" names a count and a
    duration, so its kind is unclear (None)."""
    def kinds(t: str) -> list[str]:
        words = [w for w in re.split(r"[^a-z%]+", t.lower().replace("%", " % ")) if w]
        return [k for k, pat in _UNIT_KIND_WORDS if any(re.fullmatch(pat, w) for w in words)]
    t = text or ""
    found = kinds(t)
    if "percent" in found:
        return "percent"
    paren = [k for g in re.findall(r"\(([^)]*)\)", t) for k in kinds(g)]
    if len(set(paren)) == 1:
        return paren[0]
    return found[0] if len(found) == 1 else None


def unit_status(num_kind: str | None, col_kind: str | None) -> str:
    """'ok' (same kind), 'no' (different kinds) or 'unclear'.

    A bare number (no unit in the answer) takes the column's kind when that is known: nothing contradicts it.
    It's unclear when the column's kind is unknown, so a stated unit can't be confirmed."""
    if col_kind is None:
        return "unclear"
    if num_kind is None:
        return "ok"
    return "ok" if num_kind == col_kind else "no"                     # MyLA311 / "311 calls" is a name, not a measurement

_NUM = re.compile(
    r"(?<![\w.\-/])([−\-]?)(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?"
    r"(?:\s?(%|percent\b|k\b|K\b|M\b|million\b|thousand\b|billion\b|x\b|×))?")


@dataclass
class Num:
    text: str            # as written, e.g. "1.88 million"
    value: float         # in base units (percent stays a percent number)
    tol: float           # rounding tolerance implied by how it was written
    pct: bool
    start: int
    end: int
    context: str         # the sentence or table row it sits in
    kind: str = "prose"  # prose | table
    approx: str = ""     # about / over / under …
    scope: bool = False  # described as citywide / overall / in total
    unit: str | None = None  # percent | duration | count | None (unclear)


def _sentence(text: str, i: int) -> str:
    a = max(text.rfind("\n", 0, i), text.rfind(". ", 0, i))
    b_candidates = [x for x in (text.find("\n", i), text.find(". ", i)) if x != -1]
    b = min(b_candidates) if b_candidates else len(text)
    return text[a + 1:b].strip(" .-*|")


_LOOKALIKE = str.maketrans({"\u2011": "-", "\u2010": "-", "\u2012": "-", "\u202f": " ", "\u00a0": " ",
                            "\u2009": " ", "\u2007": " "})


def _strip_markup(text: str) -> str:
    text = text.translate(_LOOKALIKE)
    text = re.sub(r"`[^`]*`", lambda m: " " * len(m.group(0)), text)            # inline code
    text = re.sub(r"https?://\S+", lambda m: " " * len(m.group(0)), text)
    return text.replace("**", "  ").replace("__", "  ")


def _skip_reason(text: str, m: re.Match, question_nums: set[str]) -> str | None:
    """Why a number isn't a measurement to check (date, year, ZIP, rank, top N, calendar span, name)."""
    raw = m.group(2) + (m.group(3) or "")
    unit = (m.group(4) or "").strip()
    before, after = text[max(0, m.start() - 24):m.start()], text[m.end():m.end() + 24]
    after_word = re.match(r"\s*([A-Za-z%]+)", after)
    after_word = after_word.group(1).lower() if after_word else ""
    has_unit = bool(unit) or bool(re.match(rf"\s*({UNIT_WORDS})\b", after, re.I)) or after.lstrip().startswith("%")
    if raw in PROPER_NUMBERS:
        return "name"
    if re.search(r"\d{4}-\d{2}-?\d{0,2}$", text[max(0, m.start() - 10):m.end()]) or re.match(r"-\d{2}", after):
        return "date"                                                    # part of an ISO date
    if re.match(r"\s*:\d{2}", after) or re.search(r"\d:$", before):
        return "time"
    if not has_unit and re.fullmatch(r"(19|20)\d{2}", raw):
        return "year"
    if re.search(rf"\b({_MONTH_RE})\.?\s*$", before, re.I) or re.match(rf"\s*(st|nd|rd|th)?\s*(of\s+)?({_MONTH_RE})\b", after, re.I):
        if not has_unit and int(float(raw)) <= 31:
            return "day of month"
    if re.match(r"(st|nd|rd|th)\b", after):
        return "ordinal"
    if re.fullmatch(r"9\d{4}", raw) and not has_unit:
        return "ZIP"
    if before.rstrip().endswith("#") or re.search(r"\b(CD|district|council district|ward|No\.)\s*$", before, re.I):
        return "identifier or rank"
    if raw in question_nums:
        return "from the question"
    if not has_unit and re.fullmatch(r"\d{1,3}", raw) and re.search(r"\b(top|bottom)\s*$", before, re.I):
        return "top N"
    if not has_unit and re.fullmatch(r"\d{1,2}", raw) and int(raw) <= 30 and re.match(r"[.)]\s+[A-Z*]", after) \
            and re.search(r"(^|\n|·|;|\(|-\s|\|\s)\s*$", before):
        return "list rank"
    if not has_unit and re.fullmatch(r"\d{1,2}", raw) and int(raw) <= 12 and (
            re.search(r"\b(first|last|past|next)\s*$", before, re.I) or
            re.match(r"\s*(-|\s)?((complete|full|partial|calendar|whole)\s+)?(months?|years?|quarters?)\b", after, re.I)):
        return "calendar span"
    return None


def extract_numbers(answer: str, question: str = "") -> tuple[list[Num], list[tuple[str, str]]]:
    """Numbers to check, and (text, reason) for the ones skipped as non-measurements."""
    question_nums = {g.replace(",", "") for g in re.findall(r"\d[\d,]*", question)}
    text = _strip_markup(answer)
    # drop the date-range and badge lines: dates, not measurements
    text = re.sub(r"^.*(Date range used|Badge)\s*:.*$", lambda m: " " * len(m.group(0)), text, flags=re.M | re.I)
    rank_cells = _rank_cell_spans(text)
    out, skipped = [], []
    for m in _NUM.finditer(text):
        whole, frac, unit = m.group(2), m.group(3) or "", (m.group(4) or "").strip()
        shown = m.group(0).strip()
        if any(a <= m.start() < b for a, b in rank_cells):
            skipped.append((shown, "list rank"))
            continue
        why = _skip_reason(text, m, question_nums)
        if why:
            skipped.append((shown, why))
            continue
        val = float(whole.replace(",", "") + frac)
        if m.group(1) in ("-", "−") and (m.start() == 0 or not text[m.start() - 1].isdigit()):
            val = -val
        if not unit:                                  # "5–15%", "10–11 days": the first inherits the second's unit
            rng = re.match(r"\s*(?:[–—-]|to)\s*\d[\d,]*(?:\.\d+)?\s?(%|percent\b|k\b|K\b|M\b|million\b|thousand\b)", text[m.end():])
            if rng:
                unit = rng.group(1)
        word_after = re.match(rf"\s*(?:[–—-]|to)?\s*(?:\d[\d,]*(?:\.\d+)?)?\s?(?:k|K|M|million|thousand|billion)?\s*-?\s*({UNIT_WORDS})\b",
                              text[m.end():])
        decimals = len(frac) - 1 if frac else 0
        tol = 0.5 * 10 ** (-decimals) * 1.01
        digits = whole.replace(",", "")
        if not frac and len(digits) >= 4 and digits.rstrip("0") != digits:    # 44,000: rounded to thousands
            tol = max(tol, 0.5 * 10 ** (len(digits) - len(digits.rstrip("0"))))
        scale = SCALE.get(unit.lower(), 1.0) if unit.lower() not in ("%", "percent", "x", "×") else 1.0
        pct = unit.lower() in ("%", "percent") or text[m.end():m.end() + 2].lstrip().startswith("%")
        line_start = text.rfind("\n", 0, m.start()) + 1
        line = text[line_start:text.find("\n", m.end()) if text.find("\n", m.end()) != -1 else len(text)]
        kind = "table" if line.lstrip().startswith("|") else "prose"
        ctx = line.strip() if kind == "table" else _sentence(text, m.start())
        ap = APPROX.search(text[max(0, m.start() - 16):m.start()])
        if not ap:                                    # "from about 143,000 to 128,000": the range shares "about"
            prev = re.search(r"(about|around|roughly|approximately|nearly|~)\s*\d[\d,.]*\s*\w*\s*(?:[–—-]|to)\s*$",
                             text[max(0, m.start() - 40):m.start()], re.I)
            ap = prev
        approx = ap.group(1).lower() if ap else ""
        scope = _in_scope(text, m.start(), m.end()) if kind == "prose" else bool(
            re.match(r"\|\s*(total|all|citywide|city-wide|overall)\b", line.strip(), re.I))
        if pct:
            ukind = "percent"
        elif kind == "table":
            ukind = _table_header_kind(text, m.start(), line_start)
        else:
            ukind = unit_kind(word_after.group(1)) if word_after else None
        out.append(Num(shown, val * scale, tol * scale, pct, m.start(), m.end(), ctx, kind, approx, scope, ukind))
    return out, skipped


def _table_header_kind(text: str, pos: int, line_start: int) -> str | None:
    """Unit kind of the answer-table column a cell sits in, from that column's header."""
    rows = text[:line_start].rstrip("\n").split("\n")          # lines above the cell's row
    sep = re.compile(r"^\s*\|[\s:\-|]+\|\s*$")
    header = None
    for k in range(len(rows) - 1, 0, -1):
        if not rows[k].lstrip().startswith("|"):
            break
        if sep.match(rows[k]) and rows[k - 1].lstrip().startswith("|"):
            header = rows[k - 1]
            break
    if header is None:
        return None
    col = text[line_start:pos].count("|") - 1
    cells = header.strip().strip("|").split("|")
    return unit_kind(cells[col]) if 0 <= col < len(cells) else None


_CLAUSE_END = re.compile(r",\s+(but|while|whereas|although|though|and)\b|;|\.\s|\n|\(", re.I)


def _in_scope(text: str, a: int, b: int) -> bool:
    """Is the number at [a, b) inside a clause that calls it citywide / overall / in total?"""
    start = max(text.rfind("\n", 0, a), text.rfind(". ", 0, a)) + 1
    for m in SCOPE_WORDS.finditer(text, start, a):
        end = _CLAUSE_END.search(text, m.end())
        if end is None or end.start() > a or (end.group(0) == "(" and end.start() < a and ")" not in text[end.start():a]):
            if end is None or end.start() > a:
                return True
    after = text[b:b + 40]
    cut = _CLAUSE_END.search(after)
    return bool(SCOPE_WORDS.search(after[:cut.start()] if cut else after))


def _rank_cell_spans(text: str) -> list[tuple[int, int]]:
    """Character spans of the cells in a table's Rank / # column."""
    spans, pos, header_cols = [], 0, None
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        is_row = ln.lstrip().startswith("|")
        if not is_row:
            header_cols = None
        elif header_cols is None and i + 1 < len(lines) and re.match(r"^\s*\|[\s:\-|]+\|\s*$", lines[i + 1]):
            header_cols = [k for k, h in enumerate(ln.strip().strip("|").split("|"))
                           if h.strip().lower() in ("rank", "#", "no.", "no", "place")]
        elif header_cols and not re.match(r"^\s*\|[\s:\-|]+\|\s*$", ln):
            pipes = [k for k, ch in enumerate(ln) if ch == "|"]
            for c in header_cols:
                if c + 1 < len(pipes):
                    spans.append((pos + pipes[c] + 1, pos + pipes[c + 1]))
        pos += len(ln) + 1
    return spans


# ---------------------------------------------------------------- check 1: unsupported numbers

@dataclass
class Match:
    how: str             # e.g. "Query 2, row 'MID CITY NC', column typical_wait_days"
    level: str           # "single-row result", "total row", "column total", "row" (one row of many)
    unit: str = "ok"     # ok | unclear (the number's or the column's kind of unit isn't known)


def _tol(n: Num, target: float) -> tuple[float, float]:
    """Allowed (low, high) for a result value given how the answer wrote the number."""
    x, t = abs(n.value), n.tol
    lo, hi = x - t, x + t
    if n.approx in ("about", "around", "roughly", "approximately", "nearly", "almost", "~", "≈", "some", "close to"):
        lo, hi = min(lo, x * 0.98), max(hi, x * 1.02)
    elif n.approx in ("over", "more than", "at least"):
        lo, hi = x - t, max(hi, x * 1.10)
    elif n.approx in ("under", "less than", "fewer than", "up to"):
        lo, hi = min(lo, x * 0.90), x + t
    return lo, hi


def _in(n: Num, v: float) -> bool:
    lo, hi = _tol(n, v)
    return lo <= abs(v) <= hi


def _level(t: Table, i: int) -> str:
    if len(t.rows) == 1:
        return "single-row result"
    if re.match(r"(total|all|citywide|city-wide|overall|grand total)\b", t.rows[i][0].strip(), re.I):
        return "total row"
    return "row"


def col_kind(t: Table, j: int) -> str | None:
    return unit_kind(t.columns[j])


def _candidates(v: float, pct: bool) -> list[float]:
    """The ways a result value can appear in the answer: as is, or as a percent of a fraction."""
    return [v, v * 100] if pct and abs(v) <= 1.0 else [v]


def find_matches(n: Num, tables: list[Table]) -> list[Match]:
    """Direct matches, then one simple step of arithmetic within one column or within one row.

    Only values with the same kind of unit count (a percent can't match days, days can't match a count).
    Matches where either kind is unknown are kept with unit='unclear', and used only if nothing clean matches."""
    found: list[Match] = []
    for t in tables:
        for i, row in enumerate(t.nums):
            for j, v in enumerate(row):
                if v is None:
                    continue
                st = unit_status(n.unit, col_kind(t, j))
                if st != "no" and any(_in(n, c) for c in _candidates(v, n.pct)):
                    found.append(Match(f"Query {t.query}, row '{t.label(i)}', column {t.columns[j]}", _level(t, i), st))
    clean = [m for m in found if m.unit == "ok"]
    if clean:
        return clean
    derived = _derived_matches(n, tables)
    if derived and (derived[0].unit == "ok" or not found):
        return derived
    return found


def _derived_matches(n: Num, tables: list[Table]) -> list[Match]:
    unclear: list[Match] = []
    for t in tables:
        for j, col in enumerate(t.columns):                       # same column
            vals = [(v, i) for i, r in enumerate(t.nums) if (v := r[j]) is not None]
            if len(vals) < 2:
                continue
            ck = col_kind(t, j)
            total = sum(v for v, _ in vals)
            if not n.pct and ck != "percent":
                st = unit_status(n.unit, ck)
                if st != "no" and _in(n, total):
                    m = Match(f"Query {t.query}, total of column {col}", "column total", st)
                    if st == "ok":
                        return [m]
                    unclear.append(m)
            if n.pct and total and ck != "percent":               # a share of a count or a duration
                for v, i in vals:
                    if _in(n, v / total * 100):
                        return [Match(f"Query {t.query}, column {col}: row '{t.label(i)}' as a share of the "
                                      f"column total", "derived")]
            if n.pct and ck == "percent":                         # a ratio of percents isn't a percent
                continue
            st = "ok" if n.pct else unit_status(n.unit, ck)       # a percent change of any non-percent column is a percent
            if st == "no":
                continue
            hit = _pair_in_column(n, sorted(vals))
            if hit:
                rel, i, k = hit
                m = Match(f"Query {t.query}, column {col}: {rel} of rows '{t.label(i)}' and '{t.label(k)}'", "derived", st)
                if st == "ok":
                    return [m]
                unclear.append(m)
        for i, row in enumerate(t.nums):                          # same row
            cells = [(j, v) for j, v in enumerate(row) if v is not None]
            for j, a in cells:
                for k, b in cells:
                    if j == k or not (rel := _derived(n, a, b)):
                        continue
                    kj, kk = col_kind(t, j), col_kind(t, k)
                    if rel in ("difference", "sum"):
                        if unit_status(kj, kk) == "no":
                            continue
                        st = unit_status(n.unit, kj or kk)
                        if st == "no":
                            continue
                    elif rel in ("a / b", "percent change"):
                        if "percent" in (kj, kk):
                            continue
                        st = "ok"
                    else:
                        st = "unclear"
                    m = Match(f"Query {t.query}, row '{t.label(i)}': {rel} of {t.columns[j]} and {t.columns[k]}",
                              "derived" if len(t.rows) == 1 else "row", st)
                    if st == "ok":
                        return [m]
                    unclear.append(m)
    return unclear[:1]


def _pair_in_column(n: Num, svals: list[tuple[float, int]]) -> tuple[str, int, int] | None:
    """Find rows a, b in one column with a - b, a + b, a / b or (a - b) / b matching n (sorted bisect search)."""
    keys = [v for v, _ in svals]
    x = abs(n.value)
    for a, ia in svals:
        targets = []
        if n.pct:
            if x:
                targets += [("a / b", a * 100 / x)]
            targets += [("percent change", a / (1 + x / 100)), ("percent change", a / (1 - x / 100)) if x < 100 else None]
        else:
            targets += [("difference", a - x), ("difference", a + x), ("sum", x - a)]
            if "x" in n.text.lower() and x:
                targets += [("ratio", a / x)]
        for tgt in filter(None, targets):
            rel, b0 = tgt
            win = abs(b0) * 0.05 + 1.0
            lo, hi = bisect.bisect_left(keys, b0 - win), bisect.bisect_right(keys, b0 + win)
            for b, ib in svals[lo:hi]:
                if ib != ia and _derived(n, a, b) == rel:
                    return rel, ia, ib
    return None


def _derived(n: Num, a: float, b: float) -> str | None:
    if n.pct:
        if b and _in(n, a / b * 100):
            return "a / b"
        if b and _in(n, (a - b) / b * 100):
            return "percent change"
        return None
    if _in(n, a - b):
        return "difference"
    if _in(n, a + b):
        return "sum"
    if b and "x" in n.text.lower() and _in(n, a / b):
        return "ratio"
    return None


@functools.lru_cache(maxsize=1)
def _notes_numbers() -> frozenset[float]:
    vals = set()
    for f in ("data/quirks.md", "data/plain_words.md"):
        for g in re.findall(r"\d[\d,]*(?:\.\d+)?", (ROOT / f).read_text(encoding="utf-8")):
            vals.add(float(g.replace(",", "")))
    return frozenset(vals)


def _text_numbers(text: str) -> set[float]:
    return {float(g.replace(",", "")) for g in re.findall(r"\d[\d,]*(?:\.\d+)?", text or "")}


def check_numbers(answer: str, question: str, sql_runs: list[dict]) -> dict:
    """Numbers with no support in a query result, or found only at the wrong level (scope)."""
    nums, skipped = extract_numbers(answer, question)
    tables = result_tables(sql_runs)
    notes = _notes_numbers()
    sql_text = _text_numbers(" ".join(r.get("sql", "") for r in sql_runs))
    unmatched, supported, unclear = [], [], []
    headline_end = _headline_span(answer)
    clean = _strip_markup(answer)
    ranges = {}                                    # "10–11 days": index of the low end -> high end
    for k in range(len(nums) - 1):
        a, b = nums[k], nums[k + 1]
        if re.fullmatch(r"\s*(?:[–—-]|to)\s*", clean[a.end:b.start]) and a.pct == b.pct and a.value <= b.value:
            ranges[k] = k + 1
    done = set()
    for k, n in enumerate(nums):
        if k in done:
            continue
        if k in ranges:
            hi = nums[ranges[k]]
            done.add(ranges[k])
            inside = _range_support(n, hi, tables)
            if inside:
                supported.append({"number": f"{n.text}–{hi.text}", "headline": n.start < headline_end,
                                  "source": inside.how})
                continue
            ends = [(x, find_matches(x, tables)) for x in (n, hi)]
            if all(ms and ms[0].unit == "ok" and (not x.scope or _scope_ok(x, ms)) for x, ms in ends):
                supported.append({"number": f"{n.text}–{hi.text}", "headline": n.start < headline_end,
                                  "source": "both ends: " + "; ".join(ms[0].how for _, ms in ends)})
                continue
            for x, ms in ends:
                _judge(x, ms, x.start < headline_end, notes, sql_text, unmatched, supported, answer, tables, unclear)
            continue
        ms = find_matches(n, tables)
        _judge(n, ms, n.start < headline_end, notes, sql_text, unmatched, supported, answer, tables, unclear)
    return {"unmatched": unmatched, "supported": supported, "unit_unclear": unclear, "skipped": skipped}


def _scope_ok(n: Num, ms: list[Match]) -> bool:
    return any(m.level in ("single-row result", "total row", "column total") for m in ms) or \
        any(_names_row(n.context, m.how) for m in ms)


def _range_support(lo: Num, hi: Num, tables: list[Table]) -> Match | None:
    """A result value inside the range, at the level the claim describes."""
    a, b = abs(lo.value) - lo.tol, abs(hi.value) + hi.tol
    for t in tables:
        for i, row in enumerate(t.nums):
            for j, v in enumerate(row):
                if v is None or unit_status(hi.unit or lo.unit, col_kind(t, j)) != "ok":
                    continue
                for c in _candidates(v, lo.pct):
                    if a <= abs(c) <= b:
                        m = Match(f"Query {t.query}, row '{t.label(i)}', column {t.columns[j]}", _level(t, i))
                        if not (lo.scope or hi.scope) or _scope_ok(lo, [m]):
                            return m
    return None


def _judge(n: Num, ms: list[Match], headline: bool, notes, sql_text, unmatched: list, supported: list,
           answer: str, tables: list[Table], unclear: list) -> None:
    if ms and n.scope and not _scope_ok(n, ms):
        unmatched.append({"number": n.text, "context": n.context, "headline": headline,
                          "reason": "described as citywide / overall / total, but it matches only rows for "
                                    "individual groups (" + "; ".join(m.how for m in ms[:3]) + "); no query "
                                    "computed that level"})
        return
    if not ms and n.kind == "table":
        ms = _remainder_support(n, answer, tables)
    if ms and all(m.unit == "unclear" for m in ms):
        unclear.append({"number": n.text, "context": n.context, "headline": headline,
                        "unit": n.unit or "unclear", "source": ms[0].how})
        return
    if ms:
        supported.append({"number": n.text, "headline": headline, "source": ms[0].how})
        return
    where = []
    if any(_in(n, v) for v in notes):
        where.append("the notes files")
    if any(_in(n, v) for v in sql_text):
        where.append("the SQL text")
    wrong_unit = _wrong_unit_matches(n, tables)
    reason = ("found only in " + " and ".join(where) + ", not in any query result") if where else \
        "not found in any query result, and not simple arithmetic within one column or one row"
    if wrong_unit:
        reason += (f"; the same value appears only in a column with a different kind of unit "
                   f"({n.unit} in the answer: {wrong_unit})")
    unmatched.append({"number": n.text, "context": n.context, "headline": headline, "reason": reason})


def _wrong_unit_matches(n: Num, tables: list[Table]) -> str:
    """Where the value appears in a column of a different kind of unit (e.g. a percent that equals a day count)."""
    hits = []
    for t in tables:
        for i, row in enumerate(t.nums):
            for j, v in enumerate(row):
                if v is not None and unit_status(n.unit, col_kind(t, j)) == "no" and \
                        any(_in(n, c) for c in _candidates(v, n.pct)):
                    hits.append(f"Query {t.query}, row '{t.label(i)}', column {t.columns[j]} ({col_kind(t, j)})")
    return "; ".join(hits[:2])


def _remainder_support(n: Num, answer: str, tables: list[Table]) -> list[Match]:
    """An 'Other' row in an answer table = a result column's total minus the other rows the table shows."""
    for at in answer_tables(_strip_markup(answer)):
        for r_i, row in enumerate(at["rows"]):
            if " | ".join(row) not in n.context.strip("| ") and n.context.strip("| ") not in " | ".join(row):
                continue
            for c, cell in enumerate(row):
                if n.text not in cell:
                    continue
                others = [_first_num(r[c]) for k, r in enumerate(at["rows"]) if k != r_i and c < len(r)]
                if any(o is None for o in others):
                    continue
                rest = sum(o.value for o in others)
                for t in tables:
                    for j, col in enumerate(t.columns):
                        if unit_status(n.unit, col_kind(t, j)) == "no":
                            continue
                        vals = [r[j] for r in t.nums if r[j] is not None]
                        if len(vals) > len(others) and _in(n, sum(vals) - rest):
                            return [Match(f"Query {t.query}, column {col}: total minus the other rows the table shows",
                                          "derived")]
    return []


def _names_row(context: str, how: str) -> bool:
    """True if the sentence names the row a match came from (e.g. 'July 2025' for row '2025-07-01')."""
    m = re.search(r"row '([^']+)'", how)
    if not m:
        return False
    label = m.group(1).split(" · ")[0]
    ctx = context.lower()
    d = re.match(r"(\d{4})-(\d{2})", label)
    if d:
        y, mo = d.group(1), int(d.group(2))
        names = [calendar.month_name[mo].lower(), calendar.month_abbr[mo].lower()]
        return y in ctx and any(re.search(rf"\b{nm}\b", ctx) for nm in names)
    return len(label) > 3 and label.lower() in ctx


def _headline_span(answer: str) -> int:
    """End of the '**Answer:**' paragraph (headline numbers live there)."""
    m = re.search(r"\*\*Answer:\*\*", answer)
    if not m:
        return 0
    nxt = re.search(r"\n\s*\n|\n\*\*(Details|Caveats)", answer[m.end():])
    return m.end() + (nxt.start() if nxt else len(answer) - m.end())


# ---------------------------------------------------------------- check 2: omissions (plain_words.md)

STOP = set("a an the on in my is to of someone there i me near get it for at too our your this that my "
           "and or by with from be are was were has have do does did how what who many much".split())


def _stem(w: str) -> str:
    w = w.lower().strip("'\".,!?()")
    for suf in ("ies",):
        if w.endswith(suf) and len(w) > 4:
            return w[:-3] + "y"
    if w.endswith("es") and len(w) > 4 and w[-3] in "sxz":
        return w[:-2]
    if w.endswith("s") and len(w) > 3 and not w.endswith("ss"):
        return w[:-1]
    return w


def _tokens(text: str) -> set[str]:
    return {_stem(w) for w in re.findall(r"[A-Za-z']+", text)} - STOP


@functools.lru_cache(maxsize=1)
def _plain_words_rows() -> tuple:
    return tuple(_load_plain_words())


def load_plain_words() -> list[dict]:
    return list(_plain_words_rows())


def _load_plain_words() -> list[dict]:
    """Rows of the 'Residents say | RequestType | Notes' tables in data/plain_words.md."""
    rows, in_table = [], False
    for ln in (ROOT / "data/plain_words.md").read_text(encoding="utf-8").splitlines():
        if ln.startswith("| Residents say | RequestType"):
            in_table = True
            continue
        if not ln.startswith("|"):
            in_table = False
            continue
        if not in_table or re.match(r"^\|[\s:\-|]+\|$", ln):
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        phrases = re.findall(r"\"([^\"]+)\"", cells[0])
        types = re.findall(r"\*\*([^*]+)\*\*", cells[1])
        types = [re.sub(r"\s*\(\d[\d,.]*k?\)\s*$", "", t).strip() for t in types]
        rows.append({"phrases": phrases, "types": types, "notes": cells[2] if len(cells) > 2 else "",
                     "ask": "*ask*" in cells[1]})
    return rows


def _phrase_groups(phrase: str) -> list[set[str]]:
    """Content words of a phrase; 'couch / mattress' becomes one either-or group."""
    phrase = re.sub(r"\s*/\s*", "/", phrase)
    groups = []
    for w in phrase.split():
        alts = {_stem(a) for a in w.split("/") if a} - STOP
        if alts:
            groups.append(alts)
    return groups


def _loose(text: str) -> str:
    return re.sub(r"[\s\-_/*`]+", " ", text.translate(_LOOKALIKE).lower())


def check_omissions(question: str, answer: str, sql_runs: list[dict]) -> list[dict]:
    """Request types a matching resident phrase points to that the answer never names."""
    if not sql_runs:                                    # declines and clarifying questions
        return []
    q = _tokens(question)
    named = _loose(answer) + " " + _loose(" ".join(r.get("sql", "") for r in sql_runs))
    found, seen = [], set()
    for row in load_plain_words():
        if row["ask"]:
            continue
        hit = next((p for p in row["phrases"] if (g := _phrase_groups(p)) and all(grp & q for grp in g)), None)
        if not hit:
            continue
        for t in row["types"]:
            if _loose(t) not in named and t not in seen:
                seen.add(t)
                found.append({"type": t, "phrase": hit, "notes": row["notes"]})
    return found


# ---------------------------------------------------------------- check 4: date ranges

_LIT = r"(?:(?:DATE|TIMESTAMP)\s*)?'(\d{4}-\d{2}-\d{2})(?:[ T](\d{2}:\d{2}(?::\d{2})?))?'"
_COL = r"(?<![\w.])(?:\w+\.)?CreatedDate(?!\s*::\s*date)(?!\s*\)\s*::)"
_CMP = re.compile(rf"{_COL}\s*(>=|>|<=|<|=)\s*{_LIT}", re.I)
_BETWEEN = re.compile(rf"{_COL}\s+BETWEEN\s+{_LIT}\s+AND\s+{_LIT}", re.I)
_DATE_LEVEL = re.compile(rf"(CAST\s*\(\s*(?:\w+\.)?CreatedDate\s+AS\s+DATE\s*\)|(?:\w+\.)?CreatedDate\s*::\s*date|"
                         rf"date_trunc\(\s*'day'\s*,\s*(?:\w+\.)?CreatedDate\s*\))\s*(>=|>|<=|<|=|BETWEEN)", re.I)
_YEAR = re.compile(r"(?:year\s*\(\s*(?:\w+\.)?CreatedDate\s*\)|extract\s*\(\s*year\s+from\s+(?:\w+\.)?CreatedDate\s*\)|"
                   r"date_part\(\s*'year'\s*,\s*(?:\w+\.)?CreatedDate\s*\))\s*=\s*(\d{4})", re.I)
_OTHER_FN = re.compile(r"\b(month|year|date_trunc|strftime|extract|date_part|quarter|week|dayofyear)\s*\("
                       r"[^()]*CreatedDate[^()]*\)\s*(?:::\s*\w+\s*)?(=|<|>|!=|\bIN\b|\bBETWEEN\b)", re.I)


def _fn(part: str) -> str:
    return (rf"(?:{part}\s*\(\s*(?:\w+\.)?CreatedDate\s*\)|extract\s*\(\s*{part}\s+from\s+(?:\w+\.)?CreatedDate\s*\)|"
            rf"date_part\(\s*'{part}'\s*,\s*(?:\w+\.)?CreatedDate\s*\))")


_YEARS = re.compile(_fn("year") + r"\s*(?:=\s*(\d{4})|IN\s*\(([\d,\s]+)\))", re.I)
_MONTHS_F = re.compile(_fn("month") + r"\s*(?:BETWEEN\s+(\d{1,2})\s+AND\s+(\d{1,2})|IN\s*\(([\d,\s]+)\)|=\s*(\d{1,2}))", re.I)


def _d(s: str) -> dt.date:
    return dt.date.fromisoformat(s)


def query_ranges(sql: str, coverage: tuple[dt.date, dt.date]) -> dict:
    """The CreatedDate ranges a query covers (inclusive dates), date-only `<=` problems, and parse confidence."""
    where = sql
    problems, ranges, bounds = [], [], []
    for m in _BETWEEN.finditer(where):
        a, b, bt = m.group(1), m.group(3), m.group(4)
        end = _d(b) - dt.timedelta(days=1) if not bt else _d(b)
        if not bt:
            problems.append(f"`BETWEEN … AND '{b}'` on the timestamp CreatedDate stops at midnight, so it drops {b} "
                            "after 00:00")
        ranges.append((_d(a), end))
    rest = _BETWEEN.sub(" ", where)
    for m in _CMP.finditer(rest):
        op, d, t = m.group(1), _d(m.group(2)), m.group(3)
        if op in (">=", ">"):
            bounds.append(("lo", d, m.start()))
        elif op == "<":
            bounds.append(("hi", d - dt.timedelta(days=1) if not t else d, m.start()))
        elif op == "<=":
            if not t:
                problems.append(f"`CreatedDate <= '{d}'` on the timestamp CreatedDate stops at midnight, so it drops "
                                f"{d} after 00:00")
                bounds.append(("hi", d - dt.timedelta(days=1), m.start()))
            else:
                bounds.append(("hi", d, m.start()))
        elif op == "=":
            ranges.append((d, d))
    years = [int(y) for m in _YEARS.finditer(where) for y in ([m.group(1)] if m.group(1) else m.group(2).split(","))]
    mm = _MONTHS_F.search(where)
    if years and mm and len(_MONTHS_F.findall(where)) == 1:
        if mm.group(1):
            lo_m, hi_m = int(mm.group(1)), int(mm.group(2))
        else:
            ms = [int(x) for x in (mm.group(3).split(",") if mm.group(3) else [mm.group(4)])]
            lo_m, hi_m = min(ms), max(ms)
            if ms != list(range(lo_m, hi_m + 1)):
                years = []                                 # not a contiguous span: leave it to the Reviewer
        for y in years:
            ranges.append((dt.date(y, lo_m, 1), dt.date(y, hi_m, calendar.monthrange(y, hi_m)[1])))
    elif years and not mm:
        ranges += [(dt.date(y, 1, 1), dt.date(y, 12, 31)) for y in years]
    stripped = _MONTHS_F.sub(" ", _YEARS.sub(" ", where)) if years else where
    # pair each lower bound with the next upper bound, in text order
    bounds.sort(key=lambda b: b[2])
    lo = None
    for kind, d, _ in bounds:
        if kind == "lo":
            if lo is not None:
                ranges.append((lo, coverage[1]))
            lo = d
        else:
            ranges.append((lo or coverage[0], d))
            lo = None
    if lo is not None:
        ranges.append((lo, coverage[1]))
    other = bool(_OTHER_FN.search(stripped)) or bool(_DATE_LEVEL.search(where))
    if not ranges and not other:
        ranges.append(coverage)                          # no filter: the whole snapshot
    capped = [(max(a, coverage[0]), min(b, coverage[1])) for a, b in ranges]
    filtered = bool(bounds) or bool(_BETWEEN.search(where)) or bool(years) or "=" in "".join(
        mt.group(1) for mt in _CMP.finditer(rest))
    return {"ranges": capped, "problems": problems, "confident": not other, "filtered": filtered}


_MONTHNUM = {k: v for k, v in MONTHS.items()}
_STATED = re.compile(
    rf"(\d{{4}}-\d{{2}}-\d{{2}})|(?:\b({_MONTH_RE})\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?\b(?:,?\s+(\d{{4}}))?)|"
    rf"(?:\b({_MONTH_RE})\.?(?:\s+(\d{{4}})\b|(?=\s*(?:[–—-]|to\b|through\b|→)\s*(?:{_MONTH_RE}))))", re.I)


def parse_stated_ranges(line: str) -> list[tuple[dt.date, dt.date, str, str]] | None:
    """Ranges in a 'Date range used' line: (start, end, start granularity, end granularity). None if unsure."""
    toks = []
    for m in _STATED.finditer(line):
        if m.group(1):
            toks.append([_d(m.group(1)), "day", None])
        elif m.group(2):
            toks.append([(int(MONTHS[m.group(2).lower()]), int(m.group(3))), "day",
                         int(m.group(4)) if m.group(4) else None])
        elif m.group(5):
            toks.append([(int(MONTHS[m.group(5).lower()]), None), "month",
                         int(m.group(6)) if m.group(6) else None])
    if not toks or len(toks) % 2:
        return None
    # fill missing years from the next token that has one (then the previous)
    years = [t[0].year if isinstance(t[0], dt.date) else t[2] for t in toks]
    for i in range(len(toks)):
        if years[i] is None:
            nxt = next((y for y in years[i + 1:] if y), None) or next((y for y in reversed(years[:i]) if y), None)
            if nxt is None:
                return None
            years[i] = nxt
    out = []
    for k in range(0, len(toks), 2):
        pair = []
        for idx, pos in ((k, "start"), (k + 1, "end")):
            val, gran, _ = toks[idx]
            if isinstance(val, dt.date):
                pair.append((val, gran))
            else:
                mo, day = val
                y = years[idx]
                if day is None:
                    day = 1 if pos == "start" else calendar.monthrange(y, mo)[1]
                try:
                    pair.append((dt.date(y, mo, day), gran))
                except ValueError:
                    return None
        out.append((pair[0][0], pair[1][0], pair[0][1], pair[1][1]))
    return out


def _same(stated: dt.date, actual: dt.date, gran: str) -> bool:
    return (stated.year, stated.month) == (actual.year, actual.month) if gran == "month" else stated == actual


def check_dates(answer: str, sql_runs: list[dict], coverage: tuple[dt.date, dt.date]) -> list[str]:
    findings = []
    qr = [(i, query_ranges(r.get("sql", ""), coverage)) for i, r in enumerate(sql_runs, 1) if r.get("ok")]
    for i, q in qr:
        for p in q["problems"]:
            findings.append(f"Query {i}: {p}.")
    m = re.search(r"Date range used\s*:\**\s*(.+)", answer.translate(_LOOKALIKE), re.I)
    if not m or not qr:
        return findings
    stated = parse_stated_ranges(m.group(1))
    if stated is None or not all(q["confident"] for _, q in qr):
        return findings                                    # a filter we couldn't read: say nothing
    filtered = [q for _, q in qr if q["filtered"]]
    actual = {rg for q in (filtered or [q for _, q in qr]) for rg in q["ranges"]}
    for s0, s1, g0, g1 in stated:
        if not any(_same(s0, a0, g0) and _same(s1, a1, g1) for a0, a1 in actual):
            shown = "; ".join(f"{a} to {b}" for a, b in sorted(actual))
            findings.append(f"The stated range {s0} to {s1} doesn't match what the queries' CreatedDate filters cover "
                            f"({shown}, capped to the data's coverage {coverage[0]} to {coverage[1]}).")
    return findings


# ---------------------------------------------------------------- check 5: partial rankings

def answer_tables(answer: str) -> list[dict]:
    lines, out, i = answer.splitlines(), [], 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:\-|]+\|\s*$", lines[i + 1]):
            header = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            rows, j = [], i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                rows.append([c.strip() for c in lines[j].strip().strip("|").split("|")])
                j += 1
            out.append({"header": header, "rows": rows})
            i = j
        else:
            i += 1
    return out


def _first_num(cell: str) -> Num | None:
    clean = _strip_markup(cell)
    m = _NUM.search(clean)
    if not m or _DATE_CELL.match(clean.strip()) or re.search(r"\d{4}-\d{2}", clean):
        return None
    whole, frac, unit = m.group(2), m.group(3) or "", (m.group(4) or "").strip()
    decimals = len(frac) - 1 if frac else 0
    scale = SCALE.get(unit.lower(), 1.0) if unit.lower() not in ("%", "percent", "x", "×") else 1.0
    val = float(whole.replace(",", "") + frac) * scale
    return Num(m.group(0), val, 0.5 * 10 ** (-decimals) * scale, unit in ("%", "percent"), 0, 0, cell)


def check_rankings(answer: str, sql_runs: list[dict]) -> list[str]:
    findings = []
    tables = result_tables(sql_runs)
    for at in answer_tables(answer):
        if len(at["rows"]) < 3:
            continue
        rank_cols = {k for k, h in enumerate(at["header"]) if h.strip().lower() in ("rank", "#", "no.", "place")}
        for j, h in enumerate(at["header"]):
            if j in rank_cols:
                continue
            nums = [_first_num(r[j]) if j < len(r) else None for r in at["rows"]]
            if any(n is None for n in nums):
                continue
            vals = [n.value for n in nums]
            desc = all(a >= b for a, b in zip(vals, vals[1:]))
            asc = bool(rank_cols) and all(a <= b for a, b in zip(vals, vals[1:]))
            if not (desc or asc) or len(set(vals)) < 2 or _chronological(at):
                continue
            for t in tables:
                for c, col in enumerate(t.columns):
                    colvals = [(i, r[c]) for i, r in enumerate(t.nums) if r[c] is not None]
                    if len(colvals) <= len(vals):
                        continue
                    used = set()
                    for n in nums:
                        hit = next((i for i, v in colvals if i not in used and _in(n, v)), None)
                        if hit is None:
                            break
                        used.add(hit)
                    else:
                        edge = min(vals) if desc else max(vals)
                        skipped = [(i, v) for i, v in colvals if i not in used and
                                   ((v > edge + nums[0].tol) if desc else (v < edge - nums[0].tol))]
                        if skipped:
                            skipped.sort(key=lambda x: -x[1] if desc else x[1])
                            ex = ", ".join(f"'{t.label(i)}' ({t.rows[i][c]})" for i, _ in skipped[:5])
                            findings.append(
                                f"The table ranked by '{h}' ({'highest' if desc else 'lowest'} first) stops at "
                                f"{_fmt(edge)}, but Query {t.query} column {col} has {len(skipped)} more row(s) "
                                f"{'above' if desc else 'below'} that which the table leaves out: {ex}.")
                        break
                else:
                    continue
                break
    return findings


def _month_key(cell: str) -> tuple[int, int] | None:
    c = _strip_markup(cell).strip()
    m = re.match(r"(\d{4})-(\d{2})", c)
    if m:
        return int(m.group(1)), int(m.group(2))
    m = re.match(rf"({_MONTH_RE})\.?\s+(\d{{4}})", c, re.I)
    return (int(m.group(2)), MONTHS[m.group(1).lower()]) if m else None


def _chronological(at: dict) -> bool:
    """A table whose first column is months in time order is a time series, not a ranking."""
    keys = [_month_key(r[0]) for r in at["rows"] if r]
    return all(keys) and keys == sorted(keys)


def _fmt(v: float) -> str:
    return f"{v:,.0f}" if float(v).is_integer() else f"{v:,.2f}"


# ---------------------------------------------------------------- all checks

def run_all(question: str, answer: str, sql_runs: list[dict], coverage: tuple[dt.date, dt.date]) -> dict:
    return {
        "numbers": check_numbers(answer, question, sql_runs),
        "omissions": check_omissions(question, answer, sql_runs),
        "dates": check_dates(answer, sql_runs, coverage),
        "rankings": check_rankings(answer, sql_runs),
    }


def format_findings(f: dict) -> str:
    """The 'Code check findings' section of the Reviewer's input."""
    out = ["## Code check findings",
           "Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one."]
    nu = f["numbers"]["unmatched"]
    out.append("\n### Numbers without support in a query result")
    out += [f"- **{u['number']}**{' (headline)' if u['headline'] else ''}: {u['reason']}. In: \"{u['context'][:220]}\""
            for u in nu] or ["- None: every number checked was found in a query result or simple arithmetic on one."]
    uu = f["numbers"].get("unit_unclear") or []
    if uu:
        out.append("\n### Numbers matched only where the kind of unit is unclear")
        out += [f"- **{u['number']}**{' (headline)' if u['headline'] else ''} (unit in the answer: {u['unit']}): "
                f"matches {u['source']}, but the code couldn't tell if the units agree. In: \"{u['context'][:220]}\""
                for u in uu]
    hs = [s for s in f["numbers"]["supported"] if s["headline"]]
    if hs:
        out.append("\n### Headline numbers and where the code found them")
        out += [f"- {s['number']}: {s['source']}" for s in hs]
    out.append("\n### Related request types the answer doesn't name")
    out += [f"- **{o['type']}**: plain_words.md maps \"{o['phrase']}\" to it. Notes: {o['notes'] or '—'}"
            for o in f["omissions"]] or ["- None found."]
    out.append("\n### Date filters vs the stated date range")
    out += [f"- {d}" for d in f["dates"]] or ["- No problem found (or the filters were too complex to check in code)."]
    out.append("\n### Ranked tables")
    out += [f"- {r}" for r in f["rankings"]] or ["- No ranked table skips rows the query returned."]
    return "\n".join(out)
