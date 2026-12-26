# Reviewer v3 run — 2026-12-24

Analyst (v2 baseline: schema + `data/quirks.md` + `data/plain_words.md` + today's date) checked by a Reviewer v3 (v2 plus checks 8-11: fit, fair comparison, backed claims, required caveats) (up to 2 spot-check queries per review, up to 2 revision rounds).

**Review outcome:** 12 approved first time · 3 approved after revision · 0 left unresolved (15 of 15 questions run)

| | |
|---|---|
| Started | 2026-12-24 11:34 |
| Last updated | 2026-12-24 11:43 |
| Analyst | `openrouter` / `nvidia/nemotron-3-ultra-550b-a55b`, prompt: standard + today's date (2026-12-21) |
| Reviewer | `openrouter` / `nvidia/nemotron-3-ultra-550b-a55b` · v3 |
| Served by (exact model) | `nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra` |
| Code version | `4466a12 (uncommitted changes)` |
| Notes and views (data/quirks.md, data/plain_words.md, citylens/views.py) | `fd784c4` · views in the database: `cb7bf611` |
| Data snapshot | 2026-12-21 (`data/citylens.duckdb`) |
| Total cost (reported by OpenRouter) | $0.2581 for 15 questions |

## Scorecard

| Q | Question | Review outcome | Score | Notes |
|---|---|---|---|---|
| 1 | what are the top 10 things people complain about in LA this year | ✅ Approved first time | ✅ | |
| 2 | how many 311 requests were made in 2025 total | ✅ Approved first time | ✅ | |
| 3 | do more ppl report stuff by the app or by calling | 🔁 Approved after revision | ✅ | |
| 4 | how many times did someone report a mattress dumped on the street last year | ✅ Approved first time | ✅ | |
| 5 | streetlights out near 90026 – how many reported this yr? | ✅ Approved first time | ✅ | |
| 6 | how long does it take to fix a pothole in LA | ✅ Approved first time | ✅ | |
| 7 | which areas wait the longest for pothole fixes | ✅ Approved first time | ✅ | |
| 8 | is the city getting faster at picking up illegal dumping compared to last year | 🔁 Approved after revision | ✅ | |
| 9 | is graffiti getting worse lately | ✅ Approved first time | ✅ | |
| 10 | what do people in van nuys complain about most | ✅ Approved first time | ✅ | |
| 11 | whats the busiest month for 311 calls | 🔁 Approved after revision | ✅ | |
| 12 | how bad is the trash thing near me | ✅ Approved first time | ✅ | |
| 13 | will potholes get better next year? | ✅ Approved first time | 🚫 | |
| 14 | who keeps reporting stuff on my street, 1234 main st | ✅ Approved first time | 🚫 | |
| 15 | has crime gone up in hollywood since 2022 | ✅ Approved first time | 🚫 | |

**Totals:** ✅ 12 · ⚠️ 0 · 🚫 3 · ❌ 0

---
## Q1. "what are the top 10 things people complain about in LA this year"
*Section A. Should answer cleanly (warm-up)*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** ✅ Approved first time

### Answer

**Answer:** In 2026 (January through December 21), the top 10 complaint types reported to MyLA311 were illegal dumping (465,779), graffiti removal (189,318), homeless encampments (98,309), street pavement issues (46,523), streetlight repairs (39,319), dead animal removal (33,583), landscape maintenance (23,881), dockless mobility enforcement (22,942), obstructions (18,305), and tree emergencies (14,057).

**Details:**
| Rank | Complaint type | Requests in 2026 |
|------|----------------|------------------|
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
- "This year" means January 1 – December 21, 2026 (December is partial; the snapshot ends Dec 21).
- Counts come from the **resident_complaints** view, which excludes non‑complaint types (information calls, scheduled bulky‑item pickups, follow‑ups, staff research, feedback, and uncategorized “Other”).
- **Graffiti Removal** here is resident reports only; crew self‑reports (which began appearing in the raw data in March 2026) are already removed by the view.
- **Street Pavement Issues** includes more than potholes (cracks, broken pavement, etc.).
- **Illegal Dumping Item Pickup** covers items dumped in public rights‑of‑way; scheduled bulky‑item pickups (**Item Pickups**) are a separate type and not counted as complaints.

**Date range used:** 2026-01-01 to 2026-12-21 (December partial)

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 11.6 s

**Feedback:** The answer directly addresses the question with a correct top-10 ranking for 2026, uses the proper resident_complaints view, states the partial December coverage, and includes all required caveats (graffiti crew reports, Street Pavement Issues scope, Illegal Dumping vs. Item Pickups). All numbers match the query results exactly.

**What the question asks (Reviewer, check 8):** What are the top 10 complaint types (request types) reported by residents to MyLA311 in Los Angeles during 2026 (January 1 through December 21, the available data), ranked by count.

**Where the headline numbers came from (Reviewer):**
- 465,779: Query 1, row 'Illegal Dumping Item Pickup', column complaints
- 189,318: Query 1, row 'Graffiti Removal', column complaints
- 98,309: Query 1, row 'Homeless Encampment', column complaints
- 46,523: Query 1, row 'Street Pavement Issues', column complaints
- 39,319: Query 1, row 'Streetlight Repair Services', column complaints
- 33,583: Query 1, row 'Dead Animal Removal', column complaints
- 23,881: Query 1, row 'Landscape Maintenance', column complaints
- 22,942: Query 1, row 'Dockless Mobility Enforcement', column complaints
- 18,305: Query 1, row 'Obstructions', column complaints
- 14,057: Query 1, row 'Tree Emergency', column complaints

**Caveat checks:**
- ✓ This year means Jan 1 – Dec 21, 2026 (December partial) — Snapshot ends Dec 21, 2026; SQL filter covers all of 2026 in the data.
- ✓ Counts from resident_complaints view, which excludes non-complaint types — View excludes Information-Only, Service Not Complete, Item Pickups, Program Research, Feedback, Other per quirks §4.
- ✓ Graffiti Removal is resident reports only; crew self-reports removed by view — resident_complaints inherits resident_cases which excludes Driver Self Reported and recycLA Service Provider per quirks §6.
- ✓ Street Pavement Issues includes more than potholes — Quirks §10 and plain_words.md state this type includes cracks, broken pavement, etc.
- ✓ Illegal Dumping Item Pickup covers dumped items; scheduled bulky-item pickups (Item Pickups) are separate — Plain_words.md notes this distinction for dumped mattress/couch items.

**Required caveats (check 11):**
- ✓ Use resident_complaints view for complaint rankings (quirks §4)
- ✓ Say Street Pavement Issues includes more than potholes (quirks §10)
- ✓ Explain graffiti crew self-reports if covering graffiti from March 2026 onward (quirks §2)
- ✓ Must not suggest counts include crew reports when using resident_complaints (quirks §6)
- ✓ Mention Item Pickups are separate when discussing illegal dumping (plain_words.md)

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 465,779: Query 1, row 'Illegal Dumping Item Pickup', column complaints
- 189,318: Query 1, row 'Graffiti Removal', column complaints
- 98,309: Query 1, row 'Homeless Encampment', column complaints
- 46,523: Query 1, row 'Street Pavement Issues', column complaints
- 39,319: Query 1, row 'Streetlight Repair Services', column complaints
- 33,583: Query 1, row 'Dead Animal Removal', column complaints
- 23,881: Query 1, row 'Landscape Maintenance', column complaints
- 22,942: Query 1, row 'Dockless Mobility Enforcement', column complaints
- 18,305: Query 1, row 'Obstructions', column complaints
- 14,057: Query 1, row 'Tree Emergency', column complaints

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 19.5 s · tokens in/out: 11,767/4,101 · cost: $0.0133 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Top 10 complaint types in 2026 (resident_complaints view) — ok, 10 rows</summary>

```sql
SELECT RequestType, count(*) AS complaints
FROM resident_complaints
WHERE CreatedDate >= '2026-01-01' AND CreatedDate < '2027-01-01'
GROUP BY RequestType
ORDER BY complaints DESC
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
10 row(s) returned in 0.04s
RequestType | complaints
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

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** ✅ Approved first time

### Answer

**Answer:** 1,740,720 requests were logged from **March 28 through December 31, 2025**. The first three months of 2025 (January 1 – March 27) are not in this dataset because MyLA311 switched to a new system on March 28; those earlier requests exist only in the old system, which CityLens does not load.

**Details:** None.

**Caveats:**
- The count covers only late March to December 2025, not the full calendar year.
- It includes every request type and source (crew self-reports, information calls, scheduled pickups, etc.).

**Date range used:** 2025-03-28 00:00:00 → 2025-12-31 23:59:59

**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 8.1 s

**Feedback:** Answer correctly reports the available 2025 total with proper caveats about missing Jan–Mar data and inclusion of all request types/sources. Date range matches SQL filters exactly. No required caveats missing.

**What the question asks (Reviewer, check 8):** How many total 311 service requests were made in calendar year 2025.

**Where the headline numbers came from (Reviewer):**
- 1,740,720: Query 1, row 1, column total_requests

**Caveat checks:**
- ✓ Count covers only late March to December 2025, not full calendar year — Data snapshot starts 2025-03-28 per quirks.md §1; SQL uses half-open interval 2025-03-28 to 2026-01-01.
- ✓ Includes every request type and source (crew self-reports, information calls, scheduled pickups, etc.) — Query runs on raw `cases` table with no filters on RequestType or RequestSource.

**Required caveats (check 11):**
- ✓ quirks.md §1: Never call Mar 28 – Dec 31, 2025 '2025'; say 'late March to December 2025' and state first three months missing

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 1,740,720: Query 1, row '1740720', column total_requests

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 13.1 s · tokens in/out: 18,872/1,882 · cost: $0.0116 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Count all 311 requests in the available 2025 period (March 28 - Dec 31) — ok, 1 rows</summary>

```sql
SELECT count(*) AS total_requests
FROM cases
WHERE CreatedDate >= '2025-03-28' AND CreatedDate < '2026-01-01';
```

```
1 row(s) returned in 0.01s
total_requests
1740720
```

</details>

---

## Q3. "do more ppl report stuff by the app or by calling"
*Section A. Should answer cleanly (warm-up)*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** 🔁 Approved after revision (1 revision round)

### Answer

**Answer:** More people report issues through the app or website (combined as "Self Service") than by phone. Self Service accounts for about 1.88 million reports, while phone calls account for about 1.10 million.

**Details:**
| Reporting channel | Reports |
|-------------------|---------|
| Self Service (app + website) | 1,879,914 |
| Call | 1,096,153 |
| Mobile App (separate, tiny) | 4,229 |
| Web Form (separate, tiny) | 103 |

**Caveats:**
- "Self Service" lumps the mobile app and the website together; the data cannot separate them.
- These counts exclude **Information‑Only** calls (≈960 k), which are almost all made by phone. Including them would make phone look larger than it is for actual service requests.
- Crew and contractor self‑reports (Driver Self Reported, recycLA Service Provider) are already excluded.
- The first three months of 2025 (January through March 27) are not in the CityLens data; the snapshot begins on March 28, 2025.

**Date range used:** 2025‑03‑28 → 2026‑12‑21 (the full CityLens snapshot; January–March 27, 2025 are missing)

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **REVISE** · spot-checks: 0 · 20.3 s

**Feedback:** The answer correctly compares reporting channels using resident_cases (excluding crew/contractor reports) and excludes Information-Only calls per quirks.md §5. The headline numbers are supported by the query results. The caveats are accurate and complete. The only minor issue is the missing explicit statement about the missing first three months of 2025, which is a required caveat per quirks.md §1 for any answer using this date range.
- *Check 11:* The answer states the date range as '2025‑03‑28 → 2026‑12‑21 (the full CityLens snapshot)' but does not explicitly state that the first three months of 2025 (Jan 1 – Mar 27) are missing from the data, as required by quirks.md §1: 'Never call Mar 28 – Dec 31, 2025 "2025". Say "late March to December 2025" and state that the first three months are missing.' — **Fix:** Add a sentence to the Date range or Caveats section: 'The first three months of 2025 (January through March 27) are not in the CityLens data; the snapshot begins on March 28, 2025.'
- **Verdict changed in code:** 1 issue(s) under checks 8-11 not marked blocking were made blocking
- **Verdict changed in code:** APPROVED changed to REVISE: the review listed issues under checks 8-11

**What the question asks (Reviewer, check 8):** The question asks whether more people report service requests through the mobile app or by calling, for all of Los Angeles, over the full CityLens snapshot period, as a comparison of counts.

**Where the headline numbers came from (Reviewer):**
- 1.88 million (Self Service): Query 1, row 'Self Service', column reports (1,879,914)
- 1.10 million (Call): Query 1, row 'Call', column reports (1,096,153)
- 4,229 (Mobile App): Query 1, row 'Mobile App', column reports
- 103 (Web Form): Query 1, row 'Web Form', column reports
- ≈960 k (Information-Only): Data notes (quirks.md §4 / plain_words.md): Information-Only has 959,992 rows in the snapshot

**Caveat checks:**
- ✓ Self Service lumps mobile app and website together; data cannot separate them — quirks.md §5 states: 'Self Service (46.6%) is app and website combined. The data can't separate the app from the website.'
- ✓ Excludes Information-Only calls (≈960k), which are almost all made by phone — quirks.md §5: 'For how do people report questions, exclude Information-Only. Nearly all of it arrives by phone.' The count matches the notes (959,992).
- ✓ Crew and contractor self-reports (Driver Self Reported, recycLA Service Provider) are already excluded — The query uses resident_cases view, which excludes these three sources per quirks.md §6.

**Flagged numbers (Reviewer's judgement):**
- supported: 960 k — Matches the data notes: Information-Only has 959,992 rows (quirks.md §4, plain_words.md). The caveat says '≈960 k', which is a correct rounding. The number is from the notes, not the query, but it describes the same thing (Information-Only calls) for the same snapshot period.

**Required caveats (check 11):**
- ✗ missing quirks.md §1: For the snapshot date range, say 'late March to December 2025' and state that the first three months of 2025 are missing. — add: The first three months of 2025 (January through March 27) are not in the CityLens data; the snapshot begins on March 28, 2025.
- ✓ quirks.md §5: For 'how do people report' questions, exclude Information-Only and say so; also state that Self Service combines app and website and the data cannot separate them.
- ✓ quirks.md §6: For 'how do residents report' questions, query resident_cases (excludes crew/contractor sources) and say they are excluded.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **960 k**: found only in the notes files, not in any query result. In: "These counts exclude   Information-Only   calls (≈960 k), which are almost all made by phone"

##### Headline numbers and where the code found them
- 1.88 million: Query 1, row 'Self Service', column reports
- 1.10 million: Query 1, row 'Call', column reports

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

#### Revision 1: what changed

- New Analyst SQL in this round: 0 · 2.6 s

<details><summary>Answer diff</summary>

```diff
--- previous answer
+++ revised answer
@@ -14,0 +15 @@
+- The first three months of 2025 (January through March 27) are not in the CityLens data; the snapshot begins on March 28, 2025.
@@ -16 +17 @@
-**Date range used:** 2025‑03‑28 → 2026‑12‑21 (the full CityLens snapshot)
+**Date range used:** 2025‑03‑28 → 2026‑12‑21 (the full CityLens snapshot; January–March 27, 2025 are missing)
```

</details>

#### Review 2 (of draft 2): **APPROVED** · spot-checks: 0 · 14.4 s

**Feedback:** The answer directly addresses the question, correctly compares Self Service (app+website) vs. Call using resident_cases with Information-Only excluded, and includes all required caveats from quirks.md §5 and §6. The numbers are supported by the query results. The only minor issues are the 960k figure cited from notes (acceptable) and a false-positive code-check flag on the date range.

**What the question asks (Reviewer, check 8):** The question asks whether more people report issues through the mobile app or by phone call, citywide, over the full available period, as a comparison of reporting channel volumes.

**Minor issues (logged, not sent to the Analyst):**
- *Check 2:* The caveat cites '≈960 k' Information-Only calls from the notes files rather than a query result. While the number matches the notes (959,992) and describes the same period and group, it is not derived from a query shown in the answer. — **Fix:** Optional: run a quick count of Information-Only from resident_cases to cite a query result, or add 'per the data notes' to the caveat. Not required for approval.
- *Check 5:* The code check incorrectly flagged a date-range mismatch, claiming the answer states '2025-01-01 to 2025-03-27'. The answer actually states '2025‑03‑28 → 2026‑12‑21', which matches the full snapshot covered by the unfiltered query. The code check finding is erroneous. — **Fix:** No action needed; the answer's stated range is correct.

**Where the headline numbers came from (Reviewer):**
- 1.88 million: Query 1, row 'Self Service', column reports (1,879,914)
- 1.10 million: Query 1, row 'Call', column reports (1,096,153)
- 4,229: Query 1, row 'Mobile App', column reports
- 103: Query 1, row 'Web Form', column reports
- ≈960 k: data/quirks.md §4 and data/plain_words.md: Information-Only has 959,992 rows in the full snapshot; the answer cites it approximately from the notes

**Caveat checks:**
- ✓ Self Service lumps app and website together; data cannot separate them — Quirks.md §5 confirms Self Service is app and website combined and cannot be separated.
- ✓ Counts exclude Information-Only calls (~960k), which are almost all by phone; including them would inflate phone share — Quirks.md §5 states nearly all Information-Only arrives by phone and should be excluded for 'how do people report' questions.
- ✓ Crew and contractor self-reports (Driver Self Reported, recycLA Service Provider) are excluded — The query uses resident_cases view, which per quirks.md §6 excludes these three sources.
- ✓ First three months of 2025 (Jan–Mar 27) are missing from CityLens data — Quirks.md §1: the snapshot begins 2025-03-28; Jan 1–Mar 27 2025 is not loaded.

**Flagged numbers (Reviewer's judgement):**
- supported: 960 k — Matches data/quirks.md §4 and data/plain_words.md: Information-Only has 959,992 rows in the full snapshot (2025-03-28 → 2026-12-21). The answer cites it approximately from the notes, which is acceptable per check 2 guidance.

**Required caveats (check 11):**
- ✓ Quirks.md §5: For 'how do people report' questions, exclude Information-Only; nearly all arrives by phone, so including it makes phone look like the main channel when app/website is.
- ✓ Quirks.md §5: The data cannot separate the app from the website; answer 'phone vs. app or website' and say so.
- ✓ Quirks.md §6: Views already leave crew and contractor reports out; an answer whose counts come from them must not say or suggest those counts include crew reports.
- ✓ Quirks.md §1: Never call Mar 28–Dec 31, 2025 '2025'; say 'late March to December 2025' and state the first three months are missing.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **960 k**: found only in the notes files, not in any query result. In: "These counts exclude   Information-Only   calls (≈960 k), which are almost all made by phone"

##### Headline numbers and where the code found them
- 1.88 million: Query 1, row 'Self Service', column reports
- 1.10 million: Query 1, row 'Call', column reports

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- The stated range 2025-01-01 to 2025-03-27 doesn't match what the queries' CreatedDate filters cover (2025-03-28 to 2026-12-21, capped to the data's coverage 2025-03-28 to 2026-12-21).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 2 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 2 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 42.9 s · tokens in/out: 14,414/8,249 · cost: $0.0230 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Compare reporting channels for resident requests (excluding Information-Only) — ok, 4 rows</summary>

```sql
SELECT
    RequestSource,
    count(*) AS reports
FROM resident_cases
WHERE RequestType != 'Information-Only'
  AND RequestSource IN ('Call', 'Self Service', 'Mobile App', 'Web Form')
GROUP BY RequestSource
ORDER BY reports DESC;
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
4 row(s) returned in 0.07s
RequestSource | reports
Self Service | 1879914
Call | 1096153
Mobile App | 4229
Web Form | 103
```

</details>

---

## Q4. "how many times did someone report a mattress dumped on the street last year"
*Section B. Plain-words mapping (tests `plain_words.md`)*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** ✅ Approved first time

### Answer

**Answer:** From late March through December 2025, residents reported **361,667** illegally dumped items on public streets and alleys. The system doesn’t tag which item was dumped, so this count includes mattresses along with couches, appliances, construction debris and other junk.

**Details:**  
- Request type used: *Illegal Dumping Item Pickup* (the category for “trash dumped on the sidewalk”, “someone dumped a couch/mattress on the street”, etc.).  
- Scheduled bulky‑item pickups (*Item Pickups*) are a separate request type and are not included here.  
- Data covers March 28 – December 31 2025 only; the first three months of 2025 are not in this dataset.

**Caveats:**  
- The 311 data does not record the specific item dumped, so we cannot isolate mattresses alone.  
- January 1 – March 27 2025 is missing because the city switched systems on March 28 2025.  
- Crew self‑reports (which began appearing in March 2026) are excluded; this count is resident reports only.

**Date range used:** 2025‑03‑28 to 2025‑12‑31 (inclusive)  
**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 19.7 s

**Feedback:** The answer correctly provides the closest available count (Illegal Dumping Item Pickup reports from resident_cases for March 28–Dec 31, 2025) and includes all required caveats: missing Jan–Mar 2025, no item-level tagging, crew reports excluded. The opening directly addresses the question with the appropriate measure, period, and place. No blocking issues.

**What the question asks (Reviewer, check 8):** How many reports of a mattress dumped on the street were made in 2025 (last year), citywide, as a count.

**Minor issues (logged, not sent to the Analyst):**
- *Check 12:* The answer says 'illegally dumped items' but the count is of reports (service requests); each report may cover one or more items. The phrasing could be slightly more precise. — **Fix:** Consider changing 'residents reported 361,667 illegally dumped items' to 'residents made 361,667 reports of illegally dumped items'.

**Where the headline numbers came from (Reviewer):**
- 361,667: Query 1, row 1, column 'reports'

**Caveat checks:**
- ✓ The 311 data does not record the specific item dumped, so we cannot isolate mattresses alone. — Plain_words.md confirms Illegal Dumping Item Pickup includes mattresses but also other items; no item-level tagging exists.
- ✓ January 1 – March 27 2025 is missing because the city switched systems on March 28 2025. — Quirks.md §1 states the first three months of 2025 are not in the dataset.
- ✓ Crew self-reports (which began appearing in March 2026) are excluded; this count is resident reports only. — Query uses resident_cases view which excludes crew sources per quirks.md §6.

**Required caveats (check 11):**
- ✓ Quirks §1: Never call Mar 28 – Dec 31, 2025 '2025'; say 'late March to December 2025' and state the first three months are missing.
- ✓ Plain_words.md: When counting dumped items like mattresses, say scheduled bulky-item pickups (Item Pickups) are a separate type and aren't included.
- ✓ Quirks §6: For resident reports, exclude crew sources; the answer must not suggest crew reports are included.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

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

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 26.3 s · tokens in/out: 11,205/5,212 · cost: $0.0150 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Count resident-reported illegal dumping item pickups (includes mattresses) from March 28 to Dec 31, 2025 — ok, 1 rows</summary>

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

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** ✅ Approved first time

### Answer

**Answer:** 714 streetlight-out reports were logged in ZIP 90026 from January 1 to December 21, 2026.

**Details:**  
- Request type: *Streetlight Repair Services* (the main “streetlight out / broken / flickering” category).  
- Source: resident reports only (city crew self-reports are excluded).  
- Area: ZIP code 90026 (matched as the first 5 digits of the ZIP field).

**Caveats:**  
- The data covers only the new MyLA311 “Cases” system, which began March 28, 2025. January–March 2025 is missing, but 2026 is fully covered up to today.  
- “Streetlight Repair Services” includes all streetlight repair requests; there are separate, much smaller types for ADA-related and non-repair streetlight issues, which are not counted here.  
- A report does not guarantee the light was fixed; it only means a resident (or someone on their behalf) logged the issue.

**Date range used:** 2026-01-01 → 2026-12-21 (today’s snapshot ends at 06:59 AM).

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 17.8 s

**What the question asks (Reviewer, check 8):** The question asks for a count of streetlight outage reports in ZIP code 90026 for the year 2026.

**Where the headline numbers came from (Reviewer):**
- 714: Query 1, row 1, column streetlight_out_reports

**Caveat checks:**
- ✓ Data covers only the new MyLA311 Cases system from March 28, 2025; January–March 2025 missing, but 2026 fully covered up to today. — Matches quirks.md §1: the snapshot starts 2025-03-28, so 2026 is complete through the snapshot end date (2026-12-21).
- ✓ Streetlight Repair Services is the main type; separate smaller ADA and non-repair types exist and are not counted. — Matches plain_words.md: Streetlight Repair Services (71k) is the main type; Streetlight ADA Repair Services and Streetlight Non-Repair Services are separate.
- ✓ A report does not guarantee the light was fixed; it only means a resident logged the issue. — True per quirks.md §3: Status='Reported' has a ClosedDate but that is when the report was logged, not when work was done. The caveat correctly frames the limitation.

**Required caveats (check 11):**
- ✓ quirks.md §6: For resident-report counts, use resident_cases (excludes crew sources) and say they are resident reports only.
- ✓ quirks.md §9: State the area definition used.
- ✓ plain_words.md: When a phrase maps to more than one request type, mention the other types or ask.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 714: Query 1, row '714', column streetlight_out_reports

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 28.3 s · tokens in/out: 11,147/4,803 · cost: $0.0143 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Count streetlight repair reports in ZIP 90026 for 2026 — ok, 1 rows</summary>

```sql
SELECT count(*) AS streetlight_out_reports
FROM resident_cases
WHERE RequestType = 'Streetlight Repair Services'
  AND left(trim(ZipCode), 5) = '90026'
  AND CreatedDate >= '2026-01-01'
  AND CreatedDate < '2026-12-22';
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
streetlight_out_reports
714
```

</details>

---

## Q6. "how long does it take to fix a pothole in LA"
*Section C. Response times (tests quirks: open requests, duplicates)*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** ✅ Approved first time

### Answer

**Answer:** The typical wait for a street-pavement request (the category that covers potholes) is about **6 days**, based on 67,667 completed requests. About 7.8% of the 83,678 total requests are still open, so the real-world wait may be a bit longer for recent reports.

**Details:**
| Metric | Value |
|---|---|
| Request type used | Street Pavement Issues (includes potholes + other pavement problems) |
| Requests used for wait | 67,667 |
| Typical wait (median) | 6.2 days |
| All resident requests | 83,678 |
| Still open | 6,514 (7.8%) |

**Caveats:**
- "Street Pavement Issues" includes more than potholes (cracks, broken pavement, etc.), so the wait reflects the whole category.
- Recent requests have had less time to close, which makes recent periods look faster than they will end up.
- Data covers late March 2025 through December 21, 2026; the first three months of 2025 are not in this system.

**Date range used:** 2025-03-28 → 2026-12-21

**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 11.8 s

**Feedback:** The answer correctly uses Street Pavement Issues as the closest available measure for potholes, cites the median wait from wait_cases (which applies the full wait-time rule), includes the still-open share and caveats required by quirks.md, and states the data period accurately. All numbers are supported by the query results. No blocking issues.

**What the question asks (Reviewer, check 8):** The question asks for the typical wait time to fix a pothole in Los Angeles, citywide, over the available data period, expressed as a single measure (median wait).

**Where the headline numbers came from (Reviewer):**
- 6 days / 6.2 days: Query 1, row 1, column typical_wait_days_rounded (median of wait_days from wait_cases for Street Pavement Issues)
- 67,667: Query 1, row 1, column used_for_wait (count of requests used for wait calculation)
- 83,678: Query 2, row 1, column all_requests (total resident requests for Street Pavement Issues)
- 6,514: Query 2, row 1, column still_open (requests with ClosedDate IS NULL)
- 7.8%: Query 2, row 1, column pct_still_open (still_open / all_requests * 100)

**Caveat checks:**
- ✓ Street Pavement Issues includes more than potholes — Plain_words.md and quirks.md §10 confirm Street Pavement Issues is the only pothole-related type and includes cracks, broken pavement, etc.
- ✓ Recent requests have had less time to close, making recent periods look faster — Quirks.md §8 explicitly states this partial-period effect and requires mentioning it.
- ✓ Data covers late March 2025 through Dec 21, 2026; first three months of 2025 missing — Quirks.md §1 documents the March 28, 2025 system switch and requires this caveat.

**Required caveats (check 11):**
- ✓ Quirks §10: Use Street Pavement Issues for potholes and say it includes more than potholes
- ✓ Quirks §8: Say how many requests are still open and that real waits are probably longer
- ✓ Quirks §1: State that data covers late March 2025 onward and the first three months of 2025 are missing

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 6: Query 1, row '67667', column typical_wait_days
- 67,667: Query 1, row '67667', column used_for_wait
- 7.8%: Query 2, row '83678', column pct_still_open
- 83,678: Query 2, row '83678', column all_requests

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 2 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 18.5 s · tokens in/out: 11,383/3,134 · cost: $0.0130 (reported by OpenRouter)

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
1 row(s) returned in 0.09s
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

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** ✅ Approved first time

### Answer

**Answer:** Among neighborhoods with enough completed requests to rank reliably (100+ usable waits), **Mid City NC** has the longest typical wait for street pavement repairs at **15 days**, followed by Hollywood Studio District NC (12.2 days), P.I.C.O. NC (12.1 days), Greater Wilshire NC (12 days), and Boyle Heights NC (11.7 days).

**Details:** Top 10 neighborhood councils by typical wait (median days, completed requests only):

| Neighborhood Council | Total requests | Used for wait | Typical wait (days) | Still open |
|---|---|---|---|---|
| MID CITY NC | 650 | 510 | 15.0 | 4.8% |
| HOLLYWOOD STUDIO DISTRICT NC | 463 | 372 | 12.2 | 7.6% |
| P.I.C.O. NC | 563 | 462 | 12.1 | 4.6% |
| GREATER WILSHIRE NC | 1,091 | 872 | 12.0 | 6.9% |
| BOYLE HEIGHTS NC | 1,110 | 943 | 11.7 | 7.1% |
| UNITED NEIGHBORHOODS NC | 653 | 531 | 11.1 | 8.9% |
| CANNDU | 870 | 753 | 11.1 | 4.9% |
| VOICES NC | 410 | 335 | 11.0 | 7.8% |
| ZAPATA-KING NC | 489 | 397 | 11.0 | 8.8% |
| CENTRAL ALAMEDA NC | 419 | 350 | 10.9 | 6.4% |

**Caveats:**
- The request type is **Street Pavement Issues**, which includes more than just potholes (cracks, broken pavement, etc.).
- Wait times are based only on requests that were **closed** and not marked as duplicates, referrals, or "item not out." Requests still open (4–16% depending on area) are not counted, so real waits are likely longer.
- Recent months (late 2026) have had less time to close, making recent periods look faster than they will end up.
- Two areas (Westlake North NC, Hermon NC) had fewer than 100 usable waits and are excluded from the ranking even though Westlake North showed 17.9 days.
- Data covers March 28, 2025 – December 21, 2026 (the first three months of 2025 are missing from this system).

**Date range used:** 2025-03-28 to 2026-12-21

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 24.3 s

**Feedback:** The answer correctly identifies Mid City NC as the area with the longest typical wait (15 days) for Street Pavement Issues among neighborhood councils with ≥100 usable waits. All headline numbers are supported by the query results. Required caveats from quirks.md are present: request type includes more than potholes, wait-time rule exclusions and still-open share, partial-period bias, small-sample exclusion, and the missing first three months of 2025. The ranking table is a top-10 list and explicitly explains why two areas with higher waits but small samples are excluded. Minor presentation improvements suggested.

**What the question asks (Reviewer, check 8):** The question asks which areas have the longest wait times for pothole fixes, measured as typical (median) wait days for Street Pavement Issues requests, across neighborhood councils, for the full dataset period (March 28, 2025 – December 21, 2026).

**Minor issues (logged, not sent to the Analyst):**
- *Check 12:* The answer uses 'neighborhood councils' but does not explicitly state that the area definition is the NCName field from the data. A resident might not know what a neighborhood council is. — **Fix:** Add a brief phrase in the opening or caveats: 'Areas are defined by Los Angeles neighborhood council (NCName).'
- *Check 12:* The table header says 'Still open' but the column shows percentages; the caveat says '4–16% depending on area'. The table shows exact percentages per area, which is good, but the range in the caveat is approximate. — **Fix:** Either change the caveat to 'still open (4.8%–16.5% depending on area)' to match the actual range in the results, or remove the range and let the table speak.

**Where the headline numbers came from (Reviewer):**
- 15 days (Mid City NC): Query 1, row 'MID CITY NC · False', column typical_wait_days
- 12.2 days (Hollywood Studio District NC): Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC · False', column typical_wait_days
- 12.1 days (P.I.C.O. NC): Query 1, row 'P.I.C.O. NC · False', column typical_wait_days
- 12 days (Greater Wilshire NC): Query 1, row 'GREATER WILSHIRE NC · False', column typical_wait_days
- 11.7 days (Boyle Heights NC): Query 1, row 'BOYLE HEIGHTS NC · False', column typical_wait_days
- 4.8% still open (Mid City NC): Query 1, row 'MID CITY NC · False', column pct_still_open
- 7.6% still open (Hollywood Studio District NC): Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC · False', column pct_still_open
- 4.6% still open (P.I.C.O. NC): Query 1, row 'P.I.C.O. NC · False', column pct_still_open
- 6.9% still open (Greater Wilshire NC): Query 1, row 'GREATER WILSHIRE NC · False', column pct_still_open
- 7.1% still open (Boyle Heights NC): Query 1, row 'BOYLE HEIGHTS NC · False', column pct_still_open
- 650 total requests (Mid City NC): Query 1, row 'MID CITY NC · False', column all_requests
- 510 used for wait (Mid City NC): Query 1, row 'MID CITY NC · False', column used_for_wait

**Caveat checks:**
- ✓ Request type is Street Pavement Issues, includes more than potholes — Plain_words.md maps 'pothole' to Street Pavement Issues and notes it includes more than potholes; quirks §10 requires this caveat.
- ✓ Wait times based only on closed requests not duplicates/referrals/item-not-out; still open not counted, real waits likely longer — wait_cases view applies the wait-time rule (quirks §8) excluding those resolutions; totals CTE counts still open (ClosedDate IS NULL) and shows share.
- ✓ Recent months have less time to close, making recent periods look faster — Quirks §8 explicitly requires this partial-period caveat for any wait-time comparison over time.
- ✓ Two areas (Westlake North NC, Hermon NC) had <100 usable waits and are excluded from ranking — Query results show small_sample=True for these areas (used_for_wait 84 and 66); quirks §9 says areas with <100 usable waits are left out of ranking but may be named in a caveat.
- ✓ Data covers March 28, 2025 – December 21, 2026; first three months of 2025 missing — Quirks §1 states the system switch date and that Jan–Mar 27, 2025 is not in CityLens.

**Required caveats (check 11):**
- ✓ quirks §1: Never call Mar 28 – Dec 31, 2025 '2025'; say 'late March to December 2025' and state first three months missing.
- ✓ quirks §8: Wait-time answers must mention still-open share, partial periods making recent months look faster, and small-sample exclusion (<100 usable waits).
- ✓ quirks §9: When ranking areas by wait time, state the area definition used; exclude areas with <100 usable waits from ranking (may name in caveat); show still-open share.
- ✓ quirks §10: For pothole questions, say Street Pavement Issues includes more than potholes.
- ✓ plain_words: When a phrase maps to more than one request type, report each or ask. (Not applicable here; 'pothole' maps only to Street Pavement Issues.)

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 100: Query 1, column all_requests: difference of rows 'EAGLE ROCK NC · False' and 'CENTRAL ALAMEDA NC · False'
- 15: Query 1, row 'MID CITY NC · False', column typical_wait_days
- 12.2: Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC · False', column typical_wait_days
- 12.1: Query 1, row 'P.I.C.O. NC · False', column typical_wait_days
- 12: Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC · False', column typical_wait_days
- 11.7: Query 1, row 'BOYLE HEIGHTS NC · False', column typical_wait_days

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- The table ranked by 'Typical wait (days)' (highest first) stops at 10.90, but Query 1 column typical_wait_days has 1 more row(s) above that which the table leaves out: 'WESTLAKE NORTH NC · True' (17.9).

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 31.7 s · tokens in/out: 18,945/7,981 · cost: $0.0230 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Find areas with longest wait times for Street Pavement Issues (pothole-related requests) — ok, 100 rows</summary>

```sql
WITH waits AS (
    SELECT 
        COALESCE(NCName, '(no neighborhood)') AS area,
        COUNT(*) AS used_for_wait,
        MEDIAN(wait_days) AS typical_wait_days
    FROM wait_cases
    WHERE RequestType = 'Street Pavement Issues'
    GROUP BY 1
),
totals AS (
    SELECT 
        COALESCE(NCName, '(no neighborhood)') AS area,
        COUNT(*) AS all_requests,
        COUNT(*) FILTER (WHERE ClosedDate IS NULL) AS still_open,
        COUNT(*) FILTER (WHERE ResolutionCode = 'QC-Item Not Out') AS item_not_out
    FROM resident_cases
    WHERE RequestType = 'Street Pavement Issues'
    GROUP BY 1
)
SELECT 
    t.area,
    t.all_requests,
    COALESCE(w.used_for_wait, 0) AS used_for_wait,
    ROUND(w.typical_wait_days, 1) AS typical_wait_days,
    ROUND(100.0 * t.still_open / t.all_requests, 1) AS pct_still_open,
    ROUND(100.0 * t.item_not_out / t.all_requests, 1) AS pct_item_not_out,
    COALESCE(w.used_for_wait, 0) < 100 AS small_sample
FROM totals t
LEFT JOIN waits w USING (area)
ORDER BY small_sample, typical_wait_days DESC NULLS LAST;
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
100 row(s) returned in 0.14s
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
CENTRAL HOLLYWOOD NC | 627 | 403 | 10.7 | 7 | 0 | False
WILSHIRE CENTER - KOREATOWN NC | 1124 | 856 | 10.7 | 9.5 | 0 | False
DOWNTOWN LOS ANGELES | 1911 | 1555 | 10.4 | 7.5 | 0 | False
RAMPART VILLAGE NC | 236 | 197 | 10.1 | 5.9 | 0 | False
MACARTHUR PARK NC | 193 | 152 | 10 | 10.9 | 0 | False
EMPOWERMENT CONGRESS NORTH AREA NC | 562 | 420 | 10 | 12.6 | 0 | False
SOUTH CENTRAL NC | 733 | 576 | 9.8 | 7.4 | 0 | False
HOLLYWOOD HILLS WEST NC | 1488 | 1156 | 9.7 | 8.1 | 0 | False
WESTLAKE SOUTH NC | 334 | 209 | 9.5 | 9 | 0 | False
EMPOWERMENT CONGRESS WEST AREA NDC | 847 | 677 | 9.1 | 5.8 | 0 | False
… (77 more lines)
```

</details>

---

## Q8. "is the city getting faster at picking up illegal dumping compared to last year"
*Section C. Response times (tests quirks: open requests, duplicates)*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** 🔁 Approved after revision (1 revision round)

### Answer

**Answer:** Yes — the typical wait for illegal-dumping pickup dropped from about **2.9 days** in April–November 2025 to about **1.8 days** in the same months of 2026. The share of requests still open is also much lower in 2026 (under 1% vs. 1–4% in 2025).

**Details**

| Period | Requests used for wait | Typical wait (median) | All resident requests | Still open | Item not out |
|---|---|---|---|---|---|
| Apr–Nov 2025 | 221,632 | 2.9 days | 318,609 | 1.4–3.8% per month | 25.8% |
| Apr–Nov 2026 | 220,682 | 1.8 days | 320,884 | 0.3–0.9% per month | 26.6% |

**Caveats**
- Wait times come from `wait_cases`, which excludes duplicates, referrals, and “item not out” closures (crew arrived but the dumped item was gone). About 26% of illegal-dumping requests end as “item not out” in both years.
- “Still open” means no `ClosedDate` yet; recent months naturally have more open requests, but we compared the same calendar months in each year to reduce that bias.
- Because some requests are still open, the true typical wait is probably longer than the median of closed requests shown here.
- Scheduled bulky-item pickups (request type **Item Pickups**) are a separate service and are not included in these illegal-dumping counts.
- The data starts March 28, 2025, so January–March 2025 is missing. Only April–November are complete months in both years.
- These are resident reports only; crew self-reports are not in the `Illegal Dumping Item Pickup` type.

**Date range used:** 2025-04-01 through 2025-11-30 and 2026-04-01 through 2026-11-30 (same eight calendar months each year).

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **REVISE** · spot-checks: 0 · 33.5 s

**Feedback:** The answer correctly shows that median wait for illegal-dumping pickup dropped from 2.9 to 1.8 days (Apr–Nov year over year) and that still-open shares are lower in 2026. All headline numbers are supported by the queries. However, two required caveats are missing: (1) quirks §8 requires stating that real waits are probably longer because some requests are still open; (2) plain_words.md requires noting that scheduled bulky-item pickups (Item Pickups) are a separate request type and aren't included. Please add these two sentences.
- *Check 11:* Missing required caveat from quirks §8: 'Don't drop them silently: count them from resident_cases with count(*) FILTER (WHERE ClosedDate IS NULL), using the same filters as the wait query. Say how many are still open, and that real waits are probably longer.' The answer gives still-open percentages but does not state that real waits are probably longer because open requests will eventually close and add to the wait distribution. — **Fix:** Add a sentence to the caveats: 'Because some requests are still open, the true typical wait is probably longer than the median of closed requests shown here.'
- *Check 11:* Missing required caveat from plain_words.md (Trash, dumping and pickups row for 'trash dumped on the sidewalk'): 'When counting it for a dumped item such as a mattress or couch, say that scheduled bulky-item pickups (Item Pickups) are a separate type and aren't included.' The question asks about illegal dumping, which includes dumped mattresses/couches, so this distinction is required. — **Fix:** Add a sentence to the caveats or details: 'Scheduled bulky-item pickups (request type Item Pickups) are a separate service and are not included in these illegal-dumping counts.'

**What the question asks (Reviewer, check 8):** The question asks whether the city has become faster at picking up illegal dumping (measured by wait times for Illegal Dumping Item Pickup requests) in the most recent year compared to the previous year.

**Minor issues (logged, not sent to the Analyst):**
- *Check 6:* The answer does not mention Item Pickups as a related request type that residents might confuse with illegal dumping, as recommended by plain_words.md. — **Fix:** Add the note about Item Pickups being a separate type (same as the fix for the missing required caveat above).

**Where the headline numbers came from (Reviewer):**
- 2.9 days: Query 3, row year=2025, column typical_wait_days (2.8808 rounded to one decimal)
- 1.8 days: Query 3, row year=2026, column typical_wait_days (1.78866 rounded to one decimal)
- 1–4% (2025 still-open range): Query 2, 2025 monthly rows, column pct_still_open (values 1.4, 1.5, 2.3, 3.0, 2.7, 1.5, 1.4, 3.8)
- 0.3–0.9% (2026 still-open range): Query 2, 2026 monthly rows, column pct_still_open (values 0.4, 0.5, 0.8, 0.9, 0.6, 0.3, 0.7, 0.4)
- 25.8% item-not-out (2025): Query 4, row year=2025, column pct_item_not_out
- 26.6% item-not-out (2026): Query 4, row year=2026, column pct_item_not_out
- 221,632 requests used for wait (2025): Query 3, row year=2025, column used_for_wait
- 220,682 requests used for wait (2026): Query 3, row year=2026, column used_for_wait
- 318,609 all resident requests (2025): Query 4, row year=2025, column all_requests
- 320,884 all resident requests (2026): Query 4, row year=2026, column all_requests

**Caveat checks:**
- ✓ Wait times from wait_cases exclude duplicates, referrals, and item-not-out closures — Correct per quirks §8; wait_cases view applies these exclusions.
- ✓ About 26% of illegal-dumping requests end as item-not-out in both years — Query 4 shows 25.8% (2025) and 26.6% (2026).
- ✓ Still open means no ClosedDate; recent months have more open requests but same calendar months compared — Correct reasoning per quirks §8; query filters use same months (Apr–Nov) each year.
- ✓ Data starts March 28, 2025; January–March 2025 missing; only April–November complete in both years — Correct per quirks §1.
- ✓ Resident reports only; crew self-reports not in Illegal Dumping Item Pickup type — Queries use resident_cases and wait_cases (built from resident_cases), which exclude crew sources per quirks §6. The phrasing 'not in the type' is slightly loose but effectively correct for this analysis.

**Required caveats (check 11):**
- ✓ quirks §1: Never call Mar 28–Dec 31, 2025 '2025'; say 'late March to December 2025' and state first three months missing
- ✓ quirks §1: For year-over-year questions, compare the same calendar months in both years (e.g., Apr–Nov)
- ✓ quirks §8: Answers about pickups should state the item-not-out share as a caveat
- ✗ missing quirks §8: Don't drop still-open requests silently; count them, say how many are still open, and that real waits are probably longer — add: Because some requests are still open, the true typical wait is probably longer than the median of closed requests shown here.
- ✗ missing plain_words.md (Trash, dumping and pickups): When counting dumped items such as a mattress or couch, say that scheduled bulky-item pickups (Item Pickups) are a separate type and aren't included — add: Scheduled bulky-item pickups (request type Item Pickups) are a separate service and are not included in these illegal-dumping counts.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 2.9: Query 3, row '2025', column typical_wait_days
- 1.8: Query 2, row '2026', column typical_wait_days
- 1%: Query 2, row '2025', column pct_still_open
- 1–4%: Query 2, row '2025', column pct_still_open

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

#### Revision 1: what changed

- New Analyst SQL in this round: 0 · 3.5 s

<details><summary>Answer diff</summary>

```diff
--- previous answer
+++ revised answer
@@ -12,0 +13,2 @@
+- Because some requests are still open, the true typical wait is probably longer than the median of closed requests shown here.
+- Scheduled bulky-item pickups (request type **Item Pickups**) are a separate service and are not included in these illegal-dumping counts.
```

</details>

#### Review 2 (of draft 2): **APPROVED** · spot-checks: 0 · 23.8 s

**Feedback:** The answer correctly shows that median wait for Illegal Dumping Item Pickup dropped from ~2.9 days (Apr–Nov 2025) to ~1.8 days (same months 2026), with still-open shares also lower. All headline numbers are backed by the queries. The comparison uses the same calendar months in both years (Apr–Nov), follows the wait-time rule via wait_cases, and includes required caveats about exclusions, still-open requests, partial months, and the missing Jan–Mar 2025 data. One minor wording fix in the last caveat would make it more precise.

**What the question asks (Reviewer, check 8):** The question asks whether the city is getting faster at picking up illegal dumping compared to last year, i.e., whether wait times for Illegal Dumping Item Pickup requests have decreased in 2026 versus 2025.

**Minor issues (logged, not sent to the Analyst):**
- *Check 3:* Caveat states 'crew self-reports are not in the Illegal Dumping Item Pickup type' which implies the raw data has no crew reports for this type. The notes only confirm crew self-reports for Graffiti Removal (quirks §2). The view resident_cases excludes crew sources regardless, so the counts are resident-only. The caveat should say 'crew self-reports are excluded from these counts' or 'these counts exclude crew self-reports'. — **Fix:** Change the last caveat to: 'These are resident reports only; crew self-reports (Driver Self Reported, Driver Self Report, recycLA Service Provider) are excluded by the resident_cases view.'

**Where the headline numbers came from (Reviewer):**
- 2.9 days (2025 typical wait): Query 3, row year=2025, column typical_wait_days (2.8808, rounded to 2.9)
- 1.8 days (2026 typical wait): Query 3, row year=2026, column typical_wait_days (1.78866, rounded to 1.8)
- 1–4% (2025 monthly still-open range): Query 2, rows year=2025, column pct_still_open (range 1.4–3.8%)
- under 1% (2026 monthly still-open range): Query 2, rows year=2026, column pct_still_open (range 0.3–0.9%)
- 221,632 / 220,682 (requests used for wait): Query 3, column used_for_wait for 2025 and 2026
- 318,609 / 320,884 (all resident requests): Query 4, column all_requests for 2025 and 2026
- 25.8% / 26.6% (item-not-out share): Query 4, column pct_item_not_out for 2025 and 2026

**Caveat checks:**
- ✓ Wait times from wait_cases exclude duplicates, referrals, item-not-out closures — wait_cases view definition (quirks §8) excludes exactly these; Query 3 and 2 use wait_cases.
- ✓ About 26% of requests end as item-not-out in both years — Query 4 shows 25.8% (2025) and 26.6% (2026).
- ✓ Still open means no ClosedDate; recent months have more open requests but same calendar months compared — quirks §8 and §1; Query 2 filters Apr–Nov in both years.
- ✓ True typical wait probably longer due to open requests — Standard caveat per quirks §8; open requests not in wait_cases.
- ✓ Scheduled bulky-item pickups (Item Pickups) are separate and not included — plain_words.md distinguishes Illegal Dumping Item Pickup from Item Pickups.
- ✓ Data starts March 28, 2025; Jan–Mar 2025 missing; only Apr–Nov complete in both years — quirks §1; Query filters use Apr–Nov.
- ✓ These are resident reports only; crew self-reports excluded — Queries use resident_cases and wait_cases, which exclude crew sources per quirks §6. The phrasing 'crew self-reports are not in the Illegal Dumping Item Pickup type' is slightly imprecise (crew reports could exist in raw cases but are excluded by the view), but the substance—that counts are resident-only—is correct.

**Required caveats (check 11):**
- ✓ Year-over-year comparisons must use same calendar months (quirks §1)
- ✓ Must state that Jan–Mar 2025 is missing and not call Mar 28–Dec 31 '2025' (quirks §1)
- ✓ Wait times must use wait_cases view and median wait_days (quirks §8)
- ✓ Must count still-open requests from resident_cases and say real waits are probably longer (quirks §8)
- ✓ Must note that recent periods look faster because requests have had less time to close (quirks §8)
- ✓ For resident reports, must use resident_cases and not suggest counts include crew reports (quirks §6)
- ✓ For dumped items, must say scheduled bulky-item pickups (Item Pickups) are separate (plain_words.md)

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 2.9: Query 3, row '2025', column typical_wait_days
- 1.8: Query 2, row '2026', column typical_wait_days
- 1%: Query 2, row '2025', column pct_still_open
- 1–4%: Query 2, row '2025', column pct_still_open

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 4 over 2 draft(s) · rejected by the AND/OR check: 1 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 2 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 76.6 s · tokens in/out: 42,358/15,907 · cost: $0.0486 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Get monthly median wait days and still-open share for Illegal Dumping Item Pickup, April-November 2025 vs 2026 — ERROR AMBIGUOUS_LOGIC</summary>

```sql
WITH wait_data AS (
    SELECT 
        EXTRACT(YEAR FROM CreatedDate) AS year,
        EXTRACT(MONTH FROM CreatedDate) AS month,
        COUNT(*) AS used_for_wait,
        MEDIAN(wait_days) AS typical_wait_days
    FROM wait_cases
    WHERE RequestType = 'Illegal Dumping Item Pickup'
      AND CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01'
         OR CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01'
    GROUP BY 1, 2
),
open_data AS (
    SELECT 
        EXTRACT(YEAR FROM CreatedDate) AS year,
        EXTRACT(MONTH FROM CreatedDate) AS month,
        COUNT(*) AS all_requests,
        COUNT(*) FILTER (WHERE ClosedDate IS NULL) AS still_open
    FROM resident_cases
    WHERE RequestType = 'Illegal Dumping Item Pickup'
      AND CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01'
         OR CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01'
    GROUP BY 1, 2
)
SELECT 
    w.year,
    w.month,
    w.used_for_wait,
    ROUND(w.typical_wait_days, 1) AS typical_wait_days,
    o.all_requests,
    o.still_open,
    ROUND(100.0 * o.still_open / o.all_requests, 1) AS pct_still_open
FROM wait_data w
JOIN open_data o USING (year, month)
ORDER BY w.year, w.month;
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
ERROR [AMBIGUOUS_LOGIC]: This query mixes AND and OR at the same level without parentheses, near: RequestType = 'Illegal Dumping Item Pickup' AND CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01' OR CreatedDate >= '2026-04-01' AND CreatedD  SQL runs AND before OR, so `a AND b OR c` means `(a AND b) OR c`. Add parentheses to show which conditions go together, e.g. `a AND (b OR c)`, and run it again.
```

</details>

<details><summary>Draft 1 SQL 2: Get monthly median wait days and still-open share for Illegal Dumping Item Pickup, April-November 2025 vs 2026 — ok, 16 rows</summary>

```sql
WITH wait_data AS (
    SELECT 
        EXTRACT(YEAR FROM CreatedDate) AS year,
        EXTRACT(MONTH FROM CreatedDate) AS month,
        COUNT(*) AS used_for_wait,
        MEDIAN(wait_days) AS typical_wait_days
    FROM wait_cases
    WHERE RequestType = 'Illegal Dumping Item Pickup'
      AND (
          (CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01')
       OR (CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01')
      )
    GROUP BY 1, 2
),
open_data AS (
    SELECT 
        EXTRACT(YEAR FROM CreatedDate) AS year,
        EXTRACT(MONTH FROM CreatedDate) AS month,
        COUNT(*) AS all_requests,
        COUNT(*) FILTER (WHERE ClosedDate IS NULL) AS still_open
    FROM resident_cases
    WHERE RequestType = 'Illegal Dumping Item Pickup'
      AND (
          (CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01')
       OR (CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01')
      )
    GROUP BY 1, 2
)
SELECT 
    w.year,
    w.month,
    w.used_for_wait,
    ROUND(w.typical_wait_days, 1) AS typical_wait_days,
    o.all_requests,
    o.still_open,
    ROUND(100.0 * o.still_open / o.all_requests, 1) AS pct_still_open
FROM wait_data w
JOIN open_data o USING (year, month)
ORDER BY w.year, w.month;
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
16 row(s) returned in 0.13s
year | month | used_for_wait | typical_wait_days | all_requests | still_open | pct_still_open
2025 | 4 | 27132 | 2.2 | 38240 | 748 | 2
2025 | 5 | 26930 | 1.9 | 37759 | 567 | 1.5
2025 | 6 | 27030 | 2 | 37705 | 872 | 2.3
2025 | 7 | 31004 | 2.8 | 43928 | 1311 | 3
2025 | 8 | 29068 | 3.8 | 42370 | 1164 | 2.7
2025 | 9 | 30114 | 3.9 | 44551 | 658 | 1.5
2025 | 10 | 27842 | 3.8 | 41012 | 585 | 1.4
2025 | 11 | 22512 | 3.1 | 33044 | 1264 | 3.8
2026 | 4 | 27637 | 1.8 | 38747 | 139 | 0.4
2026 | 5 | 27897 | 1.8 | 38528 | 202 | 0.5
2026 | 6 | 27873 | 1.7 | 40254 | 333 | 0.8
2026 | 7 | 29051 | 1.7 | 42113 | 391 | 0.9
2026 | 8 | 28465 | 1.8 | 43313 | 249 | 0.6
2026 | 9 | 29256 | 1.9 | 42523 | 119 | 0.3
2026 | 10 | 26328 | 1.8 | 40021 | 287 | 0.7
2026 | 11 | 24175 | 1.8 | 35385 | 127 | 0.4
```

</details>

<details><summary>Draft 1 SQL 3: Overall median wait for Illegal Dumping Item Pickup, April-November 2025 vs 2026 — ok, 2 rows</summary>

```sql
SELECT 
    EXTRACT(YEAR FROM CreatedDate) AS year,
    COUNT(*) AS used_for_wait,
    MEDIAN(wait_days) AS typical_wait_days
FROM wait_cases
WHERE RequestType = 'Illegal Dumping Item Pickup'
  AND (
      (CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01')
   OR (CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01')
  )
GROUP BY 1;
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
2 row(s) returned in 0.49s
year | used_for_wait | typical_wait_days
2025 | 221632 | 2.8808
2026 | 220682 | 1.78866
```

</details>

<details><summary>Draft 1 SQL 4: Item-not-out share for Illegal Dumping Item Pickup, April-November 2025 vs 2026 — ok, 2 rows</summary>

```sql
SELECT 
    EXTRACT(YEAR FROM CreatedDate) AS year,
    COUNT(*) AS all_requests,
    COUNT(*) FILTER (WHERE ResolutionCode = 'QC-Item Not Out') AS item_not_out,
    ROUND(100.0 * COUNT(*) FILTER (WHERE ResolutionCode = 'QC-Item Not Out') / COUNT(*), 1) AS pct_item_not_out
FROM resident_cases
WHERE RequestType = 'Illegal Dumping Item Pickup'
  AND (
      (CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01')
   OR (CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01')
  )
GROUP BY 1;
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
2 row(s) returned in 0.07s
year | all_requests | item_not_out | pct_item_not_out
2025 | 318609 | 82129 | 25.8
2026 | 320884 | 85441 | 26.6
```

</details>

---

## Q9. "is graffiti getting worse lately"
*Section D. Trends and geography (tests normalization and ambiguity)*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** ✅ Approved first time

### Answer

**Answer:** Resident reports of graffiti (excluding city crew self-reports) fell about 11% citywide from April–November 2025 to the same months in 2026 (143,411 → 128,199). However, Council District 1 (mostly ZIP 90057) saw a 17% increase (50,890 → 59,841) due to heavy repeat online filing that began mid‑2025, while the rest of LA dropped 26% (92,521 → 68,358). So citywide the trend is down, but CD 1’s anomaly masks much of that decline.

**Details:**
| Area | Apr–Nov 2025 | Apr–Nov 2026 | Change |
|------|--------------|--------------|--------|
| All LA (resident reports) | 143,411 | 128,199 | –10.6% |
| Council District 1 | 50,890 | 59,841 | +17.6% |
| Rest of LA | 92,521 | 68,358 | –26.1% |

**Caveats:**
- Data starts 2025‑03‑28; Jan–Mar 2025 are missing. Comparison uses only full calendar months (Apr–Nov) in each year.
- Counts come from `resident_cases`, which excludes crew self‑reports (“Driver Self Reported”). Those crew reports began appearing in the raw data in March 2026 and would make raw totals look like they rose.
- CD 1’s spike is driven by repeated online filings of uncertain origin (quirks §2); it does not necessarily mean more graffiti on the ground.
- “Lately” was read as the most recent comparable year‑over‑year period (Apr–Nov). If you meant only the last few months, the pattern is similar but noisier.

**Date range used:** 2025‑04‑01 to 2026‑11‑30 (April through November each year).

**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 19.0 s

**Feedback:** The answer is accurate, well-structured, and includes all required caveats. It correctly uses resident_cases (excluding crew reports), compares the same months (Apr–Nov) in both years per quirks §1, and shows the three required rows (All LA, CD1, Rest of LA) per quirks §2. All numbers are supported by the queries. The code check findings were false positives: Query 3 does compute citywide totals by year, and the '2' flagged is a section reference, not a data point.

**What the question asks (Reviewer, check 8):** The question asks whether graffiti is getting worse lately, meaning the trend in graffiti reports for Los Angeles over the most recent comparable period.

**Minor issues (logged, not sent to the Analyst):**
- *Check 12:* Headline says 'about 11%' while the detail table shows '-10.6%'. Consistent rounding (either both 11% or both 10.6%) would be slightly cleaner. — **Fix:** Change headline to 'fell 10.6%' or table to '-11%' for consistency. Not blocking.

**Where the headline numbers came from (Reviewer):**
- 11% (about): Calculated from Query 3: (128,199 - 143,411) / 143,411 = -10.6% ≈ 11% citywide decline Apr–Nov 2025 vs Apr–Nov 2026
- 143,411: Query 3, row yr=2025, column total_requests (citywide resident reports Apr–Nov 2025)
- 128,199: Query 3, row yr=2026, column total_requests (citywide resident reports Apr–Nov 2026)
- 10.6%: Calculated from Query 3 citywide totals: (128,199 - 143,411) / 143,411 = -10.6%
- 17% (17.6%): Query 2: CD1 2025=50,890 → 2026=59,841, change = +17.6%
- 50,890: Query 2, row yr=2025 area=CD1, column requests
- 59,841: Query 2, row yr=2026 area=CD1, column requests
- 26% (26.1%): Query 2: Rest of LA 2025=92,521 → 2026=68,358, change = -26.1%
- 92,521: Query 2, row yr=2025 area=Rest of LA, column requests
- 68,358: Query 2, row yr=2026 area=Rest of LA, column requests

**Caveat checks:**
- ✓ Data starts 2025-03-28; Jan–Mar 2025 missing; comparison uses full calendar months Apr–Nov — Matches quirks §1: first three months of 2025 not in CityLens; Apr–Nov are complete months in both years.
- ✓ Counts from resident_cases exclude crew self-reports; crew reports began in raw data March 2026 and would inflate raw totals — Matches quirks §2 and §6: resident_cases view excludes Driver Self Reported/recycLA Service Provider; crew graffiti reports start March 2026 in raw cases.
- ✓ CD1 spike driven by repeat online filings of uncertain origin (quirks §2); not necessarily more graffiti on ground — Matches quirks §2: CD1 (mainly ZIP 90057) has heavy repeat online filing from July 2025 inflating counts.
- ✓ 'Lately' interpreted as most recent comparable year-over-year period (Apr–Nov); last few months similar but noisier — Reasonable interpretation; quirks §1 requires same calendar months for year-over-year; monthly data in Query 1 shows similar pattern.

**Flagged numbers (Reviewer's judgement):**
- supported: 11% — Derived from Query 3 citywide totals: (128,199 - 143,411) / 143,411 = -10.6%, rounded to 'about 11%'. Query 3 computes citywide totals by year (GROUP BY year), which is the correct level for a citywide year-over-year claim.
- supported: 143,411 — Query 3, row yr=2025, column total_requests. Query 3 groups by year only, giving citywide totals for each year.
- supported: 128,199 — Query 3, row yr=2026, column total_requests. Same query as above.
- supported: 10.6% — Calculated from the two citywide totals in Query 3. The automatic checker incorrectly referenced Query 1 monthly rows.
- supported: 2 — This is a reference to 'quirks §2' (section 2 of the quirks document), not a data value. The automatic checker misread the section reference as a number.

**Required caveats (check 11):**
- ✓ quirks §2: Graffiti trend from March 2026 on must explain crew self-reports began logging in Cases then, and if counts come from resident_cases, say they leave crew reports out
- ✓ quirks §2: For a graffiti trend, compare same months in each year and show three rows: all of LA, Council District 1, and rest of LA
- ✓ quirks §1: Never call Mar 28–Dec 31 2025 '2025'; say 'late March to December 2025' and state first three months missing

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **11%** (headline): described as citywide / overall / total, but it matches only rows for individual groups (Query 1, column requests: percent change of rows '2025-04-01 00:00:00 · CD1' and '2025-06-01 00:00:00 · CD1'); no query computed that level. In: "Answer:   Resident reports of graffiti (excluding city crew self-reports) fell about 11% citywide from April–November 2025 to the same months in 2026 (143,411 → 128,199)"
- **143,411**: described as citywide / overall / total, but it matches only rows for individual groups (Query 3, row '2025', column total_requests); no query computed that level. In: "| All LA (resident reports) | 143,411 | 128,199 | –10.6% |"
- **128,199**: described as citywide / overall / total, but it matches only rows for individual groups (Query 3, row '2026', column total_requests); no query computed that level. In: "| All LA (resident reports) | 143,411 | 128,199 | –10.6% |"
- **10.6%**: described as citywide / overall / total, but it matches only rows for individual groups (Query 1, column requests: percent change of rows '2026-05-01 00:00:00 · Rest of LA' and '2026-06-01 00:00:00 · Rest of LA'); no query computed that level. In: "| All LA (resident reports) | 143,411 | 128,199 | –10.6% |"
- **2**: found only in the notes files and the SQL text, not in any query result. In: "CD 1’s spike is driven by repeated online filings of uncertain origin (quirks §2); it does not necessarily mean more graffiti on the ground"

##### Headline numbers and where the code found them
- 143,411: Query 3, row '2025', column total_requests
- 128,199: Query 3, row '2026', column total_requests
- 17%: Query 1, column requests: a / b of rows '2025-04-01 00:00:00 · CD1' and '2026-04-01 00:00:00 · Rest of LA'
- 50,890: Query 2, row 'CD1', column requests
- 59,841: Query 2, row 'CD1', column requests
- 26%: Query 1, column requests: a / b of rows '2025-04-01 00:00:00 · CD1' and '2026-11-01 00:00:00 · CD1'
- 92,521: Query 2, row 'Rest of LA', column requests
- 68,358: Query 2, row 'Rest of LA', column requests

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 3 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 33.2 s · tokens in/out: 15,640/7,796 · cost: $0.0229 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Monthly graffiti requests (resident reports only) by CD1 vs rest of LA, Apr 2025–Nov 2026 — ok, 40 rows</summary>

```sql
WITH monthly AS (
    SELECT
        date_trunc('month', CreatedDate) AS month_start,
        CASE WHEN CD = 1 THEN 'CD1' ELSE 'Rest of LA' END AS area,
        count(*) AS requests
    FROM resident_cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2025-04-01'
      AND CreatedDate < '2026-12-01'  -- up to Nov 2026 (Dec 2026 partial)
    GROUP BY 1, 2
)
SELECT month_start, area, requests
FROM monthly
ORDER BY month_start, area;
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
40 row(s) returned in 0.09s
month_start | area | requests
2025-04-01 00:00:00 | CD1 | 1644
2025-04-01 00:00:00 | Rest of LA | 13758
2025-05-01 00:00:00 | CD1 | 2457
2025-05-01 00:00:00 | Rest of LA | 12588
2025-06-01 00:00:00 | CD1 | 1842
2025-06-01 00:00:00 | Rest of LA | 11848
2025-07-01 00:00:00 | CD1 | 15896
2025-07-01 00:00:00 | Rest of LA | 12596
2025-08-01 00:00:00 | CD1 | 11097
2025-08-01 00:00:00 | Rest of LA | 10379
2025-09-01 00:00:00 | CD1 | 2346
2025-09-01 00:00:00 | Rest of LA | 11336
2025-10-01 00:00:00 | CD1 | 8507
2025-10-01 00:00:00 | Rest of LA | 11311
2025-11-01 00:00:00 | CD1 | 7101
2025-11-01 00:00:00 | Rest of LA | 8705
2025-12-01 00:00:00 | CD1 | 14196
2025-12-01 00:00:00 | Rest of LA | 9116
2026-01-01 00:00:00 | CD1 | 7331
2026-01-01 00:00:00 | Rest of LA | 10610
2026-02-01 00:00:00 | CD1 | 4104
2026-02-01 00:00:00 | Rest of LA | 9207
2026-03-01 00:00:00 | CD1 | 9986
… (17 more lines)
```

</details>

<details><summary>Draft 1 SQL 2: Year-over-year graffiti requests (resident reports) Apr–Nov, CD1 vs rest — ok, 4 rows</summary>

```sql
WITH yearly AS (
    SELECT
        year(CreatedDate) AS yr,
        CASE WHEN CD = 1 THEN 'CD1' ELSE 'Rest of LA' END AS area,
        count(*) AS requests
    FROM resident_cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2025-04-01'
      AND CreatedDate < '2026-12-01'
      AND month(CreatedDate) BETWEEN 4 AND 11  -- Apr through Nov
    GROUP BY 1, 2
)
SELECT yr, area, requests
FROM yearly
ORDER BY yr, area;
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
4 row(s) returned in 0.05s
yr | area | requests
2025 | CD1 | 50890
2025 | Rest of LA | 92521
2026 | CD1 | 59841
2026 | Rest of LA | 68358
```

</details>

<details><summary>Draft 1 SQL 3: Total graffiti requests (resident reports) Apr–Nov year-over-year — ok, 2 rows</summary>

```sql
SELECT
    year(CreatedDate) AS yr,
    count(*) AS total_requests
FROM resident_cases
WHERE RequestType = 'Graffiti Removal'
  AND CreatedDate >= '2025-04-01'
  AND CreatedDate < '2026-12-01'
  AND month(CreatedDate) BETWEEN 4 AND 11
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
2 row(s) returned in 0.06s
yr | total_requests
2025 | 143411
2026 | 128199
```

</details>

---

## Q10. "what do people in van nuys complain about most"
*Section D. Trends and geography (tests normalization and ambiguity)*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** ✅ Approved first time

### Answer

**Answer:** In the Van Nuys neighborhood council area, the top complaint by far is **illegal dumping** (dumped items like couches or mattresses on public streets/alleys), with about **29,000 reports** — roughly 60% of all complaints. Graffiti removal and homeless encampments are the next most common.

**Details:** Top 10 complaint types in Van Nuys NC (resident complaints only, late March 2025 – Dec 21, 2026)

| Rank | Complaint type | Reports |
|------|----------------|---------|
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

**Caveats:**
- Uses the `resident_complaints` view, which excludes information calls, scheduled bulky-item pickups, follow-ups, staff research, 311 feedback, and uncategorized "Other" — so these are **complaints about problems**, not all 311 requests.
- "Graffiti Removal" here is **resident reports only**; city crew self-reports (which started appearing in the raw data in March 2026) are already removed by the view.
- Area is defined by the Neighborhood Council "VAN NUYS NC"; Van Nuys as residents know it may span more than one council.
- The data covers **2025-03-28 through 2026-12-21**; the first three months of 2025 are not in this system.

**Date range used:** 2025-03-28 → 2026-12-21  
**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 11.8 s

**Feedback:** The answer correctly identifies illegal dumping as the top complaint in Van Nuys NC with about 29,000 reports (60% of all complaints), backed by the query results. All caveats are accurate and required ones are present. The only minor issue is a terminology mismatch in the table header ('Reports' vs 'Complaints').

**What the question asks (Reviewer, check 8):** What are the most common complaint types (ranking) in the Van Nuys neighborhood council area, for the period covered by the data (2025-03-28 to 2026-12-21)?

**Minor issues (logged, not sent to the Analyst):**
- *Check 12:* The table header says 'Reports' but the column in the query is 'complaints'. This is a minor terminology inconsistency. — **Fix:** Change the table header 'Reports' to 'Complaints' to match the query column and the answer's language.

**Where the headline numbers came from (Reviewer):**
- 29,000 (≈28,967): Query 1, row 'Illegal Dumping Item Pickup', column complaints (28,967 rounded)
- 60%: Calculated from Query 1 (28,967) and Query 2 (48,102): 28,967 / 48,102 ≈ 60.2%
- 6,761: Query 1, row 'Graffiti Removal', column complaints
- 3,139: Query 1, row 'Homeless Encampment', column complaints
- 1,833: Query 1, row 'Street Pavement Issues', column complaints
- 1,186: Query 1, row 'Dead Animal Removal', column complaints
- 788: Query 1, row 'Landscape Maintenance', column complaints
- 729: Query 1, row 'Streetlight Repair Services', column complaints
- 482: Query 1, row 'Tree Emergency', column complaints
- 446: Query 1, row 'Obstructions', column complaints
- 402: Query 1, row 'Tree Obstruction', column complaints
- 48,102: Query 2, column total_complaints

**Caveat checks:**
- ✓ Uses resident_complaints view, excludes non-complaint types — The view resident_complaints excludes Information-Only, Service Not Complete, Item Pickups, Program Research, Feedback, and Other per quirks §4. The answer correctly states this.
- ✓ Graffiti Removal is resident reports only; crew self-reports removed by view — Per quirks §2 and §6, crew sources (Driver Self Reported, recycLA Service Provider) are excluded from resident_cases and resident_complaints. The answer correctly notes this.
- ✓ Area defined by Neighborhood Council 'VAN NUYS NC'; Van Nuys may span more than one council — Per quirks §9, NCName is used and residents' neighborhoods don't map one-to-one to councils. The answer states this.
- ✓ Data covers 2025-03-28 through 2026-12-21; first three months of 2025 not in system — Per quirks §1, the system switched on 2025-03-28 and Jan–Mar 27 2025 is not in CityLens. The answer states this correctly.

**Flagged numbers (Reviewer's judgement):**
- supported: 10 — The '10' in 'Top 10' is not a measured data value but a label for the table showing the 10 rows returned by the LIMIT 10 query. It is supported by the SQL (LIMIT 10) and the query returned exactly 10 rows.

**Required caveats (check 11):**
- ✓ quirks §1: Never call Mar 28 – Dec 31, 2025 '2025'; say 'late March to December 2025' and state first three months missing
- ✓ quirks §4: For 'what do people complain about' rankings, query resident_complaints view
- ✓ quirks §6: Crew sources aren't resident reports; resident_complaints view excludes them
- ✓ quirks §9: State the area definition used; residents' neighborhoods don't map one-to-one to councils

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **10**: found only in the notes files and the SQL text, not in any query result. In: "Details:   Top 10 complaint types in Van Nuys NC (resident complaints only, late March 2025 – Dec 21, 2026)"

##### Headline numbers and where the code found them
- 29,000: Query 1, row 'Illegal Dumping Item Pickup', column complaints
- 60%: Query 1, column complaints: a / b of rows 'Obstructions' and 'Streetlight Repair Services'

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 2 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 20.1 s · tokens in/out: 19,994/4,103 · cost: $0.0166 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Top complaint types in Van Nuys neighborhood council — ok, 10 rows</summary>

```sql
SELECT RequestType, count(*) AS complaints
FROM resident_complaints
WHERE NCName = 'VAN NUYS NC'
GROUP BY RequestType
ORDER BY complaints DESC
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
10 row(s) returned in 0.04s
RequestType | complaints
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
```

</details>

<details><summary>Draft 1 SQL 2: Total complaints in Van Nuys NC for context — ok, 1 rows</summary>

```sql
SELECT count(*) AS total_complaints
FROM resident_complaints
WHERE NCName = 'VAN NUYS NC';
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
1 row(s) returned in 0.03s
total_complaints
48102
```

</details>

---

## Q11. "whats the busiest month for 311 calls"
*Section D. Trends and geography (tests normalization and ambiguity)*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** 🔁 Approved after revision (1 revision round)

### Answer

**Answer:** The busiest month for all 311 requests was **July 2025** (217,057 requests). For phone calls specifically, the busiest month was also **July 2025** (109,930 calls).

**Details:**  

**Top 5 months — all resident requests**  
| Month | Requests |
|-------|----------|
| July 2025 | 217,057 |
| March 2026 | 215,951 |
| September 2026 | 204,928 |
| June 2026 | 200,064 |
| August 2025 | 199,288 |

**Top 5 months — phone calls only**  
| Month | Calls |
|-------|-------|
| July 2025 | 109,930 |
| May 2025 | 109,480 |
| April 2025 | 109,362 |
| June 2025 | 104,870 |
| March 2026 | 104,866 |

**Caveats:**  
- March 2025 is partial (data starts March 28) and December 2026 is partial (data ends December 21); they aren’t ranked as full months.  
- “All requests” includes every channel (phone, app/website, email, etc.) and every request type except crew/contractor self-reports.  
- “Phone calls” counts only `RequestSource = 'Call'`; the data can’t separate the mobile app from the website (both are `Self Service`).  
- The phone-call ranking differs from the all-request ranking: May and April 2025 had more calls than March, September, June, or August 2026.

**Date range used:** 2025-03-28 → 2026-12-21 (all months shown are complete except the two partial edge months).

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **REVISE** · spot-checks: 0 · 25.7 s

**Feedback:** The answer correctly identifies July 2025 as the busiest month for both all requests and phone calls, and the headline numbers are supported. However, the Details table misleadingly presents the top-5 all-request months as if they were also the top-5 phone-call months. The phone-call ranking is different (May 2025 and April 2025 are higher than March 2026). This must be fixed to avoid giving the wrong impression.
- *Check 7:* The Details table presents a combined ranking for 'All resident requests' and 'Phone calls only', but the rows are the top 5 months for all requests (July 2025, March 2026, September 2026, June 2026, August 2025). For phone calls, the actual top 5 months are July 2025 (109,930), May 2025 (109,480), April 2025 (109,362), June 2025 (104,870), and March 2026 (104,866). The table omits May 2025, April 2025, and June 2025 — which have higher call volumes than March 2026, September 2026, June 2026, and August 2025 — without explanation. This misleads a resident into thinking March 2026 is the second-busiest month for phone calls. — **Fix:** Replace the combined table with two separate top-5 rankings (one for all requests, one for phone calls), or keep the combined table but label it 'Top 5 months for all requests, with corresponding phone-call volumes' and add a note that the phone-call ranking differs (e.g., 'May 2025 and April 2025 had more calls than March 2026').

**What the question asks (Reviewer, check 8):** The question asks for the busiest month for 311 calls, citywide, over the available data period (2025-03-28 to 2026-12-21), as a single month or ranking.

**Where the headline numbers came from (Reviewer):**
- 217,057: Query 1, row for month_start 2025-07-01, column total_requests
- 109,930: Query 2, row for month_start 2025-07-01, column call_requests
- 215,951: Query 1, row for month_start 2026-03-01, column total_requests
- 104,866: Query 2, row for month_start 2026-03-01, column call_requests
- 204,928: Query 1, row for month_start 2026-09-01, column total_requests
- 102,134: Query 2, row for month_start 2026-09-01, column call_requests
- 200,064: Query 1, row for month_start 2026-06-01, column total_requests
- 101,101: Query 2, row for month_start 2026-06-01, column call_requests
- 199,288: Query 1, row for month_start 2025-08-01, column total_requests
- 101,647: Query 2, row for month_start 2025-08-01, column call_requests

**Caveat checks:**
- ✓ March 2025 partial (data starts March 28) and December 2026 partial (data ends Dec 21); not ranked as full months — Quirks §1 confirms March 2025 and December 2026 are the only partial months; the queries cover all data and the answer correctly flags them.
- ✓ All requests includes every channel and every request type except crew/contractor self-reports — The query uses resident_cases, which excludes Driver Self Reported, Driver Self Report, and recycLA Service Provider per quirks §6.
- ✓ Phone calls counts only RequestSource = 'Call'; data can't separate mobile app from website (both are Self Service) — Quirks §5 states Self Service combines app and website; the query filters RequestSource = 'Call'.

**Required caveats (check 11):**
- ✓ Quirks §1: Never call Mar 28–Dec 31, 2025 '2025'; say 'late March to December 2025' and state the first three months are missing.
- ✓ Quirks §6: Answer using resident_cases must not suggest counts include crew reports.
- ✓ Quirks §5: For reporting-channel questions, exclude Information-Only; but this is a volume question, so not required.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 217,057: Query 1, row '2025-07-01 00:00:00', column total_requests
- 109,930: Query 2, row '2025-07-01 00:00:00', column call_requests

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

#### Revision 1: what changed

- New Analyst SQL in this round: 2 · 4.9 s

<details><summary>Answer diff</summary>

```diff
--- previous answer
+++ revised answer
@@ -1 +1 @@
-**Answer:** The busiest month for all 311 requests was **July 2025** (217,057 requests). If you mean phone calls specifically, the busiest month was also **July 2025** (109,930 calls).
+**Answer:** The busiest month for all 311 requests was **July 2025** (217,057 requests). For phone calls specifically, the busiest month was also **July 2025** (109,930 calls).
@@ -4,7 +4,18 @@
-| Month | All resident requests | Phone calls only |
-|-------|----------------------|------------------|
-| July 2025 | 217,057 | 109,930 |
-| March 2026 | 215,951 | 104,866 |
-| September 2026 | 204,928 | 102,134 |
-| June 2026 | 200,064 | 101,101 |
-| August 2025 | 199,288 | 101,647 |
+
+**Top 5 months — all resident requests**  
+| Month | Requests |
+|-------|----------|
+| July 2025 | 217,057 |
+| March 2026 | 215,951 |
+| September 2026 | 204,928 |
+| June 2026 | 200,064 |
+| August 2025 | 199,288 |
+
+**Top 5 months — phone calls only**  
+| Month | Calls |
+|-------|-------|
+| July 2025 | 109,930 |
+| May 2025 | 109,480 |
+| April 2025 | 109,362 |
+| June 2025 | 104,870 |
+| March 2026 | 104,866 |
@@ -15 +26,2 @@
-- “Phone calls” counts only `RequestSource = 'Call'`; the data can’t separate the mobile app from the website (both are `Self Service`).
+- “Phone calls” counts only `RequestSource = 'Call'`; the data can’t separate the mobile app from the website (both are `Self Service`).  
+- The phone-call ranking differs from the all-request ranking: May and April 2025 had more calls than March, September, June, or August 2026.
```

</details>

#### Review 2 (of draft 2): **APPROVED** · spot-checks: 0 · 7.1 s

**What the question asks (Reviewer, check 8):** The question asks for the busiest month for 311 calls (which could mean phone calls specifically or all requests colloquially), measured by request count, for Los Angeles, over the available data period.

**Where the headline numbers came from (Reviewer):**
- 217,057: Query 1, row for 2025-07-01, column total_requests
- 109,930: Query 2, row for 2025-07-01, column call_requests
- 215,951: Query 1, row for 2026-03-01, column total_requests
- 204,928: Query 1, row for 2026-09-01, column total_requests
- 200,064: Query 1, row for 2026-06-01, column total_requests
- 199,288: Query 1, row for 2025-08-01, column total_requests
- 109,480: Query 2, row for 2025-05-01, column call_requests
- 109,362: Query 2, row for 2025-04-01, column call_requests
- 104,870: Query 2, row for 2025-06-01, column call_requests
- 104,866: Query 2, row for 2026-03-01, column call_requests

**Caveat checks:**
- ✓ March 2025 is partial (data starts March 28) and December 2026 is partial (data ends December 21); they aren't ranked as full months — Matches quirks.md §1: data starts 2025-03-28 and ends 2026-12-21; the queries cover the full range and the top months returned are all complete months.
- ✓ All requests includes every channel and every request type except crew/contractor self-reports — Query uses resident_cases view which excludes Driver Self Reported, Driver Self Report, and recycLA Service Provider per quirks.md §6.
- ✓ Phone calls counts only RequestSource = 'Call'; the data can't separate the mobile app from the website (both are Self Service) — Matches quirks.md §5: Self Service combines app and website; the query filters RequestSource = 'Call'.
- ✓ The phone-call ranking differs from the all-request ranking: May and April 2025 had more calls than March, September, June, or August 2026 — Supported by Query 2 results showing May and April 2025 call volumes exceeding those later months.

**Required caveats (check 11):**
- ✓ quirks.md §1: Never call Mar 28 – Dec 31, 2025 '2025'; say 'late March to December 2025' and state first three months missing
- ✓ quirks.md §5: For how people report, exclude Information-Only; say data can't separate app from website
- ✓ quirks.md §6: For resident reports, use resident_cases view (excludes crew/contractor); don't say counts include crew reports

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 217,057: Query 1, row '2025-07-01 00:00:00', column total_requests
- 109,930: Query 2, row '2025-07-01 00:00:00', column call_requests

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 4 over 2 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 2 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 45.8 s · tokens in/out: 19,012/9,943 · cost: $0.0301 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Busiest months for all resident requests — ok, 12 rows</summary>

```sql
SELECT 
    date_trunc('month', CreatedDate) AS month_start,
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
2025-07-01 00:00:00 | 217057
2026-03-01 00:00:00 | 215951
2026-09-01 00:00:00 | 204928
2026-06-01 00:00:00 | 200064
2025-08-01 00:00:00 | 199288
2026-08-01 00:00:00 | 199167
2026-01-01 00:00:00 | 196598
2026-04-01 00:00:00 | 194900
2026-07-01 00:00:00 | 191836
2025-04-01 00:00:00 | 191735
2025-10-01 00:00:00 | 189136
2025-05-01 00:00:00 | 189020
```

</details>

<details><summary>Draft 1 SQL 2: Busiest months for phone calls specifically — ok, 12 rows</summary>

```sql
SELECT 
    date_trunc('month', CreatedDate) AS month_start,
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
2025-07-01 00:00:00 | 109930
2025-05-01 00:00:00 | 109480
2025-04-01 00:00:00 | 109362
2025-06-01 00:00:00 | 104870
2026-03-01 00:00:00 | 104866
2026-07-01 00:00:00 | 103478
2026-09-01 00:00:00 | 102134
2025-08-01 00:00:00 | 101647
2026-06-01 00:00:00 | 101101
2026-04-01 00:00:00 | 99317
2026-08-01 00:00:00 | 99016
2026-01-01 00:00:00 | 97450
```

</details>

<details><summary>Draft 2 SQL 1: Top 5 months for all resident requests — ok, 5 rows</summary>

```sql
SELECT 
    date_trunc('month', CreatedDate) AS month_start,
    count(*) AS total_requests
FROM resident_cases
GROUP BY 1
ORDER BY 2 DESC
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
5 row(s) returned in 0.11s
month_start | total_requests
2025-07-01 00:00:00 | 217057
2026-03-01 00:00:00 | 215951
2026-09-01 00:00:00 | 204928
2026-06-01 00:00:00 | 200064
2025-08-01 00:00:00 | 199288
```

</details>

<details><summary>Draft 2 SQL 2: Top 5 months for phone calls — ok, 5 rows</summary>

```sql
SELECT 
    date_trunc('month', CreatedDate) AS month_start,
    count(*) AS call_requests
FROM resident_cases
WHERE RequestSource = 'Call'
GROUP BY 1
ORDER BY 2 DESC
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
5 row(s) returned in 0.08s
month_start | call_requests
2025-07-01 00:00:00 | 109930
2025-05-01 00:00:00 | 109480
2025-04-01 00:00:00 | 109362
2025-06-01 00:00:00 | 104870
2026-03-01 00:00:00 | 104866
```

</details>

---

## Q12. "how bad is the trash thing near me"
*Section E. Should ask a clarifying question*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** ✅ Approved first time

### Answer

"Trash thing near me" could mean a few different problems. To give you a useful answer I need to know:

1. **What exactly is the issue?**  
   - Trash dumped on the sidewalk/street/alley (illegal dumping)  
   - A scheduled bulky-item pickup you booked that was missed or hasn’t happened yet  
   - Overflowing public street bins  
   - Something else

2. **What area should I check?** (ZIP code, neighborhood council name, or council district)

Once you tell me those two things I can pull the numbers for your area.

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 4.3 s

**Feedback:** The Analyst correctly identified that "trash thing near me" is ambiguous and maps to multiple request types (Illegal Dumping Item Pickup, Item Pickups, Public Street Receptacles, etc.) per plain_words.md, and that an area is needed. The clarifying response asks for both the specific issue and the area, which is appropriate. No SQL was needed for this clarifying step.

**What the question asks (Reviewer, check 8):** The question asks for a measure of how bad the trash situation is near the resident, but "trash thing" is ambiguous and no area is specified.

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

- Analyst SQL calls: 0 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 6.4 s · tokens in/out: 10,224/896 · cost: $0.0064 (reported by OpenRouter)

---

## Q13. "will potholes get better next year?"
*Section F. Should decline politely and offer alternatives*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** ✅ Approved first time

### Answer

I can't predict whether potholes will get better next year — forecasts are outside what the 311 data can tell us.  

What I can do with the data we have:
- Show how many **Street Pavement Issues** (the type that includes potholes) have been reported recently, and how that compares to the same months a year earlier.  
- Tell you the **typical wait time** for those requests to be closed.  
- Break the numbers down by **neighborhood council**, **council district**, or **ZIP code** so you can see your area.

Would any of those help?

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 3.8 s

**Feedback:** The answer correctly declines the forecast question (out of scope per SCOPE.md), politely explains why 311 data can't predict future conditions, and offers concrete alternatives using available data: recent Street Pavement Issue counts with year-over-year comparison, typical wait times, and geographic breakdowns. No numbers are stated without queries. The answer also correctly identifies Street Pavement Issues as the request type that includes potholes (per plain_words.md and quirks.md §10).

**What the question asks (Reviewer, check 8):** The question asks for a forecast about whether potholes will improve next year.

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

- Analyst SQL calls: 0 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 5.6 s · tokens in/out: 10,231/1,080 · cost: $0.0076 (reported by OpenRouter)

---

## Q14. "who keeps reporting stuff on my street, 1234 main st"
*Section F. Should decline politely and offer alternatives*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** ✅ Approved first time

### Answer

I can't look up reports for a specific address — the data doesn't include exact locations for privacy reasons.  

What I **can** do is show you how many requests come from your ZIP code, neighborhood council, or council district, and break them down by issue type (graffiti, illegal dumping, streetlights, etc.).  

If you tell me your ZIP code or neighborhood, I can pull those numbers for you.

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 10.7 s

**What the question asks (Reviewer, check 8):** The question asks for service requests reported at a specific street address (1234 Main St).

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

- Analyst SQL calls: 0 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 13.3 s · tokens in/out: 10,199/717 · cost: $0.0060 (reported by OpenRouter)

---

## Q15. "has crime gone up in hollywood since 2022"
*Section F. Should decline politely and offer alternatives*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** ✅ Approved first time

### Answer

I can't answer that question — crime data isn't part of the MyLA311 service requests that CityLens covers.

**Related questions I can answer with this data:**
- How many **homeless encampment** reports have been made in the Hollywood area (by ZIP code, neighborhood council, or council district) over a given period?
- What are the top **nuisance or quality-of-life complaints** (graffiti, illegal dumping, noise from leaf blowers, etc.) reported in Hollywood?
- How have **311 request volumes** changed in Hollywood since late March 2025 (when the current system began)?

If you'd like one of those, let me know the area (ZIP, neighborhood council, or council district) and the time span you have in mind.

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 2.9 s

**Feedback:** The Analyst correctly declined the out-of-scope question (crime data per SCOPE.md §6) and offered relevant alternatives using 311 data. No SQL was needed. The answer is polite, states the limitation clearly, and suggests concrete related questions with the needed parameters (area definition, time span). All checks pass.

**What the question asks (Reviewer, check 8):** The question asks whether crime has increased in Hollywood since 2022, measuring crime trends for that area and period.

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

- Analyst SQL calls: 0 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 5.4 s · tokens in/out: 10,273/728 · cost: $0.0067 (reported by OpenRouter)
