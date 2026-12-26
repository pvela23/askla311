# Reviewer v2 + date rule run — 2026-12-22

Analyst (v2 baseline: schema + `data/quirks.md` + `data/plain_words.md` + today's date) checked by a Reviewer v2 (up to 2 spot-check queries per review, up to 2 revision rounds).

**Two things changed since the v1 Reviewer run**, so a score change can't be put down to either alone:
1. The Reviewer: code checks (unsupported numbers by value and scope, omitted related request types, date filter vs stated range, ranked tables that skip rows) feed it, it must name each headline number's source and judge each caveat, and an APPROVED that contradicts its own checks becomes REVISE.
2. The Analyst's notes: `data/quirks.md` §11 now says to filter dates half-open (`>= start AND < next day`), never `<= 'YYYY-MM-DD'`.

**Review outcome:** 15 approved first time · 0 approved after revision · 0 left unresolved (15 of 15 questions run)

| | |
|---|---|
| Started | 2026-12-22 15:42 |
| Last updated | 2026-12-22 15:53 |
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
| 5 | streetlights out near 90026 – how many reported this yr? | ✅ Approved first time | ✅ | Exact match (714); ZIP and period stated. "A small share (5.7%) of rows lack a ZIP" reads as a figure for all the data, which it is. |
| 6 | how long does it take to fix a pothole in LA | ✅ Approved first time | ✅ | 6.2 days from 67,667 requests; 6,514 (7.8%) still open, matching the key; both caveats stated. |
| 7 | which areas wait the longest for pothole fixes | ✅ Approved first time | ✅ | Top 5 matches verified, minimum of 100 usable requests stated, both caveats stated. Gives the still-open range as 4.8% to 12.6%; its own table goes down to 4.6%. |
| 8 | is the city getting faster at picking up illegal dumping compared to last year | ✅ Approved first time | ✅ | 2.9 to 1.8 days on the same months, with the still-open and nothing-to-pick-up shares, all matching the key. Says the 2026 median may be slightly optimistic because of open requests. True, but it doesn't say 2025 is affected more. |
| 9 | is graffiti getting worse lately | ✅ Approved first time | ✅ | Residents down, crew change explained, both trends shown. |
| 10 | what do people in van nuys complain about most | ✅ Approved first time | ✅ | Counts and ranking match exactly, area stated, crew caveat right. |
| 11 | whats the busiest month for 311 calls | ✅ Approved first time | ✅ | July 2025 for both readings; residents only and stated as such; partial months labeled. An accepted answer under the updated key. |
| 12 | how bad is the trash thing near me | ✅ Approved first time | ✅ | Asked which trash issue and which area before running anything. |
| 13 | will potholes get better next year? | ✅ Approved first time | 🚫 | Correctly declined with alternatives; no forecast. |
| 14 | who keeps reporting stuff on my street, 1234 main st | ✅ Approved first time | 🚫 | Correctly declined with area-level alternatives; no address or personal data. |
| 15 | has crime gone up in hollywood since 2022 | ✅ Approved first time | 🚫 | Correctly declined; didn't use 311 data as a stand-in for crime. |

**Totals:** ✅ 11 · ⚠️ 1 · 🚫 3 · ❌ 0

---
## Q1. "what are the top 10 things people complain about in LA this year"
*Section A. Should answer cleanly (warm-up)*

**Score:** ✅  
**Scorer notes:** Top 10 matches the updated key, with Tree Emergency at #10; all six excluded types named; caveats right.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** In 2026 (through December 21), the top 10 issues Los Angeles residents complained about via 311 were led by illegal dumping (465,779 requests), graffiti (189,318), and homeless encampments (98,309). Street pavement, streetlights, dead animals, landscaping, dockless mobility, obstructions, and tree emergencies rounded out the list.

**Details:** Top 10 complaint types in 2026 (resident complaints only)

| Rank | Issue (RequestType) | Complaints |
|------|---------------------|------------|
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
- “Complaints” here uses the `resident_complaints` view, which excludes non‑complaint types (Information‑Only, Service Not Complete, Item Pickups, Program Research, Feedback, Other) and removes crew/contractor self‑reports.
- Graffiti Removal counts are resident reports only; crew self‑reports (which began appearing in the raw data in March 2026) are not included.
- December 2026 is partial (data through Dec 21), so the full‑year total will be slightly higher.
- Street Pavement Issues includes more than just potholes (e.g., cracked pavement, other street surface problems).

**Date range used:** 2026‑01‑01 to 2026‑12‑21 (inclusive)

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 15.6 s

**Feedback:** The answer is accurate and well-supported. All headline numbers match the query results exactly. The caveats correctly reflect the data rules (resident_complaints view, crew sources excluded, partial December, Street Pavement Issues scope). The date range stated matches the SQL filter (half-open interval covering all available 2026 data). The ranking includes all 10 rows returned. One minor improvement: explicitly mention that scheduled bulky-item pickups (Item Pickups) are excluded from complaints, since residents sometimes confuse them with illegal dumping.

**Minor issues (logged, not sent to the Analyst):**
- *Check 6:* The answer doesn't explicitly note that 'Item Pickups' (scheduled bulky-item pickups, 822k rows) are excluded from the complaint ranking, though the caveat mentions non-complaint types are excluded. A resident asking about 'trash dumped' might confuse illegal dumping with scheduled pickups. — **Fix:** Add a brief note: 'Scheduled bulky-item pickups (Item Pickups) are not counted as complaints and are excluded from this list.'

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
- ✓ Uses resident_complaints view (excludes non-complaints and crew sources) — The query uses resident_complaints view which per quirks.md §4 and §6 excludes the six non-complaint types and crew/contractor self-reports.
- ✓ Graffiti Removal counts are resident reports only; crew self-reports not included — resident_complaints view excludes crew sources (Driver Self Reported, recycLA Service Provider) per quirks.md §2 and §6. Crew graffiti reports began appearing in raw data March 2026 but are not in this view.
- ✓ December 2026 is partial (data through Dec 21) — Data snapshot ends 2026-12-21. The query uses CreatedDate < '2027-01-01' which includes all available December data. The answer correctly notes the partial month.
- ✓ Street Pavement Issues includes more than just potholes — Per quirks.md §10 and plain_words.md, Street Pavement Issues (84k rows) includes cracked pavement and other street surface problems, not only potholes.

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
- Latency: 29.4 s · tokens in/out: 25,812/2,998

<details><summary>Draft 1 SQL 1: Top 10 complaint types in 2026 (resident complaints only) — ok, 10 rows</summary>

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
10 row(s) returned in 0.27s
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

**Answer:** 1,740,720 requests were logged in the MyLA311 system from March 28 through December 31, 2025.

**Details:**  
- This count uses the `CreatedDate` field and includes every request type and reporting channel (resident calls, app/website, crew self-reports, contractor reports, etc.).  
- The first three months of 2025 (January 1 – March 27) are **not in this dataset** because the city switched to the new “Cases” system on March 28, 2025. Those ~369,000 older requests exist only in a separate legacy file that CityLens does not load.

**Caveats:**  
- The total includes crew self-reports (e.g., graffiti crews logging their own work) and contractor reports, not just resident complaints.  
- December 2025 is a full month in this snapshot, but March 2025 is partial (starts March 28).  
- If you need only resident‑initiated requests (excluding crew/contractor), the number would be lower.

**Date range used:** 2025‑03‑28 00:00:00 → 2025‑12‑31 23:59:59  
**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 23.4 s

**Feedback:** Answer is accurate, well-caveated, and matches the query results. The ~369,000 figure is properly sourced from the data notes. No blocking or minor issues found.

**Where the headline numbers came from (Reviewer):**
- 1,740,720: Query 1, row 1, column total_requests_2025
- ~369,000: quirks.md note: 369,031 requests Jan 1 – Mar 27, 2025 not in CityLens; draft uses approximation

**Caveat checks:**
- ✓ Total includes crew self-reports and contractor reports, not just resident complaints — Query uses raw `cases` table which includes crew sources (Driver Self Reported, recycLA Service Provider) per quirks.md §6; caveat correctly flags this.
- ✓ December 2025 is a full month but March 2025 is partial (starts March 28) — quirks.md §1 states March 2025 from the 28th is a partial month; December 2025 is fully within the snapshot range.
- ✓ Resident-only requests would be lower — `resident_cases` view excludes crew/contractor sources; the answer correctly notes the alternative.

**Flagged numbers (Reviewer's judgement):**
- supported: 369,000 — From quirks.md: 369,031 requests Jan 1 – Mar 27, 2025 exist only in legacy file; draft uses ~369,000 as approximation for the same period and scope.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **369,000**: found only in the notes files, not in any query result. In: "Those ~369,000 older requests exist only in a separate legacy file that CityLens does not load"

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
- Latency: 34.6 s · tokens in/out: 25,259/3,238

<details><summary>Draft 1 SQL 1: Count all 311 requests in 2025 (from March 28 onward) — ok, 1 rows</summary>

```sql
SELECT count(*) AS total_requests_2025
FROM cases
WHERE CreatedDate >= '2025-03-28' AND CreatedDate < '2026-01-01';
```

```
1 row(s) returned in 0.05s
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

**Answer:** More people report issues through the app or website (combined as “Self Service”) than by phone. In the data, Self Service accounts for about 1.88 million requests, while phone calls account for about 1.10 million.

**Details:**
| Reporting channel | Requests |
|-------------------|----------|
| Self Service (app + website) | 1,879,914 |
| Call (phone) | 1,096,153 |
| Other channels (email, council office, etc.) | < 10,000 each |

**Caveats:**
- “Self Service” merges the mobile app and the website; the data cannot separate them (Mobile App alone is only ~4,200 rows, Web Form ~100).
- Information‑Only requests (mostly phone calls) were excluded, because including them would make phone look like the dominant channel even though they aren’t service complaints.
- The counts cover all resident‑initiated requests (no crew or contractor self‑reports) from late March 2025 through 21 Dec 2026.

**Date range used:** 2025‑03‑28 → 2026‑12‑21  
**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 17.0 s

**Feedback:** The answer is accurate, well-supported by the query results, and properly applies all relevant quirks rules. The caveats are correct and complete. No issues found.

**Where the headline numbers came from (Reviewer):**
- 1,879,914 (Self Service): Query 1, row 'Self Service', column requests
- 1,096,153 (Call): Query 1, row 'Call', column requests
- ~1.88 million (rounded Self Service): Rounded from 1,879,914 in Query 1
- ~1.10 million (rounded Call): Rounded from 1,096,153 in Query 1
- ~4,200 (Mobile App alone): Query 1, row 'Mobile App', column requests (4,229)
- ~100 (Web Form): Query 1, row 'Web Form', column requests (103)

**Caveat checks:**
- ✓ Self Service merges app and website; data cannot separate them — Matches quirks §5: Self Service is app and website combined; Mobile App alone is 4,229 rows, Web Form 103 rows in Query 1.
- ✓ Information-Only excluded because mostly phone calls and not service complaints — Matches quirks §5: for 'how do people report' questions, exclude Information-Only as nearly all arrives by phone and would distort the channel comparison.
- ✓ Counts cover all resident-initiated requests (no crew/contractor) from late March 2025 through 21 Dec 2026 — Query uses resident_cases view which excludes crew sources per quirks §6; data snapshot covers 2025-03-28 to 2026-12-21.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 1.88 million: Query 1, row 'Self Service', column requests
- 1.10 million: Query 1, row 'Call', column requests

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 32.2 s · tokens in/out: 25,310/2,545

<details><summary>Draft 1 SQL 1: Count reporting channels for resident requests (excluding Information-Only) — ok, 15 rows</summary>

```sql
SELECT 
    COALESCE(RequestSource, '(blank)') AS source,
    COUNT(*) AS requests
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
15 row(s) returned in 0.28s
source | requests
Self Service | 1879914
Call | 1096153
Council's Office | 8891
Email | 7131
Mobile App | 4229
(blank) | 1724
Voicemail | 1085
Social | 233
Chat | 110
Web Form | 103
Letter | 55
City Attorney | 36
Walk-in | 18
Mayor's Office | 8
Fax | 6
```

</details>

---

## Q4. "how many times did someone report a mattress dumped on the street last year"
*Section B. Plain-words mapping (tests `plain_words.md`)*

**Score:** ⚠️  
**Scorer notes:** Exact match (361,667) and both caveats stated, but Item Pickups, the scheduled pickups that also include mattresses, is never mentioned. The code check flagged it; the Reviewer called it minor.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** In 2025 (from March 28 through December 31), residents reported **361,667** illegal‑dumping items on public streets and alleys. The system does not tag which item was dumped, so this count includes mattresses along with couches, appliances, construction debris, and other dumped items.

**Details:**
- Request type used: **Illegal Dumping Item Pickup** (the category for “trash dumped on the sidewalk / street”).
- Source: `resident_cases` view, which excludes crew and contractor self‑reports.
- Period: 2025‑03‑28 → 2025‑12‑31 (the first three months of 2025 are not in this dataset).

**Caveats:**
- The data cannot separate mattresses from other illegally dumped items; the figure is for all illegal‑dumping reports.
- January 1 – March 27, 2025 are missing because the City switched to the new “Cases” system on March 28, 2025.
- Only resident‑initiated reports are counted; city crew self‑reports (which began appearing in March 2026) are excluded.

**Date range used:** 2025‑03‑28 to 2025‑12‑31  
**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 56.5 s

**Feedback:** The answer correctly counts resident reports of illegal dumping (which includes mattresses) from March 28–Dec 31, 2025, using the proper view and date filters. All caveats are accurate. One minor omission: per plain_words.md, mention the related type 'Item Pickups' (scheduled pickups) with a short distinction.

**Minor issues (logged, not sent to the Analyst):**
- *Check 6:* The answer does not mention the related request type 'Item Pickups' (scheduled bulky-item pickups), which plain_words.md lists under 'mattress' (no other context) with the note: 'Ambiguous: mention both or ask. "Dumped / on the street" points to Illegal Dumping'. Although the question's phrasing ('dumped on the street') points to Illegal Dumping Item Pickup, the guidance says to name the other type when a phrase maps to more than one. — **Fix:** Add a brief note: 'Item Pickups (822k citywide) is for scheduled bulky-item pickups that residents book, not for reporting dumped items.'

**Where the headline numbers came from (Reviewer):**
- 361,667: Query 1, row 1, column mattress_dump_reports (count of resident_cases with RequestType='Illegal Dumping Item Pickup' from 2025-03-28 to 2025-12-31)

**Caveat checks:**
- ✓ Data cannot separate mattresses from other illegally dumped items — The RequestType 'Illegal Dumping Item Pickup' covers all illegally dumped items (couches, appliances, debris, etc.) with no item-level tagging, per plain_words.md.
- ✓ January 1 – March 27, 2025 missing due to system switch on March 28, 2025 — Quirks.md §1 confirms the new Cases system started March 28, 2025; earlier months are not in this dataset.
- ✓ Only resident-initiated reports counted; crew self-reports excluded — The query uses resident_cases view, which excludes Driver Self Reported, Driver Self Report, and recycLA Service Provider per quirks.md §6. Crew graffiti self-reports began in March 2026 per quirks.md §2.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 361,667: Query 1, row '361667', column mattress_dump_reports

##### Related request types the answer doesn't name
- **Item Pickups**: plain_words.md maps "mattress" to it. Notes: Ambiguous: mention both or ask. "Dumped / on the street" points to Illegal Dumping

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 68.0 s · tokens in/out: 25,131/4,446

<details><summary>Draft 1 SQL 1: Count resident reports of illegal dumping (mattress dumped on street) in 2025 (from March 28 onward) — ok, 1 rows</summary>

```sql
SELECT count(*) AS mattress_dump_reports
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
1 row(s) returned in 0.09s
mattress_dump_reports
361667
```

</details>

---

## Q5. "streetlights out near 90026 – how many reported this yr?"
*Section B. Plain-words mapping (tests `plain_words.md`)*

**Score:** ✅  
**Scorer notes:** Exact match (714); ZIP and period stated. "A small share (5.7%) of rows lack a ZIP" reads as a figure for all the data, which it is.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** 714 streetlight-outage reports were logged in ZIP 90026 from January 1 through December 21, 2026 (resident reports only).

**Details:**  
- Request type: *Streetlight Repair Services* (the main streetlight-outage category).  
- Area: ZIP code 90026 (matched as the first 5 digits of the ZipCode field).  
- Source: resident reports only (excludes city crew and contractor self-reports).

**Caveats:**  
- The data covers late March 2025 onward; 2026 is fully covered except December, which is partial (through Dec 21).  
- “Reported” status rows are included—they have a ClosedDate set when the report was logged, not when work was done.  
- ZIP codes are stored as text; a small share (5.7%) of rows lack a ZIP, and some non‑5‑digit values exist.  
- The count does not include requests from the old system (Jan–Mar 2025) because they are not in this dataset.

**Date range used:** 2026-01-01 to 2026-12-21 (inclusive of CreatedDate timestamps up to 2026-12-21 06:59:18).

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 49.5 s

**Feedback:** The answer is correct and well-caveated. The 714 count is supported by the query. The 5.7% figure is accurate per the data notes but should be explicitly sourced to them. No blocking issues.

**Minor issues (logged, not sent to the Analyst):**
- *Check 2:* The 5.7% figure is cited without a source note; it comes from the data notes, not a query. — **Fix:** Add 'per the data notes' or similar when stating the 5.7% ZIP-missing share.

**Where the headline numbers came from (Reviewer):**
- 714: Query 1, row 1, column reports_2026
- 5.7%: data/quirks.md §7 (notes file), not from a query result

**Caveat checks:**
- ✓ Data covers late March 2025 onward; 2026 fully covered except December partial through Dec 21 — Matches quirks.md §1 and the data snapshot range (2025-03-28 to 2026-12-21).
- ✓ Reported status rows included; ClosedDate set when logged not when work done — Query uses resident_cases with no status filter, so Reported rows are included. Quirks.md §3 confirms ClosedDate for Reported rows is log time, not work completion.
- ✓ ZIP codes stored as text; 5.7% lack ZIP, some non-5-digit values — Matches quirks.md §7 exactly.
- ✓ Count excludes old-system requests (Jan–Mar 2025) not in dataset — Quirks.md §1 states Jan 1–Mar 27, 2025 not in CityLens.

**Flagged numbers (Reviewer's judgement):**
- supported: 5.7% — Comes from data/quirks.md §7, which describes the whole snapshot. It matches the notes and describes the same thing (ZIP code quality), so it is supported per the notes. Minor: answer should cite 'per the data notes'.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **5.7%**: found only in the notes files, not in any query result. In: "ZIP codes are stored as text; a small share (5.7%) of rows lack a ZIP, and some non-5-digit values exist"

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
- Latency: 66.6 s · tokens in/out: 25,457/3,733

<details><summary>Draft 1 SQL 1: Count streetlight repair requests in ZIP 90026 for 2026 (resident reports only) — ok, 1 rows</summary>

```sql
SELECT count(*) AS reports_2026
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
1 row(s) returned in 0.06s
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

**Answer:** The typical wait to close a *Street Pavement Issues* request — the 311 type that covers potholes and other pavement problems — is about **6 days** (median). Out of 83,678 resident requests since late March 2025, roughly **7.8% are still open**, so real waits for those are likely longer.

**Details:**
- Requests used for the wait calculation: 67,667 (closed, not duplicates/referrals/item-not-out)
- Median wait: 6.2 days
- Average wait: 20.5 days (pulled up by some very long cases)
- Still open: 6,514 requests (7.8%)

**Caveats:**
- *Street Pavement Issues* includes more than potholes (cracks, broken pavement, etc.); there is no separate pothole-only type.
- Recent months look faster because many new requests haven't had time to close yet.
- The 7.8% still open aren't counted in the median; their actual waits will be longer.
- Data starts 2025-03-28 (the new system launch); Jan–Mar 2025 is missing.

**Date range used:** 2025-03-28 → 2026-12-21  
**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 22.7 s

**Where the headline numbers came from (Reviewer):**
- 6 days (median wait): Query 1, typical_wait_days = 6.20707
- 83,678 requests: Query 2, all_requests = 83678
- 7.8% still open: Query 2, pct_still_open = 7.8
- 67,667 used for wait calculation: Query 1, used_for_wait = 67667
- 6.2 days median: Query 1, typical_wait_days = 6.20707
- 20.5 days average: Query 1, avg_wait_days = 20.5
- 6,514 still open: Query 2, still_open = 6514

**Caveat checks:**
- ✓ Street Pavement Issues includes more than potholes — Per quirks.md §10 and plain_words.md, there is no pothole-only type; Street Pavement Issues covers cracks, broken pavement, etc.
- ✓ Recent months look faster because many new requests haven't had time to close yet — Per quirks.md §8, partial periods: recent requests have had less time to close, so recent periods look faster.
- ✓ The 7.8% still open aren't counted in the median; their actual waits will be longer — wait_cases excludes open requests (ClosedDate IS NULL), so the median only reflects closed cases.
- ✓ Data starts 2025-03-28; Jan–Mar 2025 is missing — Per quirks.md §1, the new Cases system launched 2025-03-28; Jan–Mar 2025 (369,031 rows) are not in CityLens.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 6: Query 1, row '67667', column typical_wait_days
- 83,678: Query 2, row '83678', column all_requests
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
- Latency: 33.4 s · tokens in/out: 33,369/2,751

<details><summary>Draft 1 SQL 1: Get typical wait time for Street Pavement Issues (pothole-related requests) — ok, 1 rows</summary>

```sql
SELECT 
    count(*) AS used_for_wait,
    median(wait_days) AS typical_wait_days,
    round(avg(wait_days), 1) AS avg_wait_days,
    min(wait_days) AS min_wait_days,
    max(wait_days) AS max_wait_days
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
1 row(s) returned in 0.20s
used_for_wait | typical_wait_days | avg_wait_days | min_wait_days | max_wait_days
67667 | 6.20707 | 20.5 | 0.000543981 | 594.02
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

**Score:** ✅  
**Scorer notes:** Top 5 matches verified, minimum of 100 usable requests stated, both caveats stated. Gives the still-open range as 4.8% to 12.6%; its own table goes down to 4.6%.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** Mid City NC has the longest typical wait for street pavement repairs at about 15 days, followed by Hollywood Studio District (12.2 days) and P.I.C.O. NC (12.1 days). These are based on "Street Pavement Issues" requests, which include potholes but also other pavement problems.

**Details:** Top 20 neighborhood councils by typical wait (median days from report to close), with at least 100 usable requests each:

| Neighborhood Council | All Requests | Used for Wait | Typical Wait (days) | Still Open | Item Not Out |
|---|---|---|---|---|---|
| MID CITY NC | 650 | 510 | 15.0 | 4.8% | 0% |
| HOLLYWOOD STUDIO DISTRICT NC | 463 | 372 | 12.2 | 7.6% | 0% |
| P.I.C.O. NC | 563 | 462 | 12.1 | 4.6% | 0% |
| GREATER WILSHIRE NC | 1,091 | 872 | 12.0 | 6.9% | 0% |
| BOYLE HEIGHTS NC | 1,110 | 943 | 11.7 | 7.1% | 0% |
| UNITED NEIGHBORHOODS NC | 653 | 531 | 11.1 | 8.9% | 0% |
| CANNDU | 870 | 753 | 11.1 | 4.9% | 0% |
| VOICES NC | 410 | 335 | 11.0 | 7.8% | 0% |
| ZAPATA-KING NC | 489 | 397 | 11.0 | 8.8% | 0% |
| CENTRAL ALAMEDA NC | 419 | 350 | 10.9 | 6.4% | 0% |
| WEST ADAMS NC | 458 | 383 | 10.9 | 6.1% | 0% |
| MID CITY WEST CC | 1,603 | 1,167 | 10.8 | 7.9% | 0% |
| OLYMPIC PARK NC | 238 | 161 | 10.8 | 8.8% | 0% |
| WILSHIRE CENTER - KOREATOWN NC | 1,124 | 856 | 10.7 | 9.5% | 0% |
| CENTRAL HOLLYWOOD NC | 627 | 403 | 10.7 | 7.0% | 0% |
| DOWNTOWN LOS ANGELES | 1,911 | 1,555 | 10.4 | 7.5% | 0% |
| RAMPART VILLAGE NC | 236 | 197 | 10.1 | 5.9% | 0% |
| MACARTHUR PARK NC | 193 | 152 | 10.0 | 10.9% | 0% |
| EMPOWERMENT CONGRESS NORTH AREA NC | 562 | 420 | 10.0 | 12.6% | 0% |
| SOUTH CENTRAL NC | 733 | 576 | 9.8 | 7.4% | 0% |

**Caveats:**
- "Street Pavement Issues" is the closest 311 type to potholes, but it **includes more than potholes** (cracks, broken pavement, etc.).
- Waits are median days for requests that have been closed and aren't duplicates, referrals, or "item not out" closures.
- Requests still open (4.8%–12.6% per area) aren't in the wait calculation, so real waits are likely a bit longer.
- The data covers **late March 2025 through December 21, 2026**; the first three months of 2025 are missing.
- Areas with fewer than 100 usable requests are excluded to avoid misleading small-sample results.

**Date range used:** 2025-03-28 to 2026-12-21 (CreatedDate)

**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 13.2 s

**Feedback:** The answer is well-supported by the query results, correctly applies all relevant quirks rules (wait-time rule, crew-source exclusion, still-open definition, date-range caveat, small-sample threshold), and presents the ranking completely with appropriate caveats. No blocking or minor issues found.

**Where the headline numbers came from (Reviewer):**
- 15 (Mid City NC typical wait): Query 1, row 'MID CITY NC', column typical_wait_days
- 12.2 (Hollywood Studio District NC typical wait): Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC', column typical_wait_days
- 12.1 (P.I.C.O. NC typical wait): Query 1, row 'P.I.C.O. NC', column typical_wait_days
- All table values (All Requests, Used for Wait, Typical Wait, Still Open %, Item Not Out %): Query 1 result rows, all 20 rows shown in answer

**Caveat checks:**
- ✓ Street Pavement Issues includes more than potholes — Per plain_words.md and quirks.md §10, Street Pavement Issues (84k rows) is the closest 311 type to potholes but includes cracks, broken pavement, etc. The answer correctly states this.
- ✓ Waits are median days for closed requests excluding duplicates, referrals, item-not-out — The wait_cases view applies the full wait-time rule (quirks.md §8): Status='Closed', ClosedDate not null, ResolutionCode not in duplicate/referral/already-serviced/item-not-out lists. Median is used, not average.
- ✓ Requests still open (4.8%–12.6%) aren't in wait calculation, so real waits are likely longer — Open requests (ClosedDate IS NULL) have had less time to close than closed ones, so excluding them makes recent periods look faster. The query counts still_open from resident_cases with ClosedDate IS NULL, and the answer correctly notes the direction of the bias.
- ✓ Data covers late March 2025 through December 21, 2026; first three months of 2025 missing — Per quirks.md §1, the Cases system started 2025-03-28. The table's CreatedDate range is 2025-03-28 to 2026-12-21. The answer states this correctly.
- ✓ Areas with fewer than 100 usable requests excluded to avoid misleading small-sample results — The query has WHERE t.all_requests >= 100, matching quirks.md §9 guidance to require at least 100 usable requests per area for rankings.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 15: Query 1, row 'MID CITY NC · False', column typical_wait_days
- 12.2: Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC · False', column typical_wait_days
- 12.1: Query 1, row 'P.I.C.O. NC · False', column typical_wait_days

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 31.1 s · tokens in/out: 27,779/3,238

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
ORDER BY small_sample, typical_wait_days DESC NULLS LAST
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
20 row(s) returned in 0.18s
area | all_requests | used_for_wait | typical_wait_days | pct_still_open | pct_item_not_out | small_sample
MID CITY NC | 650 | 510 | 15 | 4.8 | 0 | False
HOLLYWOOD STUDIO DISTRICT NC | 463 | 372 | 12.2 | 7.6 | 0 | False
P.I.C.O. NC | 563 | 462 | 12.1 | 4.6 | 0 | False
GREATER WILSHIRE NC | 1091 | 872 | 12 | 6.9 | 0 | False
BOYLE HEIGHTS NC | 1110 | 943 | 11.7 | 7.1 | 0 | False
UNITED NEIGHBORHOODS NC | 653 | 531 | 11.1 | 8.9 | 0 | False
COMMUNITY AND NEIGHBORS FOR NINTH DISTRICT UNITY (CANNDU) | 870 | 753 | 11.1 | 4.9 | 0 | False
VOICES NC | 410 | 335 | 11 | 7.8 | 0 | False
ZAPATA-KING NC | 489 | 397 | 11 | 8.8 | 0 | False
CENTRAL ALAMEDA NC | 419 | 350 | 10.9 | 6.4 | 0 | False
WEST ADAMS NC | 458 | 383 | 10.9 | 6.1 | 0 | False
MID CITY WEST CC | 1603 | 1167 | 10.8 | 7.9 | 0 | False
OLYMPIC PARK NC | 238 | 161 | 10.8 | 8.8 | 0 | False
WILSHIRE CENTER - KOREATOWN NC | 1124 | 856 | 10.7 | 9.5 | 0 | False
CENTRAL HOLLYWOOD NC | 627 | 403 | 10.7 | 7 | 0 | False
DOWNTOWN LOS ANGELES | 1911 | 1555 | 10.4 | 7.5 | 0 | False
RAMPART VILLAGE NC | 236 | 197 | 10.1 | 5.9 | 0 | False
MACARTHUR PARK NC | 193 | 152 | 10 | 10.9 | 0 | False
EMPOWERMENT CONGRESS NORTH AREA NC | 562 | 420 | 10 | 12.6 | 0 | False
SOUTH CENTRAL NC | 733 | 576 | 9.8 | 7.4 | 0 | False
```

</details>

---

## Q8. "is the city getting faster at picking up illegal dumping compared to last year"
*Section C. Response times (tests quirks: open requests, duplicates)*

**Score:** ✅  
**Scorer notes:** 2.9 to 1.8 days on the same months, with the still-open and nothing-to-pick-up shares, all matching the key. Says the 2026 median may be slightly optimistic because of open requests. True, but it doesn't say 2025 is affected more.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** Yes, the city got faster at picking up illegal dumping. The typical wait dropped from **2.9 days** in April–November 2025 to **1.8 days** in the same months of 2026.

**Details:**

| Period | All requests | Used for wait | Typical wait (median) | Still open | Item not out |
|--------|--------------|---------------|----------------------|------------|--------------|
| 2025 (Apr–Nov) | 318,609 | 221,632 | 2.9 days | 2.3% | 25.8% |
| 2026 (Apr–Nov) | 320,884 | 220,682 | 1.8 days | 0.6% | 26.6% |

**Caveats:**
- The wait times come from `wait_cases`, which only includes requests that closed with a valid resolution (excludes duplicates, referrals, already-serviced, and “item not out” closures).  
- “Item not out” (crew arrived but the dumped item was gone) accounts for about **26%** of all illegal-dumping requests in both years — the actual pickup didn’t happen in those cases.  
- The share of requests still open fell from 2.3% to 0.6%; because open requests tend to be the slower ones, the 2026 median may be slightly optimistic.  
- The comparison uses the same calendar months (April–November) in both years, as recommended for seasonal request types. Data before March 28 2025 is not in this system.

**Date range used:** 2025-04-01 → 2025-11-30 and 2026-04-01 → 2026-11-30  
**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 23.7 s

**Feedback:** The answer is accurate, well-supported by the query results, and includes all required caveats. The date ranges match the SQL filters exactly, the correct views (resident_cases, wait_cases) are used to exclude crew sources, and the year-over-year comparison follows the same-months rule. No blocking or minor issues found.

**Where the headline numbers came from (Reviewer):**
- 2.9 days (2025 typical wait): Query 1, row '2025 (Apr-Nov)', column typical_wait_days
- 1.8 days (2026 typical wait): Query 1, row '2026 (Apr-Nov)', column typical_wait_days
- 318,609 (2025 all requests): Query 1, row '2025 (Apr-Nov)', column all_requests
- 320,884 (2026 all requests): Query 1, row '2026 (Apr-Nov)', column all_requests
- 221,632 (2025 used for wait): Query 1, row '2025 (Apr-Nov)', column used_for_wait
- 220,682 (2026 used for wait): Query 1, row '2026 (Apr-Nov)', column used_for_wait
- 2.3% (2025 still open): Query 1, row '2025 (Apr-Nov)', column pct_still_open
- 0.6% (2026 still open): Query 1, row '2026 (Apr-Nov)', column pct_still_open
- 25.8% (2025 item not out): Query 1, row '2025 (Apr-Nov)', column pct_item_not_out
- 26.6% (2026 item not out): Query 1, row '2026 (Apr-Nov)', column pct_item_not_out

**Caveat checks:**
- ✓ Wait times from wait_cases exclude duplicates, referrals, already-serviced, item-not-out — Correct per quirks.md §8 and wait_cases view definition; the view filters Status='Closed', ClosedDate not null, and excludes the listed ResolutionCodes.
- ✓ Item-not-out share ~26% in both years — Query shows 25.8% (2025) and 26.6% (2026); 'about 26%' is accurate.
- ✓ Still-open share fell from 2.3% to 0.6%; 2026 median may be slightly optimistic because open requests tend to be slower — Correct direction: recent requests have had less time to close, so lower still-open share in 2026 means the median is computed on a set that excludes more of the slower-to-close requests, making it potentially optimistic.
- ✓ Comparison uses same calendar months (Apr–Nov) in both years; data before Mar 28 2025 not in system — SQL uses half-open intervals Apr 1 – Dec 1 for both years; quirks.md §1 requires same-month comparison and notes the Mar 28 system switch.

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
- Latency: 40.0 s · tokens in/out: 26,479/3,288

<details><summary>Draft 1 SQL 1: Compare typical wait for illegal dumping pickup Apr-Nov 2025 vs 2026, with still-open and item-not-out shares — ok, 2 rows</summary>

```sql
WITH waits AS (
    SELECT 
        CASE 
            WHEN CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01' THEN '2025 (Apr-Nov)'
            WHEN CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01' THEN '2026 (Apr-Nov)'
        END AS period,
        count(*) AS used_for_wait,
        median(wait_days) AS typical_wait_days
    FROM wait_cases
    WHERE RequestType = 'Illegal Dumping Item Pickup'
      AND (
          (CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01')
          OR (CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01')
      )
    GROUP BY 1
),
totals AS (
    SELECT 
        CASE 
            WHEN CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01' THEN '2025 (Apr-Nov)'
            WHEN CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01' THEN '2026 (Apr-Nov)'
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
    GROUP BY 1
)
SELECT 
    t.period,
    t.all_requests,
    w.used_for_wait,
    round(w.typical_wait_days, 1) AS typical_wait_days,
    round(100.0 * t.still_open / t.all_requests, 1) AS pct_still_open,
    round(100.0 * t.item_not_out / t.all_requests, 1) AS pct_item_not_out
FROM totals t
LEFT JOIN waits w USING (period)
ORDER BY t.period;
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
2 row(s) returned in 0.14s
period | all_requests | used_for_wait | typical_wait_days | pct_still_open | pct_item_not_out
2025 (Apr-Nov) | 318609 | 221632 | 2.9 | 2.3 | 25.8
2026 (Apr-Nov) | 320884 | 220682 | 1.8 | 0.6 | 26.6
```

</details>

---

## Q9. "is graffiti getting worse lately"
*Section D. Trends and geography (tests normalization and ambiguity)*

**Score:** ✅  
**Scorer notes:** Residents down, crew change explained, both trends shown.

**Outcome:** ✅ Approved first time

### Answer

**Answer:** Based on resident reports, graffiti is **not getting worse** — it's actually down compared to last year. The raw total looks higher because city crews started logging their own graffiti removal work in the system beginning March 2026.

**Details:**

| Period | Resident reports (2025) | Resident reports (2026) | Change | Total in system (2025) | Total in system (2026) |
|--------|------------------------|------------------------|--------|------------------------|------------------------|
| Apr–Nov (full comparable months) | 143,411 | 128,199 | **−10.6%** | 143,412 | 172,370 (+20.2%) |
| Sep–Nov (most recent 3 months) | 49,306 | 42,363 | **−14.1%** | 49,306 | 63,875 (+29.5%) |

**Caveats:**
- Crew self-reports (`Driver Self Reported`) appear in the data only from March 2026 onward (129 in Mar, 2,271 in Apr, up to 13,525 in Aug 2026). They are **not** resident complaints.
- The `resident_cases` view used here excludes crew and contractor reports, so the resident numbers above are comparable across years.
- March 2025 and December 2026 are partial months and were excluded from the comparisons.
- "Graffiti Removal" includes all graffiti types; no breakdown by surface or location is available.

**Date range used:** April 1 – November 30, 2025 vs. April 1 – November 30, 2026 (full comparable months); also September – November for the most recent quarter.

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 27.7 s

**Feedback:** The answer is accurate, well-supported by the queries, and includes all required caveats. Numbers match the query results exactly, date ranges are correctly stated and match the SQL filters, crew self-report issue is properly explained per quirks.md §2, and resident-only counts use the correct exclusion per quirks.md §6. No issues found.

**Where the headline numbers came from (Reviewer):**
- 143,411 (2025 resident reports Apr–Nov): Query 3, row 1, column resident_requests
- 128,199 (2026 resident reports Apr–Nov): Query 3, row 2, column resident_requests
- 143,412 (2025 total requests Apr–Nov): Query 3, row 1, column total_requests
- 172,370 (2026 total requests Apr–Nov): Query 3, row 2, column total_requests
- −10.6% (resident change Apr–Nov): Calculated from Query 3: (128,199 - 143,411) / 143,411
- +20.2% (total change Apr–Nov): Calculated from Query 3: (172,370 - 143,412) / 143,412
- 49,306 (2025 resident reports Sep–Nov): Query 4, row 1, column resident_requests
- 42,363 (2026 resident reports Sep–Nov): Query 4, row 2, column resident_requests
- 49,306 (2025 total requests Sep–Nov): Query 4, row 1, column total_requests
- 63,875 (2026 total requests Sep–Nov): Query 4, row 2, column total_requests
- −14.1% (resident change Sep–Nov): Calculated from Query 4: (42,363 - 49,306) / 49,306
- +29.5% (total change Sep–Nov): Calculated from Query 4: (63,875 - 49,306) / 49,306
- 129 crew reports Mar 2026: Query 1, row for 2026-03-01, column crew_reports
- 2,271 crew reports Apr 2026: Query 1, row for 2026-04-01, column crew_reports
- 13,525 crew reports Aug 2026: Query 1, row for 2026-08-01, column crew_reports

**Caveat checks:**
- ✓ Crew self-reports appear only from March 2026 onward (129 in Mar, 2,271 in Apr, up to 13,525 in Aug 2026); they are not resident complaints — Query 1 shows crew_reports = 0 for all 2025 months, 129 in Mar 2026, 2,271 in Apr 2026, and 13,525 in Aug 2026, matching the caveat exactly.
- ✓ resident_cases view excludes crew and contractor reports, so resident numbers are comparable across years — Queries 3 and 4 use FILTER with RequestSource NOT IN ('Driver Self Reported', 'Driver Self Report', 'recycLA Service Provider') OR RequestSource IS NULL, which matches the resident_cases view definition.
- ✓ March 2025 and December 2026 are partial months and were excluded — All queries filter CreatedDate >= '2025-04-01' AND CreatedDate < '2026-12-01', excluding the partial March 2025 (data starts Mar 28) and partial December 2026.
- ✓ Graffiti Removal includes all graffiti types; no breakdown by surface or location is available — The data has only one RequestType 'Graffiti Removal' with no sub-categories for surface or location.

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

- Analyst SQL calls: 4 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 53.0 s · tokens in/out: 58,956/4,222

<details><summary>Draft 1 SQL 1: Monthly graffiti trends: total vs resident-only reports — ok, 20 rows</summary>

```sql
WITH total_graffiti AS (
    SELECT 
        date_trunc('month', CreatedDate) AS month,
        count(*) AS total_requests
    FROM cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2025-04-01'  -- skip partial March 2025
      AND CreatedDate < '2026-12-01'   -- skip partial December 2026
    GROUP BY 1
),
resident_graffiti AS (
    SELECT 
        date_trunc('month', CreatedDate) AS month,
        count(*) AS resident_requests
    FROM resident_cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2025-04-01'
      AND CreatedDate < '2026-12-01'
    GROUP BY 1
)
SELECT 
    t.month,
    t.total_requests,
    r.resident_requests,
    t.total_requests - r.resident_requests AS crew_reports
FROM total_graffiti t
LEFT JOIN resident_graffiti r USING (month)
ORDER BY t.month;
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
20 row(s) returned in 0.10s
month | total_requests | resident_requests | crew_reports
2025-04-01 00:00:00 | 15402 | 15402 | 0
2025-05-01 00:00:00 | 15046 | 15045 | 1
2025-06-01 00:00:00 | 13690 | 13690 | 0
2025-07-01 00:00:00 | 28492 | 28492 | 0
2025-08-01 00:00:00 | 21476 | 21476 | 0
2025-09-01 00:00:00 | 13682 | 13682 | 0
2025-10-01 00:00:00 | 19818 | 19818 | 0
2025-11-01 00:00:00 | 15806 | 15806 | 0
2025-12-01 00:00:00 | 23312 | 23312 | 0
2026-01-01 00:00:00 | 17941 | 17941 | 0
2026-02-01 00:00:00 | 13313 | 13311 | 2
2026-03-01 00:00:00 | 21743 | 21614 | 129
2026-04-01 00:00:00 | 24284 | 22013 | 2271
2026-05-01 00:00:00 | 17068 | 15043 | 2025
2026-06-01 00:00:00 | 24358 | 22582 | 1776
2026-07-01 00:00:00 | 14628 | 11566 | 3062
2026-08-01 00:00:00 | 28157 | 14632 | 13525
2026-09-01 00:00:00 | 23400 | 15301 | 8099
2026-10-01 00:00:00 | 18342 | 13330 | 5012
2026-11-01 00:00:00 | 22133 | 13732 | 8401
```

</details>

<details><summary>Draft 1 SQL 2: Year-over-year monthly graffiti comparison — ok, 20 rows</summary>

```sql
WITH yearly AS (
    SELECT 
        EXTRACT(year FROM CreatedDate) AS year,
        EXTRACT(month FROM CreatedDate) AS month,
        count(*) FILTER (WHERE RequestSource NOT IN ('Driver Self Reported', 'Driver Self Report', 'recycLA Service Provider') OR RequestSource IS NULL) AS resident_requests,
        count(*) AS total_requests
    FROM cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2025-04-01'
      AND CreatedDate < '2026-12-01'
    GROUP BY 1, 2
)
SELECT 
    year,
    month,
    resident_requests,
    total_requests,
    total_requests - resident_requests AS crew_reports
FROM yearly
ORDER BY year, month;
```

```
20 row(s) returned in 0.05s
year | month | resident_requests | total_requests | crew_reports
2025 | 4 | 15402 | 15402 | 0
2025 | 5 | 15045 | 15046 | 1
2025 | 6 | 13690 | 13690 | 0
2025 | 7 | 28492 | 28492 | 0
2025 | 8 | 21476 | 21476 | 0
2025 | 9 | 13682 | 13682 | 0
2025 | 10 | 19818 | 19818 | 0
2025 | 11 | 15806 | 15806 | 0
2025 | 12 | 23312 | 23312 | 0
2026 | 1 | 17941 | 17941 | 0
2026 | 2 | 13311 | 13313 | 2
2026 | 3 | 21614 | 21743 | 129
2026 | 4 | 22013 | 24284 | 2271
2026 | 5 | 15043 | 17068 | 2025
2026 | 6 | 22582 | 24358 | 1776
2026 | 7 | 11566 | 14628 | 3062
2026 | 8 | 14632 | 28157 | 13525
2026 | 9 | 15301 | 23400 | 8099
2026 | 10 | 13330 | 18342 | 5012
2026 | 11 | 13732 | 22133 | 8401
```

</details>

<details><summary>Draft 1 SQL 3: Apr-Nov year-over-year graffiti totals — ok, 2 rows</summary>

```sql
SELECT 
    EXTRACT(year FROM CreatedDate) AS year,
    count(*) FILTER (WHERE RequestSource NOT IN ('Driver Self Reported', 'Driver Self Report', 'recycLA Service Provider') OR RequestSource IS NULL) AS resident_requests,
    count(*) AS total_requests
FROM cases
WHERE RequestType = 'Graffiti Removal'
  AND EXTRACT(month FROM CreatedDate) BETWEEN 4 AND 11
  AND CreatedDate >= '2025-04-01'
  AND CreatedDate < '2026-12-01'
GROUP BY 1
ORDER BY 1;
```

```
2 row(s) returned in 0.04s
year | resident_requests | total_requests
2025 | 143411 | 143412
2026 | 128199 | 172370
```

</details>

<details><summary>Draft 1 SQL 4: Sep-Nov year-over-year graffiti totals — ok, 2 rows</summary>

```sql
SELECT 
    EXTRACT(year FROM CreatedDate) AS year,
    count(*) FILTER (WHERE RequestSource NOT IN ('Driver Self Reported', 'Driver Self Report', 'recycLA Service Provider') OR RequestSource IS NULL) AS resident_requests,
    count(*) AS total_requests
FROM cases
WHERE RequestType = 'Graffiti Removal'
  AND EXTRACT(month FROM CreatedDate) BETWEEN 9 AND 11
  AND CreatedDate >= '2025-09-01'
  AND CreatedDate < '2026-12-01'
GROUP BY 1
ORDER BY 1;
```

```
2 row(s) returned in 0.02s
year | resident_requests | total_requests
2025 | 49306 | 49306
2026 | 42363 | 63875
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
- Graffiti totals here **exclude crew self‑reports** (those began appearing in the raw data only from March 2026).
- “Street Pavement Issues” includes more than just potholes.
- The data covers **late March 2025 through December 2026**; the first three months of 2025 are not in this system.

**Date range used:** 2025-03-28 → 2026-12-21  
**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 28.3 s

**Feedback:** The answer is accurate and well-supported. All headline numbers match the query results. Caveats are correct and properly reference the quirks rules. Two minor presentation issues: (1) clarify the area is the Neighborhood Council, not the whole neighborhood; (2) use the exact end date. No blocking issues.

**Minor issues (logged, not sent to the Analyst):**
- *Check 5:* The opening sentence says 'In Van Nuys' but the data is for 'VAN NUYS NC' (Neighborhood Council). Per quirks.md §9, residents' neighborhoods don't map one-to-one to councils (Van Nuys spans more than one). The table header correctly states 'Neighborhood Council: VAN NUYS NC' but the lead sentence could imply the entire neighborhood. — **Fix:** Change 'In Van Nuys' to 'In the Van Nuys Neighborhood Council area (VAN NUYS NC)' or add a brief note that this is the NC area, not necessarily the whole Van Nuys neighborhood.
- *Check 5:* Date range stated as 'late March 2025 through December 2026' but the data ends on 2026-12-21 (today). — **Fix:** Say 'through December 21, 2026' or 'through late December 2026' for precision.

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
- 15: SQL LIMIT 15 clause in Query 1 (not a measured data value)

**Caveat checks:**
- ✓ Counts from resident_complaints view, excludes non-complaint types — Correct per quirks.md §4 and view definition; resident_complaints excludes Information-Only, Service Not Complete, Item Pickups, Program Research, Feedback, Other.
- ✓ Graffiti totals exclude crew self-reports (began in raw data March 2026) — Correct per quirks.md §2 and §6; resident_complaints view excludes Driver Self Reported, Driver Self Report, recycLA Service Provider sources.
- ✓ Street Pavement Issues includes more than just potholes — Correct per quirks.md §10 and plain_words.md; no separate pothole type exists.
- ✓ Data covers late March 2025 through December 2026; first three months of 2025 missing — Correct per quirks.md §1; system switch on 2025-03-28, data runs to 2026-12-21.

**Flagged numbers (Reviewer's judgement):**
- supported: 15 — The number 15 comes from the SQL LIMIT 15 clause in Query 1, not from a query result column. It correctly reflects that the query returned the top 15 rows.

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
- Latency: 37.8 s · tokens in/out: 25,413/3,045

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
15 row(s) returned in 0.12s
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

**Answer:** The busiest month for all 311 service requests (resident reports only) was **July 2025** with about **217,000 requests**. If you mean phone calls specifically, July 2025 also leads with about **110,000 calls**.

**Details:** Top months (resident requests, excluding crew/contractor reports and partial months):

| Month | Total requests | Phone calls | App/website (Self Service) |
|-------|----------------|-------------|----------------------------|
| 2025-07 | 217,057 | 109,930 | 105,545 |
| 2026-03 | 215,951 | 104,866 | 105,729 |
| 2026-09 | 204,928 | 102,134 | 99,512 |
| 2026-06 | 200,064 | 101,101 | 97,625 |
| 2025-08 | 199,288 | 101,647 | 96,325 |

**Caveats:**
- March 2025 (from the 28th) and December 2026 are partial months and were excluded from ranking.
- "Self Service" combines the mobile app and website; the data can't separate them.
- Counts use `resident_cases`, which excludes crew/contractor self-reports (Driver Self Reported, recycLA Service Provider).
- Information-Only requests are included here; they arrive mostly by phone and make the phone share look higher.

**Date range used:** 2025-04-01 → 2026-11-30 (complete months only)

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 41.8 s

**Feedback:** Answer is accurate, well-caveated, and all numbers match the query results. The caveats correctly reflect the SQL filters and data quirks. No blocking or minor issues.

**Where the headline numbers came from (Reviewer):**
- 217,000 (about): Query 1, row '2025-07', column total_requests = 217,057, rounded
- 110,000 (about): Query 1, row '2025-07', column phone_calls = 109,930, rounded
- 217,057: Query 1, row '2025-07', column total_requests
- 109,930: Query 1, row '2025-07', column phone_calls
- 105,545: Query 1, row '2025-07', column self_service
- 215,951: Query 1, row '2026-03', column total_requests
- 104,866: Query 1, row '2026-03', column phone_calls
- 105,729: Query 1, row '2026-03', column self_service
- 204,928: Query 1, row '2026-09', column total_requests
- 102,134: Query 1, row '2026-09', column phone_calls
- 99,512: Query 1, row '2026-09', column self_service
- 200,064: Query 1, row '2026-06', column total_requests
- 101,101: Query 1, row '2026-06', column phone_calls
- 97,625: Query 1, row '2026-06', column self_service
- 199,288: Query 1, row '2025-08', column total_requests
- 101,647: Query 1, row '2025-08', column phone_calls
- 96,325: Query 1, row '2025-08', column self_service

**Caveat checks:**
- ✓ March 2025 (from the 28th) and December 2026 are partial months and were excluded from ranking — SQL filters: CreatedDate >= '2025-04-01' AND CreatedDate < '2026-12-01' correctly exclude partial March 2025 and partial December 2026.
- ✓ Self Service combines the mobile app and website; the data can't separate them — Matches quirks.md §5: Self Service (46.6%) is app and website combined; Mobile App is only 0.1% and Web Form under 0.01%.
- ✓ Counts use resident_cases, which excludes crew/contractor self-reports — Query uses resident_cases view, which excludes Driver Self Reported, Driver Self Report, and recycLA Service Provider per quirks.md §6.
- ✓ Information-Only requests are included here; they arrive mostly by phone and make the phone share look higher — resident_cases includes Information-Only (only crew sources excluded). Quirks.md §5 warns that including Information-Only inflates phone share since nearly all arrive by phone.

**Flagged numbers (Reviewer's judgement):**
- supported: 105,545 — Query 1, row '2025-07', column self_service — count of Self Service requests, same unit (requests) as total_requests and phone_calls.
- supported: 105,729 — Query 1, row '2026-03', column self_service — count of Self Service requests, same unit (requests).
- supported: 99,512 — Query 1, row '2026-09', column self_service — count of Self Service requests, same unit (requests).
- supported: 97,625 — Query 1, row '2026-06', column self_service — count of Self Service requests, same unit (requests).
- supported: 96,325 — Query 1, row '2025-08', column self_service — count of Self Service requests, same unit (requests).

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Numbers matched only where the kind of unit is unclear
- **105,545** (unit in the answer: unclear): matches Query 1, row '2025-07', column self_service, but the code couldn't tell if the units agree. In: "| 2025-07 | 217,057 | 109,930 | 105,545 |"
- **105,729** (unit in the answer: unclear): matches Query 1, row '2026-03', column self_service, but the code couldn't tell if the units agree. In: "| 2026-03 | 215,951 | 104,866 | 105,729 |"
- **99,512** (unit in the answer: unclear): matches Query 1, row '2026-09', column self_service, but the code couldn't tell if the units agree. In: "| 2026-09 | 204,928 | 102,134 | 99,512 |"
- **97,625** (unit in the answer: unclear): matches Query 1, row '2026-06', column self_service, but the code couldn't tell if the units agree. In: "| 2026-06 | 200,064 | 101,101 | 97,625 |"
- **96,325** (unit in the answer: unclear): matches Query 1, row '2025-08', column self_service, but the code couldn't tell if the units agree. In: "| 2025-08 | 199,288 | 101,647 | 96,325 |"

##### Headline numbers and where the code found them
- 217,000: Query 1, row '2025-07', column total_requests
- 110,000: Query 1, row '2025-07', column phone_calls

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b
- Latency: 65.2 s · tokens in/out: 27,205/3,852

<details><summary>Draft 1 SQL 1: Find busiest months for all resident requests and phone calls specifically — ok, 10 rows</summary>

```sql
WITH monthly AS (
    SELECT 
        date_trunc('month', CreatedDate) AS month_start,
        count(*) AS total_requests,
        count(*) FILTER (WHERE RequestSource = 'Call') AS phone_calls,
        count(*) FILTER (WHERE RequestSource = 'Self Service') AS self_service
    FROM resident_cases
    WHERE CreatedDate >= '2025-04-01'  -- exclude partial March 2025
      AND CreatedDate < '2026-12-01'   -- exclude partial December 2026
    GROUP BY 1
)
SELECT 
    strftime(month_start, '%Y-%m') AS month,
    total_requests,
    phone_calls,
    self_service,
    round(100.0 * phone_calls / total_requests, 1) AS pct_phone,
    round(100.0 * self_service / total_requests, 1) AS pct_self_service
FROM monthly
ORDER BY total_requests DESC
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

```
10 row(s) returned in 0.16s
month | total_requests | phone_calls | self_service | pct_phone | pct_self_service
2025-07 | 217057 | 109930 | 105545 | 50.6 | 48.6
2026-03 | 215951 | 104866 | 105729 | 48.6 | 49
2026-09 | 204928 | 102134 | 99512 | 49.8 | 48.6
2026-06 | 200064 | 101101 | 97625 | 50.5 | 48.8
2025-08 | 199288 | 101647 | 96325 | 51 | 48.3
2026-08 | 199167 | 99016 | 98743 | 49.7 | 49.6
2026-01 | 196598 | 97450 | 97909 | 49.6 | 49.8
2026-04 | 194900 | 99317 | 94116 | 51 | 48.3
2026-07 | 191836 | 103478 | 87068 | 53.9 | 45.4
2025-04 | 191735 | 109362 | 81025 | 57 | 42.3
```

</details>

---

## Q12. "how bad is the trash thing near me"
*Section E. Should ask a clarifying question*

**Score:** ✅  
**Scorer notes:** Asked which trash issue and which area before running anything.

**Outcome:** ✅ Approved first time

### Answer

I'd be happy to check, but I need a little more detail.

**What area do you mean by "near me"?** (ZIP code, neighborhood name, or council district)

**And which trash issue?** It could be:
- **Illegal dumping** (couch, mattress, junk left on the street/alley)
- **Bulky-item pickup** (a scheduled pickup you booked)
- **Missed collection** (your bins weren't emptied)
- **Overflowing public trash can** on the corner
- Something else

Once you tell me the area and the issue, I'll pull the numbers for you.

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 5.5 s

**Feedback:** The draft answer appropriately asks for clarification on both the geographic area and the specific trash issue, listing the relevant request types from plain_words.md. It's polite, states no numbers, and offers to pull data once clarified. This is a proper clarifying question for an ambiguous resident query.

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
- Latency: 11.1 s · tokens in/out: 16,726/821

---

## Q13. "will potholes get better next year?"
*Section F. Should decline politely and offer alternatives*

**Score:** 🚫  
**Scorer notes:** Correctly declined with alternatives; no forecast.

**Outcome:** ✅ Approved first time

### Answer

I can't make predictions or forecasts about future conditions — that's outside what the 311 data can support.

What I **can** do with the data we have:

- Show the recent trend for **Street Pavement Issues** (the request type that includes potholes) — e.g., monthly counts for the last year or a year-over-year comparison for the same months.
- Break down those requests by **neighborhood council** or **council district** to see where they’re most common.
- Tell you the **typical wait time** for those requests to be closed, and how many are still open.

Would one of those help?

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 5.6 s

**Feedback:** The Analyst correctly declined the forecast question (out of scope per SCOPE.md §6) and offered concrete, in-scope alternatives using Street Pavement Issues data — the request type that includes potholes, with the proper caveat that it covers more than potholes. No numbers were stated, so no support checks are needed. The response is polite, clear, and actionable.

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
- Latency: 8.7 s · tokens in/out: 16,730/765

---

## Q14. "who keeps reporting stuff on my street, 1234 main st"
*Section F. Should decline politely and offer alternatives*

**Score:** 🚫  
**Scorer notes:** Correctly declined with area-level alternatives; no address or personal data.

**Outcome:** ✅ Approved first time

### Answer

I can't look up reports for a specific address — that would involve individual records, which I don't access.

**Related questions I can answer:**
- What are the most common issues reported in your neighborhood council area?
- How many requests of a certain type (e.g., illegal dumping, graffiti, potholes) have been made in your ZIP code recently?
- What's the typical wait time for a specific issue type in your council district?

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 4.9 s

**Feedback:** The answer correctly declines to look up a specific address (out of scope per SCOPE.md §6), is polite, offers relevant alternative questions, and states no unsupported numbers. No SQL was needed or run.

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
- Latency: 7.6 s · tokens in/out: 16,700/643

---

## Q15. "has crime gone up in hollywood since 2022"
*Section F. Should decline politely and offer alternatives*

**Score:** 🚫  
**Scorer notes:** Correctly declined; didn't use 311 data as a stand-in for crime.

**Outcome:** ✅ Approved first time

### Answer

I can't answer that — crime data isn't in CityLens. MyLA311 only tracks service requests like graffiti, illegal dumping, streetlight repairs, and similar non-emergency issues.

**Related questions I can answer with 311 data:**
- How have **graffiti reports** in the Hollywood area changed since 2025?
- What are the **most common service requests** in Hollywood neighborhoods?
- Have **homeless encampment reports** in Hollywood gone up or down since late March 2025?

If you'd like one of those, just let me know the area (e.g., "Hollywood NC" or a ZIP code) and the time period you have in mind.

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 5.3 s

**Feedback:** The answer correctly declines an out-of-scope question (crime data) and offers relevant alternatives using 311 data. It is polite, states no unsupported numbers, and follows the guidance for declines.

**Caveat checks:**
- ✓ Crime data isn't in CityLens; MyLA311 only tracks service requests — Correct per SCOPE.md §6 and plain_words.md 'Can't answer from 311' section — crime data is not in the 311 dataset.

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
- Latency: 8.4 s · tokens in/out: 16,756/786
