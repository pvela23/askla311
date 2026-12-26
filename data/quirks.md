# CityLens LA: data quirks

Known traps in the MyLA311 data. The Analyst and the Reviewer read this file for every question.
Verified against the **2026-12-21 snapshot** (table `cases`, 4,038,274 rows, 2025-03-28 → 2026-12-21).
Counts below are from that snapshot.
**Numbers in these notes cover the whole data snapshot** (all areas, 2025-03-28 → 2026-12-21) unless a note says otherwise. Don't quote one in an answer about a different period or area: run a query for that number, or leave it out.

---

## 1. Coverage: the March 28, 2025 system switch

- MyLA311 moved to a new "Cases" system on **2025-03-28**. CityLens loads only the Cases data.
- **Jan 1 – Mar 27, 2025 is not in CityLens.** About 369,000 requests from those months exist only in the old-system file (`data/raw/h73f-gn57.csv`, not loaded).
- Never call Mar 28 – Dec 31, 2025 "2025". Say "late March to December 2025" and state that the first three months are missing.
- Only two months in this snapshot are **partial**: March 2025 (from the 28th) and December 2026 (to the 21st). Every month between them, including December 2025, is complete, and "the current month" means December 2026. Don't rank or compare the two partial months as if complete.
- For year-over-year questions, compare the **same calendar months** in both years (e.g. Apr–Nov). Never use "last 6 months vs. the 6 before": several request types, graffiti especially, swing a lot by season and month.

## 2. Graffiti: crew self-reports appear only from March 2026

- Until about Aug 2025, graffiti crews logged their own work ("Driver Self Report", owner OCB) in the **old** system: about 53,000 graffiti rows after the switch, none of them in Cases.
- In Cases, *Graffiti Removal* rows with `RequestSource = 'Driver Self Reported'` start in **March 2026** (129 in Mar, 2,271 in Apr, 13,525 in Aug 2026). The 2 crew graffiti rows in Feb 2026 are `Driver Self Report`.
- This warning is about totals from the raw `cases` table only, which include these crew reports: such a total **can make graffiti look like it rose** in 2026. A graffiti trend built on `cases` must say so, and should also show the trend for resident reports only, from the view `resident_cases`. Counts from `resident_cases` or `resident_complaints` contain no crew reports, so the warning doesn't apply to them (see §6).
- Effect in this snapshot: comparing Apr–Nov year over year, **total** graffiti requests rise while **resident-only** reports fall. Always compute both; never report the total trend alone.
- When an answer covers a graffiti trend from March 2026 on, it should still explain that crews began logging their own work in Cases then, so the raw total rises for record-keeping reasons, not because more graffiti was reported. If the answer's counts come from `resident_cases`, say that they leave those crew reports out.
- **Repeat online filing in Council District 1.** From July 2025 on, Council District 1 (`CD = 1`), mainly ZIP 90057, has heavy repeat online filing of graffiti reports, and we don't know who files them. It inflates that area's graffiti counts and distorts the citywide graffiti trend. For a graffiti trend, compare the same months in each year (§1) and show three rows: all of LA, Council District 1, and the rest of LA. For an area ranking where 90057 comes first, also show the ranking without graffiti. Fewer graffiti reports doesn't prove there's less graffiti, because crews also log their own jobs.

## 3. "Reported" doesn't mean the work was done

- `Status = 'Reported'` (205,324 rows, 5.1%) always has a `ClosedDate`, but that date is when the **report was logged**, not when work was done. About 92% of these rows have `ResolutionCode = 'C-Report has been received'`.
- Never use these rows for wait times.

## 4. Not complaints

- `Information-Only` (959,992 rows, 24%) is an information call.
- `Service Not Complete` (208,661 rows, 5%) is a follow-up saying an earlier request wasn't finished.
- `Item Pickups` (821,802 rows, 20%) is a **scheduled bulky-item pickup**, not a complaint.
- `Program Research` (22,908 rows) is research by sanitation staff, not a resident complaint.
- `Feedback` (2,130 rows) is feedback about 311 itself.
- `Other` (9,486 rows) is uncategorized.
- For "what do people complain about" rankings, query the view `resident_complaints`: it leaves all six out. For "requests" questions (e.g. "what do people ask the city for most"), query `resident_cases`, which keeps `Item Pickups`. Say which definition was used.

## 5. Reporting channel

- `Self Service` (46.6%) is **app and website combined**. `Mobile App` is only 0.1%, and `Web Form` is under 0.01%. Rows labeled Mobile App and Web Form are separate from Self Service, not inside it. For app or website totals, add all three together.
- The data **can't separate the app from the website**. Answer "phone vs. app or website" and say so.
- For "how do people report" questions, exclude `Information-Only`. Nearly all of it arrives by phone, so including it makes phone look like the main reporting channel when the app/website is.

## 6. Crew sources aren't resident reports

- `Driver Self Reported` (46,895 rows) and `Driver Self Report` (69 rows) are city crews logging their own work. `recycLA Service Provider` (31,650 rows) is a waste-hauler contractor.
- For any "how do residents report" or "what do residents complain about" answer, query the view `resident_cases` (or `resident_complaints`): it leaves these three sources out and keeps rows with a blank source. Don't repeat the source list in SQL.
- **The views already leave crew and contractor reports out.** `resident_cases`, `resident_complaints` and `wait_cases` contain no rows from these three sources. An answer whose counts come from them must not say or suggest that those counts include crew reports. It may say they're resident reports only. Only counts from the raw `cases` table include crew reports, and only those need a caveat about them.

## 7. ZIP codes

- The export formats ZIPs as numbers with a thousands comma (`"90,027"`). The loader strips the comma and keeps `ZipCode` as **text**.
- 5.7% of rows have no ZIP, and 2,213 non-empty ZIPs are still not 5 digits. Match ZIPs as text, e.g. `left(trim(ZipCode), 5) = '90026'`.
- **Coverage check for a named ZIP.** The data covers the City of Los Angeles only, not LA County or other cities. When a question names a ZIP, also count all resident complaints (`resident_complaints`) in that ZIP for January 1 to December 21, 2026, whatever type or dates the question is about. Do it in the same query where possible.
  - **Under 500:** give the number asked for and the warning in the same opening sentence, e.g. "ZIP 90401 had 1 resident complaint this year, but this ZIP has very few LA 311 complaints overall because it's mostly outside the City of Los Angeles or is a very small ZIP." Use the ⚠️ Answered with caveats badge. Don't say which of the two reasons applies, and don't name another city from memory.
  - **No resident complaints at all:** open with "The data doesn't cover ZIP …". You may say the ZIP is outside Los Angeles only when that's certain, such as a New York ZIP. Don't present 0 as a finding.
  - **500 or more:** answer as usual, and don't mention this check. A small count for one complaint type in a normal ZIP isn't a sign of poor coverage.
  - Basis: in 2026, 109 five-digit ZIPs have 500 or more resident complaints and 138 have between 1 and 499.

## 8. Wait-time rule

Use the view **`wait_cases`** for every wait time. It applies this whole rule to `resident_cases` and has `wait_days` already calculated, so don't repeat the code lists below in SQL; they're here to explain what's left out and why.

Wait time = `ClosedDate - CreatedDate`, computed **only** for:

- `Status = 'Closed'`. This excludes `Reported`, `Cancelled`, `Closed Ext-Referred`, `Potential Duplicate`, `Duplicate Confirm` and all open statuses.
- `ResolutionCode` **not** one of the codes below.

**Duplicate codes (every ResolutionCode in the snapshot that means "duplicate"):**

| ResolutionCode | Rows |
|---|---|
| `DUP-Duplicate` | 86,074 |
| `B-Duplicated Request` | 16,513 |
| `CDR-Cancelled - Duplicate Request` | 16,508 |
| `DUP-Duplicate SR` | 12,337 |
| `IPR-Issue Previously Resolved by a previous SR` | 840 |
| `DUP-Duplicated Request` | 491 |
| `CA10-CA - Cancelled - Resubmittal of the same barrier by the same individual.` | 84 |
| `BD-Duplicated Request` | 24 |
| `D-Close SR due to duplicate request. Company provides duplicate request Ref no in comment area.` | 2 |

**Also excluded (another request or visit already covered it, so the time isn't a repair time):**

| ResolutionCode | Rows |
|---|---|
| `ASG-Already Serviced` | 22,087 |
| `ASD-Already Serviced` | 486 |

**Referral codes (excluded):** `1003-Referral to External Department` (20,499) and `C-Report has been referred out.` (2,083).

**QC-Item Not Out (excluded):** `QC-Item Not Out` (416,466 rows) means **the crew arrived but the item was gone**, so nothing was picked up. It's common for pickup types. Answers about pickups should state this share as a caveat (count it from `resident_cases`: `count(*) FILTER (WHERE ResolutionCode = 'QC-Item Not Out')` over all requests):

| RequestType | QC-Item Not Out share |
|---|---|
| Illegal Dumping Item Pickup | 26.0% |
| Dead Animal Removal | 24.4% |
| Item Pickups | 21.7% |
| Service Not Complete | 4.7% |
| Public Street Receptacles | 1.4% |

**Open requests:** requests still open (`Workorder Created`, `New`, `In Progress`, …) have no `ClosedDate`, so they aren't in `wait_cases`. Don't drop them silently: count them from `resident_cases` with `count(*) FILTER (WHERE ClosedDate IS NULL)`, using the same filters as the wait query. Say how many are still open, and that real waits are probably longer.

**Partial periods:** recent requests have had less time to close, so recent periods look faster. Say so in any comparison over time.

```sql
-- Typical wait for one request type: wait_cases already applies the whole rule.
SELECT count(*) AS used_for_wait, median(wait_days) AS typical_wait_days
FROM wait_cases
WHERE RequestType = '<request type>';
-- Use median(wait_days) for "typical wait", never the average.
```

**By area, with the still-open share:** total `wait_cases` and `resident_cases` **separately** by area, then join the two totals. Joining the rows first would count each request more than once. Use the same filters (type, period) in both parts.

```sql
WITH waits AS (            -- usable waits per area
    SELECT coalesce(NCName, '(no neighborhood)') AS area,
           count(*)          AS used_for_wait,
           median(wait_days) AS typical_wait_days
    FROM wait_cases
    WHERE RequestType = '<request type>'
    GROUP BY 1
),
totals AS (                -- every resident request per area, for the open and item-not-out shares
    SELECT coalesce(NCName, '(no neighborhood)') AS area,
           count(*)                                                AS all_requests,
           count(*) FILTER (WHERE ClosedDate IS NULL)              AS still_open,
           count(*) FILTER (WHERE ResolutionCode = 'QC-Item Not Out') AS item_not_out
    FROM resident_cases
    WHERE RequestType = '<request type>'
    GROUP BY 1
)
SELECT t.area,
       t.all_requests,
       coalesce(w.used_for_wait, 0)                      AS used_for_wait,
       round(w.typical_wait_days, 1)                     AS typical_wait_days,
       round(100.0 * t.still_open / t.all_requests, 1)   AS pct_still_open,
       round(100.0 * t.item_not_out / t.all_requests, 1) AS pct_item_not_out,
       coalesce(w.used_for_wait, 0) < 100                AS small_sample   -- true: leave out of the ranking (§9)
FROM totals t
LEFT JOIN waits w USING (area)
ORDER BY small_sample, typical_wait_days DESC NULLS LAST;
```

## 9. Geography

- Neighborhood council names (`NCName`) are consistent in this snapshot: 99 values, no case variants. 11.2% of rows have none.
- Residents' neighborhoods don't map one-to-one to councils (e.g. Van Nuys spans more than one). State the area definition used.
- Council district boundaries changed after redistricting. Flag any comparison across that change.
- 6.4% of rows have no coordinates.
- When ranking areas by wait time, the minimum of 100 applies to the requests used for the wait (rows in `wait_cases`), not to all requests. An area with fewer than 100 usable requests is left out of the ranking even if it has more requests in total: it may be named in a caveat, but never ranked and never first. Show the share still open too, since areas with many open requests can look misleadingly fast.
- **Default addresses skew "all requests" rankings.** Many phone calls with no real location (mostly information calls) are logged at a few default addresses, so a ranking of all requests by ZIP code, council district or neighborhood council is misleading. For questions about problems or complaints overall, rank areas with `resident_complaints`. For one named request type, such as bulky item pickups, use `resident_cases` filtered to that type, because `resident_complaints` leaves some types out. If someone asks for all requests, answer that, say this limit, and show the complaints ranking too.
## 10. Potholes

- There's no pothole request type. Use *Street Pavement Issues* (83,679 rows), and say that it **includes more than potholes**.

## 11. SQL habits

- Use `COALESCE(col, '')` before `NOT IN` on columns with blanks (RequestSource, ZipCode, CD, ResolutionCode). Plain `NOT IN` silently drops blank rows.
- Take waits from `wait_cases.wait_days`. If you ever compute a duration yourself, use date_diff('second', …)/86400.0, never date_diff('day'), which counts calendar boundaries and rounds.
- 'Still open' means ClosedDate IS NULL. Reported, Cancelled and Referred aren't open.
- Filter dates half-open: `CreatedDate >= '2026-06-01' AND CreatedDate < '2026-07-01'`. Never `CreatedDate <= 'YYYY-MM-DD'` or `BETWEEN` with a date-only end: CreatedDate is a timestamp, so that stops at midnight and drops the whole last day.
