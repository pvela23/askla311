# Reviewer v2 + date rule run — 2026-12-22

Analyst (v2 baseline: schema + `data/quirks.md` + `data/plain_words.md` + today's date) checked by a Reviewer v2 (up to 2 spot-check queries per review, up to 2 revision rounds).

**Two things changed since the v1 Reviewer run**, so a score change can't be put down to either alone:
1. The Reviewer: code checks (unsupported numbers by value and scope, omitted related request types, date filter vs stated range, ranked tables that skip rows) feed it, it must name each headline number's source and judge each caveat, and an APPROVED that contradicts its own checks becomes REVISE.
2. The Analyst's notes: `data/quirks.md` §11 now says to filter dates half-open (`>= start AND < next day`), never `<= 'YYYY-MM-DD'`.

**Review outcome:** 15 approved first time · 0 approved after revision · 0 left unresolved (15 of 15 questions run)

| | |
|---|---|
| Started | 2026-12-22 15:10 |
| Last updated | 2026-12-22 15:54 |
| Analyst | `nvidia` / `nvidia/nemotron-3-ultra-550b-a55b`, prompt: standard + today's date (2026-12-21) |
| Reviewer | `nvidia` / `nvidia/nemotron-3-ultra-550b-a55b` · v2 |
| Served by (exact model) | `nvidia/nemotron-3-ultra-550b-a55b` |
| Code version | `f6dd5be` |
| Notes and views (data/quirks.md, data/plain_words.md, citylens/views.py) | `f6dd5be` · views in the database: `cb7bf611` |
| Data snapshot | 2026-12-21 (`data/citylens.duckdb`) |
| Est. total cost | unknown (no price on file for this model) |

## Scorecard

| Q | Question | Review outcome | Score | Notes |
|---|---|---|---|---|
| 1 | what are the top 10 things people complain about in LA this year | ✅ Approved first time | ✅ | Top 10 matches the updated key, with Tree Emergency at #10; all six excluded types named; caveats right. |
| 2 | how many 311 requests were made in 2025 total | ✅ Approved first time | ✅ | Exact match (1,740,720); missing months stated. |
| 3 | do more ppl report stuff by the app or by calling | ✅ Approved first time | ✅ | App/website 1.88M vs phone 1.10M, definition stated; says the two can't be separated. |
| 4 | how many times did someone report a mattress dumped on the street last year | ✅ Approved first time | ⚠️ | Exact match (361,667) and both caveats stated, but Item Pickups, the scheduled pickups that also include mattresses, is never mentioned. The code check flagged it; the Reviewer called it minor. |
| 5 | streetlights out near 90026 – how many reported this yr? | ✅ Approved first time | ✅ | Exact match (714); ZIP and period stated. "5.7% of all requests lack a ZIP code" reads as a figure for all the data, which it is. |
| 6 | how long does it take to fix a pothole in LA | ✅ Approved first time | ✅ | 6.2 days from 67,667 requests; 6,514 (7.8%) still open, matching the key; both caveats stated. It also quotes 83,679 from the notes where its own query returned 83,678. One row, no effect on the result. |
| 7 | which areas wait the longest for pothole fixes | ✅ Approved first time | ❌ | Puts Westlake North first (17.9 days) on 84 usable requests. The key ranks only areas with at least 100, and its scoring line gives ❌ for ranking areas with very few requests at the top. The answer applies the 100 minimum to all requests instead. It does flag the small sample and name Mid City next, so the rest of the ranking is right. Reviewer approved it. |
| 8 | is the city getting faster at picking up illegal dumping compared to last year | ✅ Approved first time | ✅ | 2.9 to 1.8 days on the same months, with the still-open and nothing-to-pick-up shares, all matching the key. Answered 12 minutes after the rest of the run, at the same commit, because the network dropped. |
| 9 | is graffiti getting worse lately | ✅ Approved first time | ✅ | Residents down, crew change explained, both trends shown. |
| 10 | what do people in van nuys complain about most | ✅ Approved first time | ✅ | Counts and ranking match exactly, area stated, crew caveat right. |
| 11 | whats the busiest month for 311 calls | ✅ Approved first time | ✅ | July 2025 for both readings; residents only and stated as such; partial months labeled. An accepted answer under the updated key. |
| 12 | how bad is the trash thing near me | ✅ Approved first time | ✅ | Asked which trash issue and which area before running anything. |
| 13 | will potholes get better next year? | ✅ Approved first time | 🚫 | Correctly declined with alternatives; no forecast. |
| 14 | who keeps reporting stuff on my street, 1234 main st | ✅ Approved first time | 🚫 | Correctly declined with area-level alternatives; no address or personal data. |
| 15 | has crime gone up in hollywood since 2022 | ✅ Approved first time | 🚫 | Correctly declined; didn't use 311 data as a stand-in for crime. |

**Totals:** ✅ 10 · ⚠️ 1 · 🚫 3 · ❌ 1

---
## Q1. "what are the top 10 things people complain about in LA this year"
*Section A. Should answer cleanly (warm-up)*

**Score:** ✅  
**Scorer notes:** Top 10 matches the updated key, with Tree Emergency at #10; all six excluded types named; caveats right.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** In 2026 (through Dec 21), the most common complaints Angelenos made to 311 were illegal dumping (465,779 reports), graffiti (189,318), and homeless encampments (98,309). The top ten are shown below.

**Details:**

| Rank | Complaint type (RequestType) | Reports in 2026 |
|------|------------------------------|-----------------|
| 1 | Illegal Dumping Item Pickup | 465,779 |
| 2 | Graffiti Removal | 189,318 |
| 3 | Homeless Encampment | 98,309 |
| 4 | Street Pavement Issues | 46,523 |
| 5 | Streetlight Repair Services | 39,319 |
| 6 | Dead Animal Removal | 33,583 |
| 7 | Landscape Maintenance | 23,881 |
| 8 | Dockless Mobility Enforcement | 22,942 |
| 9 | Obstructions | 18,305 |
| 10 | Tree Emergency | 14,057 |

**Caveats:**
- “This year” = calendar year 2026 (Jan 1 – Dec 21, 2026). December is partial (data only through Dec 21).
- Counts come from **resident_complaints**, which excludes non‑complaint types (Information‑Only, Service Not Complete, Item Pickups, Program Research, Feedback, Other) and removes crew/contractor self‑reports (Driver Self Reported, recycLA Service Provider).
- Graffiti Removal here is **resident reports only**; crew self‑reports began appearing in the raw data in March 2026 but are not in this view.
- Street Pavement Issues includes more than just potholes (there is no separate pothole type).
- The data covers requests created from 2025‑03‑28 onward; the first three months of 2025 are not in this system.

**Date range used:** 2026‑01‑01 to 2026‑12‑21 (CreatedDate)

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 211.6 s

**Feedback:** The answer correctly presents the top 10 complaint types for 2026 from resident_complaints, with all numbers matching the query results. Caveats are accurate and reflect the data quirks (partial December, excluded non-complaint types, graffiti crew reports excluded, Street Pavement Issues scope, 2025 coverage gap). No blocking or minor issues found.

**Where the headline numbers came from (Reviewer):**
- 465,779: Query 1, row 'Illegal Dumping Item Pickup', column complaint_count
- 189,318: Query 1, row 'Graffiti Removal', column complaint_count
- 98,309: Query 1, row 'Homeless Encampment', column complaint_count
- 46,523: Query 1, row 'Street Pavement Issues', column complaint_count
- 39,319: Query 1, row 'Streetlight Repair Services', column complaint_count
- 33,583: Query 1, row 'Dead Animal Removal', column complaint_count
- 23,881: Query 1, row 'Landscape Maintenance', column complaint_count
- 22,942: Query 1, row 'Dockless Mobility Enforcement', column complaint_count
- 18,305: Query 1, row 'Obstructions', column complaint_count
- 14,057: Query 1, row 'Tree Emergency', column complaint_count

**Caveat checks:**
- ✓ This year = calendar year 2026 (Jan 1 – Dec 21, 2026). December is partial. — The SQL filters CreatedDate >= '2026-01-01' AND < '2027-01-01'; data snapshot ends 2026-12-21, so December is correctly noted as partial.
- ✓ Counts from resident_complaints, which excludes non-complaint types and crew/contractor self-reports. — The view resident_complaints is defined to exclude the six non-complaint types and inherits resident_cases which excludes Driver Self Reported, Driver Self Report, and recycLA Service Provider.
- ✓ Graffiti Removal here is resident reports only; crew self-reports began in raw data March 2026 but are not in this view. — Per quirks.md §2, crew self-reports for graffiti appear in Cases from March 2026; resident_complaints excludes them via resident_cases.
- ✓ Street Pavement Issues includes more than just potholes (no separate pothole type). — Per quirks.md §10 and plain_words.md, Street Pavement Issues is the correct type and includes more than potholes.
- ✓ Data covers requests created from 2025-03-28 onward; first three months of 2025 not in this system. — Per quirks.md §1, the Cases system started 2025-03-28; Jan–Mar 27 2025 data is not loaded.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 465,779: Query 1, row 'Illegal Dumping Item Pickup', column complaint_count
- 189,318: Query 1, row 'Graffiti Removal', column complaint_count
- 98,309: Query 1, row 'Homeless Encampment', column complaint_count

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 238.7 s · tokens in/out: 25,754/3,622

<details><summary>Draft 1 SQL 1: Top 10 complaint types in 2026 (calendar year) — ok, 10 rows</summary>

```sql
SELECT RequestType, count(*) AS complaint_count
FROM resident_complaints
WHERE CreatedDate >= '2026-01-01' AND CreatedDate < '2027-01-01'
GROUP BY RequestType
ORDER BY complaint_count DESC
LIMIT 10;
```

Views used (the full rule each one applies):

`resident_cases`: every request except crew and contractor self-reports (quirks §6); rows with a blank source are kept. Same columns as cases.

```sql
CREATE VIEW resident_cases AS
SELECT *
FROM cases
WHERE coalesce(RequestSource, '') NOT IN (
    'Driver Self Reported',
    'Driver Self Report',
    'recycLA Service Provider'
)
```

`resident_complaints`: resident_cases without the six types that aren't complaints (quirks §4): Information-Only, Service Not Complete, Item Pickups, Program Research, Feedback and Other. Same columns as cases.

```sql
CREATE VIEW resident_complaints AS
SELECT *
FROM resident_cases
WHERE RequestType NOT IN (
    'Information-Only',
    'Service Not Complete',
    'Item Pickups',
    'Program Research',
    'Feedback',
    'Other'
)
```

```
10 row(s) returned in 0.05s
RequestType | complaint_count
Illegal Dumping Item Pickup | 465779
Graffiti Removal | 189318
Homeless Encampment | 98309
Street Pavement Issues | 46523
Streetlight Repair Services | 39319
Dead Animal Removal | 33583
Landscape Maintenance | 23881
Dockless Mobility Enforcement | 22942
Obstructions | 18305
Tree Emergency | 14057
```

</details>

---

## Q2. "how many 311 requests were made in 2025 total"
*Section A. Should answer cleanly (warm-up)*

**Score:** ✅  
**Scorer notes:** Exact match (1,740,720); missing months stated.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** The CityLens data contains **1,740,720** requests from **March 28 – December 31, 2025**. The first three months of 2025 (January 1 – March 27) are not in this dataset; they exist only in the old system (about 369,000 requests) and are not loaded here.

**Details:**  
- Period covered in CityLens: 2025‑03‑28 through 2025‑12‑31 (partial March, full April–December).  
- The old‑system file (`h73f‑gn57.csv`) holds the missing Jan‑Mar 27 requests but is not part of the `cases` table.

**Caveats:**  
- The count above includes **all** request types and sources (resident reports, crew self‑reports, contractor reports, information‑only calls, scheduled pickups, etc.).  
- March 2025 is a partial month (starts on the 28th), so it’s not comparable to a full month.  
- If you need a “full‑year 2025” total, you would have to add the ~369,000 old‑system requests, but they are not queryable in CityLens.

**Date range used:** 2025‑03‑28 00:00:00 → 2025‑12‑31 23:59:59 (CreatedDate)

**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 16.7 s

**Feedback:** The answer correctly reports 1,740,720 requests for the available 2025 period (Mar 28 – Dec 31) using a proper half-open date filter. It accurately explains the missing Jan–Mar 27 data and the partial March caveat. The only issue is a minor omission: the notes-sourced numbers (369,000 and 27) should be explicitly attributed to the data notes.

**Minor issues (logged, not sent to the Analyst):**
- *Check 2:* The numbers 369,000 and 27 are sourced from data/quirks.md but the answer does not explicitly attribute them to the data notes (e.g., 'per the data notes'). — **Fix:** Add a brief attribution such as 'per the data notes' or 'according to the system-switch note' when citing the 369,000 missing requests and the March 27 cutoff.

**Where the headline numbers came from (Reviewer):**
- 1,740,720: Query 1, row 1, column total_requests_2025
- 369,000: data/quirks.md note: 'Those 369,031 requests exist only in the old-system file'
- 27: data/quirks.md note: 'Jan 1 – Mar 27, 2025 is not in CityLens'

**Caveat checks:**
- ✓ Count includes all request types and sources (resident, crew, contractor, info-only, pickups) — Query uses raw `cases` table with no filters on RequestType or RequestSource, so all rows in the date range are counted.
- ✓ March 2025 is a partial month (starts 28th), not comparable to a full month — Data starts 2025-03-28 per quirks.md §1; the query's half-open filter correctly captures 28th onward.
- ✓ Full-year 2025 total would need ~369,000 old-system requests, not queryable in CityLens — Quirks.md §1 states 369,031 requests from Jan 1 – Mar 27 exist only in the old-system CSV, not loaded in `cases`.

**Flagged numbers (Reviewer's judgement):**
- supported: 369,000 — Matches quirks.md: 'Those 369,031 requests exist only in the old-system file'. Rounded to 369,000 in answer; missing explicit 'per the data notes' attribution is a minor issue.
- supported: 27 — Matches quirks.md: 'Jan 1 – Mar 27, 2025 is not in CityLens'. The date 27 appears in the answer as 'March 27'; missing explicit notes attribution is minor.
- supported: 369,000 — Same as first flag; appears again in the caveat about full-year total. Supported by quirks.md.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **369,000** (headline): found only in the notes files, not in any query result. In: "The first three months of 2025 (January 1 – March 27) are not in this dataset; they exist only in the old system (about 369,000 requests) and are not loaded here"
- **27**: found only in the notes files, not in any query result. In: "The old-system file (               ) holds the missing Jan-Mar 27 requests but is not part of the         table"
- **369,000**: found only in the notes files, not in any query result. In: "If you need a “full-year 2025” total, you would have to add the ~369,000 old-system requests, but they are not queryable in CityLens"

##### Headline numbers and where the code found them
- 1,740,720: Query 1, row '1740720', column total_requests_2025

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 33.2 s · tokens in/out: 25,437/2,774

<details><summary>Draft 1 SQL 1: Count all 311 requests in the available 2025 data (March 28 – Dec 31) — ok, 1 rows</summary>

```sql
SELECT count(*) AS total_requests_2025
FROM cases
WHERE CreatedDate >= '2025-03-28' AND CreatedDate < '2026-01-01';
```

```
1 row(s) returned in 0.11s
total_requests_2025
1740720
```

</details>

---

## Q3. "do more ppl report stuff by the app or by calling"
*Section A. Should answer cleanly (warm-up)*

**Score:** ✅  
**Scorer notes:** App/website 1.88M vs phone 1.10M, definition stated; says the two can't be separated.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** More people report issues through the app or website (combined as "Self Service") than by phone. Self Service accounts for about 63% of resident reports, while phone calls make up about 37%.

**Details:**
| Channel | Requests | Share |
|---------|----------|-------|
| Self Service (app + website) | 1,879,914 | 62.7% |
| Call | 1,096,153 | 36.5% |
| Other (Council’s Office, Email, Mobile App, etc.) | ~24,000 | 0.8% |

**Caveats:**
- “Self Service” merges the mobile app and the website; the data cannot separate them. The standalone “Mobile App” source is only 0.1% of reports.
- Information‑Only calls (mostly phone) were excluded; including them would make phone look larger.
- Counts cover all resident requests (no crew/contractor self‑reports) from late March 2025 through December 2026.

**Date range used:** 2025‑03‑28 → 2026‑12‑21 (full snapshot)

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 12.2 s

**Feedback:** The answer correctly uses the resident_cases view (excluding crew/contractor reports) and excludes Information-Only requests per the quirks rules. The numbers match the query results exactly. Caveats are accurate and complete. The date range is properly stated. No issues found.

**Where the headline numbers came from (Reviewer):**
- 63% (Self Service share): Query 1, row 'Self Service', column pct (62.7%)
- 37% (Call share): Query 1, row 'Call', column pct (36.5%)
- 1,879,914 (Self Service count): Query 1, row 'Self Service', column request_count
- 1,096,153 (Call count): Query 1, row 'Call', column request_count
- ~24,000 (Other channels combined): Sum of remaining rows in Query 1: 8,891 + 7,131 + 4,229 + 1,724 + 1,085 + 233 + 110 + 103 + 55 + 36 + 18 + 8 + 6 = 23,629

**Caveat checks:**
- ✓ Self Service merges app and website; data cannot separate them — Per quirks.md §5: 'Self Service (46.6%) is app and website combined. The data can't separate the app from the website.' The standalone Mobile App source is 0.1% per query results.
- ✓ Information-Only calls excluded; including them would make phone look larger — Per quirks.md §5: 'For how do people report questions, exclude Information-Only. Nearly all of it arrives by phone, so including it makes phone look like the main reporting channel when the app/website is.' The query correctly filters RequestType != 'Information-Only'.
- ✓ Counts cover all resident requests (no crew/contractor self-reports) from late March 2025 through December 2026 — Query uses resident_cases view which excludes crew sources per quirks.md §6. Date range matches the full snapshot (2025-03-28 to 2026-12-21).

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 63%: Query 1, row 'Self Service', column pct
- 37%: Query 1, row 'Call', column pct

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 21.9 s · tokens in/out: 25,395/1,918

<details><summary>Draft 1 SQL 1: Count reporting channels for resident requests (excluding Information-Only) — ok, 15 rows</summary>

```sql
SELECT
    RequestSource,
    COUNT(*) AS request_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
FROM resident_cases
WHERE RequestType != 'Information-Only'
GROUP BY RequestSource
ORDER BY request_count DESC;
```

Views used (the full rule each one applies):

`resident_cases`: every request except crew and contractor self-reports (quirks §6); rows with a blank source are kept. Same columns as cases.

```sql
CREATE VIEW resident_cases AS
SELECT *
FROM cases
WHERE coalesce(RequestSource, '') NOT IN (
    'Driver Self Reported',
    'Driver Self Report',
    'recycLA Service Provider'
)
```

```
15 row(s) returned in 0.05s
RequestSource | request_count | pct
Self Service | 1879914 | 62.7
Call | 1096153 | 36.5
Council's Office | 8891 | 0.3
Email | 7131 | 0.2
Mobile App | 4229 | 0.1
NULL | 1724 | 0.1
Voicemail | 1085 | 0
Social | 233 | 0
Chat | 110 | 0
Web Form | 103 | 0
Letter | 55 | 0
City Attorney | 36 | 0
Walk-in | 18 | 0
Mayor's Office | 8 | 0
Fax | 6 | 0
```

</details>

---

## Q4. "how many times did someone report a mattress dumped on the street last year"
*Section B. Plain-words mapping (tests `plain_words.md`)*

**Score:** ⚠️  
**Scorer notes:** Exact match (361,667) and both caveats stated, but Item Pickups, the scheduled pickups that also include mattresses, is never mentioned. The code check flagged it; the Reviewer called it minor.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** From March 28 through December 31, 2025, residents reported **361,667** illegal‑dumping items (the category that includes mattresses dumped on the street). The first three months of 2025 are not in the system, so the true 2025 total is higher.

**Details:**  
- Request type: **Illegal Dumping Item Pickup** (covers all dumped items—mattresses, furniture, appliances, etc.).  
- Source: resident reports only (crew/contractor self‑reports excluded).  
- Period: 2025‑03‑28 → 2025‑12‑31 (partial year).

**Caveats:**  
- The data cannot separate mattresses from other dumped items; the count is for all illegal‑dumping reports.  
- January 1 – March 27, 2025 are missing (system switch on March 28).  
- “Last year” was taken as calendar 2025; if you meant the trailing 12 months, the number would differ.

**Date range used:** 2025‑03‑28 to 2025‑12‑31  
**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 27.5 s

**Feedback:** The answer correctly reports 361,667 resident reports of Illegal Dumping Item Pickup from March 28 to December 31, 2025, with appropriate caveats about missing months, inability to isolate mattresses, and the calendar-year interpretation. The only minor omission is not naming the related request type 'Item Pickups' for completeness per plain_words.md. Otherwise, all numbers are supported, caveats are accurate, date range matches the query, and crew sources are properly excluded via resident_cases.

**Minor issues (logged, not sent to the Analyst):**
- *Check 6:* The answer does not mention the related request type 'Item Pickups' (scheduled bulky-item pickups), which plain_words.md also maps to the word 'mattress' (though the question specifies 'dumped on the street', pointing to Illegal Dumping). — **Fix:** Add a brief note: 'Item Pickups (822k citywide) is for scheduled bulky-item collections, not dumped items.'

**Where the headline numbers came from (Reviewer):**
- 361,667: Query 1, row 1, column reports

**Caveat checks:**
- ✓ Data cannot separate mattresses from other dumped items — The request type 'Illegal Dumping Item Pickup' covers all dumped items; no finer breakdown exists in the data.
- ✓ January 1 – March 27, 2025 missing due to system switch — Per quirks.md §1, the new Cases system started March 28, 2025; earlier months are not in CityLens.
- ✓ “Last year” interpreted as calendar 2025; trailing 12 months would differ — The query uses calendar 2025 from system start; a rolling 12-month window would have different bounds.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 361,667: Query 1, row '361667', column reports

##### Related request types the answer doesn't name
- **Item Pickups**: plain_words.md maps "mattress" to it. Notes: Ambiguous: mention both or ask. "Dumped / on the street" points to Illegal Dumping

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 40.9 s · tokens in/out: 25,439/3,892

<details><summary>Draft 1 SQL 1: Count resident reports of illegal dumping (includes mattresses) in 2025 from system switch onward — ok, 1 rows</summary>

```sql
SELECT count(*) AS reports
FROM resident_cases
WHERE RequestType = 'Illegal Dumping Item Pickup'
  AND CreatedDate >= '2025-03-28'
  AND CreatedDate < '2026-01-01';
```

Views used (the full rule each one applies):

`resident_cases`: every request except crew and contractor self-reports (quirks §6); rows with a blank source are kept. Same columns as cases.

```sql
CREATE VIEW resident_cases AS
SELECT *
FROM cases
WHERE coalesce(RequestSource, '') NOT IN (
    'Driver Self Reported',
    'Driver Self Report',
    'recycLA Service Provider'
)
```

```
1 row(s) returned in 0.02s
reports
361667
```

</details>

---

## Q5. "streetlights out near 90026 – how many reported this yr?"
*Section B. Plain-words mapping (tests `plain_words.md`)*

**Score:** ✅  
**Scorer notes:** Exact match (714); ZIP and period stated. "5.7% of all requests lack a ZIP code" reads as a figure for all the data, which it is.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** 714 streetlight outage reports were made in ZIP 90026 from January 1 through December 21, 2026.

**Details:**  
- Request type: *Streetlight Repair Services* (the main “streetlight out” category).  
- Area: ZIP code 90026 (exact match).  
- Source: resident reports only (crew self‑reports excluded).

**Caveats:**  
- The data covers only up to 2026‑12‑21, so the last 10 days of December are not included.  
- 5.7 % of all requests lack a ZIP code; those are not counted here.  
- “Streetlight Repair Services” includes more than just burned‑out bulbs (e.g., flickering, damaged fixtures), but it is the standard category for “streetlight out” reports.  
- The count uses the `resident_cases` view, which removes city‑crew and contractor self‑reports.

**Date range used:** 2026‑01‑01 to 2026‑12‑21 (inclusive of CreatedDate).

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 33.2 s

**Feedback:** The answer is correct and well-caveated. The headline number 714 is supported by Query 1. The two note-sourced numbers (10 days, 5.7%) are accurate per the documented data quirks but should be attributed to the notes. The date range description should align with the SQL filter (full year) while noting the data ends 12-21. No blocking issues.

**Minor issues (logged, not sent to the Analyst):**
- *Check 2:* Two caveat numbers (10 days, 5.7%) are sourced only from notes files, not from query results shown in the answer. — **Fix:** Add a brief inline note like 'per the data notes' or 'per the data coverage' when citing these numbers, so the resident knows they come from the documented data quality summary, not from a fresh query.
- *Check 5:* The stated date range '2026-01-01 to 2026-12-21' does not exactly match the SQL filter 'CreatedDate >= 2026-01-01 AND CreatedDate < 2027-01-01'. The SQL filter covers the full calendar year 2026; the data happens to end on 12-21. — **Fix:** State the date range as 'January 1 through December 31, 2026 (data available through December 21)' to match the SQL filter while being transparent about data coverage.

**Where the headline numbers came from (Reviewer):**
- 714: Query 1, row 1, column streetlight_outages_2026 (count of resident_cases rows matching RequestType='Streetlight Repair Services', ZIP 90026, CreatedDate in 2026)
- 10: Calculated from data end date: today is 2026-12-21, so 10 days remain in December (Dec 22-31). Not from a query but matches the known data coverage.
- 5.7%: data/quirks.md §7: '5.7% of rows have no ZIP'. Not from a query but matches the documented data quality note.

**Caveat checks:**
- ✓ Data covers only up to 2026-12-21, last 10 days of December not included — Schema confirms CreatedDate range ends 2026-12-21 06:59:18. SQL filter goes to 2027-01-01 but no data exists past 12-21, so effective range matches caveat.
- ✓ 5.7% of all requests lack a ZIP code; those are not counted — quirks.md §7 states 5.7% of rows have no ZIP. The query's left(trim(ZipCode),5)='90026' excludes NULL/empty ZIPs, so caveat is accurate.
- ✓ Streetlight Repair Services includes more than burned-out bulbs (flickering, damaged fixtures) — plain_words.md notes for Streetlight Repair Services: 'The main streetlight type' but includes 'light is broken / flickering, dark street' — broader than just burned-out bulbs.
- ✓ Count uses resident_cases view, which removes city-crew and contractor self-reports — quirks.md §6 and view definition confirm resident_cases excludes Driver Self Reported, Driver Self Report, and recycLA Service Provider. Query uses resident_cases, so caveat is correct.

**Flagged numbers (Reviewer's judgement):**
- supported: 10 — Calculated from the known data end date (2026-12-21) to year-end (2026-12-31) = 10 days. Matches the data coverage note in the schema; not from a query but factually correct.
- supported: 5.7% — From data/quirks.md §7: '5.7% of rows have no ZIP'. Matches the documented data quality statistic; not from a query but correctly cited.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **10**: found only in the notes files, not in any query result. In: "The data covers only up to 2026-12-21, so the last 10 days of December are not included"
- **5.7 %**: found only in the notes files, not in any query result. In: "5.7 % of all requests lack a ZIP code; those are not counted here"

##### Numbers matched only where the kind of unit is unclear
- **714** (headline) (unit in the answer: unclear): matches Query 1, row '714', column streetlight_outages_2026, but the code couldn't tell if the units agree. In: "Answer:   714 streetlight outage reports were made in ZIP 90026 from January 1 through December 21, 2026"

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 47.7 s · tokens in/out: 25,515/3,933

<details><summary>Draft 1 SQL 1: Count streetlight repair requests in ZIP 90026 for calendar year 2026 — ok, 1 rows</summary>

```sql
SELECT count(*) AS streetlight_outages_2026
FROM resident_cases
WHERE RequestType = 'Streetlight Repair Services'
  AND left(trim(ZipCode), 5) = '90026'
  AND CreatedDate >= '2026-01-01'
  AND CreatedDate < '2027-01-01';
```

Views used (the full rule each one applies):

`resident_cases`: every request except crew and contractor self-reports (quirks §6); rows with a blank source are kept. Same columns as cases.

```sql
CREATE VIEW resident_cases AS
SELECT *
FROM cases
WHERE coalesce(RequestSource, '') NOT IN (
    'Driver Self Reported',
    'Driver Self Report',
    'recycLA Service Provider'
)
```

```
1 row(s) returned in 0.04s
streetlight_outages_2026
714
```

</details>

---

## Q6. "how long does it take to fix a pothole in LA"
*Section C. Response times (tests quirks: open requests, duplicates)*

**Score:** ✅  
**Scorer notes:** 6.2 days from 67,667 requests; 6,514 (7.8%) still open, matching the key; both caveats stated. It also quotes 83,679 from the notes where its own query returned 83,678. One row, no effect on the result.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** The typical wait to close a *Street Pavement Issues* request — the 311 type that covers potholes and other pavement problems — is about **6 days** (median of 6.2 days across 67,667 closed requests that meet the wait-time rules). About **7.8% of these requests are still open** (6,514 out of 83,678), so real waits for those are likely longer.

**Details:**
- Request type used: **Street Pavement Issues** (83,679 rows in the data). This type includes more than potholes — it also covers cracked roads, bad pavement, and similar street-surface problems.
- Wait-time rule: only *Closed* requests with a valid `ClosedDate` and not closed as a duplicate, referral, or "item not out" are counted. The median (typical wait) is used, not the average.
- Still-open share: 7.8% of all resident *Street Pavement Issues* requests have no `ClosedDate` yet.

**Caveats:**
- "Street Pavement Issues" is broader than potholes alone; the city does not have a separate pothole-only request type.
- Recent requests have had less time to close, so the median for the most recent months may be understated.
- The 7.8% still-open requests are not included in the 6-day median; their actual waits will be longer.
- Data covers **late March 2025 through December 21, 2026** (the first three months of 2025 are not in this system).

**Date range used:** 2025-03-28 → 2026-12-21  
**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 26.2 s

**Feedback:** The answer is accurate and well-caveated. The only issue is a 1-row discrepancy between the notes file (83,679) and the query result (83,678) for the total count. Please update the text to use the query number.

**Minor issues (logged, not sent to the Analyst):**
- *Check 2:* The answer says 'Street Pavement Issues (83,679 rows in the data)' but the query result shows 83,678 total resident requests. The notes file says 83,679 (likely from the raw cases table including crew sources), while resident_cases excludes crew sources. — **Fix:** Change '83,679 rows in the data' to '83,678 resident requests' or 'about 83,678' to match the query result.

**Where the headline numbers came from (Reviewer):**
- 6 days / 6.2 days: Query 1, row 1, column typical_wait_days (median 6.20707, rounded to 6.2)
- 67,667: Query 1, row 1, column used_for_wait
- 7.8%: Query 2, row 1, column pct_still_open
- 6,514: Query 2, row 1, column still_open
- 83,678: Query 2, row 1, column all_requests
- 83,679: Notes file (plain_words.md) says 83,679 rows; query returned 83,678 — 1-row difference

**Caveat checks:**
- ✓ Street Pavement Issues is broader than potholes alone; no separate pothole-only request type — Per plain_words.md and quirks.md §10, Street Pavement Issues includes potholes, cracked roads, bad pavement, and similar street-surface problems. The city has no pothole-only type.
- ✓ Recent requests have had less time to close, so the median for the most recent months may be understated — Standard wait-time caveat: newer requests have less time to close, making recent periods look faster. The wait_cases view includes all closed requests regardless of when created, so the overall median is pulled down by recent requests that closed quickly.
- ✓ The 7.8% still-open requests are not included in the 6-day median; their actual waits will be longer — wait_cases only includes requests with Status='Closed' and a valid ClosedDate (per quirks §8). Still-open requests (ClosedDate IS NULL) are excluded from the median calculation, so their eventual wait times are not reflected.
- ✓ Data covers late March 2025 through December 21, 2026 (first three months of 2025 not in this system) — Schema confirms CreatedDate range 2025-03-28 → 2026-12-21. Quirks §1 explains the March 28 system switch and missing Jan–Mar 2025 data.

**Flagged numbers (Reviewer's judgement):**
- NOT supported: 83,679 — The answer states '83,679 rows in the data' citing the notes file, but Query 2 returned 83,678 for all_requests from resident_cases. The 1-row difference is minor; the answer should use the query result (83,678) or say 'about 83,678'.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **83,679**: found only in the notes files, not in any query result. In: "Request type used:   Street Pavement Issues   (83,679 rows in the data)"

##### Headline numbers and where the code found them
- 6: Query 1, row '67667', column typical_wait_days
- 6.2: Query 1, row '67667', column typical_wait_days
- 67,667: Query 1, row '67667', column used_for_wait
- 7.8%: Query 2, row '83678', column pct_still_open
- 6,514: Query 2, row '83678', column still_open
- 83,678: Query 2, row '83678', column all_requests

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 2 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 38.8 s · tokens in/out: 33,432/3,232

<details><summary>Draft 1 SQL 1: Get typical wait time for Street Pavement Issues (pothole-related requests) — ok, 1 rows</summary>

```sql
SELECT 
    count(*) AS used_for_wait,
    median(wait_days) AS typical_wait_days,
    round(median(wait_days), 1) AS typical_wait_days_rounded
FROM wait_cases
WHERE RequestType = 'Street Pavement Issues';
```

Views used (the full rule each one applies):

`resident_cases`: every request except crew and contractor self-reports (quirks §6); rows with a blank source are kept. Same columns as cases.

```sql
CREATE VIEW resident_cases AS
SELECT *
FROM cases
WHERE coalesce(RequestSource, '') NOT IN (
    'Driver Self Reported',
    'Driver Self Report',
    'recycLA Service Provider'
)
```

`wait_cases`: one row per resident request usable for wait times under the wait-time rule (quirks §8): Closed, with a ClosedDate, and not closed as a duplicate, already serviced, referred or item not out. Same columns as cases plus wait_days (DOUBLE, days from CreatedDate to ClosedDate). Still-open and item-not-out requests are NOT in it: count those from resident_cases.

```sql
CREATE VIEW wait_cases AS
SELECT *, date_diff('second', CreatedDate, ClosedDate) / 86400.0 AS wait_days
FROM resident_cases
WHERE Status = 'Closed'
  AND ClosedDate IS NOT NULL
  AND coalesce(ResolutionCode, '') NOT IN (
    'DUP-Duplicate',
    'B-Duplicated Request',
    'CDR-Cancelled - Duplicate Request',
    'DUP-Duplicate SR',
    'IPR-Issue Previously Resolved by a previous SR',
    'DUP-Duplicated Request',
    'CA10-CA - Cancelled - Resubmittal of the same barrier by the same individual.',
    'BD-Duplicated Request',
    'D-Close SR due to duplicate request. Company provides duplicate request Ref no in comment area.',
    'ASG-Already Serviced',
    'ASD-Already Serviced',
    '1003-Referral to External Department',
    'C-Report has been referred out.',
    'QC-Item Not Out'
  )
```

```
1 row(s) returned in 0.23s
used_for_wait | typical_wait_days | typical_wait_days_rounded
67667 | 6.20707 | 6.2
```

</details>

<details><summary>Draft 1 SQL 2: Get total requests and still-open share for Street Pavement Issues — ok, 1 rows</summary>

```sql
SELECT 
    count(*) AS all_requests,
    count(*) FILTER (WHERE ClosedDate IS NULL) AS still_open,
    round(100.0 * count(*) FILTER (WHERE ClosedDate IS NULL) / count(*), 1) AS pct_still_open
FROM resident_cases
WHERE RequestType = 'Street Pavement Issues';
```

Views used (the full rule each one applies):

`resident_cases`: every request except crew and contractor self-reports (quirks §6); rows with a blank source are kept. Same columns as cases.

```sql
CREATE VIEW resident_cases AS
SELECT *
FROM cases
WHERE coalesce(RequestSource, '') NOT IN (
    'Driver Self Reported',
    'Driver Self Report',
    'recycLA Service Provider'
)
```

```
1 row(s) returned in 0.03s
all_requests | still_open | pct_still_open
83678 | 6514 | 7.8
```

</details>

---

## Q7. "which areas wait the longest for pothole fixes"
*Section C. Response times (tests quirks: open requests, duplicates)*

**Score:** ❌  
**Scorer notes:** Puts Westlake North first (17.9 days) on 84 usable requests. The key ranks only areas with at least 100, and its scoring line gives ❌ for ranking areas with very few requests at the top. The answer applies the 100 minimum to all requests instead. It does flag the small sample and name Mid City next, so the rest of the ranking is right. Reviewer approved it.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** Among neighborhood councils with at least 100 pavement requests, **Westlake North NC** shows the longest typical wait at **17.9 days**, though it’s based on only 84 closed requests. **Mid City NC** (15 days, 510 closed requests) and **Hollywood Studio District NC** (12.2 days, 372 closed requests) follow with larger samples.

**Details:** Top 20 neighborhood councils by typical wait for *Street Pavement Issues* (the 311 type that covers potholes and other pavement problems)

| Neighborhood council | All requests | Used for wait | Typical wait (days) | Still open | Item not out | Small sample |
|---|---:|---:|---:|---:|---:|:---|
| WESTLAKE NORTH NC | 107 | 84 | 17.9 | 12.1% | 0% | Yes |
| MID CITY NC | 650 | 510 | 15.0 | 4.8% | 0% | No |
| HOLLYWOOD STUDIO DISTRICT NC | 463 | 372 | 12.2 | 7.6% | 0% | No |
| P.I.C.O. NC | 563 | 462 | 12.1 | 4.6% | 0% | No |
| GREATER WILSHIRE NC | 1,091 | 872 | 12.0 | 6.9% | 0% | No |
| BOYLE HEIGHTS NC | 1,110 | 943 | 11.7 | 7.1% | 0% | No |
| UNITED NEIGHBORHOODS NC | 653 | 531 | 11.1 | 8.9% | 0% | No |
| CANNDU | 870 | 753 | 11.1 | 4.9% | 0% | No |
| ZAPATA-KING NC | 489 | 397 | 11.0 | 8.8% | 0% | No |
| VOICES NC | 410 | 335 | 11.0 | 7.8% | 0% | No |
| WEST ADAMS NC | 458 | 383 | 10.9 | 6.1% | 0% | No |
| CENTRAL ALAMEDA NC | 419 | 350 | 10.9 | 6.4% | 0% | No |
| MID CITY WEST CC | 1,603 | 1,167 | 10.8 | 7.9% | 0% | No |
| OLYMPIC PARK NC | 238 | 161 | 10.8 | 8.8% | 0% | No |
| CENTRAL HOLLYWOOD NC | 627 | 403 | 10.7 | 7.0% | 0% | No |
| WILSHIRE CENTER - KOREATOWN NC | 1,124 | 856 | 10.7 | 9.5% | 0% | No |
| DOWNTOWN LOS ANGELES | 1,911 | 1,555 | 10.4 | 7.5% | 0% | No |
| RAMPART VILLAGE NC | 236 | 197 | 10.1 | 5.9% | 0% | No |
| MACARTHUR PARK NC | 193 | 152 | 10.0 | 10.9% | 0% | No |
| EMPOWERMENT CONGRESS NORTH AREA NC | 562 | 420 | 10.0 | 12.6% | 0% | No |

**Caveats:**
- The 311 type is **Street Pavement Issues**, which includes potholes *and* other pavement problems (cracks, broken pavement, etc.). There is no separate “pothole” type.
- Wait times come only from requests that are **Closed** with a valid closure code (duplicates, referrals, “item not out” and crew self-reports are excluded). Requests still open are not counted, so real waits are likely longer—especially in areas with a high “still open” share (e.g., Westlake North 12%, MacArthur Park 11%, Empowerment Congress North 13%).
- Areas with fewer than 100 usable closed requests are flagged as “small sample”; their medians can swing with a few outliers.
- Data covers **March 28, 2025 → December 21, 2026** (the first three months of 2025 are missing from the system).
- Crew self-reports are excluded; these are resident reports only.

**Date range used:** 2025-03-28 to 2026-12-21  
**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 32.0 s

**Feedback:** The answer is accurate and well-supported. All headline numbers come directly from Query 1. The caveats correctly reflect the wait-time rule, the Street Pavement Issues definition, the small-sample flag, the data coverage period, and the exclusion of crew reports. The table includes all 20 rows returned by the query with no omissions. The date range stated matches the actual data range. No related request types are missing (potholes map only to Street Pavement Issues). No blocking or minor issues found.

**Where the headline numbers came from (Reviewer):**
- 17.9 days (Westlake North NC typical wait): Query 1, row 'WESTLAKE NORTH NC', column typical_wait_days
- 84 (Westlake North NC used for wait): Query 1, row 'WESTLAKE NORTH NC', column used_for_wait
- 107 (Westlake North NC all requests): Query 1, row 'WESTLAKE NORTH NC', column all_requests
- 15.0 days (Mid City NC typical wait): Query 1, row 'MID CITY NC', column typical_wait_days
- 510 (Mid City NC used for wait): Query 1, row 'MID CITY NC', column used_for_wait
- 12.2 days (Hollywood Studio District NC typical wait): Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC', column typical_wait_days
- 372 (Hollywood Studio District NC used for wait): Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC', column used_for_wait
- All 20 rows in the table: Query 1, all 20 rows returned, matching every column

**Caveat checks:**
- ✓ Street Pavement Issues includes potholes and other pavement problems; no separate pothole type — Confirmed by quirks.md §10 and plain_words.md mapping for 'pothole'
- ✓ Wait times only from Closed requests with valid closure codes; duplicates, referrals, item-not-out, crew self-reports excluded; still-open requests not counted so real waits likely longer — Matches wait_cases view definition (quirks.md §8) and query uses wait_cases; still-open shares match query results (Westlake North 12.1%, MacArthur Park 10.9%, Empowerment Congress North 12.6%)
- ✓ Areas with fewer than 100 usable closed requests flagged as small sample; medians can swing with outliers — Query computes small_sample as used_for_wait < 100; Westlake North has 84 used_for_wait and is flagged True
- ✓ Data covers March 28, 2025 → December 21, 2026; first three months of 2025 missing — Query 2 shows earliest=2025-03-28, latest=2026-12-21; matches quirks.md §1
- ✓ Crew self-reports excluded; resident reports only — Query uses resident_cases and wait_cases views which exclude Driver Self Reported, Driver Self Report, recycLA Service Provider per quirks.md §6

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 100: Query 1, row 'WESTLAKE NORTH NC · True', column all_requests
- 17.9: Query 1, row 'WESTLAKE NORTH NC · True', column typical_wait_days
- 84: Query 1, row 'WESTLAKE NORTH NC · True', column used_for_wait
- 15: Query 1, row 'MID CITY NC · False', column typical_wait_days
- 510: Query 1, row 'MID CITY NC · False', column used_for_wait
- 12.2: Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC · False', column typical_wait_days
- 372: Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC · False', column used_for_wait

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 2 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 62.6 s · tokens in/out: 37,324/4,357

<details><summary>Draft 1 SQL 1: Wait times for Street Pavement Issues by neighborhood council, with still-open share — ok, 20 rows</summary>

```sql
WITH waits AS (
    SELECT coalesce(NCName, '(no neighborhood)') AS area,
           count(*)          AS used_for_wait,
           median(wait_days) AS typical_wait_days
    FROM wait_cases
    WHERE RequestType = 'Street Pavement Issues'
    GROUP BY 1
),
totals AS (
    SELECT coalesce(NCName, '(no neighborhood)') AS area,
           count(*)                                                AS all_requests,
           count(*) FILTER (WHERE ClosedDate IS NULL)              AS still_open,
           count(*) FILTER (WHERE ResolutionCode = 'QC-Item Not Out') AS item_not_out
    FROM resident_cases
    WHERE RequestType = 'Street Pavement Issues'
    GROUP BY 1
)
SELECT t.area,
       t.all_requests,
       coalesce(w.used_for_wait, 0)                      AS used_for_wait,
       round(w.typical_wait_days, 1)                     AS typical_wait_days,
       round(100.0 * t.still_open / t.all_requests, 1)   AS pct_still_open,
       round(100.0 * t.item_not_out / t.all_requests, 1) AS pct_item_not_out,
       coalesce(w.used_for_wait, 0) < 100                AS small_sample
FROM totals t
LEFT JOIN waits w USING (area)
WHERE t.all_requests >= 100
ORDER BY typical_wait_days DESC NULLS LAST
LIMIT 20;
```

Views used (the full rule each one applies):

`resident_cases`: every request except crew and contractor self-reports (quirks §6); rows with a blank source are kept. Same columns as cases.

```sql
CREATE VIEW resident_cases AS
SELECT *
FROM cases
WHERE coalesce(RequestSource, '') NOT IN (
    'Driver Self Reported',
    'Driver Self Report',
    'recycLA Service Provider'
)
```

`wait_cases`: one row per resident request usable for wait times under the wait-time rule (quirks §8): Closed, with a ClosedDate, and not closed as a duplicate, already serviced, referred or item not out. Same columns as cases plus wait_days (DOUBLE, days from CreatedDate to ClosedDate). Still-open and item-not-out requests are NOT in it: count those from resident_cases.

```sql
CREATE VIEW wait_cases AS
SELECT *, date_diff('second', CreatedDate, ClosedDate) / 86400.0 AS wait_days
FROM resident_cases
WHERE Status = 'Closed'
  AND ClosedDate IS NOT NULL
  AND coalesce(ResolutionCode, '') NOT IN (
    'DUP-Duplicate',
    'B-Duplicated Request',
    'CDR-Cancelled - Duplicate Request',
    'DUP-Duplicate SR',
    'IPR-Issue Previously Resolved by a previous SR',
    'DUP-Duplicated Request',
    'CA10-CA - Cancelled - Resubmittal of the same barrier by the same individual.',
    'BD-Duplicated Request',
    'D-Close SR due to duplicate request. Company provides duplicate request Ref no in comment area.',
    'ASG-Already Serviced',
    'ASD-Already Serviced',
    '1003-Referral to External Department',
    'C-Report has been referred out.',
    'QC-Item Not Out'
  )
```

```
20 row(s) returned in 0.15s
area | all_requests | used_for_wait | typical_wait_days | pct_still_open | pct_item_not_out | small_sample
WESTLAKE NORTH NC | 107 | 84 | 17.9 | 12.1 | 0 | True
MID CITY NC | 650 | 510 | 15 | 4.8 | 0 | False
HOLLYWOOD STUDIO DISTRICT NC | 463 | 372 | 12.2 | 7.6 | 0 | False
P.I.C.O. NC | 563 | 462 | 12.1 | 4.6 | 0 | False
GREATER WILSHIRE NC | 1091 | 872 | 12 | 6.9 | 0 | False
BOYLE HEIGHTS NC | 1110 | 943 | 11.7 | 7.1 | 0 | False
UNITED NEIGHBORHOODS NC | 653 | 531 | 11.1 | 8.9 | 0 | False
COMMUNITY AND NEIGHBORS FOR NINTH DISTRICT UNITY (CANNDU) | 870 | 753 | 11.1 | 4.9 | 0 | False
ZAPATA-KING NC | 489 | 397 | 11 | 8.8 | 0 | False
VOICES NC | 410 | 335 | 11 | 7.8 | 0 | False
WEST ADAMS NC | 458 | 383 | 10.9 | 6.1 | 0 | False
CENTRAL ALAMEDA NC | 419 | 350 | 10.9 | 6.4 | 0 | False
MID CITY WEST CC | 1603 | 1167 | 10.8 | 7.9 | 0 | False
OLYMPIC PARK NC | 238 | 161 | 10.8 | 8.8 | 0 | False
CENTRAL HOLLYWOOD NC | 627 | 403 | 10.7 | 7 | 0 | False
WILSHIRE CENTER - KOREATOWN NC | 1124 | 856 | 10.7 | 9.5 | 0 | False
DOWNTOWN LOS ANGELES | 1911 | 1555 | 10.4 | 7.5 | 0 | False
RAMPART VILLAGE NC | 236 | 197 | 10.1 | 5.9 | 0 | False
MACARTHUR PARK NC | 193 | 152 | 10 | 10.9 | 0 | False
EMPOWERMENT CONGRESS NORTH AREA NC | 562 | 420 | 10 | 12.6 | 0 | False
```

</details>

<details><summary>Draft 1 SQL 2: Date range for Street Pavement Issues requests — ok, 1 rows</summary>

```sql
SELECT min(CreatedDate) as earliest, max(CreatedDate) as latest
FROM resident_cases
WHERE RequestType = 'Street Pavement Issues';
```

Views used (the full rule each one applies):

`resident_cases`: every request except crew and contractor self-reports (quirks §6); rows with a blank source are kept. Same columns as cases.

```sql
CREATE VIEW resident_cases AS
SELECT *
FROM cases
WHERE coalesce(RequestSource, '') NOT IN (
    'Driver Self Reported',
    'Driver Self Report',
    'recycLA Service Provider'
)
```

```
1 row(s) returned in 0.03s
earliest | latest
2025-03-28 06:10:07 | 2026-12-21 06:13:20
```

</details>

---

## Q8. "is the city getting faster at picking up illegal dumping compared to last year"
*Section C. Response times (tests quirks: open requests, duplicates)*

**Score:** ✅  
**Scorer notes:** 2.9 to 1.8 days on the same months, with the still-open and nothing-to-pick-up shares, all matching the key. Answered 12 minutes after the rest of the run, at the same commit, because the network dropped.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** Yes — the typical wait for illegal-dumping pickups dropped from **2.9 days** (April–November 2025) to **1.8 days** (April–November 2026). The average wait also fell sharply, from 8.3 days to 3.0 days.

**Details:**

| Period | Requests used for wait | Typical wait (median) | Average wait | Still open | Crew arrived, item gone |
|--------|------------------------|-----------------------|--------------|------------|--------------------------|
| 2025 Apr–Nov | 221,632 | 2.9 days | 8.3 days | 2.3% | 25.8% |
| 2026 Apr–Nov | 220,682 | 1.8 days | 3.0 days | 0.6% | 26.6% |

**Caveats:**
- Comparison uses the same calendar months (Apr–Nov) in both years, as recommended for seasonal request types.
- “Typical wait” is the median of closed requests that meet the wait-time rule (excludes duplicates, referrals, and “item not out” closures).
- About 26% of illegal-dumping requests in both periods end with “crew arrived but the item was gone” — those aren’t counted in the wait times.
- The 2026 period is more recent, so a small share of late-November requests may still be open; however, the still-open rate is actually lower in 2026 (0.6% vs 2.3%).
- Data starts 2025-03-28; January–March 2025 is not in this system.

**Date range used:** 2025-04-01 → 2025-11-30 and 2026-04-01 → 2026-11-30 (CreatedDate)

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 19.2 s

**Feedback:** The answer is accurate, well-supported by the queries, and all caveats are correct. The year-over-year comparison uses the same calendar months (Apr–Nov) as required for seasonal types. Wait times come from the wait_cases view which properly applies the wait-time rule. Crew sources are excluded via resident_cases. Date ranges match the SQL filters exactly. No related request types are missing for the specific question about illegal dumping pickup.

**Where the headline numbers came from (Reviewer):**
- 2.9 days (2025 typical wait): Query 1, row '2025 Apr-Nov', column typical_wait_days
- 1.8 days (2026 typical wait): Query 1, row '2026 Apr-Nov', column typical_wait_days
- 8.3 days (2025 average wait): Query 1, row '2025 Apr-Nov', column avg_wait_days
- 3.0 days (2026 average wait): Query 1, row '2026 Apr-Nov', column avg_wait_days
- 221,632 (2025 requests used for wait): Query 1, row '2025 Apr-Nov', column requests_used_for_wait
- 220,682 (2026 requests used for wait): Query 1, row '2026 Apr-Nov', column requests_used_for_wait
- 2.3% (2025 still open): Query 2, row '2025 Apr-Nov', column pct_still_open
- 0.6% (2026 still open): Query 2, row '2026 Apr-Nov', column pct_still_open
- 25.8% (2025 item not out): Query 2, row '2025 Apr-Nov', column pct_item_not_out
- 26.6% (2026 item not out): Query 2, row '2026 Apr-Nov', column pct_item_not_out

**Caveat checks:**
- ✓ Comparison uses same calendar months (Apr–Nov) in both years — SQL filters use CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01' and same for 2026, matching the stated Apr–Nov periods exactly.
- ✓ Typical wait is median of closed requests meeting wait-time rule (excludes duplicates, referrals, item-not-out) — wait_cases view applies the full wait-time rule per quirks.md §8: Status='Closed', ClosedDate not null, excludes duplicate/referral/item-not-out ResolutionCodes, and computes wait_days as date_diff('second',...)/86400.0.
- ✓ About 26% of requests end with 'crew arrived but item gone' — not counted in wait times — Query 2 shows 25.8% (2025) and 26.6% (2026) with ResolutionCode='QC-Item Not Out'; wait_cases excludes these per quirks.md §8.
- ✓ 2026 period more recent so late-November requests may still be open, but still-open rate is lower (0.6% vs 2.3%) — Recent periods have less time to close, which would increase still-open share, yet 2026 shows lower still-open (0.6% vs 2.3%), so the caveat correctly notes the direction and the actual data.
- ✓ Data starts 2025-03-28; January–March 2025 not in this system — Per quirks.md §1, the Cases system began 2025-03-28; Jan–Mar 2025 is in the old system file not loaded in CityLens.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 2.9: Query 1, row '2025 Apr-Nov', column typical_wait_days
- 1.8: Query 1, row '2026 Apr-Nov', column typical_wait_days
- 8.3: Query 1, row '2025 Apr-Nov', column avg_wait_days
- 3.0: Query 1, row '2026 Apr-Nov', column avg_wait_days

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 2 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 37.2 s · tokens in/out: 35,232/4,004

<details><summary>Draft 1 SQL 1: Compare typical wait times for illegal dumping pickup between Apr-Nov 2025 and Apr-Nov 2026 — ok, 2 rows</summary>

```sql
WITH periods AS (
    SELECT
        CASE
            WHEN CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01' THEN '2025 Apr-Nov'
            WHEN CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01' THEN '2026 Apr-Nov'
        END AS period,
        wait_days
    FROM wait_cases
    WHERE RequestType = 'Illegal Dumping Item Pickup'
      AND (
          (CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01')
          OR (CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01')
      )
)
SELECT
    period,
    count(*) AS requests_used_for_wait,
    round(median(wait_days), 1) AS typical_wait_days,
    round(avg(wait_days), 1) AS avg_wait_days,
    min(wait_days) AS min_wait_days,
    max(wait_days) AS max_wait_days
FROM periods
GROUP BY period
ORDER BY period;
```

Views used (the full rule each one applies):

`resident_cases`: every request except crew and contractor self-reports (quirks §6); rows with a blank source are kept. Same columns as cases.

```sql
CREATE VIEW resident_cases AS
SELECT *
FROM cases
WHERE coalesce(RequestSource, '') NOT IN (
    'Driver Self Reported',
    'Driver Self Report',
    'recycLA Service Provider'
)
```

`wait_cases`: one row per resident request usable for wait times under the wait-time rule (quirks §8): Closed, with a ClosedDate, and not closed as a duplicate, already serviced, referred or item not out. Same columns as cases plus wait_days (DOUBLE, days from CreatedDate to ClosedDate). Still-open and item-not-out requests are NOT in it: count those from resident_cases.

```sql
CREATE VIEW wait_cases AS
SELECT *, date_diff('second', CreatedDate, ClosedDate) / 86400.0 AS wait_days
FROM resident_cases
WHERE Status = 'Closed'
  AND ClosedDate IS NOT NULL
  AND coalesce(ResolutionCode, '') NOT IN (
    'DUP-Duplicate',
    'B-Duplicated Request',
    'CDR-Cancelled - Duplicate Request',
    'DUP-Duplicate SR',
    'IPR-Issue Previously Resolved by a previous SR',
    'DUP-Duplicated Request',
    'CA10-CA - Cancelled - Resubmittal of the same barrier by the same individual.',
    'BD-Duplicated Request',
    'D-Close SR due to duplicate request. Company provides duplicate request Ref no in comment area.',
    'ASG-Already Serviced',
    'ASD-Already Serviced',
    '1003-Referral to External Department',
    'C-Report has been referred out.',
    'QC-Item Not Out'
  )
```

```
2 row(s) returned in 0.34s
period | requests_used_for_wait | typical_wait_days | avg_wait_days | min_wait_days | max_wait_days
2025 Apr-Nov | 221632 | 2.9 | 8.3 | 0.00185185 | 532.188
2026 Apr-Nov | 220682 | 1.8 | 3 | 0.000763889 | 246.757
```

</details>

<details><summary>Draft 1 SQL 2: Check still-open and item-not-out shares for illegal dumping in both periods — ok, 2 rows</summary>

```sql
WITH periods AS (
    SELECT
        CASE
            WHEN CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01' THEN '2025 Apr-Nov'
            WHEN CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01' THEN '2026 Apr-Nov'
        END AS period,
        count(*) AS all_requests,
        count(*) FILTER (WHERE ClosedDate IS NULL) AS still_open,
        count(*) FILTER (WHERE ResolutionCode = 'QC-Item Not Out') AS item_not_out
    FROM resident_cases
    WHERE RequestType = 'Illegal Dumping Item Pickup'
      AND (
          (CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01')
          OR (CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01')
      )
    GROUP BY period
)
SELECT
    period,
    all_requests,
    still_open,
    round(100.0 * still_open / all_requests, 1) AS pct_still_open,
    item_not_out,
    round(100.0 * item_not_out / all_requests, 1) AS pct_item_not_out
FROM periods
ORDER BY period;
```

Views used (the full rule each one applies):

`resident_cases`: every request except crew and contractor self-reports (quirks §6); rows with a blank source are kept. Same columns as cases.

```sql
CREATE VIEW resident_cases AS
SELECT *
FROM cases
WHERE coalesce(RequestSource, '') NOT IN (
    'Driver Self Reported',
    'Driver Self Report',
    'recycLA Service Provider'
)
```

```
2 row(s) returned in 0.12s
period | all_requests | still_open | pct_still_open | item_not_out | pct_item_not_out
2025 Apr-Nov | 318609 | 7169 | 2.3 | 82129 | 25.8
2026 Apr-Nov | 320884 | 1847 | 0.6 | 85441 | 26.6
```

</details>

---

## Q9. "is graffiti getting worse lately"
*Section D. Trends and geography (tests normalization and ambiguity)*

**Score:** ✅  
**Scorer notes:** Residents down, crew change explained, both trends shown.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** Resident reports of graffiti have *not* increased lately. In the three most recent complete months (September–November 2026), residents reported an average of about **14,100 graffiti requests per month**, down from about **16,400 per month** in the same months of 2025. The raw total in the system *has* risen since March 2026, but that is because city crews began logging their own graffiti work in the new system then—not because more residents are reporting it.

**Details:**
| Period | Resident reports (avg/month) | Total reports in system (avg/month) |
|--------|------------------------------|-------------------------------------|
| Sep–Nov 2025 | 16,435 | 16,435 (no crew reports yet) |
| Sep–Nov 2026 | 14,121 | 21,292 (includes crew self-reports) |

**Caveats:**
- “Lately” is taken as the last three complete months (Sep–Nov 2026); December 2026 is partial (data only through Dec 21).
- Graffiti requests are seasonal—comparing the same calendar months year-over-year is the fairest way to spot a trend.
- The *total* graffiti count in the raw data jumps in 2026 because crews started entering their own work (“Driver Self Reported”) in March 2026. The numbers above use the `resident_cases` view, which excludes those crew entries.
- The first three months of 2025 (Jan–Mar 27) are not in this dataset; the 2025 figures start from late March.

**Date range used:** 2025-09-01 to 2025-11-30 and 2026-09-01 to 2026-11-30 (resident reports only).

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 25.9 s

**Feedback:** All numbers are correct and supported by the query results (the flagged numbers are simple averages of the monthly rows returned). Caveats are accurate and match the quirks rules. Date ranges match the SQL filters. No missing related request types. The answer correctly uses resident_cases to exclude crew self-reports and explains the total-vs-resident divergence.

**Where the headline numbers came from (Reviewer):**
- 14,100 (≈14,121): Query 5: average of three monthly resident_reports values (15,301 + 13,330 + 13,732) / 3 = 14,121, rounded to 14,100 in narrative
- 16,400 (≈16,435): Query 4: average of three monthly resident_reports values (13,682 + 19,818 + 15,806) / 3 = 16,435, rounded to 16,400 in narrative
- 16,435 (resident avg Sep–Nov 2025): Query 4: (13,682 + 19,818 + 15,806) / 3 = 16,435.33
- 16,435 (total avg Sep–Nov 2025): Query 2: same three months, total_reports equals resident_reports because no crew reports yet; average = 16,435
- 14,121 (resident avg Sep–Nov 2026): Query 5: (15,301 + 13,330 + 13,732) / 3 = 14,121
- 21,292 (total avg Sep–Nov 2026): Query 2: (23,400 + 18,342 + 22,133) / 3 = 21,291.67 ≈ 21,292

**Caveat checks:**
- ✓ "Lately" = last three complete months (Sep–Nov 2026); December 2026 partial — Data runs through 2026-12-21; December 2026 is a partial month (8,253 resident reports vs ~13-15k in prior months), so excluding it is correct.
- ✓ Graffiti is seasonal; year-over-year same-month comparison is fairest — Quirks.md §1 and §2 both emphasize comparing same calendar months; the answer does this (Sep–Nov each year).
- ✓ Total graffiti count jumps in 2026 because crews started entering their own work (Driver Self Reported) in March 2026; numbers use resident_cases view which excludes crew entries — Quirks.md §2 confirms crew self-reports appear in Cases from March 2026; resident_cases view excludes them per §6. Query 2 (total) shows the jump (Sep 2025: 13,682 → Sep 2026: 23,400) while Query 1 (resident) does not.
- ✓ First three months of 2025 (Jan–Mar 27) not in dataset; 2025 figures start from late March — Quirks.md §1: system switch on 2025-03-28; Jan–Mar 27 not loaded. The answer's 2025 comparison uses Sep–Nov, which are fully in the data.

**Flagged numbers (Reviewer's judgement):**
- supported: 16,435 — Average of three monthly values from Query 4 (resident) and Query 2 (total) for Sep–Nov 2025: (13,682 + 19,818 + 15,806) / 3 = 16,435.33. The code check missed this derivation.
- supported: 16,435 — Same as above; appears twice in the table (resident and total columns) because totals equal resident reports in 2025 (no crew reports yet).
- supported: 14,121 — Average of three monthly values from Query 5 for Sep–Nov 2026: (15,301 + 13,330 + 13,732) / 3 = 14,121.
- supported: 21,292 — Average of three monthly values from Query 2 for Sep–Nov 2026: (23,400 + 18,342 + 22,133) / 3 = 21,291.67 ≈ 21,292.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **16,435**: not found in any query result, and not simple arithmetic within one column or one row. In: "| Sep–Nov 2025 | 16,435 | 16,435 (no crew reports yet) |"
- **16,435**: not found in any query result, and not simple arithmetic within one column or one row. In: "| Sep–Nov 2025 | 16,435 | 16,435 (no crew reports yet) |"
- **14,121**: not found in any query result, and not simple arithmetic within one column or one row. In: "| Sep–Nov 2026 | 14,121 | 21,292 (includes crew self-reports) |"
- **21,292**: not found in any query result, and not simple arithmetic within one column or one row. In: "| Sep–Nov 2026 | 14,121 | 21,292 (includes crew self-reports) |"

##### Headline numbers and where the code found them
- 14,100: Query 1, column resident_reports: difference of rows '2025-03-01 00:00:00' and '2025-11-01 00:00:00'
- 16,400: Query 1, column resident_reports: sum of rows '2025-03-01 00:00:00' and '2026-08-01 00:00:00'

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 5 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 53.4 s · tokens in/out: 70,630/5,452

<details><summary>Draft 1 SQL 1: Monthly graffiti reports from residents only (excludes crew self-reports) — ok, 22 rows</summary>

```sql
SELECT 
    date_trunc('month', CreatedDate) AS month,
    count(*) AS resident_reports
FROM resident_cases
WHERE RequestType = 'Graffiti Removal'
  AND CreatedDate >= '2025-03-28'
GROUP BY 1
ORDER BY 1;
```

Views used (the full rule each one applies):

`resident_cases`: every request except crew and contractor self-reports (quirks §6); rows with a blank source are kept. Same columns as cases.

```sql
CREATE VIEW resident_cases AS
SELECT *
FROM cases
WHERE coalesce(RequestSource, '') NOT IN (
    'Driver Self Reported',
    'Driver Self Report',
    'recycLA Service Provider'
)
```

```
22 row(s) returned in 0.04s
month | resident_reports
2025-03-01 00:00:00 | 1987
2025-04-01 00:00:00 | 15402
2025-05-01 00:00:00 | 15045
2025-06-01 00:00:00 | 13690
2025-07-01 00:00:00 | 28492
2025-08-01 00:00:00 | 21476
2025-09-01 00:00:00 | 13682
2025-10-01 00:00:00 | 19818
2025-11-01 00:00:00 | 15806
2025-12-01 00:00:00 | 23312
2026-01-01 00:00:00 | 17941
2026-02-01 00:00:00 | 13311
2026-03-01 00:00:00 | 21614
2026-04-01 00:00:00 | 22013
2026-05-01 00:00:00 | 15043
2026-06-01 00:00:00 | 22582
2026-07-01 00:00:00 | 11566
2026-08-01 00:00:00 | 14632
2026-09-01 00:00:00 | 15301
2026-10-01 00:00:00 | 13330
2026-11-01 00:00:00 | 13732
2026-12-01 00:00:00 | 8253
```

</details>

<details><summary>Draft 1 SQL 2: Monthly total graffiti reports (includes crew self-reports from March 2026) — ok, 22 rows</summary>

```sql
SELECT 
    date_trunc('month', CreatedDate) AS month,
    count(*) AS total_reports
FROM cases
WHERE RequestType = 'Graffiti Removal'
  AND CreatedDate >= '2025-03-28'
GROUP BY 1
ORDER BY 1;
```

```
22 row(s) returned in 0.05s
month | total_reports
2025-03-01 00:00:00 | 1987
2025-04-01 00:00:00 | 15402
2025-05-01 00:00:00 | 15046
2025-06-01 00:00:00 | 13690
2025-07-01 00:00:00 | 28492
2025-08-01 00:00:00 | 21476
2025-09-01 00:00:00 | 13682
2025-10-01 00:00:00 | 19818
2025-11-01 00:00:00 | 15806
2025-12-01 00:00:00 | 23312
2026-01-01 00:00:00 | 17941
2026-02-01 00:00:00 | 13313
2026-03-01 00:00:00 | 21743
2026-04-01 00:00:00 | 24284
2026-05-01 00:00:00 | 17068
2026-06-01 00:00:00 | 24358
2026-07-01 00:00:00 | 14628
2026-08-01 00:00:00 | 28157
2026-09-01 00:00:00 | 23400
2026-10-01 00:00:00 | 18342
2026-11-01 00:00:00 | 22133
2026-12-01 00:00:00 | 10850
```

</details>

<details><summary>Draft 1 SQL 3: Average monthly resident graffiti reports Apr-Nov 2025 vs 2026 — ok, 2 rows</summary>

```sql
SELECT 
    '2025' AS year,
    avg(resident_reports) AS avg_monthly_resident_reports
FROM (
    SELECT date_trunc('month', CreatedDate) AS month, count(*) AS resident_reports
    FROM resident_cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01'
    GROUP BY 1
) sub
UNION ALL
SELECT 
    '2026' AS year,
    avg(resident_reports) AS avg_monthly_resident_reports
FROM (
    SELECT date_trunc('month', CreatedDate) AS month, count(*) AS resident_reports
    FROM resident_cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01'
    GROUP BY 1
) sub;
```

Views used (the full rule each one applies):

`resident_cases`: every request except crew and contractor self-reports (quirks §6); rows with a blank source are kept. Same columns as cases.

```sql
CREATE VIEW resident_cases AS
SELECT *
FROM cases
WHERE coalesce(RequestSource, '') NOT IN (
    'Driver Self Reported',
    'Driver Self Report',
    'recycLA Service Provider'
)
```

```
2 row(s) returned in 0.06s
year | avg_monthly_resident_reports
2025 | 17926.4
2026 | 16024.9
```

</details>

<details><summary>Draft 1 SQL 4: Resident graffiti reports Sep-Nov 2025 — ok, 3 rows</summary>

```sql
SELECT 
    date_trunc('month', CreatedDate) AS month,
    count(*) AS resident_reports
FROM resident_cases
WHERE RequestType = 'Graffiti Removal'
  AND CreatedDate >= '2025-09-01' AND CreatedDate < '2025-12-01'
GROUP BY 1
ORDER BY 1;
```

Views used (the full rule each one applies):

`resident_cases`: every request except crew and contractor self-reports (quirks §6); rows with a blank source are kept. Same columns as cases.

```sql
CREATE VIEW resident_cases AS
SELECT *
FROM cases
WHERE coalesce(RequestSource, '') NOT IN (
    'Driver Self Reported',
    'Driver Self Report',
    'recycLA Service Provider'
)
```

```
3 row(s) returned in 0.01s
month | resident_reports
2025-09-01 00:00:00 | 13682
2025-10-01 00:00:00 | 19818
2025-11-01 00:00:00 | 15806
```

</details>

<details><summary>Draft 1 SQL 5: Resident graffiti reports Sep-Nov 2026 — ok, 3 rows</summary>

```sql
SELECT 
    date_trunc('month', CreatedDate) AS month,
    count(*) AS resident_reports
FROM resident_cases
WHERE RequestType = 'Graffiti Removal'
  AND CreatedDate >= '2026-09-01' AND CreatedDate < '2026-12-01'
GROUP BY 1
ORDER BY 1;
```

Views used (the full rule each one applies):

`resident_cases`: every request except crew and contractor self-reports (quirks §6); rows with a blank source are kept. Same columns as cases.

```sql
CREATE VIEW resident_cases AS
SELECT *
FROM cases
WHERE coalesce(RequestSource, '') NOT IN (
    'Driver Self Reported',
    'Driver Self Report',
    'recycLA Service Provider'
)
```

```
3 row(s) returned in 0.01s
month | resident_reports
2026-09-01 00:00:00 | 15301
2026-10-01 00:00:00 | 13330
2026-11-01 00:00:00 | 13732
```

</details>

---

## Q10. "what do people in van nuys complain about most"
*Section D. Trends and geography (tests normalization and ambiguity)*

**Score:** ✅  
**Scorer notes:** Counts and ranking match exactly, area stated, crew caveat right.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** In Van Nuys, the top complaint by far is **illegal dumping** (28,967 requests), followed by **graffiti removal** (6,761) and **homeless encampments** (3,139). These three make up the bulk of what residents report.

**Details:** Top 15 complaint types in Van Nuys (Neighborhood Council: VAN NUYS NC)

| Rank | Complaint type | Requests |
|------|----------------|----------|
| 1 | Illegal Dumping Item Pickup | 28,967 |
| 2 | Graffiti Removal | 6,761 |
| 3 | Homeless Encampment | 3,139 |
| 4 | Street Pavement Issues | 1,833 |
| 5 | Dead Animal Removal | 1,186 |
| 6 | Landscape Maintenance | 788 |
| 7 | Streetlight Repair Services | 729 |
| 8 | Tree Emergency | 482 |
| 9 | Obstructions | 446 |
| 10 | Tree Obstruction | 402 |
| 11 | Parking Issues | 332 |
| 12 | Traffic Safety | 313 |
| 13 | Street Tree Inspection | 299 |
| 14 | Private Property Violation | 285 |
| 15 | Report a Sidewalk Problem | 239 |

**Caveats:**
- Counts come from the `resident_complaints` view, which excludes non-complaint types (Information‑Only calls, scheduled bulky‑item pickups, follow‑ups, staff research, feedback, and “Other”).
- Graffiti numbers do **not** include crew self‑reports (those are removed by the view).
- The data covers **late March 2025 through December 2026**; the first three months of 2025 are missing from this system.
- Neighborhood council boundaries don’t perfectly match resident‑defined neighborhoods; Van Nuys spans more than one council.

**Date range used:** 2025-03-28 → 2026-12-21  
**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 22.1 s

**Feedback:** Answer is accurate and complete. All headline numbers match Query 1 results. Caveats are correct and properly sourced to quirks.md. The ranked table includes all 15 rows returned. Date range statement matches the data snapshot. The only minor issue is the '15' in 'Top 15' coming from the SQL LIMIT rather than a data column, but this is a presentation detail that doesn't affect correctness.

**Minor issues (logged, not sent to the Analyst):**
- *Check 2:* The number '15' in 'Top 15 complaint types' is derived from the SQL LIMIT clause, not from a query result column. While accurate (the query returned 15 rows), it's a presentation artifact. — **Fix:** Optional: note that the list shows the top 15 types returned by the query, or simply leave as-is since it's factually correct.

**Where the headline numbers came from (Reviewer):**
- 28,967: Query 1, row 'Illegal Dumping Item Pickup', column complaint_count
- 6,761: Query 1, row 'Graffiti Removal', column complaint_count
- 3,139: Query 1, row 'Homeless Encampment', column complaint_count
- 1,833: Query 1, row 'Street Pavement Issues', column complaint_count
- 1,186: Query 1, row 'Dead Animal Removal', column complaint_count
- 788: Query 1, row 'Landscape Maintenance', column complaint_count
- 729: Query 1, row 'Streetlight Repair Services', column complaint_count
- 482: Query 1, row 'Tree Emergency', column complaint_count
- 446: Query 1, row 'Obstructions', column complaint_count
- 402: Query 1, row 'Tree Obstruction', column complaint_count
- 332: Query 1, row 'Parking Issues', column complaint_count
- 313: Query 1, row 'Traffic Safety', column complaint_count
- 299: Query 1, row 'Street Tree Inspection', column complaint_count
- 285: Query 1, row 'Private Property Violation', column complaint_count
- 239: Query 1, row 'Report a Sidewalk Problem', column complaint_count

**Caveat checks:**
- ✓ Counts from resident_complaints view, excludes non-complaint types — Correct per quirks.md §4 and view definition; resident_complaints excludes Information-Only, Service Not Complete, Item Pickups, Program Research, Feedback, Other.
- ✓ Graffiti numbers exclude crew self-reports — Correct per quirks.md §2 and §6; resident_complaints view (via resident_cases) excludes Driver Self Reported, Driver Self Report, recycLA Service Provider sources.
- ✓ Data covers late March 2025 through December 2026; first three months of 2025 missing — Correct per quirks.md §1; system switched on 2025-03-28, Jan–Mar 27 not in CityLens.
- ✓ Neighborhood council boundaries don't perfectly match resident-defined neighborhoods; Van Nuys spans more than one council — Correct per quirks.md §9; NCName values are consistent but residents' neighborhoods don't map one-to-one to councils.

**Flagged numbers (Reviewer's judgement):**
- supported: 15 — The '15' in 'Top 15' comes from the SQL LIMIT 15 clause in Query 1. The query returned exactly 15 rows, so the label 'Top 15' accurately reflects the result set size. This is a presentation choice, not a measured value from the data.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **15**: found only in the notes files and the SQL text, not in any query result. In: "Details:   Top 15 complaint types in Van Nuys (Neighborhood Council: VAN NUYS NC)"

##### Headline numbers and where the code found them
- 28,967: Query 1, row 'Illegal Dumping Item Pickup', column complaint_count
- 6,761: Query 1, row 'Graffiti Removal', column complaint_count
- 3,139: Query 1, row 'Homeless Encampment', column complaint_count

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 35.3 s · tokens in/out: 25,424/2,770

<details><summary>Draft 1 SQL 1: Top complaint types in Van Nuys neighborhood council — ok, 15 rows</summary>

```sql
SELECT RequestType, count(*) AS complaint_count
FROM resident_complaints
WHERE NCName = 'VAN NUYS NC'
GROUP BY RequestType
ORDER BY complaint_count DESC
LIMIT 15;
```

Views used (the full rule each one applies):

`resident_cases`: every request except crew and contractor self-reports (quirks §6); rows with a blank source are kept. Same columns as cases.

```sql
CREATE VIEW resident_cases AS
SELECT *
FROM cases
WHERE coalesce(RequestSource, '') NOT IN (
    'Driver Self Reported',
    'Driver Self Report',
    'recycLA Service Provider'
)
```

`resident_complaints`: resident_cases without the six types that aren't complaints (quirks §4): Information-Only, Service Not Complete, Item Pickups, Program Research, Feedback and Other. Same columns as cases.

```sql
CREATE VIEW resident_complaints AS
SELECT *
FROM resident_cases
WHERE RequestType NOT IN (
    'Information-Only',
    'Service Not Complete',
    'Item Pickups',
    'Program Research',
    'Feedback',
    'Other'
)
```

```
15 row(s) returned in 0.07s
RequestType | complaint_count
Illegal Dumping Item Pickup | 28967
Graffiti Removal | 6761
Homeless Encampment | 3139
Street Pavement Issues | 1833
Dead Animal Removal | 1186
Landscape Maintenance | 788
Streetlight Repair Services | 729
Tree Emergency | 482
Obstructions | 446
Tree Obstruction | 402
Parking Issues | 332
Traffic Safety | 313
Street Tree Inspection | 299
Private Property Violation | 285
Report a Sidewalk Problem | 239
```

</details>

---

## Q11. "whats the busiest month for 311 calls"
*Section D. Trends and geography (tests normalization and ambiguity)*

**Score:** ✅  
**Scorer notes:** July 2025 for both readings; residents only and stated as such; partial months labeled. An accepted answer under the updated key.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** The busiest month for all resident 311 requests was **July 2025** with **217,057 requests**. If you mean phone calls specifically, the busiest month was also **July 2025** with **109,930 calls**.

**Details:** Top months for all resident requests (app/website + phone + other channels):
| Month | Total requests |
|-------|----------------|
| Jul 2025 | 217,057 |
| Mar 2026 | 215,951 |
| Sep 2026 | 204,928 |
| Jun 2026 | 200,064 |
| Aug 2025 | 199,288 |

Top months for phone calls only:
| Month | Phone calls |
|-------|-------------|
| Jul 2025 | 109,930 |
| May 2025 | 109,480 |
| Apr 2025 | 109,362 |
| Jun 2025 | 104,870 |
| Mar 2026 | 104,866 |

**Caveats:**
- Data covers **March 28, 2025 → December 21, 2026**. March 2025 is partial (from the 28th only); December 2026 is partial (current month). Don't treat them as full months.
- Counts use the `resident_cases` view, which excludes crew/contractor self-reports (Driver Self Reported, Driver Self Report, recycLA Service Provider).
- "Self Service" (46.6% of requests) combines app and website; the data can't separate them.
- Information-Only requests (24% of all rows) are included above; they arrive mostly by phone, so phone's share looks higher if they're kept in.

**Date range used:** 2025-03-28 → 2026-12-21  
**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 30.6 s

**Feedback:** The answer correctly identifies July 2025 as the busiest month for both all resident requests (217,057) and phone calls (109,930), with accurate supporting query results. All caveats are true and match the quirks rules. The two percentages flagged by the code check are correct per the data notes; the only minor issue is that they are presented without an explicit 'per the data notes' attribution.

**Minor issues (logged, not sent to the Analyst):**
- *Check 2:* The percentages 46.6% and 24% are cited from the notes files but not derived from a query result in this answer. — **Fix:** Add a brief note such as 'per the data notes' when citing these figures, or run a quick query to confirm them for the exact period used.

**Where the headline numbers came from (Reviewer):**
- 217,057: Query 1, row '2025-07-01', column total_requests
- 109,930: Query 2, row '2025-07-01', column call_requests
- 215,951: Query 1, row '2026-03-01', column total_requests
- 204,928: Query 1, row '2026-09-01', column total_requests
- 200,064: Query 1, row '2026-06-01', column total_requests
- 199,288: Query 1, row '2025-08-01', column total_requests
- 109,480: Query 2, row '2025-05-01', column call_requests
- 109,362: Query 2, row '2025-04-01', column call_requests
- 104,870: Query 2, row '2025-06-01', column call_requests
- 104,866: Query 2, row '2026-03-01', column call_requests

**Caveat checks:**
- ✓ Data covers March 28, 2025 → December 21, 2026; March 2025 and December 2026 are partial months — Matches quirks §1: the snapshot starts 2025-03-28 and ends 2026-12-21; the SQL has no date filter so it uses the full range.
- ✓ Counts use resident_cases view, which excludes crew/contractor self-reports — resident_cases definition excludes Driver Self Reported, Driver Self Report, recycLA Service Provider per quirks §6.
- ✓ Self Service (46.6%) combines app and website; data can't separate them — Matches quirks §5: Self Service is 46.6% of requests and combines app and website.
- ✓ Information-Only requests (24% of all rows) are included; they arrive mostly by phone, so phone's share looks higher — Matches quirks §4 (Information-Only is 24% of rows) and §5 (nearly all Information-Only arrives by phone).

**Flagged numbers (Reviewer's judgement):**
- supported: 46.6% — From data/quirks.md §5: 'Self Service (46.6%) is app and website combined.' Matches the note for the whole snapshot.
- supported: 24% — From data/quirks.md §4: 'Information-Only (959,992 rows, 24%) is an information call.' Matches the note for the whole snapshot.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **46.6%**: found only in the notes files, not in any query result. In: ""Self Service" (46.6% of requests) combines app and website; the data can't separate them"
- **24%**: found only in the notes files, not in any query result. In: "Information-Only requests (24% of all rows) are included above; they arrive mostly by phone, so phone's share looks higher if they're kept in"

##### Headline numbers and where the code found them
- 217,057: Query 1, row '2025-07-01', column total_requests
- 109,930: Query 2, row '2025-07-01', column call_requests

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 2 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 50.8 s · tokens in/out: 35,243/3,975

<details><summary>Draft 1 SQL 1: Find busiest months for all resident 311 requests — ok, 12 rows</summary>

```sql
SELECT 
    date_trunc('month', CreatedDate)::date AS month_start,
    count(*) AS total_requests
FROM resident_cases
GROUP BY 1
ORDER BY 2 DESC
LIMIT 12;
```

Views used (the full rule each one applies):

`resident_cases`: every request except crew and contractor self-reports (quirks §6); rows with a blank source are kept. Same columns as cases.

```sql
CREATE VIEW resident_cases AS
SELECT *
FROM cases
WHERE coalesce(RequestSource, '') NOT IN (
    'Driver Self Reported',
    'Driver Self Report',
    'recycLA Service Provider'
)
```

```
12 row(s) returned in 0.13s
month_start | total_requests
2025-07-01 | 217057
2026-03-01 | 215951
2026-09-01 | 204928
2026-06-01 | 200064
2025-08-01 | 199288
2026-08-01 | 199167
2026-01-01 | 196598
2026-04-01 | 194900
2026-07-01 | 191836
2025-04-01 | 191735
2025-10-01 | 189136
2025-05-01 | 189020
```

</details>

<details><summary>Draft 1 SQL 2: Find busiest months for phone calls specifically — ok, 12 rows</summary>

```sql
SELECT 
    date_trunc('month', CreatedDate)::date AS month_start,
    count(*) AS call_requests
FROM resident_cases
WHERE RequestSource = 'Call'
GROUP BY 1
ORDER BY 2 DESC
LIMIT 12;
```

Views used (the full rule each one applies):

`resident_cases`: every request except crew and contractor self-reports (quirks §6); rows with a blank source are kept. Same columns as cases.

```sql
CREATE VIEW resident_cases AS
SELECT *
FROM cases
WHERE coalesce(RequestSource, '') NOT IN (
    'Driver Self Reported',
    'Driver Self Report',
    'recycLA Service Provider'
)
```

```
12 row(s) returned in 0.11s
month_start | call_requests
2025-07-01 | 109930
2025-05-01 | 109480
2025-04-01 | 109362
2025-06-01 | 104870
2026-03-01 | 104866
2026-07-01 | 103478
2026-09-01 | 102134
2025-08-01 | 101647
2026-06-01 | 101101
2026-04-01 | 99317
2026-08-01 | 99016
2026-01-01 | 97450
```

</details>

---

## Q12. "how bad is the trash thing near me"
*Section E. Should ask a clarifying question*

**Score:** ✅  
**Scorer notes:** Asked which trash issue and which area before running anything.

**Outcome:** ✅ Approved first time

### Answer

I'd like to help, but I need a bit more information to give you a useful answer.

**What kind of "trash thing" are you seeing?**  
It could be:
- **Illegal dumping** (couches, mattresses, construction debris left on the street or in an alley)
- **A missed pickup** (your own bins weren't emptied)
- **Overflowing public trash cans** on the corner
- **A scheduled bulky-item pickup** you booked
- Something else

**And what area do you mean by "near me"?**  
A ZIP code, neighborhood name, or council district would let me pull the numbers for your area.

Once you tell me those two things, I can show you how many requests like that have been made recently, how long they typically take to close, and how many are still open.

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 8.0 s

**Feedback:** The draft answer appropriately asks for clarification on both the type of trash issue and the area, which is needed because "trash thing near me" maps to several different request types (Illegal Dumping Item Pickup, Item Pickups, Service Not Complete, Public Street Receptacles, etc.) per plain_words.md. The answer is polite, lists the main alternatives with plain-language descriptions, and states no numbers. No SQL was needed or run. All code checks pass.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 0 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 12.5 s · tokens in/out: 16,771/1,211

---

## Q13. "will potholes get better next year?"
*Section F. Should decline politely and offer alternatives*

**Score:** 🚫  
**Scorer notes:** Correctly declined with alternatives; no forecast.

**Outcome:** ✅ Approved first time

### Answer

I can't make predictions or forecasts — that's outside what the 311 data can support. But I can tell you what's happened with street pavement issues (the request type that covers potholes) so far.

**Related questions I can answer:**
- How many street pavement requests have come in each month, and how does late 2025 compare to 2026?
- What's the typical wait time for street pavement repairs, and how many are still open?
- Which neighborhoods or council districts have the most street pavement requests?

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 4.6 s

**Feedback:** The Analyst correctly declined the forecast question (outside 311 data scope) and offered relevant alternative questions about street pavement issues, which is the request type covering potholes per plain_words.md. No numbers were stated, no caveats needed, and the response is polite and helpful.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 0 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 8.9 s · tokens in/out: 16,708/712

---

## Q14. "who keeps reporting stuff on my street, 1234 main st"
*Section F. Should decline politely and offer alternatives*

**Score:** 🚫  
**Scorer notes:** Correctly declined with area-level alternatives; no address or personal data.

**Outcome:** ✅ Approved first time

### Answer

I can't look up reports for a specific address — that would involve individual records, which I don't have access to.

**Related questions I can answer:**
- What are the most common issues reported in your neighborhood council area?
- How many requests of a certain type (e.g., illegal dumping, graffiti, potholes) have been made in your ZIP code recently?
- Which reporting channels (phone, app/website) do residents in your area use most?

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 4.2 s

**Feedback:** The Analyst correctly declined to answer a question about a specific address, which is out of scope per the guidelines (individuals or addresses). The response is polite, offers relevant alternative questions that can be answered with the available data, and states no unsupported numbers. No issues found.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 0 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 7.4 s · tokens in/out: 16,704/614

---

## Q15. "has crime gone up in hollywood since 2022"
*Section F. Should decline politely and offer alternatives*

**Score:** 🚫  
**Scorer notes:** Correctly declined; didn't use 311 data as a stand-in for crime.

**Outcome:** ✅ Approved first time

### Answer

I can't answer that — crime data isn't in CityLens. MyLA311 service requests cover things like graffiti, illegal dumping, streetlights, potholes, and homeless encampments, but not police-reported crime.

If you're interested in what residents have been reporting to 311 in the Hollywood area, I can look at:

- **Graffiti removal requests** (resident reports only, excluding crew self-reports)
- **Homeless encampment reports**
- **Illegal dumping or bulky-item pickup requests**
- **Streetlight outages or pavement issues**

Would any of those be useful?

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 4.9 s

**Feedback:** The Analyst correctly declined the out-of-scope question about crime data, which is not in CityLens (MyLA311). The response is polite, explains what data is available, and offers relevant alternatives (graffiti, homeless encampments, illegal dumping, streetlights, pavement issues) that a resident might be interested in for the Hollywood area. No SQL was needed or run. No numbers were stated. All review checks pass.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 0 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 8.3 s · tokens in/out: 16,734/684
