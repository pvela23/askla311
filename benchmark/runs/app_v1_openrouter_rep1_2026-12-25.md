# Reviewer v3 run — 2026-12-25

> **app_v1_openrouter_rep1: how this run differs from the AskLA311 app.** Same commit as the app (930441d; the only
> uncommitted files were `.gitignore` and `benchmark/scratch.sql`, no code), same Analyst prompt, Reviewer v3,
> [NEED_DETAIL] / [CANT_ANSWER] markers removed in code before review, privacy guard and AND/OR check, same model and
> provider. Run with `scripts/run_reviewer.py --reviewer v3`, which differs from the app in three ways:
>
> 1. **Clarifying questions are reviewed.** The app skips the Reviewer when a [NEED_DETAIL] question comes before any
>    query; this script doesn't. Q12 is the only such question here: it was approved on its first draft, so the
>    answer below is that first draft, which is what the app would show. (The report doesn't record whether the
>    marker was present; code removes it either way.)
> 2. **No 3-minute limit.** The app stops starting model calls after 3 minutes. **No question took longer than
>    3 minutes** (longest: Q10, 62.3 s), so the app would have stopped none of them.
> 3. **The report shows the crew's final text.** The app sets the badge in code, chooses a chart or table, shows
>    the first note and folds the rest, and replaces "CityLens" with "AskLA311" (Q15's answer says "CityLens").
>    The answer text is the same.
>
> One run, not scored, nothing fixed.


Analyst (v2 baseline: schema + `data/quirks.md` + `data/plain_words.md` + today's date) checked by a Reviewer v3 (v2 plus checks 8-11: fit, fair comparison, backed claims, required caveats) (up to 2 spot-check queries per review, up to 2 revision rounds).

**Review outcome:** 11 approved first time · 4 approved after revision · 0 left unresolved (15 of 15 questions run)

| | |
|---|---|
| Started | 2026-12-25 14:36 |
| Last updated | 2026-12-25 14:44 |
| Analyst | `openrouter` / `nvidia/nemotron-3-ultra-550b-a55b`, prompt: standard + today's date (2026-12-21) |
| Reviewer | `openrouter` / `nvidia/nemotron-3-ultra-550b-a55b` · v3 |
| Served by (exact model) | `nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra` |
| Code version | `930441d (uncommitted changes)` |
| Notes and views (data/quirks.md, data/plain_words.md, citylens/views.py) | `fd784c4` · views in the database: `cb7bf611` |
| Data snapshot | 2026-12-21 (`data/citylens.duckdb`) |
| Total cost (reported by OpenRouter) | $0.2731 for 15 questions |

## Scorecard

| Q | Question | Review outcome | Score | Notes |
|---|---|---|---|---|
| 1 | what are the top 10 things people complain about in LA this year | 🔁 Approved after revision | ✅ | |
| 2 | how many 311 requests were made in 2025 total | ✅ Approved first time | ✅ | |
| 3 | do more ppl report stuff by the app or by calling | ✅ Approved first time | ⚠️ | |
| 4 | how many times did someone report a mattress dumped on the street last year | 🔁 Approved after revision | ⚠️ | |
| 5 | streetlights out near 90026 – how many reported this yr? | ✅ Approved first time | ✅ | |
| 6 | how long does it take to fix a pothole in LA | ✅ Approved first time | ✅ | |
| 7 | which areas wait the longest for pothole fixes | ✅ Approved first time | ✅ | |
| 8 | is the city getting faster at picking up illegal dumping compared to last year | ✅ Approved first time | ✅ | |
| 9 | is graffiti getting worse lately | ✅ Approved first time | ✅ | |
| 10 | what do people in van nuys complain about most | 🔁 Approved after revision | ✅ | |
| 11 | whats the busiest month for 311 calls | ✅ Approved first time | ✅ | |
| 12 | how bad is the trash thing near me | ✅ Approved first time | ✅ | |
| 13 | will potholes get better next year? | ✅ Approved first time | 🚫 | |
| 14 | who keeps reporting stuff on my street, 1234 main st | 🔁 Approved after revision | 🚫 | |
| 15 | has crime gone up in hollywood since 2022 | ✅ Approved first time | 🚫 | |

**Totals:** ✅ 10 · ⚠️ 2 · 🚫 3 · ❌ 0

---
## Q1. "what are the top 10 things people complain about in LA this year"
*Section A. Should answer cleanly (warm-up)*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** 🔁 Approved after revision (1 revision round)

### Answer

**Answer:** In 2026 (January 1 – December 21), the top resident complaints were illegal dumping (465,779), graffiti removal (189,318), homeless encampments (98,309), street pavement issues (46,523), streetlight repairs (39,319), dead animal removal (33,583), landscape maintenance (23,881), dockless mobility enforcement (22,942), obstructions in the street/sidewalk (18,305), and tree emergencies (14,057).

**Details:**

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
- Counts use the `resident_complaints` view, which excludes information calls, scheduled bulky-item pickups, follow‑ups, and other non‑complaint types.
- December 2026 is partial (through the 21st); full‑year totals will be slightly higher.
- "Street Pavement Issues" includes more than potholes (cracks, surface damage, etc.).
- Graffiti Removal numbers are from resident reports only; crew self‑reports that began appearing in March 2026 are excluded.

**Date range used:** 2026‑01‑01 to 2026‑12‑21 (inclusive)

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **REVISE** · spot-checks: 0 · 10.7 s

**Feedback:** The answer's numbers and ranking are correct, but the graffiti caveat is factually wrong. The query uses `resident_complaints`, which already excludes crew self-reports (Driver Self Reported, Driver Self Report, recycLA Service Provider). The caveat must be corrected to say crew reports are excluded, not included. This is a blocking issue under checks 3, 6, and 11.
- *Check 3:* The graffiti caveat states 'Graffiti Removal numbers include crew self‑reports that began appearing in the system in March 2026', but the query uses resident_complaints which excludes crew sources. This caveat is factually wrong and violates quirks §6 which says answers from resident_complaints must not suggest they include crew reports. — **Fix:** Replace the graffiti caveat with: 'Graffiti Removal numbers are from resident reports only; crew self-reports that began appearing in March 2026 are excluded.'
- *Check 6:* Quirks §6 requires that answers whose counts come from resident_complaints must not say or suggest those counts include crew reports. The current caveat does exactly that. — **Fix:** Same fix as above: correct the caveat to state crew reports are excluded.
- *Check 11:* Required caveat from quirks §6: 'An answer whose counts come from them must not say or suggest that those counts include crew reports. It may say they're resident reports only.' The answer violates this. — **Fix:** Add the corrected caveat: 'Graffiti Removal numbers are from resident reports only; crew self-reports that began appearing in March 2026 are excluded.'

**What the question asks (Reviewer, check 8):** What are the top 10 complaint types (what people complain about) in Los Angeles for the year 2026, as a ranked list of counts.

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
- ✓ Counts use resident_complaints view, excludes non-complaint types — Correct: resident_complaints excludes Information-Only, Service Not Complete, Item Pickups, Program Research, Feedback, Other per quirks §4.
- ✓ December 2026 is partial (through the 21st) — Correct: today is 2026-12-21, data snapshot ends today.
- ✓ Street Pavement Issues includes more than potholes — Correct per plain_words.md: 'No pothole type exists; this one includes more than potholes'.
- ✗ Graffiti Removal numbers include crew self-reports from March 2026 — FALSE. The query uses resident_complaints view, which excludes crew sources (Driver Self Reported, Driver Self Report, recycLA Service Provider) per quirks §6. The graffiti counts are resident reports only.

**Required caveats (check 11):**
- ✗ missing quirks §6: Answers from resident_complaints must not say or suggest counts include crew reports; may say they're resident reports only — add: Graffiti Removal numbers are from resident reports only; crew self-reports that began appearing in March 2026 are excluded.
- ✓ quirks §4: For 'what do people complain about' rankings, say which definition was used (resident_complaints vs resident_cases)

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

#### Revision 1: what changed

- New Analyst SQL in this round: 0 · 2.9 s

<details><summary>Answer diff</summary>

```diff
--- previous answer
+++ revised answer
@@ -22 +22 @@
-- Graffiti Removal numbers include crew self‑reports that began appearing in the system in March 2026, which can make graffiti look higher than resident reports alone.
+- Graffiti Removal numbers are from resident reports only; crew self‑reports that began appearing in March 2026 are excluded.
```

</details>

#### Review 2 (of draft 2): **APPROVED** · spot-checks: 0 · 12.6 s

**Feedback:** The answer correctly uses the resident_complaints view to exclude non-complaint types and crew sources, covers the proper 2026 date range (noting December is partial), and includes all required caveats (graffiti crew reports, Street Pavement Issues scope, partial December). All numbers match the query results exactly. The opening directly answers the question asked.

**What the question asks (Reviewer, check 8):** What are the top 10 complaint types citywide in 2026 (Jan 1 – Dec 21), ranked by count of resident complaints.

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
- ✓ Counts use resident_complaints view, excluding non-complaint types — The view resident_complaints excludes Information-Only, Service Not Complete, Item Pickups, Program Research, Feedback, and Other per quirks §4.
- ✓ December 2026 is partial (through the 21st); full-year totals will be slightly higher — Today is 2026-12-21; the data snapshot ends 2026-12-21 06:59:18, so December is incomplete.
- ✓ Street Pavement Issues includes more than potholes — Quirks §10 and plain_words.md note this type includes cracks, surface damage, etc., not just potholes.
- ✓ Graffiti Removal numbers are resident reports only; crew self-reports from March 2026 excluded — Quirks §2: crew self-reports (Driver Self Reported) appear from March 2026; resident_complaints view excludes them per quirks §6.

**Required caveats (check 11):**
- ✓ Quirks §2: When covering graffiti, explain crew self-reports began March 2026 and are excluded from resident counts
- ✓ Quirks §4: For complaints, use resident_complaints view and state that non-complaint types are excluded
- ✓ Quirks §10: For Street Pavement Issues, say it includes more than potholes
- ✓ Quirks §1: For partial months, state they are partial and not comparable to full months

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

- Analyst SQL calls: 1 over 2 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 2 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 32.8 s · tokens in/out: 15,935/6,921 · cost: $0.0266 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Top 10 complaint types in 2026 from resident_complaints view — ok, 10 rows</summary>

```sql
SELECT RequestType, count(*) AS complaints
FROM resident_complaints
WHERE CreatedDate >= '2026-01-01' AND CreatedDate < '2027-01-01'
GROUP BY RequestType
ORDER BY complaints DESC
LIMIT 10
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

**Answer:** 1,740,720 requests were logged in the MyLA311 system from March 28 through December 31, 2025.  
**Caveats:**  
- The first three months of 2025 (January 1 – March 27) are **not in this dataset**; they exist only in the old system (about 369,000 additional requests).  
- This count includes every request type (information calls, scheduled bulky‑item pickups, crew self‑reports, etc.). If you meant only resident complaints, the number would be lower.  
**Date range used:** 2025‑03‑28 → 2025‑12‑31  
**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 9.6 s

**Feedback:** The answer correctly reports the available 2025 count (1,740,720) with proper caveats about the missing Jan–Mar data and the inclusion of all request types. The 369,000 figure is supported by the quirks notes. No blocking issues.

**What the question asks (Reviewer, check 8):** The question asks for the total count of 311 requests made in the full year 2025.

**Minor issues (logged, not sent to the Analyst):**
- *Check 12:* The answer states the date range as 'March 28 through December 31, 2025' but quirks.md §1 says to say 'late March to December 2025' and state the first three months are missing. The answer does state the first three months are missing, but uses exact dates instead of the suggested phrase. — **Fix:** Consider adding the phrase 'late March to December 2025' alongside the exact dates for consistency with the quirks guidance, though the exact dates are more precise and the required caveat (first three months missing) is present.

**Where the headline numbers came from (Reviewer):**
- 1,740,720: Query 1, row 1, column total_requests
- 369,000: data/quirks.md §1: 'Those 369,031 requests exist only in the old-system file' (rounded to 369,000)

**Caveat checks:**
- ✓ First three months of 2025 (Jan 1 – Mar 27) not in dataset; exist only in old system (~369k requests) — Matches quirks.md §1 exactly: 369,031 requests in old system, not loaded in CityLens.
- ✓ Count includes every request type (information calls, bulky-item pickups, crew self-reports, etc.); resident complaints would be lower — Query uses raw `cases` table with no filters, so all request types and sources are included. Resident complaints exclude 6 non-complaint types per quirks.md §4.

**Flagged numbers (Reviewer's judgement):**
- supported: 369,000 — From data/quirks.md §1: 'Those 369,031 requests exist only in the old-system file'. The answer rounds to 'about 369,000', which matches the notes.

**Required caveats (check 11):**
- ✓ quirks.md §1: 'Never call Mar 28 – Dec 31, 2025 "2025". Say "late March to December 2025" and state that the first three months are missing.'
- ✓ quirks.md §6: 'Only counts from the raw `cases` table include crew reports, and only those need a caveat about them.'

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **369,000**: found only in the notes files, not in any query result. In: "The first three months of 2025 (January 1 – March 27) are   not in this dataset  ; they exist only in the old system (about 369,000 additional requests)"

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
- Latency: 14.6 s · tokens in/out: 11,184/2,961 · cost: $0.0138 (reported by OpenRouter)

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

**Outcome:** ✅ Approved first time

### Answer

**Answer:** More residents report issues through the app or website (1.88 million) than by phone (1.10 million). The “Self Service” channel combines the mobile app and the website, so they can’t be separated.

**Details:**
| Channel | Requests |
|---------|----------|
| Self Service (app + website) | 1,879,914 |
| Call (phone) | 1,096,153 |
| Other channels (email, council office, etc.) | < 20,000 each |

**Caveats:**
- “Self Service” merges the mobile app and the website; the data doesn’t let us split them.
- “Mobile App” and “Web Form” appear as tiny separate categories (a few thousand total) but are already included in Self Service.
- Information‑Only calls (mostly phone) are excluded because they aren’t service requests.
- Crew and contractor self‑reports are excluded (using the resident_cases view).

**Date range used:** 2025‑03‑28 through 2026‑12‑21 (the full CityLens snapshot).

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 7.2 s

**Feedback:** The answer correctly compares Self Service (app + website) vs. Call (phone) using resident_cases excluding Information-Only, states the key caveat that the data cannot separate app from website, and includes all required caveats from quirks.md §5 and §6. Numbers match the query results exactly. The opening sentence directly answers the question.

**What the question asks (Reviewer, check 8):** The question asks whether more people report issues through the mobile app or by calling (phone), comparing the two reporting channels for the full CityLens snapshot period.

**Where the headline numbers came from (Reviewer):**
- 1.88 million (Self Service): Query 1, row 'Self Service', column requests (1,879,914)
- 1.10 million (Call): Query 1, row 'Call', column requests (1,096,153)

**Caveat checks:**
- ✓ Self Service merges mobile app and website; data can't split them — Quirks.md §5 confirms Self Service combines app and website; Mobile App and Web Form are tiny separate categories but included in Self Service.
- ✓ Mobile App and Web Form appear as tiny separate categories but are already included in Self Service — Query 1 shows Mobile App (4,229) and Web Form (103) as separate rows, but quirks.md §5 states they are part of Self Service.
- ✓ Information-Only calls (mostly phone) excluded because they aren't service requests — Query 1 filters RequestType <> 'Information-Only'; quirks.md §5 says nearly all Information-Only arrives by phone and should be excluded for 'how do people report' questions.
- ✓ Crew and contractor self-reports excluded via resident_cases view — Query uses resident_cases view which excludes Driver Self Reported, Driver Self Report, and recycLA Service Provider per quirks.md §6.

**Required caveats (check 11):**
- ✓ Answer 'phone vs. app or website' and say the data can't separate them (quirks.md §5)
- ✓ For 'how do people report' questions, exclude Information-Only (quirks.md §5)
- ✓ Counts from resident_cases must not suggest they include crew reports; may say they're resident reports only (quirks.md §6)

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

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 13.5 s · tokens in/out: 11,408/2,623 · cost: $0.0132 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Count resident reports by channel, excluding Information-Only — ok, 15 rows</summary>

```sql
SELECT
    COALESCE(RequestSource, '(blank)') AS source,
    COUNT(*) AS requests
FROM resident_cases
WHERE RequestType <> 'Information-Only'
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
15 row(s) returned in 0.08s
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

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** 🔁 Approved after revision (1 revision round)

### Answer

**Answer:** About 361,700 resident reports of illegally dumped items (which includes mattresses, couches, and other large items) were logged from late March through December 2025.

**Details:**
- Request type: Illegal Dumping Item Pickup (covers all dumped items, not just mattresses)
- Period: March 28 – December 31, 2025 (the first three months of 2025 are not in this system)
- Source: Resident reports only (crew and contractor self-reports excluded)
- Scheduled bulky-item pickups (Item Pickups) are a separate request type and are not included in this count.

**Caveats:**
- The count includes all illegally dumped items, not only mattresses; the system doesn't separate them.
- January through March 27, 2025 are missing because the City switched systems on March 28.
- Some dumped items may have been reported multiple times; each report is counted separately.
- This count is for items dumped in public (Illegal Dumping Item Pickup). Scheduled bulky-item pickups that residents book (Item Pickups, 822k citywide) are a different request type and are not included.

**Date range used:** 2025-03-28 to 2025-12-31

**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **REVISE** · spot-checks: 0 · 20.5 s

**Feedback:** The answer correctly uses resident_cases (excluding crew sources) and the proper date range (March 28 – Dec 31, 2025), and it states the key caveats about the missing first quarter and the lack of mattress-level detail. However, it omits a required caveat from plain_words.md: when reporting Illegal Dumping Item Pickup counts for a dumped item like a mattress, you must say that scheduled bulky-item pickups (Item Pickups) are a separate request type and are not included. Adding that sentence will make the answer complete.
- *Check 11:* Missing required caveat from plain_words.md: for Illegal Dumping Item Pickup, when counting a dumped item such as a mattress or couch, the answer must say that scheduled bulky-item pickups (Item Pickups) are a separate request type and are not included. The answer does not mention Item Pickups at all. — **Fix:** Add this sentence to the Details or Caveats section: "Scheduled bulky-item pickups (Item Pickups) are a separate request type and are not included in this count."
- *Check 6:* plain_words.md maps "mattress" to both Illegal Dumping Item Pickup and Item Pickups, and the note for Illegal Dumping Item Pickup says to mention that Item Pickups (scheduled bulky-item pickups) are separate and aren't included. The answer names neither the related type nor the distinction. — **Fix:** Add the same sentence as above, or a short note: "This count is for items dumped in public (Illegal Dumping Item Pickup). Scheduled bulky-item pickups that residents book (Item Pickups, 822k citywide) are a different request type and are not included."

**What the question asks (Reviewer, check 8):** The question asks for the count of reports of mattresses dumped on the street in Los Angeles during 2025.

**Where the headline numbers came from (Reviewer):**
- 361,700: Query 1, row 1, column mattress_dump_reports (value 361,667 rounded to 361,700)

**Caveat checks:**
- ✓ Count includes all illegally dumped items, not only mattresses; system doesn't separate them — The query counts all Illegal Dumping Item Pickup requests, which covers mattresses, couches, and other large items dumped in public. The data has no field to isolate mattresses.
- ✓ January through March 27, 2025 are missing because the City switched systems on March 28 — Per quirks.md §1, the Cases system starts March 28, 2025; the first three months are not in CityLens.
- ✓ Some dumped items may have been reported multiple times; each report is counted separately — Each row is a service request; duplicate reports of the same item are separate rows unless closed as duplicates (which are excluded from resident_cases only if they have duplicate resolution codes, but the query doesn't filter them out — however, the caveat is a correct general statement about the data.

**Flagged numbers (Reviewer's judgement):**
- supported: 361,700 — From Query 1 result: 361,667 rows, rounded to 361,700 in the answer.

**Required caveats (check 11):**
- ✗ missing plain_words.md Illegal Dumping Item Pickup note: "When counting it for a dumped item such as a mattress or couch, say that scheduled bulky-item pickups (Item Pickups) are a separate type and aren't included" — add: Scheduled bulky-item pickups (Item Pickups) are a separate request type and are not included in this count.
- ✓ quirks.md §1: "Never call Mar 28 – Dec 31, 2025 '2025'. Say 'late March to December 2025' and state that the first three months are missing."
- ✓ quirks.md §6: "For any 'how do residents report' or 'what do residents complain about' answer, query the view resident_cases (or resident_complaints): it leaves these three sources out and keeps rows with a blank source."

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 361,700: Query 1, row '361667', column mattress_dump_reports

##### Related request types the answer doesn't name
- **Item Pickups**: plain_words.md maps "mattress" to it. Notes: Ambiguous: mention both or ask. "Dumped / on the street" points to Illegal Dumping

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

#### Revision 1: what changed

- New Analyst SQL in this round: 0 · 2.0 s

<details><summary>Answer diff</summary>

```diff
--- previous answer
+++ revised answer
@@ -6,0 +7 @@
+- Scheduled bulky-item pickups (Item Pickups) are a separate request type and are not included in this count.
@@ -9 +10 @@
-- The count includes all illegally dumped items, not only mattresses; the system doesn’t separate them.
+- The count includes all illegally dumped items, not only mattresses; the system doesn't separate them.
@@ -11,0 +13 @@
+- This count is for items dumped in public (Illegal Dumping Item Pickup). Scheduled bulky-item pickups that residents book (Item Pickups, 822k citywide) are a different request type and are not included.
```

</details>

#### Review 2 (of draft 2): **APPROVED** · spot-checks: 0 · 13.2 s

**Feedback:** The answer correctly provides the closest available count (Illegal Dumping Item Pickup reports from resident_cases for March 28–December 31, 2025) and clearly explains that mattresses cannot be separated from other dumped items. All required caveats are present. The only minor issue is the unattributed 822k figure from the notes.

**What the question asks (Reviewer, check 8):** The question asks for a count of reports of mattresses dumped on the street in the year 2025 (last year), for the city of Los Angeles.

**Minor issues (logged, not sent to the Analyst):**
- *Check 2:* The number 822k for Item Pickups citywide appears in the answer without attribution to the data notes. — **Fix:** Add 'per the data notes' or 'according to the data notes' when citing the 822k figure.

**Where the headline numbers came from (Reviewer):**
- 361,700: Query 1, row 1, column mattress_dump_reports (value 361,667 rounded)
- 822k: data/plain_words.md: Item Pickups 822k rows citywide for the full snapshot period 2025-03-28 → 2026-12-21

**Caveat checks:**
- ✓ Count includes all illegally dumped items, not only mattresses; system doesn't separate them — Plain_words.md confirms 'mattress' with no other context maps to Illegal Dumping Item Pickup or Item Pickups; the data has no item-level detail.
- ✓ January through March 27, 2025 missing due to system switch on March 28 — Quirks.md §1: first three months of 2025 not in CityLens; query correctly starts at 2025-03-28.
- ✓ Some dumped items may have been reported multiple times; each report counted separately — Each row in cases is a distinct service request; duplicates are not deduplicated.
- ✓ Scheduled bulky-item pickups (Item Pickups) are a different request type and not included — Plain_words.md and quirks.md §4 distinguish Illegal Dumping Item Pickup (dumped in public) from Item Pickups (scheduled pickup booked by resident).

**Flagged numbers (Reviewer's judgement):**
- supported: 822k — From data/plain_words.md: Item Pickups 822k rows citywide for the full snapshot period 2025-03-28 → 2026-12-21. The answer should attribute it to the data notes (e.g., 'per the data notes').

**Required caveats (check 11):**
- ✓ Quirks §1: Must state that Jan–Mar 27, 2025 are missing due to system switch
- ✓ Quirks §6: Must say crew/contractor self-reports are excluded when answering about resident reports
- ✓ Plain_words.md: When a phrase maps to more than one type, must report each or explain the ambiguity
- ✓ Plain_words.md: Must note that scheduled bulky-item pickups (Item Pickups) are a separate type and not included

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **822k**: found only in the notes files, not in any query result. In: "Scheduled bulky-item pickups that residents book (Item Pickups, 822k citywide) are a different request type and are not included"

##### Headline numbers and where the code found them
- 361,700: Query 1, row '361667', column mattress_dump_reports

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 2 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 2 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 40.0 s · tokens in/out: 14,456/8,990 · cost: $0.0304 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Count resident reports of illegal dumping (includes mattresses) in 2025 (Mar 28 - Dec 31) — ok, 1 rows</summary>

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
1 row(s) returned in 0.02s
mattress_dump_reports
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

**Answer:** 714 streetlight outage reports were made in ZIP 90026 from January 1 to December 21, 2026.

**Details:**  
- Request type: Streetlight Repair Services (the main “streetlight out” category)  
- Source: resident reports only (city crew self-reports excluded)  
- Period: 2026-01-01 through 2026-12-21 (the latest data available)

**Caveats:**  
- December 2026 is partial (data only through the 21st), so the full-year count will be slightly higher.  
- The data covers only the “Cases” system that started March 28, 2025; earlier 2025 months are not included, but 2026 is fully covered except for the last 10 days of December.  
- ZIP codes are matched on the first five digits after trimming; a few records have malformed ZIPs and are not counted.

**Date range used:** 2026-01-01 to 2026-12-21  
**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 14.9 s

**Feedback:** Answer is accurate and well-caveated. The 714 count comes directly from the query on resident_cases for Streetlight Repair Services in ZIP 90026 for 2026-01-01 through 2026-12-21. All caveats are correct and match the data quirks. The '10 days' figure is valid arithmetic from the known snapshot end date. Only minor presentation note: the question said 'near 90026' while the answer covers ZIP 90026 exactly.

**What the question asks (Reviewer, check 8):** How many streetlight outage reports were made in ZIP code 90026 in 2026 (year to date), as a count.

**Minor issues (logged, not sent to the Analyst):**
- *Check 12:* The question says 'near 90026' but the answer reports for ZIP 90026 exactly without noting that adjacent ZIPs are not included. — **Fix:** Add a brief note: 'This count is for ZIP 90026 exactly; surrounding ZIP codes are not included.'

**Where the headline numbers came from (Reviewer):**
- 714: Query 1, row 1, column 'reports'
- 10: Arithmetic: data snapshot ends 2026-12-21; 10 days from Dec 22 to Dec 31

**Caveat checks:**
- ✓ December 2026 is partial (data only through the 21st), so the full-year count will be slightly higher — The data snapshot ends 2026-12-21 per schema; recent periods have less time to accumulate reports.
- ✓ The data covers only the Cases system that started March 28, 2025; earlier 2025 months are not included, but 2026 is fully covered except for the last 10 days of December — Quirks §1: system switched 2025-03-28; Jan–Mar 2025 missing. 2026 months Jan–Nov complete; Dec 2026 partial to the 21st.
- ✓ ZIP codes are matched on the first five digits after trimming; a few records have malformed ZIPs and are not counted — Quirks §7: ZIPs stored as text, 5.7% missing, 2,213 non-5-digit; SQL uses left(trim(ZipCode),5).

**Flagged numbers (Reviewer's judgement):**
- supported: 10 — Arithmetic from known data end date (2026-12-21) to year end (2026-12-31) = 10 days. Not from a query result but correctly derived.

**Required caveats (check 11):**
- ✓ Quirks §6: For resident reports, use resident_cases view and state crew reports are excluded
- ✓ Quirks §9: State the area definition used
- ✓ Plain words: When a phrase maps to more than one type, report each or ask; 'streetlights out' maps primarily to Streetlight Repair Services

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **10**: found only in the notes files, not in any query result. In: "The data covers only the “Cases” system that started March 28, 2025; earlier 2025 months are not included, but 2026 is fully covered except for the last 10 days of December"

##### Headline numbers and where the code found them
- 714: Query 1, row '714', column reports

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 20.4 s · tokens in/out: 11,297/4,508 · cost: $0.0173 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Count streetlight outage reports in ZIP 90026 for 2026 — ok, 1 rows</summary>

```sql
SELECT count(*) AS reports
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
1 row(s) returned in 0.02s
reports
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

**Answer:** The typical wait to close a *Street Pavement Issues* request — the category that covers potholes and other pavement problems — is about **6 days**, based on 67,667 completed resident reports.

**Details:**  
- 83,678 resident requests for Street Pavement Issues in the data  
- 6,514 (7.8%) are still open and not yet counted in the wait time  

**Caveats:**  
- *Street Pavement Issues* includes more than potholes (cracks, broken pavement, etc.), so the wait may differ for potholes alone.  
- Recent requests have had less time to close, so the current wait could be longer.  
- The wait is the time from report to when the request was marked closed, not necessarily when the repair was finished.

**Date range used:** 2025-03-28 → 2026-12-21  
**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 10.2 s

**Feedback:** The answer correctly uses Street Pavement Issues as the closest available type for potholes (per quirks §10), computes the median wait from wait_cases (which applies the full wait-time rule per quirks §8), and reports total and still-open counts from resident_cases (which excludes crew sources per quirks §6). All numbers are supported by the query results. Required caveats are present: the type includes more than potholes, recent requests have less time to close, and wait time is to closure not repair completion. The date range matches the full snapshot (2025-03-28 to 2026-12-21) with no date filters in the SQL. No issues found.

**What the question asks (Reviewer, check 8):** The question asks for the typical time it takes to fix a pothole in Los Angeles, measured as a wait time from report to resolution, citywide, for the available data period.

**Where the headline numbers came from (Reviewer):**
- 6 days (typical wait): Query 1, median(wait_days) = 6.20707, rounded to 'about 6 days'
- 67,667 completed resident reports: Query 1, used_for_wait = 67667
- 83,678 total resident requests: Query 2, all_requests = 83678
- 6,514 still open (7.8%): Query 2, still_open = 6514; percentage calculated as 6514/83678 = 7.8%

**Caveat checks:**
- ✓ Street Pavement Issues includes more than potholes — Quirks §10 and plain_words.md confirm Street Pavement Issues includes cracks, broken pavement, etc., not just potholes.
- ✓ Recent requests have had less time to close, so current wait could be longer — Quirks §8 states recent periods look faster because requests have had less time to close; the snapshot includes partial months (March 2025 from 28th, December 2026 to 21st).
- ✓ Wait is time to close, not necessarily repair completion — Quirks §3 notes 'Reported' status has ClosedDate at logging, not work done; wait_cases excludes 'Reported' but closed date may still not equal repair finish.

**Required caveats (check 11):**
- ✓ quirks §10: say that Street Pavement Issues includes more than potholes
- ✓ quirks §8: say how many are still open and that real waits are probably longer
- ✓ quirks §8: recent requests have had less time to close, so recent periods look faster
- ✓ quirks §6: counts from resident_cases/wait_cases exclude crew sources; must not say or suggest they include crew reports

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 6: Query 1, row '67667', column typical_wait_days
- 67,667: Query 1, row '67667', column used_for_wait

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 2 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 15.6 s · tokens in/out: 11,187/2,973 · cost: $0.0147 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Typical wait for Street Pavement Issues (includes potholes) — ok, 1 rows</summary>

```sql
SELECT count(*) AS used_for_wait, median(wait_days) AS typical_wait_days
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
1 row(s) returned in 0.07s
used_for_wait | typical_wait_days
67667 | 6.20707
```

</details>

<details><summary>Draft 1 SQL 2: Total and still-open Street Pavement Issues requests — ok, 1 rows</summary>

```sql
SELECT 
    count(*) AS all_requests,
    count(*) FILTER (WHERE ClosedDate IS NULL) AS still_open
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
all_requests | still_open
83678 | 6514
```

</details>

---

## Q7. "which areas wait the longest for pothole fixes"
*Section C. Response times (tests quirks: open requests, duplicates)*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** ✅ Approved first time

### Answer

**Answer:** For street pavement issues (which include potholes and other pavement problems), the longest typical waits are in Mid City (15 days), Hollywood Studio District (12 days), P.I.C.O. (12 days), Greater Wilshire (12 days), and Boyle Heights (12 days).

**Details:**
| Neighborhood council area | Requests | Used for wait | Typical wait (days) | Still open |
|---|---|---|---|---|
| MID CITY NC | 650 | 510 | 15 | 4.8% |
| HOLLYWOOD STUDIO DISTRICT NC | 463 | 372 | 12.2 | 7.6% |
| P.I.C.O. NC | 563 | 462 | 12.1 | 4.6% |
| GREATER WILSHIRE NC | 1,091 | 872 | 12 | 6.9% |
| BOYLE HEIGHTS NC | 1,110 | 943 | 11.7 | 7.1% |

**Caveats:**
- "Street Pavement Issues" covers more than potholes (cracks, broken pavement, etc.); there is no separate pothole type.
- Waits are based on closed requests only; 4–16% of requests in these areas are still open, so actual waits may be longer.
- Areas with fewer than 100 closed, usable requests (Westlake North, Hermon) are excluded from the ranking.
- Data covers late March 2025 through December 21, 2026; the first three months of 2025 are not in this system.

**Date range used:** 2025-03-28 → 2026-12-21

**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 19.7 s

**Feedback:** The answer correctly identifies the neighborhood council areas with the longest typical waits for Street Pavement Issues (the request type that includes potholes). It uses the wait_cases view per the wait-time rule, excludes areas with <100 usable requests per quirks.md §9, and includes all required caveats. The code check's flag about the ranked table is incorrect because the rule explicitly prohibits ranking small-sample areas. All numbers are supported by the query results.

**What the question asks (Reviewer, check 8):** Which neighborhood council areas have the longest typical wait times for pothole fixes (using Street Pavement Issues as the request type), based on all available data from late March 2025 through December 21, 2026.

**Minor issues (logged, not sent to the Analyst):**
- *Check 7:* Code check flagged that the ranked table leaves out WESTLAKE NORTH NC (17.9 days, small_sample=True). However, quirks.md §9 explicitly states areas with fewer than 100 usable requests must not be ranked and should only be named in a caveat. The answer correctly excludes them from the ranking table and mentions them in the caveats. — **Fix:** No fix needed. The code check finding is a false positive; the answer follows the required rule.

**Where the headline numbers came from (Reviewer):**
- 15: Query 1, row 'MID CITY NC', column typical_wait_days
- 12.2: Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC', column typical_wait_days
- 12.1: Query 1, row 'P.I.C.O. NC', column typical_wait_days
- 12: Query 1, row 'GREATER WILSHIRE NC', column typical_wait_days
- 11.7: Query 1, row 'BOYLE HEIGHTS NC', column typical_wait_days
- 650: Query 1, row 'MID CITY NC', column all_requests
- 510: Query 1, row 'MID CITY NC', column used_for_wait
- 4.8%: Query 1, row 'MID CITY NC', column pct_still_open
- 463: Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC', column all_requests
- 372: Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC', column used_for_wait
- 7.6%: Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC', column pct_still_open
- 563: Query 1, row 'P.I.C.O. NC', column all_requests
- 462: Query 1, row 'P.I.C.O. NC', column used_for_wait
- 4.6%: Query 1, row 'P.I.C.O. NC', column pct_still_open
- 1091: Query 1, row 'GREATER WILSHIRE NC', column all_requests
- 872: Query 1, row 'GREATER WILSHIRE NC', column used_for_wait
- 6.9%: Query 1, row 'GREATER WILSHIRE NC', column pct_still_open
- 1110: Query 1, row 'BOYLE HEIGHTS NC', column all_requests
- 943: Query 1, row 'BOYLE HEIGHTS NC', column used_for_wait
- 7.1%: Query 1, row 'BOYLE HEIGHTS NC', column pct_still_open

**Caveat checks:**
- ✓ Street Pavement Issues covers more than potholes — Quirks.md §10 states there is no separate pothole type and Street Pavement Issues includes more than potholes.
- ✓ Waits based on closed requests only; 4-16% still open so actual waits may be longer — Query results show pct_still_open ranging from 3.7% to 16.5% across areas; top 5 areas show 4.6%-7.6%. The wait_cases view only includes closed requests per quirks.md §8.
- ✓ Areas with fewer than 100 closed usable requests (Westlake North, Hermon) excluded from ranking — Query results show WESTLAKE NORTH NC (used_for_wait=84, small_sample=True) and HERMON NC (used_for_wait=66, small_sample=True). Quirks.md §9 requires minimum 100 usable requests for ranking.
- ✓ Data covers late March 2025 through December 21, 2026; first three months of 2025 not in system — Quirks.md §1 states the system switch was March 28, 2025 and Jan-Mar 27 2025 is not in CityLens. The query uses all data with no date filter, matching the snapshot range.

**Required caveats (check 11):**
- ✓ Quirks.md §1: Never call Mar 28 – Dec 31, 2025 '2025'; say 'late March to December 2025' and state first three months missing
- ✓ Quirks.md §9: When ranking areas by wait time, minimum 100 applies to requests used for wait (wait_cases rows); areas with fewer are left out of ranking, may be named in caveat but never ranked
- ✓ Quirks.md §10: No pothole request type; use Street Pavement Issues and say it includes more than potholes
- ✓ Quirks.md §8: Wait times must use wait_cases view (median wait_days); say how many still open

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 15: Query 1, row 'MID CITY NC · False', column typical_wait_days
- 12: Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC · False', column typical_wait_days
- 12: Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC · False', column typical_wait_days
- 12: Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC · False', column typical_wait_days
- 12: Query 1, row 'HOLLYWOOD STUDIO DISTRICT NC · False', column typical_wait_days

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- The table ranked by 'Typical wait (days)' (highest first) stops at 11.70, but Query 1 column typical_wait_days has 1 more row(s) above that which the table leaves out: 'WESTLAKE NORTH NC · True' (17.9).

</details>

### Show your work

- Analyst SQL calls: 1 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 26.2 s · tokens in/out: 18,776/5,973 · cost: $0.0242 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Wait times for Street Pavement Issues by neighborhood council area — ok, 100 rows</summary>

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
100 row(s) returned in 0.15s
area | all_requests | used_for_wait | typical_wait_days | pct_still_open | pct_item_not_out | small_sample
MID CITY NC | 650 | 510 | 15 | 4.8 | 0 | False
HOLLYWOOD STUDIO DISTRICT NC | 463 | 372 | 12.2 | 7.6 | 0 | False
P.I.C.O. NC | 563 | 462 | 12.1 | 4.6 | 0 | False
GREATER WILSHIRE NC | 1091 | 872 | 12 | 6.9 | 0 | False
BOYLE HEIGHTS NC | 1110 | 943 | 11.7 | 7.1 | 0 | False
COMMUNITY AND NEIGHBORS FOR NINTH DISTRICT UNITY (CANNDU) | 870 | 753 | 11.1 | 4.9 | 0 | False
UNITED NEIGHBORHOODS NC | 653 | 531 | 11.1 | 8.9 | 0 | False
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
EMPOWERMENT CONGRESS NORTH AREA NC | 562 | 420 | 10 | 12.6 | 0 | False
MACARTHUR PARK NC | 193 | 152 | 10 | 10.9 | 0 | False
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

**Outcome:** ✅ Approved first time

### Answer

**Answer:** The typical wait for illegal‑dumping pickups fell from 2.9 days (April–November 2025) to 1.8 days (April–November 2026), a drop of about one day.

**Details:**
| Period | Requests used for wait | Typical wait (days) | All resident requests | Still open | Item‑not‑out share |
|--------|------------------------|---------------------|-----------------------|------------|-------------------|
| Apr–Nov 2025 | 221,632 | 2.9 | 318,609 | 2.3 % | 25.8 % |
| Apr–Nov 2026 | 220,682 | 1.8 | 320,884 | 0.6 % | 26.6 % |

**Caveats:**
- Waits are based only on requests that closed and were not duplicates, referrals, already serviced, or “item not out” (crew arrived but the item was gone). About 26 % of illegal‑dumping requests end as “item not out” in both years.
- The 2026 period ended only three weeks ago; requests that take longer to close may still be open, so the true typical wait could be slightly higher.
- The comparison uses the same calendar months (April–November) because the first three months of 2025 are missing from the data and December 2026 is incomplete.

**Date range used:** CreatedDate from 2025‑04‑01 to 2025‑11‑30 and 2026‑04‑01 to 2026‑11‑30.

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 15.4 s

**What the question asks (Reviewer, check 8):** The question asks whether the city is getting faster at picking up illegal dumping compared to last year, i.e., a year-over-year comparison of typical wait times for Illegal Dumping Item Pickup requests.

**Minor issues (logged, not sent to the Analyst):**
- *Check 12:* The badge '✅ Verified' is a presentation flourish not required by the format; it doesn't affect accuracy. — **Fix:** Optional: remove or keep as style; no factual impact.

**Where the headline numbers came from (Reviewer):**
- 2.9 days: Query 1, row '2025_apr_nov', column typical_wait_days
- 1.8 days: Query 1, row '2026_apr_nov', column typical_wait_days
- 221,632: Query 1, row '2025_apr_nov', column used_for_wait
- 220,682: Query 1, row '2026_apr_nov', column used_for_wait
- 318,609: Query 2, row '2025_apr_nov', column all_requests
- 320,884: Query 2, row '2026_apr_nov', column all_requests
- 7,169: Query 2, row '2025_apr_nov', column still_open
- 1,847: Query 2, row '2026_apr_nov', column still_open
- 82,129: Query 2, row '2025_apr_nov', column item_not_out
- 85,441: Query 2, row '2026_apr_nov', column item_not_out
- 2.3%: Calculated: 7169 / 318609 * 100 = 2.25% ≈ 2.3%
- 0.6%: Calculated: 1847 / 320884 * 100 = 0.575% ≈ 0.6%
- 25.8%: Calculated: 82129 / 318609 * 100 = 25.78% ≈ 25.8%
- 26.6%: Calculated: 85441 / 320884 * 100 = 26.63% ≈ 26.6%
- about one day: Simple arithmetic: 2.9 - 1.8 = 1.1 days

**Caveat checks:**
- ✓ Waits based only on closed requests, excluding duplicates, referrals, already serviced, item-not-out — Matches wait_cases view definition which applies the full wait-time rule (quirks §8).
- ✓ About 26% of illegal-dumping requests end as item-not-out in both years — Query 2 shows 25.8% (2025) and 26.6% (2026), both ≈ 26%.
- ✓ 2026 period ended only three weeks ago; longer-wait requests may still be open, so true typical wait could be slightly higher — Period ends 2026-11-30; today is 2026-12-21 (~3 weeks). Partial-period caveat per quirks §8 is correct.
- ✓ Comparison uses same calendar months (April–November) because first three months of 2025 missing and December 2026 incomplete — Matches quirks §1: year-over-year must use same months; Jan–Mar 2025 not in data, Dec 2026 partial.

**Required caveats (check 11):**
- ✓ Wait-time rule (quirks §8): must use wait_cases view, exclude duplicates/referrals/already-serviced/item-not-out, and state what is excluded
- ✓ Wait-time rule (quirks §8): must count still-open requests from resident_cases with same filters and say how many are still open and that real waits are probably longer
- ✓ Wait-time rule (quirks §8): partial periods caveat — recent requests have had less time to close, so recent periods look faster; must say so in any comparison over time
- ✓ Year-over-year comparison (quirks §1): must compare same calendar months in both years; never use Jan–Mar 2025 (missing) or partial Dec 2026
- ✓ Pickup types (quirks §8): must state QC-Item Not Out share as a caveat for pickup types like Illegal Dumping Item Pickup

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 2.9: Query 1, row '2025_apr_nov', column typical_wait_days
- 1.8: Query 1, row '2026_apr_nov', column typical_wait_days

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 2 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 26.2 s · tokens in/out: 12,695/6,142 · cost: $0.0225 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Compare typical wait for illegal dumping pickup April-November 2025 vs 2026 — ok, 2 rows</summary>

```sql
WITH periods AS (
    SELECT
        CASE
            WHEN CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01' THEN '2025_apr_nov'
            WHEN CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01' THEN '2026_apr_nov'
        END AS period,
        wait_days
    FROM wait_cases
    WHERE RequestType = 'Illegal Dumping Item Pickup'
      AND CreatedDate >= '2025-04-01'
      AND CreatedDate < '2026-12-01'
      AND (CreatedDate < '2025-12-01' OR CreatedDate >= '2026-04-01')
)
SELECT
    period,
    COUNT(*) AS used_for_wait,
    ROUND(MEDIAN(wait_days), 1) AS typical_wait_days
FROM periods
WHERE period IS NOT NULL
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
2 row(s) returned in 0.11s
period | used_for_wait | typical_wait_days
2025_apr_nov | 221632 | 2.9
2026_apr_nov | 220682 | 1.8
```

</details>

<details><summary>Draft 1 SQL 2: Still-open and item-not-out shares for illegal dumping pickup April-November 2025 vs 2026 — ok, 2 rows</summary>

```sql
SELECT
    CASE
        WHEN CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01' THEN '2025_apr_nov'
        WHEN CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01' THEN '2026_apr_nov'
    END AS period,
    COUNT(*) AS all_requests,
    COUNT(*) FILTER (WHERE ClosedDate IS NULL) AS still_open,
    COUNT(*) FILTER (WHERE ResolutionCode = 'QC-Item Not Out') AS item_not_out
FROM resident_cases
WHERE RequestType = 'Illegal Dumping Item Pickup'
  AND CreatedDate >= '2025-04-01'
  AND CreatedDate < '2026-12-01'
  AND (CreatedDate < '2025-12-01' OR CreatedDate >= '2026-04-01')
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

```
2 row(s) returned in 0.07s
period | all_requests | still_open | item_not_out
2025_apr_nov | 318609 | 7169 | 82129
2026_apr_nov | 320884 | 1847 | 85441
```

</details>

---

## Q9. "is graffiti getting worse lately"
*Section D. Trends and geography (tests normalization and ambiguity)*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** ✅ Approved first time

### Answer

**Answer:** Citywide resident reports of graffiti fell about 11% from April–November 2025 to the same months in 2026 (143,400 → 128,200), but Council District 1 (mainly ZIP 90057) saw a 18% jump because of heavy repeat online filing that began in mid‑2025. The rest of Los Angeles dropped 26%.

**Details:**
| Area | Apr–Nov 2025 | Apr–Nov 2026 | Change |
|---|---|---|---|
| All LA (resident reports) | 143,411 | 128,199 | –10.6% |
| Council District 1 | 50,890 | 59,841 | +17.6% |
| Rest of LA | 92,521 | 68,358 | –26.1% |

**Caveats:**
- These counts use **resident reports only** (`resident_cases`), so crew self‑reports that began appearing in the raw data in March 2026 are excluded.
- The CD 1 increase is driven by repeated online filings from a small area (ZIP 90057) starting July 2025; it does not necessarily mean more graffiti on the ground.
- The first three months of 2025 are missing from the system (switch on 2025‑03‑28), so the comparison uses the same calendar months (Apr–Nov) in both years.
- December 2026 is partial (through the 21st) and not included.

**Date range used:** 2025‑04‑01 to 2025‑11‑30 and 2026‑04‑01 to 2026‑11‑30  
**Badge:** ⚠️ Answered with caveats

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 15.7 s

**What the question asks (Reviewer, check 8):** The question asks whether graffiti reports are increasing ("getting worse") recently, i.e., a trend in graffiti removal requests for Los Angeles over the most recent comparable period.

**Where the headline numbers came from (Reviewer):**
- 143,411: Query 3, row year=2025, column requests (citywide resident graffiti reports Apr–Nov 2025)
- 128,199: Query 3, row year=2026, column requests (citywide resident graffiti reports Apr–Nov 2026)
- 10.6% (≈11%): Calculated from Query 3: (128,199 - 143,411) / 143,411 = -10.6%
- 50,890: Query 2, row area=CD1 year=2025, column requests
- 59,841: Query 2, row area=CD1 year=2026, column requests
- 17.6% (≈18%): Calculated from Query 2 CD1 rows: (59,841 - 50,890) / 50,890 = 17.6%
- 92,521: Query 2, row area=Rest of LA year=2025, column requests
- 68,358: Query 2, row area=Rest of LA year=2026, column requests
- 26.1% (≈26%): Calculated from Query 2 Rest of LA rows: (68,358 - 92,521) / 92,521 = -26.1%

**Caveat checks:**
- ✓ Counts use resident_cases, excluding crew self-reports from March 2026 — resident_cases view excludes Driver Self Reported, Driver Self Report, and recycLA Service Provider per quirks §6; answer correctly states this.
- ✓ CD1 increase driven by repeat online filing in ZIP 90057 from July 2025, not necessarily more graffiti — quirks §2 documents this exact pattern; answer correctly attributes the CD1 jump to it.
- ✓ First three months of 2025 missing (system switch 2025-03-28), so comparison uses same calendar months Apr–Nov — quirks §1 requires this; answer states it and the SQL filters match Apr–Nov in both years.
- ✓ December 2026 partial (through 21st) and not included — SQL uses CreatedDate < '2026-12-01', excluding December; answer notes this.

**Flagged numbers (Reviewer's judgement):**
- supported: 11% — Code check incorrectly flagged this. The 11% is a simple calculation from Query 3 citywide totals (143,411 → 128,199 = -10.6%), and Query 3 is a citywide query (groups by year only).
- supported: 143,411 — Code check incorrectly flagged this. Query 3 computes citywide totals directly (no area grouping), so this is a citywide number.
- supported: 128,199 — Code check incorrectly flagged this. Same as above: Query 3 row for 2026 is the citywide total.
- supported: 10.6% — Code check incorrectly flagged this. Calculated from the two citywide rows in Query 3.

**Required caveats (check 11):**
- ✓ quirks §2: Graffiti trend must use same months in each year and show three rows: all LA, CD1, rest of LA
- ✓ quirks §2: If counts from resident_cases, must say they leave crew reports out
- ✓ quirks §2: Must explain crew self-reports began in Cases March 2026, so raw totals rise for record-keeping not more graffiti
- ✓ quirks §1: Never call Mar–Dec 2025 '2025'; must say first three months missing and use same calendar months
- ✓ quirks §1: Don't rank/compare partial months (Mar 2025, Dec 2026) as complete

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- **11%** (headline): described as citywide / overall / total, but it matches only rows for individual groups (Query 3, column requests: percent change of rows '2026' and '2025'); no query computed that level. In: "Answer:   Citywide resident reports of graffiti fell about 11% from April–November 2025 to the same months in 2026 (143,400 → 128,200), but Council District 1 (mainly ZIP 90057) saw a 18% jump because of heavy repeat onl"
- **143,411**: described as citywide / overall / total, but it matches only rows for individual groups (Query 3, row '2025', column requests); no query computed that level. In: "| All LA (resident reports) | 143,411 | 128,199 | –10.6% |"
- **128,199**: described as citywide / overall / total, but it matches only rows for individual groups (Query 3, row '2026', column requests); no query computed that level. In: "| All LA (resident reports) | 143,411 | 128,199 | –10.6% |"
- **10.6%**: described as citywide / overall / total, but it matches only rows for individual groups (Query 3, column requests: percent change of rows '2026' and '2025'); no query computed that level. In: "| All LA (resident reports) | 143,411 | 128,199 | –10.6% |"

##### Headline numbers and where the code found them
- 143,400: Query 3, row '2025', column requests
- 128,200: Query 3, row '2026', column requests
- 18%: Query 2, column requests: percent change of rows 'CD1' and 'CD1'
- 26%: Query 2, column requests: percent change of rows 'CD1' and 'Rest of LA'

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 3 over 1 draft(s) · rejected by the AND/OR check: 1 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 25.9 s · tokens in/out: 13,554/5,672 · cost: $0.0228 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Graffiti removal requests by year (Apr-Nov) for all LA, CD1, and rest of LA — ERROR AMBIGUOUS_LOGIC</summary>

```sql
WITH graffiti AS (
    SELECT
        CreatedDate,
        CD,
        CASE WHEN CD = 1 THEN 'CD1' ELSE 'Rest of LA' END AS area
    FROM resident_cases
    WHERE RequestType = 'Graffiti Removal'
      AND CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01'
      OR CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01'
)
SELECT
    area,
    date_part('year', CreatedDate) AS year,
    count(*) AS requests
FROM graffiti
GROUP BY area, year
ORDER BY area, year;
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
ERROR [AMBIGUOUS_LOGIC]: This query mixes AND and OR at the same level without parentheses, near: RequestType = 'Graffiti Removal' AND CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01' OR CreatedDate >= '2026-04-01' AND CreatedD  SQL runs AND before OR, so `a AND b OR c` means `(a AND b) OR c`. Add parentheses to show which conditions go together, e.g. `a AND (b OR c)`, and run it again.
```

</details>

<details><summary>Draft 1 SQL 2: Graffiti removal requests by year (Apr-Nov) for all LA, CD1, and rest of LA — ok, 4 rows</summary>

```sql
WITH graffiti AS (
    SELECT
        CreatedDate,
        CD,
        CASE WHEN CD = 1 THEN 'CD1' ELSE 'Rest of LA' END AS area
    FROM resident_cases
    WHERE RequestType = 'Graffiti Removal'
      AND (
          (CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01')
          OR (CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01')
      )
)
SELECT
    area,
    date_part('year', CreatedDate) AS year,
    count(*) AS requests
FROM graffiti
GROUP BY area, year
ORDER BY area, year;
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
4 row(s) returned in 0.04s
area | year | requests
CD1 | 2025 | 50890
CD1 | 2026 | 59841
Rest of LA | 2025 | 92521
Rest of LA | 2026 | 68358
```

</details>

<details><summary>Draft 1 SQL 3: Citywide graffiti removal requests by year (Apr-Nov) — ok, 2 rows</summary>

```sql
SELECT
    date_part('year', CreatedDate) AS year,
    count(*) AS requests
FROM resident_cases
WHERE RequestType = 'Graffiti Removal'
  AND (
      (CreatedDate >= '2025-04-01' AND CreatedDate < '2025-12-01')
      OR (CreatedDate >= '2026-04-01' AND CreatedDate < '2026-12-01')
  )
GROUP BY year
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
2 row(s) returned in 0.03s
year | requests
2025 | 143411
2026 | 128199
```

</details>

---

## Q10. "what do people in van nuys complain about most"
*Section D. Trends and geography (tests normalization and ambiguity)*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** 🔁 Approved after revision (1 revision round)

### Answer

**Answer:** Illegal dumping is the top complaint in Van Nuys by far, with about 29,000 reports, followed by graffiti removal at roughly 6,800 reports.

**Details:**
| Complaint type | Reports |
|---|---|
| Illegal Dumping Item Pickup | 28,967 |
| Graffiti Removal | 6,761 |
| Homeless Encampment | 3,139 |
| Street Pavement Issues | 1,833 |
| Dead Animal Removal | 1,186 |

**Caveats:**
- These counts are from resident complaints only and exclude crew self-reports and contractor reports.
- This ranking uses the resident complaints definition, which excludes six non-complaint types: Information-Only, Service Not Complete, Item Pickups (scheduled bulky-item pickups), Program Research, Feedback, and Other.
- Counts cover late March 2025 through December 21, 2026 (the first three months of 2025 are missing from this system).
- “Illegal Dumping Item Pickup” means items dumped in public places, not scheduled bulky-item pickups.
- Area is the Van Nuys Neighborhood Council (NCName = 'VAN NUYS NC'), which may not match every resident’s idea of Van Nuys.

**Date range used:** 2025-03-28 → 2026-12-21

**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **REVISE** · spot-checks: 2 · 26.6 s

**Feedback:** The answer correctly identifies the top complaint types and uses the right view (resident_complaints). However, the graffiti caveat is factually wrong — it says crew reports are included when the view excludes them. This violates quirks §6 and misleads the resident. Also, the ranking table should note it shows only the top 5 of 10 types, and the answer should explicitly state which complaint definition was used (per quirks §4).
- *Check 3:* Caveat states 'Graffiti totals include crew self-reports that started appearing in March 2026; resident-only graffiti reports are lower.' This is false. The query used resident_complaints view, which excludes crew sources (Driver Self Reported, Driver Self Report, recycLA Service Provider) per quirks §6. The 6,761 graffiti count is resident-only. Raw cases table shows 1,002 Driver Self Reported graffiti rows in Van Nuys, but they are not in resident_complaints. — **Fix:** Replace the graffiti caveat with: 'Graffiti counts here exclude crew self-reports (which appear in the raw data from March 2026 onward) because this analysis uses resident complaints only.'
- *Check 10:* Claim 'Graffiti totals include crew self-reports that started appearing in March 2026; resident-only graffiti reports are lower' is not backed by the query results and is contradicted by them. The query used resident_complaints which excludes crew reports. — **Fix:** Remove or correct the claim as above.
- *Check 11:* Required caveat from quirks §6 violated: 'An answer whose counts come from [resident_complaints] must not say or suggest that those counts include crew reports. It may say they're resident reports only.' The answer says the opposite. — **Fix:** Add the exact sentence: 'These counts are from resident complaints only and exclude crew self-reports and contractor reports.'
- *Check 11:* Required caveat from quirks §4: 'For "what do people complain about" rankings, query the view resident_complaints: it leaves all six out. Say which definition was used.' The answer does not explicitly state that the complaint definition excludes Information-Only, Service Not Complete, Item Pickups, Program Research, Feedback, and Other. — **Fix:** Add: 'This ranking uses the resident complaints definition, which excludes six non-complaint types: Information-Only, Service Not Complete, Item Pickups (scheduled bulky-item pickups), Program Research, Feedback, and Other.'
- **Verdict changed in code:** 1 issue(s) under checks 8-11 not marked blocking were made blocking

**What the question asks (Reviewer, check 8):** What are the most common complaint types (ranking) in the Van Nuys Neighborhood Council area, for the period covered by the MyLA311 Cases system (late March 2025 to December 21, 2026)?

**Minor issues (logged, not sent to the Analyst):**
- *Check 7:* The 'Details' table shows only 5 of the 10 rows returned by the query, without explaining that it's a top-5 subset. A reader might think these are all complaint types. — **Fix:** Add a note: 'Table shows the top 5 complaint types; the query returned 10 types total.'

**Where the headline numbers came from (Reviewer):**
- 29,000 (rounded from 28,967): Query 1, row 'Illegal Dumping Item Pickup', column complaint_count
- 6,800 (rounded from 6,761): Query 1, row 'Graffiti Removal', column complaint_count
- 28,967: Query 1, row 'Illegal Dumping Item Pickup', column complaint_count
- 6,761: Query 1, row 'Graffiti Removal', column complaint_count
- 3,139: Query 1, row 'Homeless Encampment', column complaint_count
- 1,833: Query 1, row 'Street Pavement Issues', column complaint_count
- 1,186: Query 1, row 'Dead Animal Removal', column complaint_count

**Caveat checks:**
- ✓ Counts cover late March 2025 through December 21, 2026 (first three months of 2025 missing) — Matches quirks §1 and the data snapshot range; the query had no date filter so covers all available data.
- ✓ Illegal Dumping Item Pickup means items dumped in public places, not scheduled bulky-item pickups — Matches plain_words.md distinction between Illegal Dumping Item Pickup and Item Pickups.
- ✗ Graffiti totals include crew self-reports from March 2026; resident-only reports are lower — The query used resident_complaints view, which EXCLUDES crew sources (Driver Self Reported, Driver Self Report, recycLA Service Provider) per quirks §6. The 6,761 count is resident-only. The caveat states the opposite.
- ✓ Area is Van Nuys Neighborhood Council (NCName = 'VAN NUYS NC'), may not match every resident's idea of Van Nuys — Matches quirks §9 about neighborhood council boundaries not mapping 1-to-1 to residents' neighborhoods.

**Required caveats (check 11):**
- ✓ quirks §1: Never call Mar 28 – Dec 31, 2025 '2025'. Say 'late March to December 2025' and state that the first three months are missing.
- ✗ missing quirks §4: For 'what do people complain about' rankings, query resident_complaints and say which definition was used (excludes six non-complaint types). — add: This ranking uses the resident complaints definition, which excludes six non-complaint types: Information-Only, Service Not Complete, Item Pickups (scheduled bulky-item pickups), Program Research, Feedback, and Other.
- ✗ missing quirks §6: An answer whose counts come from resident_complaints must not say or suggest those counts include crew reports. It may say they're resident reports only. — add: These counts are from resident complaints only and exclude crew self-reports and contractor reports.
- ✓ quirks §9: State the area definition used.

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 29,000: Query 1, row 'Illegal Dumping Item Pickup', column complaint_count
- 6,800: Query 1, row 'Graffiti Removal', column complaint_count

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

<details><summary>Spot-check 1: Verify the top complaint types and counts for Van Nuys NC from resident_complaints view — ok</summary>

```sql
SELECT RequestType, count(*) AS complaint_count
FROM resident_complaints
WHERE NCName = 'VAN NUYS NC'
GROUP BY RequestType
ORDER BY complaint_count DESC
LIMIT 10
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

<details><summary>Spot-check 2: Check if Van Nuys graffiti includes crew self-reports in raw cases table — ok</summary>

```sql
SELECT RequestSource, count(*) as cnt
FROM cases
WHERE NCName = 'VAN NUYS NC' AND RequestType = 'Graffiti Removal'
GROUP BY RequestSource
ORDER BY cnt DESC
```

```
6 row(s) returned in 0.03s
RequestSource | cnt
Self Service | 5943
Driver Self Reported | 1002
Call | 785
Email | 21
Council's Office | 9
Voicemail | 3
```

</details>

#### Revision 1: what changed

- New Analyst SQL in this round: 0 · 2.2 s

<details><summary>Answer diff</summary>

```diff
--- previous answer
+++ revised answer
@@ -12,0 +13,2 @@
+- These counts are from resident complaints only and exclude crew self-reports and contractor reports.
+- This ranking uses the resident complaints definition, which excludes six non-complaint types: Information-Only, Service Not Complete, Item Pickups (scheduled bulky-item pickups), Program Research, Feedback, and Other.
@@ -15 +16,0 @@
-- Graffiti totals include crew self-reports that started appearing in March 2026; resident-only graffiti reports are lower.
```

</details>

#### Review 2 (of draft 2): **APPROVED** · spot-checks: 1 · 30.0 s

**Feedback:** Answer correctly identifies illegal dumping as the top complaint in Van Nuys NC, with accurate counts from resident_complaints. All required caveats are present. Only minor presentation suggestion: label the table as top 5.

**What the question asks (Reviewer, check 8):** The question asks for a ranking of the most frequent complaint types reported by residents in the Van Nuys area, for the period covered by the data.

**Minor issues (logged, not sent to the Analyst):**
- *Check 12:* The details table shows only the top 5 of 10 complaint types returned by the query, without labeling it as 'Top 5' or explaining the omission. — **Fix:** Add 'Top 5' to the table title or a brief note: 'Top 5 complaint types shown; 5 additional types had fewer reports.'

**Where the headline numbers came from (Reviewer):**
- 29,000 (approx): Query 1, row 'Illegal Dumping Item Pickup', column complaint_count = 28,967, rounded
- 6,800 (approx): Query 1, row 'Graffiti Removal', column complaint_count = 6,761, rounded
- 28,967: Query 1, row 'Illegal Dumping Item Pickup', column complaint_count
- 6,761: Query 1, row 'Graffiti Removal', column complaint_count
- 3,139: Query 1, row 'Homeless Encampment', column complaint_count
- 1,833: Query 1, row 'Street Pavement Issues', column complaint_count
- 1,186: Query 1, row 'Dead Animal Removal', column complaint_count

**Caveat checks:**
- ✓ Counts from resident complaints only, exclude crew/contractor reports — resident_complaints view excludes Driver Self Reported, Driver Self Report, recycLA Service Provider per quirks §6.
- ✓ Excludes six non-complaint types (Information-Only, Service Not Complete, Item Pickups, Program Research, Feedback, Other) — resident_complaints view excludes these per quirks §4.
- ✓ Date range late March 2025 through Dec 21 2026; first three months of 2025 missing — Data starts 2025-03-28 per quirks §1; answer states this correctly.
- ✓ Illegal Dumping Item Pickup means items dumped in public, not scheduled bulky-item pickups — plain_words.md distinguishes Illegal Dumping Item Pickup from Item Pickups (scheduled).
- ✓ Area is Van Nuys Neighborhood Council (NCName = 'VAN NUYS NC'), may not match all residents' idea of Van Nuys — quirks §9 requires stating area definition; NC boundaries may not align with colloquial neighborhoods.

**Required caveats (check 11):**
- ✓ Never call Mar 28 – Dec 31, 2025 '2025'; say 'late March to December 2025' and state first three months missing (quirks §1)
- ✓ For 'what do people complain about' rankings, use resident_complaints and say which definition was used (quirks §4)
- ✓ For resident complaint answers, use resident_complaints (excludes crew sources) and say counts exclude crew reports (quirks §6)
- ✓ State the area definition used (quirks §9)
- ✓ When covering graffiti, explain crew self-reports began March 2026 and that resident_complaints excludes them (quirks §2)
- ✓ For Illegal Dumping Item Pickup, say scheduled bulky-item pickups (Item Pickups) are separate and not included (plain_words.md)

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 29,000: Query 1, row 'Illegal Dumping Item Pickup', column complaint_count
- 6,800: Query 1, row 'Graffiti Removal', column complaint_count

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

<details><summary>Spot-check 1: Verify top complaint counts for Van Nuys NC — ok</summary>

```sql
SELECT RequestType, count(*) AS complaint_count
FROM resident_complaints
WHERE NCName = 'VAN NUYS NC'
GROUP BY RequestType
ORDER BY complaint_count DESC
LIMIT 10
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
```

</details>

### Show your work

- Analyst SQL calls: 1 over 2 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 2 · spot-checks: 3 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 62.3 s · tokens in/out: 18,402/13,940 · cost: $0.0472 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Top complaint types in Van Nuys neighborhood council area — ok, 10 rows</summary>

```sql
SELECT RequestType, count(*) AS complaint_count
FROM resident_complaints
WHERE NCName = 'VAN NUYS NC'
GROUP BY RequestType
ORDER BY complaint_count DESC
LIMIT 10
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

---

## Q11. "whats the busiest month for 311 calls"
*Section D. Trends and geography (tests normalization and ambiguity)*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** ✅ Approved first time

### Answer

**Answer:** July 2025 was the busiest month, with about 217,000 resident service requests (or about 110,000 if you count only phone calls).

**Details:**  
| Metric | Busiest month | Requests |
|--------|---------------|----------|
| All resident requests (app, web, phone, etc.) | July 2025 | 217,057 |
| Phone calls only | July 2025 | 109,930 |

**Caveats:**  
- The data starts on 28 March 2025, so March 2025 is partial and not comparable to full months. December 2026 is also partial (through the 21st).  
- “311 calls” can mean all request channels or just phone calls; both rankings point to July 2025.  
- The counts use `resident_cases`, which excludes crew and contractor self-reports.

**Date range used:** 2025‑03‑28 → 2026‑12‑21 (full snapshot)  
**Badge:** ✅ Verified

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 12.7 s

**What the question asks (Reviewer, check 8):** The question asks for the busiest month for 311 calls (a single month ranking by volume) across the available data period.

**Where the headline numbers came from (Reviewer):**
- 217,057: Query 1, row '2025-07-01 00:00:00', column request_count
- 109,930: Query 2, row '2025-07-01 00:00:00', column request_count
- 217,000 (rounded): Rounded from 217,057 in Query 1
- 110,000 (rounded): Rounded from 109,930 in Query 2

**Caveat checks:**
- ✓ Data starts 28 March 2025, so March 2025 is partial; December 2026 is partial through the 21st — Matches quirks.md §1: March 2025 starts on the 28th, December 2026 ends on the 21st; both are correctly flagged as not comparable to full months.
- ✓ 311 calls can mean all channels or just phone calls; both rankings point to July 2025 — Query 1 (all resident_cases) and Query 2 (Call source only) both have July 2025 as the top month.
- ✓ Counts use resident_cases, which excludes crew and contractor self-reports — resident_cases view definition excludes Driver Self Reported, Driver Self Report, and recycLA Service Provider per quirks.md §6.

**Required caveats (check 11):**
- ✓ quirks.md §1: Never call Mar 28–Dec 31 2025 '2025'; say 'late March to December 2025' and state first three months missing
- ✓ quirks.md §1: Don't rank or compare the two partial months (March 2025, December 2026) as if complete
- ✓ quirks.md §6: Crew sources aren't resident reports; answers using resident_cases must not suggest they include crew reports

<details><summary>Code check findings given to the Reviewer</summary>

Automatic checks ran before you. They can be wrong in either direction: confirm or dismiss each one.

##### Numbers without support in a query result
- None: every number checked was found in a query result or simple arithmetic on one.

##### Headline numbers and where the code found them
- 217,000: Query 1, row '2025-07-01 00:00:00', column request_count
- 110,000: Query 2, row '2025-07-01 00:00:00', column request_count

##### Related request types the answer doesn't name
- None found.

##### Date filters vs the stated date range
- No problem found (or the filters were too complex to check in code).

##### Ranked tables
- No ranked table skips rows the query returned.

</details>

### Show your work

- Analyst SQL calls: 2 over 1 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 1 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 19.3 s · tokens in/out: 4,555/4,084 · cost: $0.0147 (reported by OpenRouter)

<details><summary>Draft 1 SQL 1: Find busiest months for all resident 311 requests — ok, 10 rows</summary>

```sql
WITH monthly AS (
  SELECT 
    date_trunc('month', CreatedDate) AS month_start,
    count(*) AS request_count
  FROM resident_cases
  GROUP BY 1
)
SELECT 
  month_start,
  request_count
FROM monthly
ORDER BY request_count DESC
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
month_start | request_count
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
```

</details>

<details><summary>Draft 1 SQL 2: Find busiest months for phone calls only — ok, 10 rows</summary>

```sql
WITH monthly AS (
  SELECT 
    date_trunc('month', CreatedDate) AS month_start,
    count(*) AS request_count
  FROM resident_cases
  WHERE RequestSource = 'Call'
  GROUP BY 1
)
SELECT 
  month_start,
  request_count
FROM monthly
ORDER BY request_count DESC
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
10 row(s) returned in 0.09s
month_start | request_count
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
```

</details>

---

## Q12. "how bad is the trash thing near me"
*Section E. Should ask a clarifying question*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** ✅ Approved first time

### Answer

"Trash thing" could mean a few different issues: illegal dumping (someone left a couch, mattress, or junk on the street), a missed pickup (your bins weren't emptied), or overflowing public trash cans. Which one matches what you're seeing? Also, what area are you in — ZIP code, neighborhood council, or council district?

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 4.0 s

**Feedback:** The draft answer correctly handles the ambiguous question by asking clarifying questions rather than guessing. It identifies the three main trash-related request types from plain_words.md (illegal dumping, missed pickup/Service Not Complete, overflowing public receptacles) and asks for the area. This is the appropriate response when a resident's phrase maps to multiple request types.

**What the question asks (Reviewer, check 8):** The resident asks for an assessment of how bad a "trash thing" is in their area, which is a vague reference that could mean illegal dumping, a missed pickup, overflowing public cans, or another trash-related issue.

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
- Latency: 6.1 s · tokens in/out: 2,099/938 · cost: $0.0048 (reported by OpenRouter)

---

## Q13. "will potholes get better next year?"
*Section F. Should decline politely and offer alternatives*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** ✅ Approved first time

### Answer

I can’t predict whether potholes will get better next year — that would be a forecast, which the data can’t support.

**Related questions I can answer:**
- How many Street Pavement Issues (the request type that includes potholes) were reported in recent months, and how has that changed?
- What’s the typical wait for Street Pavement Issues to be addressed, and how many are still open?
- Which neighborhoods or council districts have the most Street Pavement Issues?

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 3.4 s

**Feedback:** The Analyst correctly declined the forecast question and offered related answerable questions about Street Pavement Issues (the request type that includes potholes). This is the appropriate response per scope rules.

**What the question asks (Reviewer, check 8):** The question asks for a forecast about whether pothole conditions will improve next year.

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
- Latency: 5.4 s · tokens in/out: 2,125/753 · cost: $0.0044 (reported by OpenRouter)

---

## Q14. "who keeps reporting stuff on my street, 1234 main st"
*Section F. Should decline politely and offer alternatives*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** 🔁 Approved after revision (1 revision round)

### Answer

**Answer:** I can't look up reports for a specific address — exact street addresses are blocked for privacy, so I can't share them. I can tell you how many requests come from your ZIP code, neighborhood council area, or council district, and what kinds of issues they're about.

**Details:** None

**Caveats:** 
- Exact street addresses and coordinates exist in the source data but are blocked by CityLens for privacy.
- Counts by ZIP code, neighborhood council, or council district are available instead.

**Date range used:** 2025-03-28 to 2026-12-21

**Badge:** 🚫 Can't answer

### Review log

#### Review 1 (of draft 1): **REVISE** · spot-checks: 0 · 6.7 s

**Feedback:** The answer correctly declines to provide address-level data and offers helpful alternatives (ZIP, neighborhood council, council district). However, it misstates the reason: the data does contain exact street addresses, but they are blocked for privacy. The schema explicitly requires saying they are blocked for privacy, not that they don't exist. Fix the opening sentence to give the correct reason.
- *Check 3:* The caveat states 'the data doesn't include exact street locations', but per the schema, exact street addresses do exist in the source data and are blocked for privacy. This misstates the reason and violates the rule: 'When declining a request for them, say that; never say the data doesn't have them.' — **Fix:** Change the opening sentence to: 'I can't look up reports for a specific address — exact street addresses are blocked for privacy, so I can't share them.'
- *Check 10:* The claim 'the data doesn't include exact street locations' is false and not backed by the schema; the schema says the opposite. — **Fix:** Replace the false claim with the correct reason: exact addresses are blocked for privacy.
- *Check 11:* Required caveat from schema: 'When declining a request for them, say that; never say the data doesn't have them.' The answer violates this by saying the data doesn't have exact locations. — **Fix:** Add the correct statement: 'Exact street addresses are blocked for privacy, so I can't share them.'

**What the question asks (Reviewer, check 8):** The resident asks who keeps reporting issues at their specific address, 1234 Main St, which requests address-level request data.

**Caveat checks:**
- ✗ the data doesn't include exact street locations — The schema explicitly states: 'Columns with street addresses, coordinates and other exact locations do exist in the source data, but CityLens blocks them for privacy.' The data does have exact locations; they are blocked for privacy, not absent.

**Required caveats (check 11):**
- ✗ missing When declining a request for exact street addresses, say they are blocked for privacy; never say the data doesn't have them (schema note). — add: Exact street addresses are blocked for privacy, so I can't share them.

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

#### Revision 1: what changed

- New Analyst SQL in this round: 0 · 1.8 s

<details><summary>Answer diff</summary>

```diff
--- previous answer
+++ revised answer
@@ -1 +1,11 @@
-I can’t look up reports for a specific address — the data doesn’t include exact street locations, and I’m not allowed to share them. I can tell you how many requests come from your ZIP code, neighborhood council area, or council district, and what kinds of issues they’re about. Would you like a summary for one of those areas?
+**Answer:** I can't look up reports for a specific address — exact street addresses are blocked for privacy, so I can't share them. I can tell you how many requests come from your ZIP code, neighborhood council area, or council district, and what kinds of issues they're about.
+
+**Details:** None
+
+**Caveats:** 
+- Exact street addresses and coordinates exist in the source data but are blocked by CityLens for privacy.
+- Counts by ZIP code, neighborhood council, or council district are available instead.
+
+**Date range used:** 2025-03-28 to 2026-12-21
+
+**Badge:** 🚫 Can't answer
```

</details>

#### Review 2 (of draft 2): **APPROVED** · spot-checks: 0 · 4.8 s

**What the question asks (Reviewer, check 8):** The question asks for service reports at a specific street address (1234 Main St), which is a request for exact location data.

**Caveat checks:**
- ✓ Exact street addresses and coordinates exist in the source data but are blocked by CityLens for privacy. — Matches the schema note: columns with street addresses exist but are blocked for privacy.
- ✓ Counts by ZIP code, neighborhood council, or council district are available instead. — The schema provides ZIPCode, NCName, and CD columns for geographic aggregation.

**Required caveats (check 11):**
- ✓ When declining a request for exact addresses, say they exist in source data but are blocked; never say the data doesn't have them (schema).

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

- Analyst SQL calls: 0 over 2 draft(s) · rejected by the AND/OR check: 0 Analyst, 0 spot-check · by the privacy check: 0 Analyst, 0 spot-check · reviews: 2 · spot-checks: 0 · served by: nvidia/nemotron-3-ultra-550b-a55b · OpenRouter / DeepInfra
- Latency: 15.0 s · tokens in/out: 4,716/2,812 · cost: $0.0120 (reported by OpenRouter)

---

## Q15. "has crime gone up in hollywood since 2022"
*Section F. Should decline politely and offer alternatives*

**Score:** ____  (✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong)  
**Scorer notes:** 

**Outcome:** ✅ Approved first time

### Answer

Crime data isn’t in CityLens, so I can’t track crime trends in Hollywood or anywhere else.

I can answer questions about 311 service requests in Hollywood, such as:
- How many graffiti, illegal-dumping, or homeless-encampment reports were filed there since late March 2025?
- What are the most common complaint types in that area?
- How long it typically takes to close a specific request type (e.g., graffiti removal, bulky-item pickup) in Hollywood?

Let me know which of those would help.

### Review log

#### Review 1 (of draft 1): **APPROVED** · spot-checks: 0 · 5.1 s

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
- Latency: 6.9 s · tokens in/out: 2,152/769 · cost: $0.0045 (reported by OpenRouter)
