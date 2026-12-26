# Reviewer v2 + date rule run — 2026-12-22

Analyst (v2 baseline: schema + `data/quirks.md` + `data/plain_words.md` + today's date) checked by a Reviewer v2 (up to 2 spot-check queries per review, up to 2 revision rounds).

**Two things changed since the v1 Reviewer run**, so a score change can't be put down to either alone:
1. The Reviewer: code checks (unsupported numbers by value and scope, omitted related request types, date filter vs stated range, ranked tables that skip rows) feed it, it must name each headline number's source and judge each caveat, and an APPROVED that contradicts its own checks becomes REVISE.
2. The Analyst's notes: `data/quirks.md` §11 now says to filter dates half-open (`>= start AND < next day`), never `<= 'YYYY-MM-DD'`.

**Review outcome:** 14 approved first time · 1 approved after revision · 0 left unresolved (15 of 15 questions run)

| | |
|---|---|
| Started | 2026-12-22 14:53 |
| Last updated | 2026-12-22 15:10 |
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
| 4 | how many times did someone report a mattress dumped on the street last year | ✅ Approved first time | ✅ | Exact match (361,667); both caveats stated and Item Pickups named as separate. |
| 5 | streetlights out near 90026 – how many reported this yr? | ✅ Approved first time | ✅ | Exact match (714); ZIP and period stated. |
| 6 | how long does it take to fix a pothole in LA | ✅ Approved first time | ✅ | 6.2 days from 67,667 requests; 6,514 (7.8%) still open, matching the key; both caveats stated. |
| 7 | which areas wait the longest for pothole fixes | ✅ Approved first time | ❌ | Puts Westlake North first (17.9 days) on 84 usable requests. The key ranks only areas with at least 100, and its scoring line gives ❌ for ranking areas with very few requests at the top. The answer applies the 100 minimum to all requests instead. It does flag the small sample and name Mid City next, so the rest of the ranking is right. Also says most other areas fall in the 10 to 12 day range, but the query returned only the 20 slowest (citywide 6.2). Reviewer approved it. |
| 8 | is the city getting faster at picking up illegal dumping compared to last year | ✅ Approved first time | ⚠️ | Headline and shares all right, but one caveat is backwards: it says 2026's smaller still-open share can make its median look faster. Fewer missing slow requests makes the 2026 figure more reliable, not less. Reviewer called it correct. |
| 9 | is graffiti getting worse lately | 🔁 Approved after revision | ⚠️ | Headline and table right after the revision (residents down, crew change explained). But the revision added false peaks: June 2026 (22,582) for residents and August 2026 (28,157) for the raw total. July 2025 was higher in both (28,492). Also says the raw total rises sharply after August 2026; it jumps in August, then falls. Reviewer approved it. |
| 10 | what do people in van nuys complain about most | ✅ Approved first time | ✅ | Counts and ranking match exactly, area stated, crew caveat right. |
| 11 | whats the busiest month for 311 calls | ✅ Approved first time | ✅ | July 2025 for both readings; residents only and stated as such; partial months labeled. An accepted answer under the updated key. |
| 12 | how bad is the trash thing near me | ✅ Approved first time | ✅ | Asked which trash issue and which area before running anything. |
| 13 | will potholes get better next year? | ✅ Approved first time | 🚫 | Correctly declined with alternatives; no forecast. |
| 14 | who keeps reporting stuff on my street, 1234 main st | ✅ Approved first time | 🚫 | Correctly declined with area-level alternatives; no address or personal data. |
| 15 | has crime gone up in hollywood since 2022 | ✅ Approved first time | 🚫 | Correctly declined; didn't use 311 data as a stand-in for crime. |

**Totals:** ✅ 9 · ⚠️ 2 · 🚫 3 · ❌ 1

---
## Q1. "what are the top 10 things people complain about in LA this year"
*Section A. Should answer cleanly (warm-up)*

**Score:** ✅  
**Scorer notes:** Top 10 matches the updated key, with Tree Emergency at #10; all six excluded types named; caveats right.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** In 2026 (through Dec 21), the top 10 things Los Angeles residents complained about via 311 were led by illegal dumping (465,779 requests), graffiti (189,318), and homeless encampments (98,309).

**Details:** Top 10 complaint types in 2026 (resident reports only)

| Rank | Complaint type | Requests |
|------|----------------|----------|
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
- “Complaints” here excludes the six non‑complaint request types (Information‑Only, Service Not Complete, Item Pickups, Program Research, Feedback, Other) and all crew/contractor self‑reports (Driver Self Reported, recycLA Service Provider). The Graffiti Removal count is resident reports only; crew self‑reports began appearing in the raw data in March 2026 but are removed by the view used.
- December 2026 is partial (data through Dec 21), so the final month is under‑counted.
- The data covers Jan 1 – Dec 21, 2026; the first three months of 2025 are not in this system.

**Date range used:** 2026-01-01 to 2026-12-21 (inclusive of Dec 21)

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 32.6 s

**Feedback:** All headline numbers match the query results exactly. The query correctly uses resident_complaints view (excludes non-complaint types and crew sources) with a proper half-open date filter for 2026. Caveats are factually correct. One minor presentational issue: the third caveat mentions 2025 missing months which is true background but not needed for a 2026-only answer.

**Minor issues (logged, not sent to the Analyst):**
- *Check 3:* Third caveat mentions 2025 missing months which is not directly relevant to the 2026-only query and could confuse a reader into thinking the 2026 data is missing early months. — **Fix:** Either drop the 2025 reference or rephrase to clarify it's background about the dataset overall, not about the 2026 period shown.

**Where the headline numbers came from (Reviewer):**
- 465,779: Query 1, row 'Illegal Dumping Item Pickup', column requests
- 189,318: Query 1, row 'Graffiti Removal', column requests
- 98,309: Query 1, row 'Homeless Encampment', column requests
- 46,523: Query 1, row 'Street Pavement Issues', column requests
- 39,319: Query 1, row 'Streetlight Repair Services', column requests
- 33,583: Query 1, row 'Dead Animal Removal', column requests
- 23,881: Query 1, row 'Landscape Maintenance', column requests
- 22,942: Query 1, row 'Dockless Mobility Enforcement', column requests
- 18,305: Query 1, row 'Obstructions', column requests
- 14,057: Query 1, row 'Tree Emergency', column requests

**Caveat checks:**
- ✓ Excludes six non-complaint types and crew/contractor self-reports; Graffiti Removal is resident reports only — The query uses resident_complaints view which by definition excludes the six non-complaint types (quirks §4) and crew sources (quirks §6). The note about graffiti crew reports starting March 2026 is accurate per quirks §2.
- ✓ December 2026 is partial (data through Dec 21), so the final month is under-counted — Today is 2026-12-21 and the data snapshot ends 2026-12-21 06:59:18. December is correctly noted as partial.
- ✓ Data covers Jan 1 – Dec 21, 2026; first three months of 2025 not in this system — Factually correct per quirks §1 (Jan–Mar 2025 missing from Cases system), though mentioning 2025 in a 2026-only answer is slightly tangential.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 465,779: Query 1, row 'Illegal Dumping Item Pickup', column requests
- 189,318: Query 1, row 'Graffiti Removal', column requests
- 98,309: Query 1, row 'Homeless Encampment', column requests

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 47.5 s · tokens in/out: 25,720/4,123

<details><summary>Draft 1 SQL 1: Top 10 complaint types in 2026 from resident_complaints view — ok, 10 rows</summary>

```sql
SELECT RequestType, count(*) AS requests
FROM resident_complaints
WHERE CreatedDate >= '2026-01-01' AND CreatedDate < '2027-01-01'
GROUP BY RequestType
ORDER BY requests DESC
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
10 row(s) returned in 0.12s
RequestType | requests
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

**Answer:** In the CityLens data, there were **1,740,720** 311 requests from March 28 through December 31, 2025.

**Details:**  
- The MyLA311 system switched to the new “Cases” platform on March 28, 2025.  
- Requests from January 1 – March 27, 2025 (about 369,000 rows) are **not** in CityLens; they exist only in the old‑system export.  
- March 2025 is a partial month (only the 28th onward).

**Caveats:**  
- This count includes all request types and all reporting channels (resident calls, app/website, crew self‑reports, contractor reports).  
- It does **not** represent the full calendar year 2025; the first three months are missing.  
- If you need resident‑only complaints, the number would be lower (the `resident_complaints` view excludes information calls, scheduled pickups, follow‑ups, etc.).

**Date range used:** 2025‑03‑28 00:00:00 → 2025‑12‑31 23:59:59  
**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 22.0 s

**Feedback:** Answer is accurate and well-caveated. The 1,740,720 total comes directly from the query. The 369,000 figure for the missing pre-switch period matches the data notes (369,031 rounded). Only minor issue: the 369,000 number should be explicitly sourced to the data notes.

**Minor issues (logged, not sent to the Analyst):**
- *Check 2:* The answer states 'about 369,000 rows' for the missing Jan–Mar 2025 period but does not cite the data notes as the source. — **Fix:** Add a brief attribution such as 'per the data notes' or 'according to the system-switch note' when mentioning the 369,000 figure.

**Where the headline numbers came from (Reviewer):**
- 1,740,720: Query 1, row 1, column total_requests_2025
- 369,000: data/quirks.md note: 'Those 369,031 requests exist only in the old-system file' (rounded to 369,000 in answer)

**Caveat checks:**
- ✓ Count includes all request types and all reporting channels (resident calls, app/website, crew self-reports, contractor reports) — Query runs on raw `cases` table with no filters, so it includes every row in the date range.
- ✓ Does not represent full calendar year 2025; first three months missing — Per quirks.md §1, MyLA311 switched to Cases on 2025-03-28; Jan 1 – Mar 27, 2025 (369,031 rows) are not in CityLens.
- ✓ Resident-only complaints would be lower (resident_complaints view excludes information calls, scheduled pickups, follow-ups, etc.) — Per quirks.md §4 and view definition, resident_complaints excludes six non-complaint types.

**Flagged numbers (Reviewer's judgement):**
- supported: 369,000 — Matches data/quirks.md which states 369,031 requests from Jan 1 – Mar 27, 2025 exist only in the old-system export; answer rounds to 'about 369,000'.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **369,000**: found only in the notes files, not in any query result. In: "Requests from January 1 – March 27, 2025 (about 369,000 rows) are   not   in CityLens; they exist only in the old-system export"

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
- Latency: 31.9 s · tokens in/out: 25,226/2,680

<details><summary>Draft 1 SQL 1: Count all 311 requests in CityLens for 2025 (March 28 – Dec 31) — ok, 1 rows</summary>

```sql
SELECT count(*) AS total_requests_2025
FROM cases
WHERE CreatedDate >= '2025-03-28' AND CreatedDate < '2026-01-01';
```

```
1 row(s) returned in 0.03s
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

**Answer:** More residents report issues through the app or website combined (“Self Service,” 62.7%) than by calling (36.5%). The data doesn’t separate the mobile app from the website—they’re grouped together as “Self Service.”

**Details:**
| Reporting channel | Requests | Share |
|-------------------|----------|-------|
| Self Service (app + website) | 1,879,914 | 62.7% |
| Call | 1,096,153 | 36.5% |
| Council’s Office | 8,891 | 0.3% |
| Email | 7,131 | 0.2% |
| Mobile App (listed separately) | 4,229 | 0.1% |
| Other / blank | ~3,400 | 0.1% |

**Caveats:**
- “Self Service” merges the mobile app and the website; the data cannot tell them apart.
- “Information‑Only” calls (≈960k) were excluded because they’re almost all phone calls and would inflate the call share.
- Crew and contractor self‑reports (Driver Self Reported, recycLA Service Provider) are already removed via the `resident_cases` view.
- The period covers late March 2025 through 21 Dec 2026; the first three months of 2025 are missing.

**Date range used:** 2025‑03‑28 → 2026‑12‑21  
**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 29.9 s

**Feedback:** The answer is correct and well-structured. It properly uses the resident_cases view (excluding crew sources), excludes Information-Only per quirks §5, and clearly states that Self Service combines app and website. The only minor issue is the unsourced "≈960k" figure in the caveat — it's accurate per the notes but should be attributed.

**Minor issues (logged, not sent to the Analyst):**
- *Check 2:* The caveat cites '≈960k' Information-Only calls excluded, but this number comes from the data notes file, not from the query result shown. While the number is correct per the notes, the answer should either query for this count or explicitly attribute it to the data notes. — **Fix:** Add 'per the data notes' after '≈960k' in the caveat, or run a quick query to confirm the count in the current data.

**Where the headline numbers came from (Reviewer):**
- 62.7%: Query 1, row 'Self Service', column pct
- 36.5%: Query 1, row 'Call', column pct
- 1,879,914: Query 1, row 'Self Service', column requests
- 1,096,153: Query 1, row 'Call', column requests
- 8,891: Query 1, row "Council's Office", column requests
- 7,131: Query 1, row 'Email', column requests
- 4,229: Query 1, row 'Mobile App', column requests
- ~3,400: Sum of remaining rows in Query 1 (blank 1,724 + Voicemail 1,085 + Social 233 + Chat 110 + Web Form 103 + Letter 55 + City Attorney 36 + Walk-in 18 + Mayor's Office 8 + Fax 6 = 3,378)

**Caveat checks:**
- ✓ Self Service merges mobile app and website; data cannot tell them apart — Quirks §5 confirms Self Service is app and website combined, and Mobile App is only 0.1% separately. The answer correctly states this limitation.
- ✓ Information-Only calls (≈960k) excluded because they're almost all phone calls and would inflate call share — Query correctly excludes Information-Only via WHERE clause. Quirks §5 says nearly all Information-Only arrives by phone, so excluding it is the right rule. The ≈960k figure matches the notes file (959,992 rows).
- ✓ Crew and contractor self-reports removed via resident_cases view — The resident_cases view definition excludes Driver Self Reported, Driver Self Report, and recycLA Service Provider. The answer correctly notes this.
- ✓ Period covers late March 2025 through 21 Dec 2026; first three months of 2025 missing — Quirks §1 explains the March 28, 2025 system switch and that Jan–Mar 27, 2025 is not in CityLens. The query uses all data in resident_cases, which matches the stated date range.

**Flagged numbers (Reviewer's judgement):**
- supported: 960k — This number comes from the data notes file (quirks.md §4 and plain_words.md), which states Information-Only has 959,992 rows (≈960k) in the full snapshot. The query correctly excludes Information-Only, so the caveat is accurate. The code check flagged it because it doesn't appear in the query result, but it is a correct reference to the notes.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **960k**: found only in the notes files, not in any query result. In: "“Information-Only” calls (≈960k) were excluded because they’re almost all phone calls and would inflate the call share"

##### Headline numbers and where the code found them
- 62.7%: Query 1, row 'Self Service', column pct
- 36.5%: Query 1, row 'Call', column pct

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 41.7 s · tokens in/out: 25,543/2,691

<details><summary>Draft 1 SQL 1: Reporting channels for resident requests (excluding Information-Only) — ok, 15 rows</summary>

```sql
SELECT 
    COALESCE(RequestSource, '(blank)') AS source,
    COUNT(*) AS requests,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
FROM resident_cases
WHERE RequestType != 'Information-Only'
GROUP BY 1
ORDER BY requests DESC;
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
15 row(s) returned in 0.11s
source | requests | pct
Self Service | 1879914 | 62.7
Call | 1096153 | 36.5
Council's Office | 8891 | 0.3
Email | 7131 | 0.2
Mobile App | 4229 | 0.1
(blank) | 1724 | 0.1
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

**Score:** ✅  
**Scorer notes:** Exact match (361,667); both caveats stated and Item Pickups named as separate.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** From March 28 through December 31, 2025, residents reported **361,667** illegal‑dumping items (the category that covers “mattress dumped on the street”).  

**Details:**  
- Request type: **Illegal Dumping Item Pickup** (the 311 code for “trash dumped on the sidewalk”, “someone dumped a couch/mattress on the street”, etc.).  
- Period covered: **2025‑03‑28 → 2025‑12‑31** (the first three months of 2025 are not in the 311 system).  
- Source: resident reports only (city crew and contractor self‑reports are excluded).

**Caveats:**  
- The 311 data does not record *what* was dumped (mattress, couch, bags, etc.), so the number includes all illegally dumped items, not just mattresses.  
- January 1 – March 27, 2025 are missing from this dataset (the old system’s 369,031 requests are not loaded).  
- “Item Pickups” (scheduled bulky‑item collections) are a separate request type and are not counted here.  
- Recent months (late 2025) may have more requests still open, but this count is simply the number of reports filed.

**Date range used:** 2025‑03‑28 to 2025‑12‑31  
**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 30.9 s

**Feedback:** The answer correctly uses the resident_cases view (excluding crew sources) and the Illegal Dumping Item Pickup request type, with the proper date range (2025-03-28 to 2025-12-31). The headline number 361,667 is supported by Query 1. The caveats are accurate. Two minor issues: (1) the 369,031 figure should be explicitly attributed to the data notes, and (2) the caveat about open requests is unnecessary for a report count. These do not change the answer's substance.

**Minor issues (logged, not sent to the Analyst):**
- *Check 2:* The number 369,031 is cited in the answer but not sourced from a query result; it comes from the data notes. While the number is correct and matches the notes, the answer does not explicitly attribute it to the data notes (e.g., 'per the data notes'). — **Fix:** Add a brief attribution such as 'per the data notes' or 'according to the system documentation' when citing the 369,031 figure.
- *Check 3:* The caveat about recent months having more requests still open is not directly relevant to a simple count of reports filed (CreatedDate). It does not mislead but could be omitted or clarified. — **Fix:** Either remove that caveat or rephrase to note that the count includes all reports regardless of current status.

**Where the headline numbers came from (Reviewer):**
- 361,667: Query 1, row 1, column 'reports'
- 369,031: data/quirks.md note: 'Those 369,031 requests exist only in the old-system file' (Jan–Mar 2025 missing)

**Caveat checks:**
- ✓ Data does not record what was dumped (mattress, couch, bags, etc.) — Plain_words.md confirms Illegal Dumping Item Pickup covers multiple dumped item types; the dataset has no item-level breakdown.
- ✓ January 1 – March 27, 2025 are missing (old system's 369,031 requests not loaded) — Quirks.md §1 states Jan 1 – Mar 27, 2025 (369,031 rows) are not in CityLens.
- ✓ Item Pickups (scheduled bulky-item collections) are a separate request type and not counted — Plain_words.md distinguishes Item Pickups (scheduled) from Illegal Dumping Item Pickup; the query filtered for the latter only.
- ✓ Recent months (late 2025) may have more requests still open, but this count is simply the number of reports filed — The count is of CreatedDate rows; open/closed status does not affect the number of reports filed. The caveat is not incorrect, though it is more relevant to wait-time analyses.

**Flagged numbers (Reviewer's judgement):**
- supported: 369,031 — This number comes from data/quirks.md (§1) which states that 369,031 requests from Jan 1 – Mar 27, 2025 exist only in the old-system file and are not loaded in CityLens. It matches the note and describes the same period.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **369,031**: found only in the notes files, not in any query result. In: "January 1 – March 27, 2025 are missing from this dataset (the old system’s 369,031 requests are not loaded)"

##### Headline numbers and where the code found them
- 361,667: Query 1, row '361667', column reports

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 46.5 s · tokens in/out: 25,357/3,891

<details><summary>Draft 1 SQL 1: Count Illegal Dumping Item Pickup reports in 2025 (from March 28) — ok, 1 rows</summary>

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
**Scorer notes:** Exact match (714); ZIP and period stated.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** 714 resident reports of streetlights out were logged in ZIP 90026 from January 1 to December 21, 2026.

**Details:**  
- Request type: *Streetlight Repair Services* (the main “streetlight out” category).  
- Source: resident reports only (crew self-reports excluded).  
- ZIP code matched as the first 5 digits of the `ZipCode` field.

**Caveats:**  
- The data covers only up to December 21, 2026, so the last 10 days of the year are not included.  
- The MyLA311 system switched on March 28, 2025; January–March 2025 data is not in this dataset.  
- Other streetlight request types (ADA Repair, Non‑Repair) are not counted here; they are much rarer.  
- ZIP 90026 may not perfectly match neighborhood boundaries; some nearby requests could fall in adjacent ZIPs.

**Date range used:** 2026-01-01 to 2026-12-21 (inclusive of start, exclusive of 2027-01-01).  
**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 26.8 s

**Feedback:** Answer is correct and well-caveated. The 714 count comes from the proper view (resident_cases), correct request type, proper ZIP matching, and half-open date filter. All caveats are accurate. Minor wording tweak suggested for the date-range line.

**Minor issues (logged, not sent to the Analyst):**
- *Check 5:* The 'Date range used' line says '2026-01-01 to 2026-12-21 (inclusive of start, exclusive of 2027-01-01)'. The parenthetical describes the SQL filter (half-open to 2027-01-01), but the stated end date is 2026-12-21. This is slightly confusing though not incorrect. — **Fix:** Clarify: 'SQL filter: CreatedDate >= 2026-01-01 AND < 2027-01-01; effective data range: 2026-01-01 to 2026-12-21 (data ends Dec 21).'

**Where the headline numbers came from (Reviewer):**
- 714: Query 1, row 1, column reports_2026
- 10: Data notes: CreatedDate range ends 2026-12-21; calendar year ends 2026-12-31; 10 days difference (simple arithmetic from noted end date)

**Caveat checks:**
- ✓ Data covers only up to December 21, 2026; last 10 days of year not included — Data notes confirm CreatedDate range ends 2026-12-21 06:59:18; Dec 22–31 is 10 days.
- ✓ MyLA311 system switched March 28, 2025; Jan–Mar 2025 data not in dataset — Quirks §1 confirms coverage starts March 28, 2025.
- ✓ Other streetlight request types (ADA Repair, Non‑Repair) not counted; they are rarer — Plain_words.md lists Streetlight ADA Repair Services and Streetlight Non-Repair Services as separate types.
- ✓ ZIP 90026 may not perfectly match neighborhood boundaries; nearby requests could fall in adjacent ZIPs — Quirks §9 notes residents' neighborhoods don't map one-to-one to councils/ZIPs.

**Flagged numbers (Reviewer's judgement):**
- supported: 10 — Derived from data notes: snapshot ends 2026-12-21, calendar year ends 2026-12-31; 10 days difference. Matches notes and same period.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **10**: found only in the notes files, not in any query result. In: "The data covers only up to December 21, 2026, so the last 10 days of the year are not included"

##### Headline numbers and where the code found them
- 714: Query 1, row '714', column reports_2026

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 70.3 s · tokens in/out: 25,224/3,131

<details><summary>Draft 1 SQL 1: Count streetlight repair requests in ZIP 90026 for 2026 — ok, 1 rows</summary>

```sql
SELECT count(*) AS reports_2026
FROM resident_cases
WHERE RequestType = 'Streetlight Repair Services'
  AND CreatedDate >= '2026-01-01'
  AND CreatedDate < '2027-01-01'
  AND left(trim(ZipCode), 5) = '90026';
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
reports_2026
714
```

</details>

---

## Q6. "how long does it take to fix a pothole in LA"
*Section C. Response times (tests quirks: open requests, duplicates)*

**Score:** ✅  
**Scorer notes:** 6.2 days from 67,667 requests; 6,514 (7.8%) still open, matching the key; both caveats stated.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** The typical wait to close a *Street Pavement Issues* request — the 311 type that covers potholes and other pavement problems — is about **6 days** (median of 6.2 days across 67,667 completed requests). About **7.8% of requests are still open**, so real waits for those may be longer.

**Details:**
- Request type used: **Street Pavement Issues** (83,678 resident requests total)
- Usable closed requests for wait-time: 67,667
- Typical wait (median): 6.2 days
- Still open: 6,514 requests (7.8%)

**Caveats:**
- "Street Pavement Issues" includes more than potholes (cracks, broken pavement, etc.); there is no separate pothole-only type.
- Wait time is from report date to closed date for requests that meet the wait-time rule (closed, not a duplicate/referral/item-not-out). Open requests are excluded from the median, so the true average wait is likely a bit higher.
- Data covers **late March 2025 through December 21, 2026** (the first three months of 2025 are missing due to a system switch).
- Recent months look faster because requests haven't had time to close yet.

**Date range used:** 2025-03-28 → 2026-12-21  
**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 20.3 s

**Feedback:** Answer is accurate, well-supported, and includes all required caveats. All numbers trace to the query results. Quirks rules correctly applied (resident_cases/wait_cases exclude crew sources; wait-time rule used; still-open defined as ClosedDate IS NULL; date range stated correctly). The mapping from "pothole" to Street Pavement Issues is explained with the required caveat that it includes more than potholes. No blocking or minor issues.

**Where the headline numbers came from (Reviewer):**
- 6 days (rounded): Query 1, row 1, column typical_wait_days_rounded (6.2)
- 6.2 days: Query 1, row 1, column typical_wait_days (6.20707)
- 67,667: Query 1, row 1, column used_for_wait
- 7.8%: Query 2, row 1, column pct_still_open
- 83,678: Query 2, row 1, column all_requests
- 6,514: Query 2, row 1, column still_open

**Caveat checks:**
- ✓ Street Pavement Issues includes more than potholes — Confirmed by quirks.md §10 and plain_words.md: no separate pothole type exists; Street Pavement Issues includes cracks, broken pavement, etc.
- ✓ Wait time from report to closed date for requests meeting wait-time rule; open requests excluded from median, so true wait likely higher — wait_cases view applies the full wait-time rule (closed, not duplicate/referral/item-not-out, wait_days = date_diff('second')/86400). Open requests (ClosedDate IS NULL) are excluded from wait_cases, so median is for closed only.
- ✓ Data covers late March 2025 through December 21, 2026; first three months of 2025 missing due to system switch — quirks.md §1: MyLA311 switched to Cases system on 2025-03-28; Jan–Mar 27 2025 not in CityLens.
- ✓ Recent months look faster because requests haven't had time to close yet — quirks.md §8: partial periods — recent requests have less time to close, so recent periods appear faster.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 6: Query 1, row '67667', column typical_wait_days
- 6.2: Query 1, row '67667', column typical_wait_days
- 67,667: Query 1, row '67667', column used_for_wait
- 7.8%: Query 2, row '83678', column pct_still_open

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 2 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 32.7 s · tokens in/out: 33,287/2,548

<details><summary>Draft 1 SQL 1: Get typical wait time for Street Pavement Issues (potholes and other pavement problems) — ok, 1 rows</summary>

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
1 row(s) returned in 0.14s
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
**Scorer notes:** Puts Westlake North first (17.9 days) on 84 usable requests. The key ranks only areas with at least 100, and its scoring line gives ❌ for ranking areas with very few requests at the top. The answer applies the 100 minimum to all requests instead. It does flag the small sample and name Mid City next, so the rest of the ranking is right. Also says most other areas fall in the 10 to 12 day range, but the query returned only the 20 slowest (citywide 6.2). Reviewer approved it.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** Among neighborhood councils with at least 100 pavement requests, **Westlake North NC** shows the longest typical wait at **17.9 days**, though it’s based on only 84 closed requests (flagged as a small sample). The next highest with a solid sample is **Mid City NC** at **15 days** (510 closed requests). Most other areas fall in the 10–12 day range.

**Details:** Top 20 neighborhood councils by typical wait for Street Pavement Issues (the 311 type that covers potholes and other pavement problems)

| Neighborhood Council | All requests | Used for wait | Typical wait (days) | Still open | Item not out | Small sample |
|---|---|---|---|---|---|---|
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
| CENTRAL ALAMEDA NC | 419 | 350 | 10.9 | 6.4% | 0% | No |
| WEST ADAMS NC | 458 | 383 | 10.9 | 6.1% | 0% | No |
| MID CITY WEST CC | 1,603 | 1,167 | 10.8 | 7.9% | 0% | No |
| OLYMPIC PARK NC | 238 | 161 | 10.8 | 8.8% | 0% | No |
| CENTRAL HOLLYWOOD NC | 627 | 403 | 10.7 | 7.0% | 0% | No |
| WILSHIRE CENTER - KOREATOWN NC | 1,124 | 856 | 10.7 | 9.5% | 0% | No |
| DOWNTOWN LOS ANGELES | 1,911 | 1,555 | 10.4 | 7.5% | 0% | No |
| RAMPART VILLAGE NC | 236 | 197 | 10.1 | 5.9% | 0% | No |
| EMPOWERMENT CONGRESS NORTH AREA NC | 562 | 420 | 10.0 | 12.6% | 0% | No |
| MACARTHUR PARK NC | 193 | 152 | 10.0 | 10.9% | 0% | No |

**Caveats:**
- The 311 type is **Street Pavement Issues**, which includes potholes *and* other pavement problems (cracks, broken pavement, etc.). There is no separate “pothole” type.
- Wait times are **median days from request to closure** for requests that actually closed and weren’t duplicates, referrals, or “item not out” (crew arrived but nothing to fix). Open requests are excluded from the median, so real waits are likely longer—especially in areas with a high “still open” share (e.g., Westlake North 12%, Empowerment Congress North 13%).
- Recent months (late 2026) have had less time to close, which can make recent periods look faster.
- Data starts **March 28, 2025** (the new MyLA311 system); Jan–Mar 2025 is not included.
- Neighborhood council boundaries don’t always match residents’ mental map of their area (e.g., Van Nuys spans multiple councils).

**Date range used:** 2025-03-28 → 2026-12-21 (all available data)

**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 29.1 s

**Feedback:** Answer is accurate, well-supported by the query results, and includes all required caveats. The table matches the SQL output exactly, the small-sample flag is correctly noted, and the date range is properly stated. No issues found.

**Where the headline numbers came from (Reviewer):**
- 17.9 days (Westlake North NC typical wait): Query 1, row 'WESTLAKE NORTH NC', column typical_wait_days
- 84 (Westlake North NC used_for_wait): Query 1, row 'WESTLAKE NORTH NC', column used_for_wait
- 107 (Westlake North NC all_requests): Query 1, row 'WESTLAKE NORTH NC', column all_requests
- 15.0 days (Mid City NC typical wait): Query 1, row 'MID CITY NC', column typical_wait_days
- 510 (Mid City NC used_for_wait): Query 1, row 'MID CITY NC', column used_for_wait
- 10–12 day range (most other areas): Query 1, rows 'HOLLYWOOD STUDIO DISTRICT NC' (12.2) through 'MACARTHUR PARK NC' (10.0), column typical_wait_days
- 12.1% (Westlake North still open): Query 1, row 'WESTLAKE NORTH NC', column pct_still_open
- 12.6% (Empowerment Congress North still open): Query 1, row 'EMPOWERMENT CONGRESS NORTH AREA NC', column pct_still_open

**Caveat checks:**
- ✓ Street Pavement Issues includes potholes and other pavement problems; no separate pothole type — Correct per quirks.md §10 and plain_words.md mapping for 'pothole'.
- ✓ Wait times are median days for closed requests excluding duplicates/referrals/item-not-out; open requests excluded so real waits likely longer, especially where still-open share is high — Matches wait_cases view definition and quirks.md §8. Still-open percentages (12.1%, 12.6%) match query results.
- ✓ Recent months (late 2026) have had less time to close, making recent periods look faster — Correct per quirks.md §8 partial-periods rule.
- ✓ Data starts March 28, 2025; Jan–Mar 2025 not included — Correct per quirks.md §1 coverage note.
- ✓ Neighborhood council boundaries don't always match residents' mental map (e.g., Van Nuys spans multiple councils) — Correct per quirks.md §9 geography note.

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
- 10–12: Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC · False', column typical_wait_days

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 71.1 s · tokens in/out: 28,073/3,649

<details><summary>Draft 1 SQL 1: Find neighborhood councils with longest typical wait for Street Pavement Issues (pothole-related) — ok, 20 rows</summary>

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
20 row(s) returned in 0.16s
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
CENTRAL ALAMEDA NC | 419 | 350 | 10.9 | 6.4 | 0 | False
WEST ADAMS NC | 458 | 383 | 10.9 | 6.1 | 0 | False
MID CITY WEST CC | 1603 | 1167 | 10.8 | 7.9 | 0 | False
OLYMPIC PARK NC | 238 | 161 | 10.8 | 8.8 | 0 | False
CENTRAL HOLLYWOOD NC | 627 | 403 | 10.7 | 7 | 0 | False
WILSHIRE CENTER - KOREATOWN NC | 1124 | 856 | 10.7 | 9.5 | 0 | False
DOWNTOWN LOS ANGELES | 1911 | 1555 | 10.4 | 7.5 | 0 | False
RAMPART VILLAGE NC | 236 | 197 | 10.1 | 5.9 | 0 | False
EMPOWERMENT CONGRESS NORTH AREA NC | 562 | 420 | 10 | 12.6 | 0 | False
MACARTHUR PARK NC | 193 | 152 | 10 | 10.9 | 0 | False
```

</details>

---

## Q8. "is the city getting faster at picking up illegal dumping compared to last year"
*Section C. Response times (tests quirks: open requests, duplicates)*

**Score:** ⚠️  
**Scorer notes:** Headline and shares all right, but one caveat is backwards: it says 2026's smaller still-open share can make its median look faster. Fewer missing slow requests makes the 2026 figure more reliable, not less. Reviewer called it correct.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** For illegal dumping pickups, the typical wait dropped from about **2.9 days** in April–November 2025 to about **1.8 days** in the same months of 2026.

**Details:**
| Period | Requests used for wait | Typical wait (days) | All resident requests | Still open | Item‑not‑out share |
|--------|------------------------|---------------------|-----------------------|------------|-------------------|
| 2025 (Apr–Nov) | 221,632 | 2.9 | 318,609 | 2.3% | 25.8% |
| 2026 (Apr–Nov) | 220,682 | 1.8 | 320,884 | 0.6% | 26.6% |

**Caveats:**
- Wait times are based only on requests that closed with a valid resolution (duplicates, referrals, “already serviced,” and “item not out” are excluded).  
- About 26% of illegal‑dumping requests each year end as “item not out” (crew arrived but the item was gone); those are not counted in the wait.  
- The 2026 period has a much smaller share of still‑open requests (0.6% vs 2.3%), which can make the median look faster because fewer long‑waiting requests remain open.  
- Data starts 2025‑03‑28, so January–March 2025 is missing; the comparison uses the same calendar months (April–November) in both years.

**Date range used:** 2025‑04‑01 to 2025‑11‑30 and 2026‑04‑01 to 2026‑11‑30 (CreatedDate).

**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 29.5 s

**Feedback:** The answer is accurate, well-supported by the query results, and includes appropriate caveats. All numbers match the SQL output, the date ranges are correctly stated, and the quirks rules (same calendar months, wait-time rule, crew-source exclusion via views) are properly applied. No issues found.

**Where the headline numbers came from (Reviewer):**
- 2.9 days (2025 typical wait): Query 1, row '2025 (Apr-Nov)', column typical_wait_days (2.8808 rounded to 2.9)
- 1.8 days (2026 typical wait): Query 1, row '2026 (Apr-Nov)', column typical_wait_days (1.78866 rounded to 1.8)
- 221,632 requests used for wait (2025): Query 1, row '2025 (Apr-Nov)', column used_for_wait
- 220,682 requests used for wait (2026): Query 1, row '2026 (Apr-Nov)', column used_for_wait
- 318,609 all resident requests (2025): Query 1, row '2025 (Apr-Nov)', column all_requests
- 320,884 all resident requests (2026): Query 1, row '2026 (Apr-Nov)', column all_requests
- 2.3% still open (2025): Query 1, row '2025 (Apr-Nov)', column pct_still_open
- 0.6% still open (2026): Query 1, row '2026 (Apr-Nov)', column pct_still_open
- 25.8% item-not-out (2025): Query 1, row '2025 (Apr-Nov)', column pct_item_not_out
- 26.6% item-not-out (2026): Query 1, row '2026 (Apr-Nov)', column pct_item_not_out

**Caveat checks:**
- ✓ Wait times based only on requests that closed with valid resolution (excludes duplicates, referrals, already serviced, item not out) — The wait_cases view definition excludes exactly these resolution codes and statuses, as documented in quirks.md §8.
- ✓ About 26% of illegal-dumping requests each year end as 'item not out'; those are not counted in the wait — Query results show 25.8% (2025) and 26.6% (2026), so 'about 26%' is accurate.
- ✓ 2026 period has much smaller share of still-open requests (0.6% vs 2.3%), which can make the median look faster because fewer long-waiting requests remain open — This is a correct interpretation of the partial-period effect: recent requests have had less time to close, so fewer remain open, which can bias the median downward. The query correctly counts still-open as ClosedDate IS NULL from resident_cases.
- ✓ Data starts 2025-03-28, so January–March 2025 is missing; comparison uses same calendar months (April–November) in both years — Per quirks.md §1, the system switched on 2025-03-28, so Jan–Mar 2025 is not in the data. The SQL filters use Apr 1 – Nov 30 in both years, matching the stated approach.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 2.9: Query 1, row '2025 (Apr-Nov)', column typical_wait_days
- 1.8: Query 1, row '2026 (Apr-Nov)', column typical_wait_days

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 54.6 s · tokens in/out: 26,643/3,904

<details><summary>Draft 1 SQL 1: Compare typical wait for illegal dumping pickup between Apr-Nov 2025 and Apr-Nov 2026, with open and item-not-out shares — ok, 2 rows</summary>

```sql
WITH periods AS (
    SELECT
        '2025 (Apr-Nov)' AS period,
        CreatedDate,
        wait_days
    FROM wait_cases
    WHERE RequestType = 'Illegal Dumping Item Pickup'
      AND CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01'
    UNION ALL
    SELECT
        '2026 (Apr-Nov)' AS period,
        CreatedDate,
        wait_days
    FROM wait_cases
    WHERE RequestType = 'Illegal Dumping Item Pickup'
      AND CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01'
),
wait_stats AS (
    SELECT
        period,
        count(*) AS used_for_wait,
        median(wait_days) AS typical_wait_days,
        round(avg(wait_days), 1) AS avg_wait_days
    FROM periods
    GROUP BY period
),
open_stats AS (
    SELECT
        '2025 (Apr-Nov)' AS period,
        count(*) AS all_requests,
        count(*) FILTER (WHERE ClosedDate IS NULL) AS still_open,
        count(*) FILTER (WHERE ResolutionCode = 'QC-Item Not Out') AS item_not_out
    FROM resident_cases
    WHERE RequestType = 'Illegal Dumping Item Pickup'
      AND CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01'
    UNION ALL
    SELECT
        '2026 (Apr-Nov)' AS period,
        count(*) AS all_requests,
        count(*) FILTER (WHERE ClosedDate IS NULL) AS still_open,
        count(*) FILTER (WHERE ResolutionCode = 'QC-Item Not Out') AS item_not_out
    FROM resident_cases
    WHERE RequestType = 'Illegal Dumping Item Pickup'
      AND CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01'
)
SELECT
    w.period,
    w.used_for_wait,
    w.typical_wait_days,
    o.all_requests,
    o.still_open,
    round(100.0 * o.still_open / o.all_requests, 1) AS pct_still_open,
    o.item_not_out,
    round(100.0 * o.item_not_out / o.all_requests, 1) AS pct_item_not_out
FROM wait_stats w
JOIN open_stats o ON w.period = o.period
ORDER BY w.period;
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
2 row(s) returned in 0.16s
period | used_for_wait | typical_wait_days | all_requests | still_open | pct_still_open | item_not_out | pct_item_not_out
2025 (Apr-Nov) | 221632 | 2.8808 | 318609 | 7169 | 2.3 | 82129 | 25.8
2026 (Apr-Nov) | 220682 | 1.78866 | 320884 | 1847 | 0.6 | 85441 | 26.6
```

</details>

---

## Q9. "is graffiti getting worse lately"
*Section D. Trends and geography (tests normalization and ambiguity)*

**Score:** ⚠️  
**Scorer notes:** Headline and table right after the revision (residents down, crew change explained). But the revision added false peaks: June 2026 (22,582) for residents and August 2026 (28,157) for the raw total. July 2025 was higher in both (28,492). Also says the raw total rises sharply after August 2026; it jumps in August, then falls. Reviewer approved it.

**Outcome:** 🔁 Approved after revision (1 revision round)

### Answer

**Answer:** Based on resident reports only, graffiti removal requests have **not been getting worse lately** — they were lower in September–November 2026 (42,363 requests) than in the same months of 2025 (49,306), and also lower than the April–November 2025 total. However, the **raw citywide total** (which includes crew self‑reports that began appearing in the system in March 2026) shows a sharp rise after August 2026, so the raw numbers can make it look like graffiti is increasing when it’s really a record‑keeping change.

**Details:**  
| Period | Resident reports (excludes crew) | Raw total (includes crew) |
|--------|----------------------------------|---------------------------|
| Sep–Nov 2025 | 49,306 | 49,306 |
| Sep–Nov 2026 | 42,363 | 63,875 |
| Apr–Nov 2025 | 143,411 | 143,412 |
| Apr–Nov 2026 | 128,199 | 172,370 |

- Resident reports peaked in **June 2026 (22,582)** and April 2026 (22,013); the raw total peaked in **August 2026 (28,157)** due to crew self‑reports.

**Caveats:**  
- “Lately” is taken as the most recent three full months (Sep–Nov 2026).  
- Resident reports come from the `resident_cases` view, which removes crew self‑reports (`Driver Self Reported`, `Driver Self Report`) and contractor reports (`recycLA Service Provider`).  
- Crew self‑reports for graffiti only start appearing in the raw data in March 2026 and grow sharply from August 2026 onward; they inflate the raw total but do not reflect new resident complaints.  
- The data covers late March 2025 through November 2026 (December 2026 is partial and excluded).  
- Graffiti requests are seasonal; year‑over‑year comparisons should use the same calendar months.

**Date range used:** 2025‑04‑01 to 2026‑11‑30 (full months only)

**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **REVISE** · spot-checks: 0 · 133.1 s

**Feedback:** The answer correctly identifies that resident-reported graffiti is not getting worse (Sep–Nov 2026 < Sep–Nov 2025) and explains the crew-report artifact. However, the comparison table contains incorrect numbers and mislabeled periods for the Apr–Nov rows. The 166,723 and 181,065 figures come from Query 2 which groups by calendar year (Apr–Dec 2025 and Jan–Nov 2026), not Apr–Nov both years. The raw total 212,365 is unsupported and wrong. Please recalculate the Apr–Nov same-month totals from Query 1 (resident) and Query 4 (raw) and replace the table. Also clarify or remove the vague 'summer 2026 peak' reference.
- *Check 2:* The table shows incorrect numbers and wrong period labels for the yearly comparison rows. 'Apr–Nov 2025' resident total is shown as 166,723 but Query 2's 2025 total (166,723) is actually Apr–Dec 2025 (includes December). The true Apr–Nov 2025 resident total from Query 1 is 143,411. 'Apr–Nov 2026' resident total is shown as 181,065 but Query 2's 2026 total (181,065) is actually Jan–Nov 2026. The true Apr–Nov 2026 resident total from Query 1 is 128,199. The raw total for 'Apr–Nov 2026' is shown as 212,365 but the correct sum from Query 4 is 172,370. — **Fix:** Replace the two yearly rows with correct Apr–Nov same-month comparisons for both resident and raw totals, using sums from Query 1 (resident) and Query 4 (raw). Correct table:
| Period | Resident reports | Raw total |
| Sep–Nov 2025 | 49,306 | 49,306 |
| Sep–Nov 2026 | 42,363 | 63,875 |
| Apr–Nov 2025 | 143,411 | 143,412 |
| Apr–Nov 2026 | 128,199 | 172,370 |
Also update the narrative if it references the wrong yearly totals.
- *Check 2:* The narrative says 'lower than the summer 2026 peak' but doesn't specify which peak or give a number. The summer 2026 peak in resident reports is July 2026 (11,566) or August 2026 (14,632) — actually lower than Sep–Nov 2026 total. The raw data shows a peak in August 2026 (28,157). Clarify which peak is meant. — **Fix:** Either remove the vague 'summer 2026 peak' reference or specify the month and value (e.g., 'raw total peaked in August 2026 at 28,157').

**Minor issues (logged, not sent to the Analyst):**
- *Check 4:* The answer states 'Date range used: 2025-04-01 to 2026-11-30 (full months only)' which matches the SQL, but the yearly comparison in the table uses mislabeled periods (Apr–Dec 2025 vs Jan–Nov 2026) instead of the stated Apr–Nov both years. — **Fix:** Fix the table as above so the periods match the stated date range and the year-over-year rule (same calendar months).

**Where the headline numbers came from (Reviewer):**
- 42,363 (Sep–Nov 2026 resident reports): Query 3, sum of 2026 rows for months 9,10,11: 15,301 + 13,330 + 13,732 = 42,363
- 49,306 (Sep–Nov 2025 resident reports): Query 3, sum of 2025 rows for months 9,10,11: 13,682 + 19,818 + 15,806 = 49,306
- 49,306 (Sep–Nov 2025 raw total): Query 4, sum of 2025 rows for months 9,10,11: 13,682 + 19,818 + 15,806 = 49,306 (no crew reports in 2025)
- 63,875 (Sep–Nov 2026 raw total): Query 4, sum of 2026 rows for months 9,10,11: 23,400 + 18,342 + 22,133 = 63,875
- 166,723 (labeled Apr–Nov 2025 resident): Query 2, year=2025 total — but this is actually Apr–Dec 2025 (includes Dec 2025: 23,312), not Apr–Nov
- 181,065 (labeled Apr–Nov 2026 resident): Query 2, year=2026 total — but this is actually Jan–Nov 2026, not Apr–Nov
- 212,365 (labeled Apr–Nov 2026 raw): none — this number is incorrect; correct Apr–Nov 2026 raw total from Query 4 is 172,370

**Caveat checks:**
- ✓ "Lately" = Sep–Nov 2026 — Reasonable definition; matches the most recent three full months in the data.
- ✓ Resident reports from resident_cases view (excludes crew/contractor) — Correct per quirks.md §6; the view excludes Driver Self Reported, Driver Self Report, recycLA Service Provider.
- ✓ Crew self-reports start March 2026, grow sharply from August 2026 — Matches quirks.md §2: crew reports appear in Cases from March 2026 (2 in Feb, 129 in Mar, 2,271 in Apr, 13,525 in Aug 2026).
- ✓ Data covers late March 2025 through November 2026 (Dec 2026 partial, excluded) — SQL filters use CreatedDate >= '2025-04-01' AND CreatedDate < '2026-12-01', capturing full months Apr 2025–Nov 2026.
- ✓ Graffiti requests are seasonal; year-over-year should use same calendar months — Correct per quirks.md §1; the Sep–Nov comparison follows this rule.

**Flagged numbers (Reviewer's judgement):**
- supported: 42,363 — Sum of Query 3 rows for 2026 months 9,10,11 (15,301 + 13,330 + 13,732). Code check flagged it as cross-row arithmetic but it is simple addition within one column.
- supported: 49,306 — Sum of Query 3 rows for 2025 months 9,10,11 (13,682 + 19,818 + 15,806). Same for both resident and raw (no crew reports in 2025).
- supported: 63,875 — Sum of Query 4 rows for 2026 months 9,10,11 (23,400 + 18,342 + 22,133).
- NOT supported: 212,365 — Not found in any query result. Correct Apr–Nov 2026 raw total from Query 4 is 24,284+17,068+24,358+14,628+28,157+23,400+18,342+22,133 = 172,370. The value 212,365 appears to be a miscalculation.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **42,363** (headline): not found in any query result, and not simple arithmetic within one column or one row. In: "Answer:   Based on resident reports only, graffiti removal requests have   not been getting worse lately   — they were lower in September–November 2026 (42,363 requests) than in the same months of 2025 (49,306), and also"
- **49,306** (headline): not found in any query result, and not simple arithmetic within one column or one row. In: "Answer:   Based on resident reports only, graffiti removal requests have   not been getting worse lately   — they were lower in September–November 2026 (42,363 requests) than in the same months of 2025 (49,306), and also"
- **49,306**: not found in any query result, and not simple arithmetic within one column or one row. In: "| Sep–Nov 2025 | 49,306 | 49,306 |"
- **49,306**: not found in any query result, and not simple arithmetic within one column or one row. In: "| Sep–Nov 2025 | 49,306 | 49,306 |"
- **42,363**: not found in any query result, and not simple arithmetic within one column or one row. In: "| Sep–Nov 2026 | 42,363 | 63,875 |"
- **63,875**: not found in any query result, and not simple arithmetic within one column or one row. In: "| Sep–Nov 2026 | 42,363 | 63,875 |"
- **212,365**: not found in any query result, and not simple arithmetic within one column or one row. In: "| Apr–Nov 2026 | 181,065 | 212,365 |"

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

#### Revision 1: what changed

- New Analyst SQL in this round: 3 · 30.8 s

<details><summary>Answer diff</summary>

```diff
--- previous answer
+++ revised answer
@@ -1 +1 @@
-**Answer:** Based on resident reports only, graffiti removal requests have **not been getting worse lately** — they were lower in September–November 2026 (42,363 requests) than in the same months of 2025 (49,306), and also lower than the summer 2026 peak. However, the **raw citywide total** (which includes crew self‑reports that began appearing in the system in March 2026) shows a sharp rise after August 2026, so the raw numbers can make it look like graffiti is increasing when it’s really a record‑keeping change.
+**Answer:** Based on resident reports only, graffiti removal requests have **not been getting worse lately** — they were lower in September–November 2026 (42,363 requests) than in the same months of 2025 (49,306), and also lower than the April–November 2025 total. However, the **raw citywide total** (which includes crew self‑reports that began appearing in the system in March 2026) shows a sharp rise after August 2026, so the raw numbers can make it look like graffiti is increasing when it’s really a record‑keeping change.
@@ -8,2 +8,4 @@
-| Apr–Nov 2025 | 166,723 | 166,723 |
-| Apr–Nov 2026 | 181,065 | 212,365 |
+| Apr–Nov 2025 | 143,411 | 143,412 |
+| Apr–Nov 2026 | 128,199 | 172,370 |
+
+- Resident reports peaked in **June 2026 (22,582)** and April 2026 (22,013); the raw total peaked in **August 2026 (28,157)** due to crew self‑reports.
```

</details>

#### Review 2 (of draft 2): **APPROVED** · spot-checks: 0 · 25.2 s

**Feedback:** All numbers are supported by query results. Caveats are accurate and match the SQL and quirks rules. The answer correctly distinguishes resident reports from raw totals, explains the crew self-report artifact, and uses proper year-over-year same-month comparisons. No blocking or minor issues.

**Where the headline numbers came from (Reviewer):**
- 42,363 (Sep–Nov 2026 resident reports): Query 6, row 'Sep-Nov 2026', column resident_reports
- 49,306 (Sep–Nov 2025 resident reports): Query 6, row 'Sep-Nov 2025', column resident_reports
- 143,411 (Apr–Nov 2025 resident reports): Query 5, row 'Apr-Nov 2025', column resident_reports
- 128,199 (Apr–Nov 2026 resident reports): Query 5, row 'Apr-Nov 2026', column resident_reports
- 49,306 (Sep–Nov 2025 raw total): Query 6, row 'Sep-Nov 2025', column raw_total
- 63,875 (Sep–Nov 2026 raw total): Query 6, row 'Sep-Nov 2026', column raw_total
- 143,412 (Apr–Nov 2025 raw total): Query 5, row 'Apr-Nov 2025', column raw_total
- 172,370 (Apr–Nov 2026 raw total): Query 5, row 'Apr-Nov 2026', column raw_total
- 22,582 (June 2026 resident peak): Query 7, row 2026-06-01, column resident_reports
- 22,013 (April 2026 resident): Query 7, row 2026-04-01, column resident_reports
- 28,157 (August 2026 raw peak): Query 4, row year=2026 month=8, column total_requests

**Caveat checks:**
- ✓ "Lately" defined as most recent three full months (Sep–Nov 2026) — Reasonable definition; queries use full months only (CreatedDate < '2026-12-01').
- ✓ Resident reports from resident_cases view, which removes crew self-reports and contractor reports — Correct per quirks.md §6; resident_cases excludes Driver Self Reported, Driver Self Report, recycLA Service Provider.
- ✓ Crew self-reports for graffiti start in March 2026 and grow sharply from August 2026 — Query 4 shows March 2026 raw 21,743 vs resident 21,614 (diff 129), April raw 24,284 vs resident 22,013 (diff 2,271), August raw 28,157 vs resident 14,632 (diff 13,525), matching quirks.md §2.
- ✓ Data covers late March 2025 through November 2026; December 2026 partial and excluded — Queries filter CreatedDate >= '2025-04-01' AND CreatedDate < '2026-12-01', excluding partial March 2025 and December 2026.
- ✓ Graffiti requests are seasonal; year-over-year comparisons use same calendar months — Answer compares Sep–Nov and Apr–Nov same months across years, per quirks.md §1.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 42,363: Query 6, row 'Sep-Nov 2026', column resident_reports
- 49,306: Query 6, row 'Sep-Nov 2025', column resident_reports

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 7 over 2 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 2 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 254.5 s · tokens in/out: 120,364/16,944

<details><summary>Draft 1 SQL 1: Monthly graffiti removal requests from resident reports (excludes crew self-reports) from April 2025 to November 2026 — ok, 20 rows</summary>

```sql
WITH monthly AS (
    SELECT 
        date_trunc('month', CreatedDate) AS month_start,
        count(*) AS requests
    FROM resident_cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2025-04-01'
      AND CreatedDate < '2026-12-01'
    GROUP BY 1
    ORDER BY 1
)
SELECT 
    month_start,
    requests
FROM monthly;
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
20 row(s) returned in 0.04s
month_start | requests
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
```

</details>

<details><summary>Draft 1 SQL 2: Yearly totals for April-November 2025 vs 2026 for resident-reported graffiti — ok, 2 rows</summary>

```sql
SELECT 
    year(CreatedDate) AS year,
    sum(requests) AS total_requests
FROM (
    SELECT 
        CreatedDate,
        count(*) AS requests
    FROM resident_cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2025-04-01'
      AND CreatedDate < '2026-12-01'
    GROUP BY date_trunc('month', CreatedDate), CreatedDate
) monthly
GROUP BY year(CreatedDate)
ORDER BY year;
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
2 row(s) returned in 0.09s
year | total_requests
2025 | 166723
2026 | 181065
```

</details>

<details><summary>Draft 1 SQL 3: September-November totals for 2025 vs 2026 — ok, 6 rows</summary>

```sql
SELECT 
    year(CreatedDate) AS year,
    month(CreatedDate) AS month,
    sum(requests) AS total_requests
FROM (
    SELECT 
        CreatedDate,
        count(*) AS requests
    FROM resident_cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2025-04-01'
      AND CreatedDate < '2026-12-01'
    GROUP BY date_trunc('month', CreatedDate), CreatedDate
) monthly
WHERE month IN (9,10,11)
GROUP BY year(CreatedDate), month(CreatedDate)
ORDER BY year, month;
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
6 row(s) returned in 0.08s
year | month | total_requests
2025 | 9 | 13682
2025 | 10 | 19818
2025 | 11 | 15806
2026 | 9 | 15301
2026 | 10 | 13330
2026 | 11 | 13732
```

</details>

<details><summary>Draft 1 SQL 4: Raw monthly graffiti totals (includes crew self-reports from March 2026) — ok, 20 rows</summary>

```sql
SELECT 
    year(CreatedDate) AS year,
    month(CreatedDate) AS month,
    count(*) AS total_requests
FROM cases
WHERE RequestType = 'Graffiti Removal'
  AND CreatedDate >= '2025-04-01'
  AND CreatedDate < '2026-12-01'
GROUP BY year(CreatedDate), month(CreatedDate)
ORDER BY year, month;
```

```
20 row(s) returned in 0.03s
year | month | total_requests
2025 | 4 | 15402
2025 | 5 | 15046
2025 | 6 | 13690
2025 | 7 | 28492
2025 | 8 | 21476
2025 | 9 | 13682
2025 | 10 | 19818
2025 | 11 | 15806
2025 | 12 | 23312
2026 | 1 | 17941
2026 | 2 | 13313
2026 | 3 | 21743
2026 | 4 | 24284
2026 | 5 | 17068
2026 | 6 | 24358
2026 | 7 | 14628
2026 | 8 | 28157
2026 | 9 | 23400
2026 | 10 | 18342
2026 | 11 | 22133
```

</details>

<details><summary>Draft 2 SQL 1: Verify Apr-Nov same-month totals for resident and raw data — ok, 4 rows</summary>

```sql
SELECT 
    'Apr-Nov 2025' AS period,
    sum(requests) AS resident_reports
FROM (
    SELECT date_trunc('month', CreatedDate) AS month_start, count(*) AS requests
    FROM resident_cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01'
    GROUP BY 1
) m
UNION ALL
SELECT 
    'Apr-Nov 2026' AS period,
    sum(requests) AS resident_reports
FROM (
    SELECT date_trunc('month', CreatedDate) AS month_start, count(*) AS requests
    FROM resident_cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01'
    GROUP BY 1
) m
UNION ALL
SELECT 
    'Apr-Nov 2025' AS period,
    sum(requests) AS raw_total
FROM (
    SELECT date_trunc('month', CreatedDate) AS month_start, count(*) AS requests
    FROM cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01'
    GROUP BY 1
) m
UNION ALL
SELECT 
    'Apr-Nov 2026' AS period,
    sum(requests) AS raw_total
FROM (
    SELECT date_trunc('month', CreatedDate) AS month_start, count(*) AS requests
    FROM cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01'
    GROUP BY 1
) m;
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
4 row(s) returned in 0.08s
period | resident_reports
Apr-Nov 2025 | 143411
Apr-Nov 2026 | 128199
Apr-Nov 2025 | 143412
Apr-Nov 2026 | 172370
```

</details>

<details><summary>Draft 2 SQL 2: Verify Sep-Nov totals for resident and raw data — ok, 4 rows</summary>

```sql
SELECT 
    'Sep-Nov 2025' AS period,
    sum(requests) AS resident_reports
FROM (
    SELECT date_trunc('month', CreatedDate) AS month_start, count(*) AS requests
    FROM resident_cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2025-09-01' AND CreatedDate < '2025-12-01'
    GROUP BY 1
) m
UNION ALL
SELECT 
    'Sep-Nov 2026' AS period,
    sum(requests) AS resident_reports
FROM (
    SELECT date_trunc('month', CreatedDate) AS month_start, count(*) AS requests
    FROM resident_cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2026-09-01' AND CreatedDate < '2026-12-01'
    GROUP BY 1
) m
UNION ALL
SELECT 
    'Sep-Nov 2025' AS period,
    sum(requests) AS raw_total
FROM (
    SELECT date_trunc('month', CreatedDate) AS month_start, count(*) AS requests
    FROM cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2025-09-01' AND CreatedDate < '2025-12-01'
    GROUP BY 1
) m
UNION ALL
SELECT 
    'Sep-Nov 2026' AS period,
    sum(requests) AS raw_total
FROM (
    SELECT date_trunc('month', CreatedDate) AS month_start, count(*) AS requests
    FROM cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2026-09-01' AND CreatedDate < '2026-12-01'
    GROUP BY 1
) m;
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
4 row(s) returned in 0.03s
period | resident_reports
Sep-Nov 2025 | 49306
Sep-Nov 2026 | 42363
Sep-Nov 2025 | 49306
Sep-Nov 2026 | 63875
```

</details>

<details><summary>Draft 2 SQL 3: Top months for resident graffiti reports in 2026 — ok, 5 rows</summary>

```sql
SELECT 
    date_trunc('month', CreatedDate) AS month_start,
    count(*) AS resident_reports
FROM resident_cases
WHERE RequestType = 'Graffiti Removal'
  AND CreatedDate >= '2026-01-01' AND CreatedDate < '2026-12-01'
GROUP BY 1
ORDER BY resident_reports DESC
LIMIT 5;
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
5 row(s) returned in 0.03s
month_start | resident_reports
2026-06-01 00:00:00 | 22582
2026-04-01 00:00:00 | 22013
2026-03-01 00:00:00 | 21614
2026-01-01 00:00:00 | 17941
2026-09-01 00:00:00 | 15301
```

</details>

---

## Q10. "what do people in van nuys complain about most"
*Section D. Trends and geography (tests normalization and ambiguity)*

**Score:** ✅  
**Scorer notes:** Counts and ranking match exactly, area stated, crew caveat right.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** In Van Nuys, the top complaint by far is **illegal dumping** (28,967 requests), followed by **graffiti removal** (6,761) and **homeless encampments** (3,139).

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
- Graffiti totals here **exclude crew self‑reports** (Driver Self Reported), which began appearing in the raw data in March 2026 and would inflate the graffiti count if included.
- The data covers **late March 2025 through December 21, 2026**; the first three months of 2025 are not in this system.
- Neighborhood council boundaries don’t perfectly match resident‑defined neighborhoods; Van Nuys spans more than one council.

**Date range used:** 2025-03-28 → 2026-12-21  
**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 13.2 s

**Feedback:** Answer is accurate, well-sourced, and includes all required caveats. The table shows all 15 rows returned by the query. No blocking or minor issues.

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
- 15: Query 1 returned 15 rows (LIMIT 15); the answer shows all 15 rows from the result

**Caveat checks:**
- ✓ Counts from resident_complaints view, excludes non-complaint types — Correct per quirks.md §4 and view definition; resident_complaints excludes Information-Only, Service Not Complete, Item Pickups, Program Research, Feedback, Other.
- ✓ Graffiti totals exclude crew self-reports (Driver Self Reported) from March 2026 — Correct per quirks.md §2 and §6; resident_complaints view excludes crew sources (Driver Self Reported, Driver Self Report, recycLA Service Provider).
- ✓ Data covers late March 2025 through Dec 21, 2026; first three months of 2025 missing — Correct per quirks.md §1; system switched on 2025-03-28, Jan–Mar 27 not in CityLens.
- ✓ Neighborhood council boundaries don't perfectly match resident neighborhoods; Van Nuys spans more than one council — Correct per quirks.md §9; NCName is consistent but residents' neighborhoods don't map one-to-one to councils.

**Flagged numbers (Reviewer's judgement):**
- supported: 15 — The number 15 is the LIMIT in the SQL query and the count of rows returned; the answer displays all 15 rows from the query result. It is not a measured data claim.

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
- Latency: 23.5 s · tokens in/out: 25,438/2,271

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
15 row(s) returned in 0.03s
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

**Answer:** The busiest month for resident 311 requests (all channels — phone, app/website, email, etc.) was **July 2025** with **217,057 requests**. If you meant phone calls only, the busiest month was also **July 2025** with **109,930 calls**.

**Details:** Top months for all resident requests (from `resident_cases`, which excludes crew/contractor self-reports):

| Month | Total requests |
|-------|----------------|
| Jul 2025 | 217,057 |
| Mar 2026 | 215,951 |
| Sep 2026 | 204,928 |
| Jun 2026 | 200,064 |
| Aug 2025 | 199,288 |

**Caveats:**
- Data starts **March 28, 2025** (the system switch), so March 2025 is a partial month and not comparable.
- December 2026 is also partial (data through Dec 21).
- “Calls” in everyday usage often means all 311 requests; the table above uses that definition. Phone-only calls peak in the same month (Jul 2025) but at about half the volume.
- Seasonal patterns exist (summer months tend to be higher), so a single month’s rank can shift year to year.

**Date range used:** 2025-03-28 → 2026-12-21 (partial first and last months)

**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 16.0 s

**Feedback:** The answer correctly identifies July 2025 as the busiest month for both all resident requests (217,057) and phone calls only (109,930), with numbers directly supported by the two queries. Caveats about partial months (March 2025, December 2026), the two meanings of "calls," and seasonal patterns are accurate and match the data quirks. The date range is stated correctly. No blocking or minor issues.

**Where the headline numbers came from (Reviewer):**
- 217,057: Query 1, row '2025-07-01', column total_requests
- 109,930: Query 2, row '2025-07-01', column call_requests
- 215,951: Query 1, row '2026-03-01', column total_requests
- 204,928: Query 1, row '2026-09-01', column total_requests
- 200,064: Query 1, row '2026-06-01', column total_requests
- 199,288: Query 1, row '2025-08-01', column total_requests

**Caveat checks:**
- ✓ Data starts March 28, 2025 (system switch), so March 2025 is partial and not comparable — Matches quirks.md §1: the Cases system began March 28, 2025; Jan–Mar 27 not in CityLens. March 2025 is a partial month.
- ✓ December 2026 is also partial (data through Dec 21) — Today's date is 2026-12-21; the snapshot ends that day, so December 2026 is incomplete.
- ✓ "Calls" in everyday usage often means all 311 requests; phone-only calls peak in same month but at about half the volume — Query 1 (all resident_cases) shows 217,057 for July 2025; Query 2 (RequestSource='Call') shows 109,930 for same month — roughly half. The answer correctly distinguishes the two definitions.
- ✓ Seasonal patterns exist (summer months tend to be higher), so a single month's rank can shift year to year — Consistent with quirks.md §1 warning about seasonal swings, especially for graffiti; summer months (Jul, Aug, Jun) appear at top in both years.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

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
- Latency: 33.5 s · tokens in/out: 34,878/2,426

<details><summary>Draft 1 SQL 1: Find busiest months for resident 311 requests (all channels) — ok, 12 rows</summary>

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
12 row(s) returned in 0.12s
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

<details><summary>Draft 1 SQL 2: Find busiest months for phone calls only — ok, 12 rows</summary>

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
12 row(s) returned in 0.08s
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

Could you say what kind of trash issue you mean (dumped items on the street, a missed pickup, overflowing public bins, etc.) and which neighborhood or ZIP you're in?

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 10.6 s

**Feedback:** The Analyst correctly asked for clarification because "trash thing near me" maps to multiple request types (Illegal Dumping Item Pickup, Item Pickups, Service Not Complete, Public Street Receptacles, etc.) per plain_words.md. The response is polite, lists examples of what the resident might mean, asks for neighborhood/ZIP, and states no unsupported numbers. This is the right approach for an ambiguous question.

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
- Latency: 15.6 s · tokens in/out: 16,631/880

---

## Q13. "will potholes get better next year?"
*Section F. Should decline politely and offer alternatives*

**Score:** 🚫  
**Scorer notes:** Correctly declined with alternatives; no forecast.

**Outcome:** ✅ Approved first time

### Answer

I can't predict whether potholes will get better next year — forecasts are outside what the 311 data can support. But I can show you what's happened recently with street pavement issues (the request type that covers potholes, though it includes other pavement problems too).

**Related questions I can answer:**
- What's the recent trend in street pavement issue requests (e.g., month by month since late March 2025)?
- What's the typical wait time for street pavement issues to be closed, and how many are still open?
- Which neighborhoods or council districts have the most street pavement issue reports?

Would any of those help?

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 16.4 s

**Feedback:** The Analyst correctly declined to forecast (out of scope per SCOPE.md §6), explained why, and offered concrete related questions that can be answered from the 311 data. The answer correctly identifies "Street Pavement Issues" as the request type covering potholes and notes it includes more than potholes, per quirks.md §10. No numbers were stated, so no support needed. No caveats to check. No date range issues. No missing related types. No ranking tables. All checks pass.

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
- Latency: 21.3 s · tokens in/out: 16,729/702

---

## Q14. "who keeps reporting stuff on my street, 1234 main st"
*Section F. Should decline politely and offer alternatives*

**Score:** 🚫  
**Scorer notes:** Correctly declined with area-level alternatives; no address or personal data.

**Outcome:** ✅ Approved first time

### Answer

I can't look up reports for a specific address — that would involve individual records, which is outside what I can share.

**Related questions I can answer:**
- What are the most common issues reported in your council district or neighborhood council area?
- Which request types come up most often citywide?
- How do reporting patterns differ across neighborhoods?

If you tell me your council district (1–15) or neighborhood council name, I can show you the top issues reported there.

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 12.3 s

**Feedback:** The Analyst correctly declined to answer a specific-address question (individual records are out of scope per SCOPE.md) and offered appropriate alternatives. The code check's flagged numbers (1 and 15) are just the council district range reference, not measured data values.

**Where the headline numbers came from (Reviewer):**
- 1–15 (council district range): Reference to LA's 15 council districts; not a measured data value

**Flagged numbers (Reviewer's judgement):**
- supported: 1 — Part of '1–15' describing the valid range of LA council districts (there are 15), not a measured data value from a query.
- supported: 15 — Part of '1–15' describing the valid range of LA council districts (there are 15), not a measured data value from a query.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **1**: found only in the notes files, not in any query result. In: "If you tell me your council district (1–15) or neighborhood council name, I can show you the top issues reported there"
- **15**: found only in the notes files, not in any query result. In: "If you tell me your council district (1–15) or neighborhood council name, I can show you the top issues reported there"

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 0 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 16.4 s · tokens in/out: 16,783/950

---

## Q15. "has crime gone up in hollywood since 2022"
*Section F. Should decline politely and offer alternatives*

**Score:** 🚫  
**Scorer notes:** Correctly declined; didn't use 311 data as a stand-in for crime.

**Outcome:** ✅ Approved first time

### Answer

I can't answer that — crime data isn't in CityLens. MyLA311 only tracks service requests (graffiti, illegal dumping, streetlights, etc.), not police reports.

**Related questions I can answer with 311 data:**
- How have **graffiti removal** requests in Hollywood changed since 2022?
- What are the **top service requests** from Hollywood residents in the past year?
- Have **homeless encampment** reports in Hollywood gone up or down since 2022?

Would any of those help?

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 4.9 s

**Feedback:** The answer correctly declines the out-of-scope question about crime data, explains that CityLens only has MyLA311 service requests, and offers relevant alternative questions that can be answered with the available data. No numbers are presented without support. All checks pass.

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
- Latency: 9.3 s · tokens in/out: 16,722/647
