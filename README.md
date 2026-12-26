# AskLA311

**Ask LA's 311 data. Get an honest answer.**

> The project is called **AskLA311**. The code package is named `citylens` (the project's first name was CityLens LA), and the settings use `CITYLENS_` names.

> Unofficial project built on public City of Los Angeles open data. Not affiliated with the City of LA or MyLA311.
>
> Data: MyLA311 Cases, City of Los Angeles - Information Technology Agency, CC0 1.0

![The AskLA311 app showing the saved answer to "Is graffiti getting worse lately?": an "Answered with caveats" badge, the answer that resident reports are down about 11% citywide and about 26% outside Council District 1, and a bar chart of resident graffiti reports for April to November in 2025 and 2026 for all of LA, Council District 1 and the rest of LA](docs/askla311.png)

## Overview

AskLA311 is an AI analyst for Los Angeles MyLA311 service requests. You ask a question in everyday English. It answers from the city's open data, shows its work, and says so when the data can't support an answer. A second AI reviews each answer before you see it. Accuracy is measured against a hand-verified benchmark, not claimed.

### Results

| Test | Result |
|---|---|
| 15 questions, no notes about the data | 7 wrong |
| Same 15 questions, same AI, with the notes | 0 to 2 wrong across three runs |
| Same 15 questions, latest full run (2026-12-25) | 10 of 12 fully right, 2 right with a flaw, 3 of 3 correctly declined |
| New questions it had never seen (earlier version, 2026-12-22) | 7.0 of 12 on average over three runs, 4 of 9 correctly declined; not retested since |

Each test has 12 questions to handle and 3 to decline. The 15 questions were used to improve the app, so the last row is the fairer test. It can still be wrong: check important numbers. Details: [benchmark/RESULTS.md](benchmark/RESULTS.md).

**Status:**
- **Built and benchmarked:** the data layer, a guarded SQL executor, three database views, the Analyst, and Reviewers v1, v2 and v3 (v3 is the default).
- **The app** ([app.py](app.py)) is built in two steps: six saved answer cards, and live questions in a compact chat. It runs locally and isn't hosted.
- **Scores** are in [benchmark/RESULTS.md](benchmark/RESULTS.md). The design is in [SCOPE.md](SCOPE.md).

## How it works

```
Question
  → Analyst: writes SQL
  → Safety check: read-only, SELECT only, privacy guard, AND/OR check
  → DuckDB: runs the query on the local copy of the data
  → Analyst: writes a draft answer from the results
  → Reviewer: checks the draft against the queries and their results
        APPROVED → Answer
        REVISE   → back to the Analyst with specific feedback (at most 2 rounds;
                   if it still isn't approved, the answer is marked "Answered with caveats")
```

- **Analyst** ([citylens/baseline.py](citylens/baseline.py)): gets the schema (including the views), [data/quirks.md](data/quirks.md), [data/plain_words.md](data/plain_words.md) and today's date. It may run up to 6 queries per question. It can also ask one clarifying question, or decline.
- **Safety check** ([citylens/executor.py](citylens/executor.py)): every query, the Reviewer's included, goes through a guarded executor. It is read-only, runs one SELECT per call, has a 30-second timeout and returns at most 1,000 rows. Local-file access, extension loading and setting changes are blocked.
  - The **AND/OR check** rejects a query that mixes `AND` and `OR` at one level without parentheses.
  - The **privacy guard** ([citylens/privacy.py](citylens/privacy.py)) lets queries read only an allowlist of columns. Nothing that locates a property or an exact point (addresses, coordinates, map grid) or names a person can be read, and case numbers can only be counted. It rejects any query it can't check.
- **Reviewer v3** (the default; [citylens/reviewer_v3.py](citylens/reviewer_v3.py)) sees the question, every query and its result, the draft and both notes files. It may run 2 spot-check queries per review.
  - It does everything Reviewer v2 does. Code checks ([citylens/review_checks.py](citylens/review_checks.py)) run first and pass their findings to the Reviewer. They flag numbers no query result supports, related request types the answer doesn't name, date filters that don't match the stated range, and ranked tables that skip rows.
  - The Reviewer marks each issue blocking or minor. Only blocking issues send a draft back.
  - v3 adds four checks: the answer fits the question, comparisons are fair, claims are backed by the results or the notes, and the caveats the notes require are there. A problem found by these four always sends the draft back.
  - Choose the version with `CITYLENS_REVIEWER` in `.env` (`v1`, `v2` or `v3`; default `v3`).
- **Model:** both agents use `nvidia/nemotron-3-ultra-550b-a55b`.
  - The provider is set by `LLM_PROVIDER` in `.env` (`anthropic`, `gemini`, `nvidia` or `openrouter`). There is no default, and the code stops with an error rather than switch provider on its own.
  - Runs since 2026-12-24 use OpenRouter. Requests go only to DeepInfra, with OpenRouter's fallbacks off, and providers that store or train on requests are refused. Every call asks for the standard service tier (`service_tier: "default"`). Reports show the company that served each answer and the cost OpenRouter reports.

## Architecture

```mermaid
flowchart TD
    subgraph entry["Ways in"]
        APP["AskLA311 app<br/>app.py"]
        RUN["Benchmark runners<br/>scripts/run_reviewer.py<br/>scripts/run_benchmark.py"]
    end

    CARDS[("Six saved cards<br/>app/cached/cards.json")]
    LIVE["Live questions<br/>citylens/live.py<br/>3-minute limit, badges, charts"]

    subgraph crew["Crew (LangGraph): citylens/reviewer.py"]
        ANALYST["Analyst<br/>citylens/baseline.py"]
        REVIEWER["Reviewer v3<br/>citylens/reviewer_v3.py"]
        CHECKS["Code checks<br/>citylens/review_checks.py"]
    end

    NOTES[/"Schema, data/quirks.md,<br/>data/plain_words.md, today's date"/]
    LLM["citylens/llm.py"]
    AI(["OpenRouter → DeepInfra<br/>nvidia/nemotron-3-ultra-550b-a55b"])

    subgraph safety["Safety check: citylens/executor.py"]
        EXEC["Read-only, one SELECT,<br/>30 s, 1,000 rows,<br/>AND/OR check"]
        PRIV["Privacy guard<br/>citylens/privacy.py"]
    end

    DB[("DuckDB: data/citylens.duckdb<br/>table cases + views resident_cases,<br/>resident_complaints, wait_cases")]

    subgraph build["Built offline"]
        RAW[/"data/raw CSVs"/]
        LOAD["scripts/load_duckdb.py<br/>scripts/create_views.py"]
        EXPORT["scripts/export_cards.py"]
    end

    APP -- "example question" --> CARDS
    APP -- "typed question" --> LIVE
    LIVE --> ANALYST
    RUN --> ANALYST
    NOTES --> ANALYST
    NOTES --> REVIEWER
    ANALYST -- "draft" --> REVIEWER
    CHECKS --> REVIEWER
    REVIEWER -- "REVISE + feedback" --> ANALYST
    REVIEWER -- "final answer" --> LIVE
    REVIEWER -- "final answer" --> RUN
    ANALYST <--> LLM
    REVIEWER <--> LLM
    LLM <--> AI
    ANALYST -- "SQL" --> EXEC
    REVIEWER -- "spot-check SQL" --> EXEC
    EXEC --> PRIV
    PRIV --> DB
    RAW --> LOAD --> DB
    EXPORT -- "re-runs saved SQL" --> EXEC
    EXPORT --> CARDS
```

- The saved cards never reach the crew, the model or the database. Only live questions and benchmark runs do.
- Every query passes the executor and the privacy guard before it reaches DuckDB, including the Reviewer's spot-checks and the card export.
- `run_benchmark.py` uses the Analyst alone, with no Reviewer. `run_reviewer.py` uses the whole crew.

## The app

```bash
.venv/bin/streamlit run app.py
```

- **Six saved answer cards** load from [app/cached/cards.json](app/cached/cards.json). They need no model calls, database, `.env` or API key. `scripts/export_cards.py` rebuilds that file from the Reviewer v3 run report. It re-runs the saved queries read-only and makes no model calls.
- **Live questions** go through [citylens/live.py](citylens/live.py): the Analyst, Reviewer v3, the privacy guard and the AND/OR check. They need both `.env` and `data/citylens.duckdb`. Without them, Ask says live questions are turned off.
- **Limits:**
  - one live question at a time;
  - 300 characters per typed message;
  - after 3 minutes no new model call starts, and the answer is "This took too long. Try a narrower question."
- A clarifying question asked before any query skips the Reviewer.
- **Follow-ups:** the first message of a conversation is sent exactly as typed. Every later message, after any badge and after a saved example, is sent with up to the last 3 exchanges (each message and its answer sentence, labeled as earlier conversation), and the new message last. The Reviewer sees the same text. "New question" starts over.
- **Per-call record:** each live answer keeps one line per model call: Analyst or Reviewer, seconds, output tokens, the service tier the response reports, cost, and any retries or waits. It is kept when the 3-minute limit stops a run, and never holds the question or the answer.
- Typed questions aren't saved to disk.
- **Each answer shows:**
  - a badge, set in code (see [SCOPE.md](SCOPE.md) §8);
  - a short answer;
  - a chart or short table;
  - the first note, then folded "More notes" and "Show your work" sections.

## Database views

The filters the Analyst kept copying by hand now live in three DuckDB views ([citylens/views.py](citylens/views.py)). [data/quirks.md](data/quirks.md) points to them.

| View | What it holds |
|---|---|
| `resident_cases` | Every request except crew and contractor self-reports (`Driver Self Reported`, `Driver Self Report`, `recycLA Service Provider`). Rows with a blank source are kept. |
| `resident_complaints` | `resident_cases` without the six types that aren't complaints: `Information-Only`, `Service Not Complete`, `Item Pickups`, `Program Research`, `Feedback` and `Other`. |
| `wait_cases` | `resident_cases` rows usable for wait times under the wait-time rule (closed, with a closed date, not a duplicate, referral, already serviced or item-not-out), plus a `wait_days` column. |

## What's here

| Path | What it is |
|---|---|
| [SCOPE.md](SCOPE.md) | Project scope, data notes (including the March 2025 system switch) and the design |
| [BENCHMARK.md](BENCHMARK.md) | 15 resident-style questions with expected behavior, verified answers and scoring rules |
| [benchmark/RESULTS.md](benchmark/RESULTS.md) | Scores for the benchmark runs, and what they show |
| `benchmark/runs/` | 15 of the run reports (`.md`, scored by hand). A new run also writes a progress file (`.json`, used to resume); none are included |
| `benchmark/answers.sql` | Hand-reviewed SQL behind the verified answers |
| [data/quirks.md](data/quirks.md) | Known traps in the 311 data, including the wait-time rule |
| [data/plain_words.md](data/plain_words.md) | Everyday phrases mapped to the real request-type names |
| `app.py` | The AskLA311 app (Streamlit) |
| `app/cached/cards.json` | The six saved answer cards and their query results |
| `citylens/live.py` | The app's live-question path: limits, badges, charts |
| `citylens/executor.py` | The guarded SQL executor, including the AND/OR check |
| `citylens/privacy.py` | The privacy guard: which columns and table functions a query may read |
| `citylens/views.py` | The three views and their rules |
| `citylens/baseline.py` | The Analyst (also runs alone as the no-Reviewer baseline) |
| `citylens/reviewer.py`, `citylens/reviewer_v2.py`, `citylens/reviewer_v3.py` | The Analyst + Reviewer loop; Reviewers v1, v2 and v3 |
| `citylens/review_checks.py` | The code checks used by Reviewers v2 and v3 |
| `citylens/llm.py` | LLM providers, with pause-and-retry on rate limits |
| `scripts/` | Data loading, view creation, profiling, the saved-card export and the benchmark runners |
| `tests/` | Offline tests (no API calls; the ones that read the local database skip without it) |

**Before you start, three things to know:**
- **Your results won't match exactly.** Everything here was built and scored on a download of the city's data taken on **2026-12-21** (4,038,274 requests, created 2025-03-28 to 2026-12-21). The city keeps adding requests and updating old ones, so a new download won't match that snapshot. Tests that check exact counts (in `tests/test_views.py`, `tests/test_app.py` and `tests/test_live.py`) can fail, and the verified answers in [BENCHMARK.md](BENCHMARK.md) and the six saved cards can differ from what your copy gives.
- **Live questions need your own paid API key.** Typed questions in the app, `citylens.baseline`, `citylens.reviewer` and the benchmark runners all call a model provider and cost money. A full 15-question benchmark run cost about $0.15 to $0.30 on OpenRouter. The six saved cards and the tests need no key.
- **Only some run reports are included.** `benchmark/runs/` holds 15 of the reports, without their `.json` progress files. [benchmark/RESULTS.md](benchmark/RESULTS.md) says which, and also summarizes runs whose reports aren't here.

## Get started

Requires Python 3.11+ and about 2 GB of free disk space (1.6 GB of downloads and a 0.3 GB database).

**1. Clone and install.**

```bash
git clone https://github.com/pvela23/askla311.git
cd askla311
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

On older macOS builds of Python, `pip install` may try to build packages from source (for example `libcst` or `cryptography`) and fail with "can't find Rust compiler". If it does, run `SYSTEM_VERSION_COMPAT=0 .venv/bin/pip install --only-binary cryptography -r requirements.txt`.

**2. Run the offline tests.** They need no `.env`, no key and no database, and make no API calls. The tests that read the database skip until you build it.

```bash
.venv/bin/python -m pytest -q
```

**3. Download the data.** It isn't stored in this repo. It comes from two MyLA311 "Cases" datasets on the [LA Open Data portal](https://data.lacity.org):

- `73a2-6ar5`: MyLA311 Cases March 2025 to December 2025
- `2cy6-i7zn`: MyLA311 Cases 2026

```bash
mkdir -p data/raw
for id in 73a2-6ar5 2cy6-i7zn; do
  curl -fL -o "data/raw/$id.csv" "https://data.lacity.org/api/v3/views/$id/export.csv"
done
```

Data: MyLA311 Cases, City of Los Angeles - Information Technology Agency, CC0 1.0. The city moved to the Cases system on 2025-03-28, so **there is no data for Jan 1 – Mar 27, 2025**. A new download won't match the 2026-12-21 snapshot used here (see above).

**4. Build the database.**

```bash
.venv/bin/python scripts/load_duckdb.py        # builds data/citylens.duckdb, then creates the views
.venv/bin/python -m pytest -q                  # now also runs the database tests; exact-count ones may fail on a new download
```

`load_duckdb.py` creates the views at the end. To create or replace only the views (after editing `citylens/views.py`, for example), run:

```bash
.venv/bin/python scripts/create_views.py
```

It opens the database for writing, so close anything else that has the file open first. It leaves the `cases` table alone, checks that its row count hasn't changed, and prints each view's row count. The app and the agents only ever open the database read-only.

**5. Start the app.** The six saved cards work now, with no key.

```bash
.venv/bin/streamlit run app.py
```

**6. For live questions, add your own key.** Copy `.env.example` to `.env` and put your OpenRouter key in `OPENROUTER_API_KEY` (or pick another provider from the commented examples), then restart the app. `.env` is git-ignored; never commit it.

```bash
cp .env.example .env
```

## Ask one question

```bash
# needs .env with LLM_PROVIDER (e.g. openrouter) and that provider's key (e.g. OPENROUTER_API_KEY); each call costs money
.venv/bin/python -m citylens.baseline "how long does it take to fix a pothole in LA"   # Analyst only
.venv/bin/python -m citylens.reviewer "how long does it take to fix a pothole in LA"   # Analyst + Reviewer (CITYLENS_REVIEWER, default v3)
```

## Run the benchmark

Each run answers all 15 questions in [BENCHMARK.md](BENCHMARK.md) and writes a report to `benchmark/runs/`, with a blank score line for each question. Every question calls the provider's API.

```bash
# Analyst only (no Reviewer), with today's date in the prompt
.venv/bin/python scripts/run_benchmark.py --today 2026-12-21 --pause 10 \
    --out benchmark/runs/baseline_<provider>_<name>_<date>.md

# Analyst + Reviewer v3
.venv/bin/python scripts/run_reviewer.py --reviewer v3 --pause 10 \
    --out benchmark/runs/reviewer_v3_<provider>_<name>_<date>.md

# Variant: schema only, without quirks.md and plain_words.md
.venv/bin/python scripts/run_benchmark.py --no-guides --out benchmark/runs/baseline_<provider>_noguides_<date>.md
```

- **Always pass `--out` with a new file name.** `run_reviewer.py` defaults to an old report's path.
- `run_reviewer.py --reviewer` picks `v1`, `v2` or `v3`. Without it, `CITYLENS_REVIEWER` is used (default `v3`).
- `--only 1,6,9` runs some questions; `--list` shows the parsed questions without calling the API.
- **Resuming:** if a run stops, run the same command again. It reads the `.json` progress file next to the report and skips answered questions. Both runners refuse to resume or rewrite a report that has scores in it.
- Each report header records the model, the company that served it, the code version, the notes and views version, and the cost when the provider reports it.
- **Scoring is by hand:** fill in each question's **Score:** line using the rules in [BENCHMARK.md](BENCHMARK.md), then add the totals to [benchmark/RESULTS.md](benchmark/RESULTS.md).

On a rate-limit or temporary-overload error (HTTP 429, 503, 504, 529), the run pauses, using the server's suggested wait when it gives one, and retries up to `LLM_RATE_LIMIT_RETRIES` times. Keys are never printed or written to reports.

## License

The code is under the MIT License (see [LICENSE](LICENSE)). The data is not included; it is published by the City of Los Angeles under CC0 1.0 (see above).
