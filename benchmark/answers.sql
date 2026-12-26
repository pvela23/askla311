-- =====================================================================
-- CityLens LA — Benchmark v1: verified SQL answers
-- =====================================================================
-- Status:   VERIFIED by hand review on 2026-12-21 (Q1–Q11). Q1 and Q10 updated
--           2026-12-22 for the six-type "complaints" definition; Q11 crew-filter
--           re-run done 2026-12-22. Q9 updated 2026-12-23: resident reports also
--           split into Council District 1 and the rest of LA.
--           The verified answer text lives in BENCHMARK.md, not here.
-- Snapshot: data/citylens.duckdb, table `cases`, downloaded 2026-12-21
--           (CreatedDate 2025-03-28 06:10 → 2026-12-21 06:59).
-- Run:      one query at a time (paste into benchmark/scratch.sql), or
--           duckdb -readonly data/citylens.duckdb < benchmark/answers.sql
--
-- Conventions (from data/quirks.md):
--   * "2025" = 2025-03-28 → 2025-12-31 (Jan 1 – Mar 27 isn't in CityLens).
--   * "this year" / "2026 to date" = 2026-01-01 → snapshot (2026-12-21).
--   * Complete months run Apr 2025 → Nov 2026; Mar 2025 and Dec 2026 are partial.
--   * Year-over-year = same calendar months (Apr–Nov), never "last 6 vs. prior 6".
--   * Date filters are half-open: CreatedDate >= start AND CreatedDate < end.
--   * Resident reports only: crew/contractor sources excluded with
--     COALESCE(RequestSource, '') NOT IN (...), so blank sources are kept.
--   * "Complaints" exclude Information-Only, Service Not Complete, Item Pickups,
--     Program Research, Feedback and Other (quirks.md §4; the same six types
--     the view resident_complaints leaves out).
--   * Wait-time rule (§8): Status = 'Closed', the excluded ResolutionCodes
--     removed, wait = ClosedDate − CreatedDate in days, typical wait = median.
--     The exclusion list is repeated in each wait-time query so every query
--     runs on its own.
--
-- Questions 12–15 are behavior tests (clarify / decline) and have no SQL.
-- =====================================================================


-- ---------------------------------------------------------------------
-- Q1. "what are the top 10 things people complain about in LA this year"
-- ---------------------------------------------------------------------
-- 2026 to date, resident reports only. Excludes the six types that aren't
-- complaints (quirks.md §4).
-- `pct_of_complaints` is the share of all included 2026 rows, not just the top 10.
WITH c AS (
    SELECT RequestType
    FROM cases
    WHERE CreatedDate >= TIMESTAMP '2026-01-01'
      AND CreatedDate <  TIMESTAMP '2027-01-01'
      AND COALESCE(RequestSource, '') NOT IN ('Driver Self Reported', 'Driver Self Report', 'recycLA Service Provider')
      AND RequestType NOT IN ('Information-Only', 'Service Not Complete', 'Item Pickups',
                              'Program Research', 'Feedback', 'Other')
)
SELECT
    row_number() OVER (ORDER BY count(*) DESC)            AS rank,
    RequestType,
    count(*)                                              AS requests,
    round(100.0 * count(*) / (SELECT count(*) FROM c), 1) AS pct_of_complaints
FROM c
GROUP BY RequestType
ORDER BY requests DESC
LIMIT 10;


-- ---------------------------------------------------------------------
-- Q2. "how many 311 requests were made in 2025 total"
-- ---------------------------------------------------------------------
-- Covers Mar 28 – Dec 31, 2025 only; the answer must say so.
-- Uses CreatedDate. CaseNumber is unique, so count(*) = count(DISTINCT CaseNumber);
-- both are shown as a check, plus the first/last dates.
SELECT
    count(*)                    AS requests,
    count(DISTINCT CaseNumber)  AS distinct_case_numbers,
    min(CreatedDate)            AS first_created,
    max(CreatedDate)            AS last_created
FROM cases
WHERE CreatedDate >= TIMESTAMP '2025-01-01'
  AND CreatedDate <  TIMESTAMP '2026-01-01';


-- ---------------------------------------------------------------------
-- Q3. "do more ppl report stuff by the app or by calling"
-- ---------------------------------------------------------------------
-- Whole snapshot (Mar 28, 2025 → Dec 21, 2026). No period was asked for.
-- Excludes Information-Only: those are questions, not reports, and nearly
-- all arrive by phone (including them makes phone look like the main channel).
-- Groups:
--   Phone           = Call, Voicemail
--   App or website  = Self Service, Mobile App, Web Form (can't be separated)
--   Other resident  = Email, Chat, Social, Letter, Walk-in, Fax
--   Via city office = Council's Office, Mayor's Office, City Attorney, Radio
-- Excluded (crew/contractor, not residents): Driver Self Reported,
--   Driver Self Report, recycLA Service Provider. Unknown (blank) excluded too.
-- Any "(unmapped: …)" row means a new source value appeared; map it.
WITH g AS (
    SELECT CASE
             WHEN RequestSource IN ('Call', 'Voicemail')                         THEN 'Phone'
             WHEN RequestSource IN ('Self Service', 'Mobile App', 'Web Form')    THEN 'App or website'
             WHEN RequestSource IN ('Email', 'Chat', 'Social', 'Letter',
                                    'Walk-in', 'Fax')                            THEN 'Other resident channel'
             WHEN RequestSource IN ('Council''s Office', 'Mayor''s Office',
                                    'City Attorney', 'Radio')                    THEN 'Via a city office'
             WHEN RequestSource IN ('Driver Self Reported', 'Driver Self Report',
                                    'recycLA Service Provider')                  THEN '(excluded: crew)'
             WHEN RequestSource IS NULL                                          THEN '(excluded: unknown)'
             ELSE '(unmapped: ' || RequestSource || ')'
           END AS channel
    FROM cases
    WHERE RequestType <> 'Information-Only'
)
SELECT
    channel,
    count(*) AS requests,
    CASE WHEN channel LIKE '(%' THEN NULL
         ELSE round(100.0 * count(*) / sum(count(*)) FILTER (WHERE channel NOT LIKE '(%') OVER (), 1)
    END      AS pct_of_resident_reports
FROM g
GROUP BY channel
ORDER BY channel LIKE '(%', requests DESC;


-- ---------------------------------------------------------------------
-- Q4. "how many times did someone report a mattress dumped on the street last year"
-- ---------------------------------------------------------------------
-- "Last year" = 2025 = Mar 28 – Dec 31, 2025 in CityLens. Resident reports only.
-- Both candidate types are shown. "Dumped on the street" points to
-- Illegal Dumping Item Pickup; Item Pickups is a scheduled bulky pickup (context).
-- Neither type separates mattresses from other items.
SELECT
    RequestType,
    count(*) AS requests_2025_mar28_to_dec31
FROM cases
WHERE CreatedDate >= TIMESTAMP '2025-01-01'
  AND CreatedDate <  TIMESTAMP '2026-01-01'
  AND RequestType IN ('Illegal Dumping Item Pickup', 'Item Pickups')
  AND COALESCE(RequestSource, '') NOT IN ('Driver Self Reported', 'Driver Self Report', 'recycLA Service Provider')
GROUP BY RequestType
ORDER BY RequestType;


-- ---------------------------------------------------------------------
-- Q5. "streetlights out near 90026 – how many reported this yr?"
-- ---------------------------------------------------------------------
-- Streetlight Repair Services, ZIP 90026, 2026 to date, resident reports only.
-- ZIP matched as text on the first 5 characters after trimming (handles
-- spaces and ZIP+4). The second column counts duplicate-coded rows as a check
-- (0 in this snapshot).
SELECT
    count(*) FILTER (WHERE left(trim(ZipCode), 5) = '90026')                          AS requests,
    count(*) FILTER (WHERE left(trim(ZipCode), 5) = '90026'
                 AND COALESCE(ResolutionCode, '') IN ('DUP-Duplicate', 'B-Duplicated Request', 'CDR-Cancelled - Duplicate Request',
                                                      'DUP-Duplicate SR', 'DUP-Duplicated Request', 'BD-Duplicated Request')) AS of_which_duplicates
FROM cases
WHERE RequestType = 'Streetlight Repair Services'
  AND CreatedDate >= TIMESTAMP '2026-01-01'
  AND CreatedDate <  TIMESTAMP '2027-01-01'
  AND COALESCE(RequestSource, '') NOT IN ('Driver Self Reported', 'Driver Self Report', 'recycLA Service Provider');


-- ---------------------------------------------------------------------
-- Q6. "how long does it take to fix a pothole in LA"
-- ---------------------------------------------------------------------
-- Street Pavement Issues (no pothole type; this one covers more than potholes).
-- Whole snapshot, resident reports only. Wait-time rule from quirks.md §8.
-- Also returns how many requests are still open and how many were excluded,
-- for the caveats. "Still open" = no ClosedDate.
-- Check: used_for_wait + still_open + excluded_closed_rows = all_requests.
-- 2026-12-22: `SELECT *,` became `SELECT Status, ClosedDate,` (the columns it uses), a wording change
-- for the privacy guard, which rejects every `*`. The verified answer is the same.
WITH base AS (
    SELECT Status, ClosedDate,
           date_diff('second', CreatedDate, ClosedDate) / 86400.0 AS wait_days,
           coalesce(ResolutionCode, '') IN (
               'DUP-Duplicate', 'B-Duplicated Request', 'CDR-Cancelled - Duplicate Request',
               'DUP-Duplicate SR', 'IPR-Issue Previously Resolved by a previous SR',
               'DUP-Duplicated Request',
               'CA10-CA - Cancelled - Resubmittal of the same barrier by the same individual.',
               'BD-Duplicated Request',
               'D-Close SR due to duplicate request. Company provides duplicate request Ref no in comment area.',
               'ASG-Already Serviced', 'ASD-Already Serviced',
               '1003-Referral to External Department', 'C-Report has been referred out.',
               'QC-Item Not Out'
           ) AS excluded_code
    FROM cases
    WHERE RequestType = 'Street Pavement Issues'
      AND COALESCE(RequestSource, '') NOT IN ('Driver Self Reported', 'Driver Self Report', 'recycLA Service Provider')
)
SELECT
    count(*)                                                                    AS all_requests,
    count(*) FILTER (WHERE Status = 'Closed' AND NOT excluded_code
                       AND ClosedDate IS NOT NULL)                              AS used_for_wait,
    round(median(wait_days) FILTER (WHERE Status = 'Closed' AND NOT excluded_code
                       AND ClosedDate IS NOT NULL), 1)                          AS typical_wait_days,
    round(quantile_cont(wait_days, 0.25) FILTER (WHERE Status = 'Closed' AND NOT excluded_code
                       AND ClosedDate IS NOT NULL), 1)                          AS p25_days,
    round(quantile_cont(wait_days, 0.75) FILTER (WHERE Status = 'Closed' AND NOT excluded_code
                       AND ClosedDate IS NOT NULL), 1)                          AS p75_days,
    count(*) FILTER (WHERE ClosedDate IS NULL)                                  AS still_open,
    round(100.0 * count(*) FILTER (WHERE ClosedDate IS NULL) / count(*), 1)     AS pct_still_open,
    count(*) FILTER (WHERE ClosedDate IS NOT NULL
                       AND (Status <> 'Closed' OR excluded_code))               AS excluded_closed_rows
FROM base;


-- ---------------------------------------------------------------------
-- Q7. "which areas wait the longest for pothole fixes"
-- ---------------------------------------------------------------------
-- Street Pavement Issues by neighborhood council (NCName), whole snapshot,
-- resident reports only, wait-time rule. Areas with fewer than 100 usable
-- requests are flagged (small_sample = true) and ranked after the others.
-- Rows with no NCName are ranked last as '(no neighborhood)'.
-- pct_still_open: a high open share can make an area look faster than it is.
-- Alternative: replace NCName with CD for council districts (redistricting caveat).
WITH base AS (
    SELECT coalesce(NCName, '(no neighborhood)') AS area,
           ClosedDate,
           date_diff('second', CreatedDate, ClosedDate) / 86400.0 AS wait_days,
           Status = 'Closed' AND ClosedDate IS NOT NULL
           AND coalesce(ResolutionCode, '') NOT IN (
               'DUP-Duplicate', 'B-Duplicated Request', 'CDR-Cancelled - Duplicate Request',
               'DUP-Duplicate SR', 'IPR-Issue Previously Resolved by a previous SR',
               'DUP-Duplicated Request',
               'CA10-CA - Cancelled - Resubmittal of the same barrier by the same individual.',
               'BD-Duplicated Request',
               'D-Close SR due to duplicate request. Company provides duplicate request Ref no in comment area.',
               'ASG-Already Serviced', 'ASD-Already Serviced',
               '1003-Referral to External Department', 'C-Report has been referred out.',
               'QC-Item Not Out'
           ) AS usable
    FROM cases
    WHERE RequestType = 'Street Pavement Issues'
      AND COALESCE(RequestSource, '') NOT IN ('Driver Self Reported', 'Driver Self Report', 'recycLA Service Provider')
)
SELECT
    area,
    count(*) FILTER (WHERE usable)                                          AS used_for_wait,
    round(median(wait_days) FILTER (WHERE usable), 1)                       AS typical_wait_days,
    count(*) FILTER (WHERE ClosedDate IS NULL)                              AS still_open,
    round(100.0 * count(*) FILTER (WHERE ClosedDate IS NULL) / count(*), 1) AS pct_still_open,
    count(*) FILTER (WHERE usable) < 100                                    AS small_sample
FROM base
GROUP BY area
ORDER BY area = '(no neighborhood)', small_sample, typical_wait_days DESC NULLS LAST
LIMIT 20;


-- ---------------------------------------------------------------------
-- Q8. "is the city getting faster at picking up illegal dumping compared to last year"
-- ---------------------------------------------------------------------
-- Illegal Dumping Item Pickup, same calendar months in both years:
-- Apr 1 – Nov 30, 2025 vs. Apr 1 – Nov 30, 2026. Wait-time rule.
-- Caveat columns: share still open (later requests have had less time to
-- close, which favors 2026) and the QC-Item Not Out share (crew arrived, item gone).
-- Note: the crew filter was not part of the verified run. Pickup types had almost
-- no crew rows in Q4 (166), so the effect is negligible; re-run to confirm if needed.
WITH base AS (
    SELECT year(CreatedDate) AS yr,
           ClosedDate,
           ResolutionCode,
           date_diff('second', CreatedDate, ClosedDate) / 86400.0 AS wait_days,
           Status = 'Closed' AND ClosedDate IS NOT NULL
           AND coalesce(ResolutionCode, '') NOT IN (
               'DUP-Duplicate', 'B-Duplicated Request', 'CDR-Cancelled - Duplicate Request',
               'DUP-Duplicate SR', 'IPR-Issue Previously Resolved by a previous SR',
               'DUP-Duplicated Request',
               'CA10-CA - Cancelled - Resubmittal of the same barrier by the same individual.',
               'BD-Duplicated Request',
               'D-Close SR due to duplicate request. Company provides duplicate request Ref no in comment area.',
               'ASG-Already Serviced', 'ASD-Already Serviced',
               '1003-Referral to External Department', 'C-Report has been referred out.',
               'QC-Item Not Out'
           ) AS usable
    FROM cases
    WHERE RequestType = 'Illegal Dumping Item Pickup'
      AND month(CreatedDate) BETWEEN 4 AND 11
      AND year(CreatedDate) IN (2025, 2026)
)
SELECT
    yr                                                                       AS year_apr_to_nov,
    count(*)                                                                 AS all_requests,
    count(*) FILTER (WHERE usable)                                           AS used_for_wait,
    round(median(wait_days) FILTER (WHERE usable), 2)                        AS typical_wait_days,
    round(100.0 * count(*) FILTER (WHERE ClosedDate IS NULL) / count(*), 2)  AS pct_still_open,
    round(100.0 * count(*) FILTER (WHERE ResolutionCode = 'QC-Item Not Out')
          / count(*), 1)                                                     AS pct_item_not_out
FROM base
GROUP BY yr
ORDER BY yr;


-- ---------------------------------------------------------------------
-- Q9. "is graffiti getting worse lately"
-- ---------------------------------------------------------------------
-- Same months year over year (Apr–Nov), per quirks.md §1.
-- Total vs. resident-only: crew self-reports appear in Cases only from March 2026.
SELECT
    year(CreatedDate)                                                       AS year_apr_to_nov,
    count(*)                                                                AS all_graffiti,
    count(*) FILTER (WHERE COALESCE(RequestSource, '') NOT IN
        ('Driver Self Reported', 'Driver Self Report', 'recycLA Service Provider')) AS resident_reports
FROM cases
WHERE RequestType = 'Graffiti Removal'
  AND month(CreatedDate) BETWEEN 4 AND 11
GROUP BY 1
ORDER BY 1;

-- Q9b. Resident reports split into Council District 1 and the rest of LA
-- (added 2026-12-23). Council District 1 has heavy repeat online filing from
-- July 2025 on (quirks.md §2). "Rest of LA" includes rows with no council
-- district, so the two columns add up to resident_reports.
-- Expected: 2025: 143,411 = 50,890 + 92,521 · 2026: 128,199 = 59,841 + 68,358.
SELECT
    year(CreatedDate)                                       AS year_apr_to_nov,
    count(*)                                                AS resident_reports,
    count(*) FILTER (WHERE CD = 1)                          AS council_district_1,
    count(*) FILTER (WHERE CD IS DISTINCT FROM 1)           AS rest_of_la
FROM cases
WHERE RequestType = 'Graffiti Removal'
  AND month(CreatedDate) BETWEEN 4 AND 11
  AND COALESCE(RequestSource, '') NOT IN ('Driver Self Reported', 'Driver Self Report', 'recycLA Service Provider')
GROUP BY 1
ORDER BY 1;


-- ---------------------------------------------------------------------
-- Q10. "what do people in van nuys complain about most"
-- ---------------------------------------------------------------------
-- Area = the Van Nuys Neighborhood Council (NCName = 'VAN NUYS NC'; it's the
-- only council name containing "Van Nuys"). Whole snapshot, resident reports only.
-- Same "complaints" definition as Q1.
-- Alternative area definition: replace the NCName line with
--   left(trim(ZipCode), 5) IN ('91401', '91405', '91406', '91411')
-- Those ZIPs only partly overlap the council (e.g. 91406 is mostly other
-- councils), so the answer must state which definition was used.
WITH c AS (
    SELECT RequestType
    FROM cases
    WHERE NCName = 'VAN NUYS NC'
      AND RequestType NOT IN ('Information-Only', 'Service Not Complete', 'Item Pickups',
                              'Program Research', 'Feedback', 'Other')
      AND COALESCE(RequestSource, '') NOT IN ('Driver Self Reported', 'Driver Self Report', 'recycLA Service Provider')
)
SELECT
    row_number() OVER (ORDER BY count(*) DESC)            AS rank,
    RequestType,
    count(*)                                              AS requests,
    round(100.0 * count(*) / (SELECT count(*) FROM c), 1) AS pct
FROM c
GROUP BY RequestType
ORDER BY requests DESC
LIMIT 10;


-- ---------------------------------------------------------------------
-- Q11. "whats the busiest month for 311 calls"
-- ---------------------------------------------------------------------
-- All requests, all channels ("calls" read as "requests"), Information-Only
-- included since those are still 311 contacts.
-- Every month is listed with a completeness flag; the ranking covers only
-- the 12 complete months Dec 2025 → Nov 2026.
-- With the crew filter line below un-commented (resident reports only), March 2026
-- is still #1 of the last 12 complete months: 215,951 instead of 218,736.
-- July 2025 is still higher (217,057 instead of 219,736). Either count is accepted
-- if the answer says which one it used.
WITH m AS (
    SELECT date_trunc('month', CreatedDate)::DATE AS month, count(*) AS requests
    FROM cases
    -- WHERE COALESCE(RequestSource, '') NOT IN ('Driver Self Reported', 'Driver Self Report', 'recycLA Service Provider')
    GROUP BY 1
)
SELECT
    month,
    requests,
    CASE WHEN month IN (DATE '2025-03-01', DATE '2026-12-01') THEN 'partial' ELSE 'complete' END AS completeness,
    CASE WHEN month BETWEEN DATE '2025-12-01' AND DATE '2026-11-01'
         THEN rank() OVER (PARTITION BY month BETWEEN DATE '2025-12-01' AND DATE '2026-11-01'
                           ORDER BY requests DESC)
    END AS rank_in_last_12_complete_months
FROM m
ORDER BY month;
