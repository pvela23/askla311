"""Build app/cached/cards.json: the six saved answer cards, with fresh query results. No model calls.

    .venv/bin/python scripts/export_cards.py

The card wording is fixed (approved by hand, from the design preview). The numbers are not: each card's
SQL is taken from the Reviewer v3 run report, re-run read-only on the local database through the guarded
Executor (the one the app's live mode uses), and the chart values come from those results. Every number in
a card's answer, notes and "Requests used" line is checked against the results after normal (half-up)
rounding; if any doesn't match, the export lists them all and stops without writing cards.json.
Queries the AND/OR check rejected in the run are never used.
"""
from __future__ import annotations

import datetime as dt
import decimal
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

REPORT = ROOT / "benchmark/runs/reviewer_v3_openrouter_rep1_2026-12-24.md"
OUT = ROOT / "app/cached/cards.json"
RUN_DAY = "December 24, 2026"

# --- the approved card text ----------------------------------------------------------------------------
# `queries` name the Analyst queries in the report ("Draft d SQL n"); `show` is the one shown in Show your work.
CARDS = [
    {"id": "complaints", "benchmark_q": 1, "badge": "ok",
     "question": "What do people in LA complain about most this year?",
     "answer": "Illegal dumping, by a wide margin. Residents have reported it 465,779 times in 2026, more than "
               "twice as often as graffiti, which comes second.",
     "chart_title": "Complaints in 2026, top ten types",
     "notes": ["December is only counted through the 21st.",
               "Information calls and booked bulky-item pickups are left out, because they are not complaints.",
               "Graffiti counts are resident reports only, not jobs logged by city crews."],
     "dates": "January 1 to December 21, 2026", "rows": "952,016 across these ten types",
     "review": "The AI reviewer approved the first draft.",
     "queries": {"top10": (1, 1)}, "show": "top10"},
    {"id": "pothole_waits", "benchmark_q": 7, "badge": "ok",
     "question": "Which areas wait longest for pothole fixes?",
     "answer": "Mid City waits longest. The typical street repair there takes 15 days, followed by Hollywood "
               "Studio District at about 12.",
     "chart_title": "Typical wait for a street repair, five slowest areas",
     "notes": ["The city groups potholes with cracks and other broken pavement, so this covers all of them.",
               "Requests still open are not counted, so real waits are likely longer.",
               "Only areas with at least 100 finished repairs are ranked."],
     "dates": "March 28, 2025 to December 21, 2026", "rows": "3,159 finished requests in these five areas",
     "review": "The AI reviewer approved the first draft.",
     "queries": {"areas": (1, 1)}, "show": "areas"},
    {"id": "dumping_speed", "benchmark_q": 8, "badge": "ok",
     "question": "Is the city picking up illegal dumping faster than last year?",
     "answer": "Yes. The typical pickup took 1.8 days in April to November 2026, down from 2.9 days in the same "
               "months of 2025.",
     "chart_title": "Typical wait for a pickup, April to November",
     "notes": ["Crews found nothing to pick up in about 26% of requests in 2025 and 27% in 2026. Those are not "
               "counted in the wait.",
               "Only April to November is compared, because early 2025 is missing from the data.",
               "Fewer than 1% of the April to November 2026 requests are still open."],
     "dates": "April to November, 2025 and 2026", "rows": "221,632 in 2025 and 220,682 in 2026",
     "review": "A safety check blocked one faulty query before it ran. The reviewer sent the first draft back "
               "once, then approved the second.",
     "queries": {"monthly": (1, 2), "yearly": (1, 3), "not_out": (1, 4)}, "show": "yearly"},
    {"id": "graffiti", "benchmark_q": 9, "badge": "warn",
     "question": "Is graffiti getting worse lately?",
     "answer": "Reports are down about 11% citywide. Outside Council District 1, where online reports are filed "
               "over and over, they fell about 26%.",
     "chart_title": "Resident graffiti reports, April to November",
     "notes": ["Fewer reports does not prove there is less graffiti.",
               "Much of the District 1 total is repeat online filing. We do not know who files it.",
               "City crews began logging their own graffiti jobs in March 2026. Those are left out so the years "
               "compare fairly."],
     "dates": "April to November, 2025 and 2026", "rows": "143,411 in 2025 and 128,199 in 2026",
     "review": "The AI reviewer approved the first draft.",
     "queries": {"by_area": (1, 2), "total": (1, 3)}, "show": "by_area"},
    {"id": "trash_near_me", "benchmark_q": 12, "badge": "ask", "query_source_q": 10,
     "question": "How bad is the trash thing near me?",
     "answer": "That could mean a few different things. Is it dumped trash, a missed bulky-item pickup, or an "
               "overflowing public bin? And which area should I check?",
     "reply": "Dumped trash, in Van Nuys",
     "follow": {"badge": "ok", "answer": "It is the biggest complaint in Van Nuys. Residents reported illegal dumping "
                                         "28,967 times since late March 2025, about 60% of all complaints there."},
     "chart_title": "Top five complaints in Van Nuys",
     "notes": ["Van Nuys here means the Van Nuys Neighborhood Council area.",
               "Booked bulky-item pickups are a separate service and are not counted."],
     "dates": "March 28, 2025 to December 21, 2026", "rows": "48,102 complaints in Van Nuys",
     "review": "The numbers come from the saved question about the top complaints in Van Nuys. The AI reviewer "
               "approved its first draft.",
     "queries": {"top10": (1, 1), "total": (1, 2)}, "show": ["top10", "total"]},
    {"id": "crime", "benchmark_q": 15, "badge": "no",
     "question": "Has crime gone up in Hollywood since 2022?",
     "answer": "I only have 311 service requests, which do not include crime. They also start in March 2025.",
     "notes_title": "What I can tell you about Hollywood",
     "notes": ["How many homeless encampment reports were made there",
               "The most common complaints, such as graffiti and illegal dumping",
               "How the number of 311 requests has changed since spring 2025"],
     "queries": {}},
]

Q1_LABELS = {"Illegal Dumping Item Pickup": "Illegal dumping", "Graffiti Removal": "Graffiti",
             "Homeless Encampment": "Homeless encampments", "Street Pavement Issues": "Street pavement",
             "Streetlight Repair Services": "Streetlight repair", "Dead Animal Removal": "Dead animals",
             "Landscape Maintenance": "Landscape maintenance", "Dockless Mobility Enforcement": "Scooters and bikes",
             "Obstructions": "Obstructions", "Tree Emergency": "Tree emergencies"}
Q12_LABELS = {"Illegal Dumping Item Pickup": "Illegal dumping", "Graffiti Removal": "Graffiti",
              "Homeless Encampment": "Homeless encampments", "Street Pavement Issues": "Street pavement",
              "Dead Animal Removal": "Dead animals"}
Q7_LABELS = {"MID CITY NC": "Mid City", "HOLLYWOOD STUDIO DISTRICT NC": "Hollywood Studio District",
             "P.I.C.O. NC": "P.I.C.O.", "GREATER WILSHIRE NC": "Greater Wilshire", "BOYLE HEIGHTS NC": "Boyle Heights"}


class Mismatch(Exception):
    pass


# --- reading the report and running the queries ------------------------------------------------------------
def report_queries(n: int) -> dict[tuple[int, int], dict]:
    """The Analyst queries of benchmark question n in the v3 report, keyed by (draft, query number)."""
    md = REPORT.read_text(encoding="utf-8")
    starts = [m.start() for m in re.finditer(r"^## Q\d+\. ", md, re.M)] + [len(md)]
    sec = next(md[a:b] for a, b in zip(starts, starts[1:]) if md[a:].startswith(f"## Q{n}. "))
    out = {}
    for m in re.finditer(r"<details><summary>Draft (\d+) SQL (\d+): (.*?)</summary>(.*?)</details>", sec, re.S):
        purpose, status = m.group(3).rsplit(" — ", 1)
        sql = re.search(r"^(`{3,4})sql\n(.*?)\n\1$", m.group(4), re.M | re.S).group(2)
        out[(int(m.group(1)), int(m.group(2)))] = {"purpose": purpose, "status": status, "sql": sql}
    return out


def _plain(v):
    if isinstance(v, decimal.Decimal):
        return float(v)
    if isinstance(v, (dt.datetime, dt.date)):
        return v.isoformat()
    return v


def run_queries(ex, card: dict) -> dict[str, dict]:
    if not card["queries"]:
        return {}
    saved = report_queries(card.get("query_source_q", card["benchmark_q"]))
    out = {}
    for name, key in card["queries"].items():
        q = saved[key]
        if not q["status"].startswith("ok"):
            raise Mismatch(f"Q{card['benchmark_q']} {name}: Draft {key[0]} SQL {key[1]} failed in the run "
                           f"({q['status']}); it is never used.")
        r = ex.run(q["sql"])
        if not r.ok or r.truncated:
            raise Mismatch(f"Q{card['benchmark_q']} {name}: the query didn't run cleanly now: "
                           f"{r.error_type or 'truncated'} {r.error or ''}")
        out[name] = {"purpose": q["purpose"], "sql": q["sql"], "columns": list(r.columns),
                     "rows": [[_plain(v) for v in row] for row in r.rows], "row_count": r.row_count}
    return out


def table(res: dict) -> list[dict]:
    return [dict(zip(res["columns"], row)) for row in res["rows"]]


# --- number checks -------------------------------------------------------------------------------------------
def rounded(v: float, places: int) -> decimal.Decimal:
    return decimal.Decimal(str(v)).quantize(decimal.Decimal(1).scaleb(-places), rounding=decimal.ROUND_HALF_UP)


def shown_value(token: str) -> tuple[decimal.Decimal, int]:
    t = token.replace(",", "").rstrip("%")
    return decimal.Decimal(t), (len(t.split(".")[1]) if "." in t else 0)


class Checker:
    """Collects number checks for one card: `num` for a measured number, `fixed` for a number that isn't a query
    result (a year, a date, a rule), `claim` for a worded claim. Every number in the card's text must be covered."""

    def __init__(self, card: dict):
        self.card, self.rows, self.covered, self.problems = card, [], [], []

    def _texts(self) -> dict[str, str]:
        t = {"answer": self.card["answer"], "rows": self.card.get("rows", ""),
             "reply": self.card.get("reply", ""), "follow answer": (self.card.get("follow") or {}).get("answer", "")}
        t.update({f"note {i + 1}": n for i, n in enumerate(self.card["notes"])})
        t.update({f"chart note {g['name']}": g["note"] for g in (self.card.get("chart") or {}).get("groups", [])
                  if g.get("note")})
        t.update({"dates": self.card.get("dates", "")})
        return t

    def _find(self, where: str, token: str) -> None:
        text = self._texts().get(where, "")
        if not re.search(rf"(?<![\d.,]){re.escape(token)}(?!\d|,\d|\.\d)", text):
            self.problems.append(f"{where}: expected to find {token!r} in {text!r}")
        self.covered.append((where, token))

    def num(self, where: str, token: str, values, label: str) -> None:
        """`token` as shown (e.g. '2.9', '465,779', '26%'); every value must round to it."""
        self._find(where, token)
        shown, places = shown_value(token)
        values = values if isinstance(values, list) else [values]
        ok = all(rounded(v, places) == shown for v in values)
        self.rows.append({"where": where, "shown": token, "what": label,
                          "query": ", ".join(f"{v:,.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else f"{v:,}"
                                             for v in values), "ok": ok})
        if not ok:
            self.problems.append(f"{where}: shows {token} ({label}) but the query gives "
                                 f"{', '.join(str(v) for v in values)}")

    def fixed(self, where: str, token: str, reason: str, ok: bool = True) -> None:
        self._find(where, token)
        self.rows.append({"where": where, "shown": token, "what": reason, "query": "—", "ok": ok})
        if not ok:
            self.problems.append(f"{where}: {token} — {reason}: doesn't hold")

    def claim(self, where: str, words: str, ok: bool, detail: str) -> None:
        if words not in self._texts().get(where, ""):
            self.problems.append(f"{where}: expected the words {words!r}")
        self.rows.append({"where": where, "shown": words, "what": "claim", "query": detail, "ok": ok})
        if not ok:
            self.problems.append(f"{where}: {words!r} doesn't hold: {detail}")

    def finish(self) -> None:
        """Every number token in the card's text must have been checked."""
        for where, text in self._texts().items():
            for m in re.finditer(r"\d[\d,]*(?:\.\d+)?%?", text):
                tok = m.group(0).rstrip(",")
                if (where, tok) not in self.covered:
                    self.problems.append(f"{where}: the number {tok!r} isn't checked against anything")


def build(ex) -> tuple[list[dict], list[str]]:
    first, last = ex.run("SELECT min(CreatedDate)::DATE, max(CreatedDate)::DATE FROM cases").rows[0]
    first, last = str(first), str(last)
    cards, problems = [], []
    for spec in CARDS:
        card = {k: v for k, v in spec.items() if k not in ("queries", "show")}
        try:
            res = run_queries(ex, spec)
        except Mismatch as e:
            problems.append(str(e))
            continue
        card["queries"] = res
        shows = [spec["show"]] if isinstance(spec.get("show"), str) else spec.get("show", [])
        card["sql"] = [res[k]["sql"] for k in shows]
        c = Checker(card)
        q = spec["benchmark_q"]
        last_day_ok, first_day_ok = last == "2026-12-21", first == "2025-03-28"

        if q == 1:
            rows = table(res["top10"])
            card["chart"] = {"title": spec["chart_title"], "unit": "count", "groups": [
                {"name": Q1_LABELS[r["RequestType"]], "note": "", "bars": [{"key": "", "value": r["complaints"]}]}
                for r in rows]}
            if [r["RequestType"] for r in rows] != list(Q1_LABELS):
                problems.append(f"Q1: the top ten types or their order changed: {[r['RequestType'] for r in rows]}")
            c.num("answer", "465,779", rows[0]["complaints"], "Illegal Dumping Item Pickup, 2026")
            c.fixed("answer", "2026", "the year asked about")
            c.claim("answer", "more than twice as often as graffiti", rows[0]["complaints"] > 2 * rows[1]["complaints"],
                    f"{rows[0]['complaints']:,} / {rows[1]['complaints']:,} = {rows[0]['complaints'] / rows[1]['complaints']:.2f}")
            c.claim("answer", "graffiti, which comes second", rows[1]["RequestType"] == "Graffiti Removal",
                    f"second row: {rows[1]['RequestType']}")
            c.num("rows", "952,016", sum(r["complaints"] for r in rows), "sum of the ten rows")
            c.fixed("note 1", "21", f"last day of data ({last})", last_day_ok)
            c.fixed("dates", "1", "the query starts 2026-01-01", "'2026-01-01'" in card["sql"][0])
            c.fixed("dates", "21", f"last day of data ({last})", last_day_ok)
            c.fixed("dates", "2026", "the year asked about")

        elif q == 7:
            rows = [r for r in table(res["areas"]) if not r["small_sample"]][:5]
            card["chart"] = {"title": spec["chart_title"], "unit": "days", "groups": [
                {"name": Q7_LABELS.get(r["area"], r["area"]), "note": "", "bars": [{"key": "", "value": r["typical_wait_days"]}]}
                for r in rows]}
            if [r["area"] for r in rows] != list(Q7_LABELS):
                problems.append(f"Q7: the five slowest areas changed: {[r['area'] for r in rows]}")
            c.num("answer", "15", rows[0]["typical_wait_days"], "Mid City typical wait, days")
            c.num("answer", "12", rows[1]["typical_wait_days"], "Hollywood Studio District typical wait, days (\"about 12\")")
            c.num("rows", "3,159", sum(r["used_for_wait"] for r in rows), "usable waits in the five areas")
            c.fixed("note 3", "100", "the ranking minimum (quirks §9); each of the five has ≥ 100 usable waits",
                    all(r["used_for_wait"] >= 100 for r in rows))
            c.fixed("dates", "28", f"first day of data ({first})", first_day_ok)
            c.fixed("dates", "2025", f"first day of data ({first})", first_day_ok)
            c.fixed("dates", "21", f"last day of data ({last})", last_day_ok)
            c.fixed("dates", "2026", f"last day of data ({last})", last_day_ok)

        elif q == 8:
            yr = {int(r["year"]): r for r in table(res["yearly"])}
            no = {int(r["year"]): r for r in table(res["not_out"])}
            mo = [r for r in table(res["monthly"]) if int(r["year"]) == 2026]
            card["chart"] = {"title": spec["chart_title"], "unit": "days", "groups": [
                {"name": str(y), "note": "", "bars": [{"key": "", "value": yr[y]["typical_wait_days"], "year": y}]}
                for y in (2025, 2026)]}
            c.num("answer", "1.8", yr[2026]["typical_wait_days"], "typical wait Apr–Nov 2026, days")
            c.num("answer", "2.9", yr[2025]["typical_wait_days"], "typical wait Apr–Nov 2025, days")
            c.fixed("answer", "2026", "the later year compared")
            c.fixed("answer", "2025", "the earlier year compared")
            c.num("rows", "221,632", yr[2025]["used_for_wait"], "usable waits Apr–Nov 2025")
            c.num("rows", "220,682", yr[2026]["used_for_wait"], "usable waits Apr–Nov 2026")
            c.fixed("rows", "2025", "year")
            c.fixed("rows", "2026", "year")
            c.num("note 1", "26%", 100 * no[2025]["item_not_out"] / no[2025]["all_requests"],
                  "nothing to pick up, % of requests, Apr–Nov 2025")
            c.num("note 1", "27%", 100 * no[2026]["item_not_out"] / no[2026]["all_requests"],
                  "nothing to pick up, % of requests, Apr–Nov 2026")
            c.fixed("note 1", "2025", "year")
            c.fixed("note 1", "2026", "year")
            c.fixed("note 2", "2025", f"first day of data ({first})", first_day_ok)
            share = 100 * sum(r["still_open"] for r in mo) / sum(r["all_requests"] for r in mo)
            c.claim("note 3", "Fewer than 1%", share < 1, f"{sum(r['still_open'] for r in mo):,} of "
                    f"{sum(r['all_requests'] for r in mo):,} = {share:.2f}% still open, Apr–Nov 2026")
            c.covered.append(("note 3", "1%"))
            c.fixed("note 3", "2026", "year")
            c.fixed("dates", "2025", "year")
            c.fixed("dates", "2026", "year")

        elif q == 9:
            by = {(int(r["yr"]), r["area"]): r["requests"] for r in table(res["by_area"])}
            tot = {int(r["yr"]): r["total_requests"] for r in table(res["total"])}
            rows3 = [("All of LA", tot[2025], tot[2026]), ("Council District 1", by[(2025, "CD1")], by[(2026, "CD1")]),
                     ("Rest of LA", by[(2025, "Rest of LA")], by[(2026, "Rest of LA")])]
            pct = lambda a, b: 100 * (b - a) / a                                    # noqa: E731
            notes = {"All of LA": "Down 10.6%", "Council District 1": "Up 17.6%", "Rest of LA": "Down 26.1%"}
            card["chart"] = {"title": spec["chart_title"], "unit": "count", "groups": [
                {"name": name, "note": notes[name], "bars": [{"key": "2025", "value": a}, {"key": "2026", "value": b}]}
                for name, a, b in rows3]}
            if tot[2025] != by[(2025, "CD1")] + by[(2025, "Rest of LA")] or tot[2026] != by[(2026, "CD1")] + by[(2026, "Rest of LA")]:
                problems.append("Q9: all of LA doesn't equal Council District 1 plus the rest of LA")
            for name, a, b in rows3:
                word, val = notes[name].split()
                c.num(f"chart note {name}", val, abs(pct(a, b)), f"{name} change, %")
                c.claim(f"chart note {name}", word, (word == "Down") == (b < a), f"{a:,} → {b:,}")
            c.num("answer", "11%", abs(pct(tot[2025], tot[2026])), "all of LA change, % (\"down about 11%\")")
            c.claim("answer", "down about 11% citywide", tot[2026] < tot[2025], f"{tot[2025]:,} → {tot[2026]:,}")
            c.fixed("answer", "1", "Council District 1 (the query's CD = 1)", "CD = 1" in card["sql"][0])
            c.num("answer", "26%", abs(pct(*rows3[2][1:])), "rest of LA change, % (\"fell about 26%\")")
            c.num("rows", "143,411", tot[2025], "all of LA, Apr–Nov 2025")
            c.num("rows", "128,199", tot[2026], "all of LA, Apr–Nov 2026")
            c.fixed("rows", "2025", "year")
            c.fixed("rows", "2026", "year")
            c.fixed("note 2", "1", "Council District 1")
            c.fixed("note 3", "2026", "crews started logging their own jobs in March 2026 (quirks.md §2)")
            c.fixed("dates", "2025", "year")
            c.fixed("dates", "2026", "year")

        elif q == 12:
            rows = table(res["top10"])[:5]
            total = table(res["total"])[0]["total_complaints"]
            card["chart"] = {"title": spec["chart_title"], "unit": "count", "groups": [
                {"name": Q12_LABELS[r["RequestType"]], "note": "", "bars": [{"key": "", "value": r["complaints"]}]}
                for r in rows]}
            if [r["RequestType"] for r in rows] != list(Q12_LABELS):
                problems.append(f"Q12: the top five Van Nuys types or their order changed: {[r['RequestType'] for r in rows]}")
            c.claim("follow answer", "It is the biggest complaint in Van Nuys",
                    rows[0]["RequestType"] == "Illegal Dumping Item Pickup", f"first row: {rows[0]['RequestType']}")
            c.num("follow answer", "28,967", rows[0]["complaints"], "illegal dumping complaints, Van Nuys NC")
            c.num("follow answer", "60%", 100 * rows[0]["complaints"] / total, "illegal dumping share of Van Nuys complaints, %")
            c.fixed("follow answer", "2025", f"first day of data ({first}): late March 2025", first_day_ok)
            c.num("rows", "48,102", total, "all complaints, Van Nuys NC")
            c.fixed("note 1", "Van Nuys Neighborhood Council", "both queries filter NCName = 'VAN NUYS NC'",
                    all("NCName = 'VAN NUYS NC'" in x for x in card["sql"]))
            c.fixed("dates", "28", f"first day of data ({first}); the queries have no date filter",
                    first_day_ok and not any("CreatedDate" in x for x in card["sql"]))
            c.fixed("dates", "2025", f"first day of data ({first})", first_day_ok)
            c.fixed("dates", "21", f"last day of data ({last})", last_day_ok)
            c.fixed("dates", "2026", f"last day of data ({last})", last_day_ok)

        elif q == 15:
            c.fixed("answer", "311", "the dataset's name")
            c.fixed("answer", "2025", f"first day of data ({first}): March 2025", first.startswith("2025-03"))
            c.fixed("note 3", "311", "the dataset's name")
            c.fixed("note 3", "2025", f"first day of data ({first}): spring 2025", first.startswith("2025-03"))

        c.finish()
        card["checks"] = c.rows
        problems += [f"Q{q}: {p}" for p in c.problems]
        cards.append(card)
    return cards, problems


# --- privacy scan ---------------------------------------------------------------------------------------------
PRIVATE_COLUMNS = {"casenumber", "latitude", "longitude", "address", "streetaddress", "owner", "location"}


def privacy_problems(cards: list[dict]) -> list[str]:
    out = []
    text = json.dumps(cards, ensure_ascii=False)
    for c in cards:
        for name, r in c.get("queries", {}).items():
            bad = {col for col in r["columns"] if col.lower() in PRIVATE_COLUMNS}
            if bad:
                out.append(f"{c['id']} {name}: result has private columns {sorted(bad)}")
    if re.search(r"(?<![\d.])\d{7,}(?!\d)", text):            # a whole number of 7+ digits; decimals don't count
        out.append("a run of 7 or more digits (looks like a case number)")
    if re.search(r"-?\b1[01]\d\.\d{3,}|\b3[34]\.\d{4,}", text):
        out.append("a number that looks like a coordinate")
    if re.search(r"\b\d{1,5}\s+[A-Za-z]+(\s+[A-Za-z]+)?\s+(st|ave|blvd|rd|dr|way|pl|street|avenue|boulevard)\b", text, re.I):
        out.append("text that looks like a street address")
    return out


def git_rev() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except OSError:
        return "unknown"


def main() -> None:
    from citylens.executor import Executor

    with Executor() as ex:
        cards, problems = build(ex)
    problems += privacy_problems(cards)
    for c in cards:
        print(f"\nQ{c['benchmark_q']}  {c['question']}")
        for r in c["checks"]:
            print(f"  {'ok ' if r['ok'] else 'NO '} {r['where']:<28} {r['shown']:<40} {r['query']:<40} {r['what']}")
    if problems:
        print("\nSTOPPED: these don't match the query results, so cards.json was not written:", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        sys.exit(1)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"run_day": RUN_DAY, "data_through": "December 21, 2026",
                               "source_report": str(REPORT.relative_to(ROOT)), "code_version": git_rev(),
                               "cards": cards}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nWrote {OUT.relative_to(ROOT)} ({len(cards)} cards). Every number matched.")


if __name__ == "__main__":
    main()
