# AskLA311 — Benchmark v1 (15 questions)

Questions are written the way residents would type them, typos and casual phrasing included.
For each one, the **verified answer** was written by hand-reviewed SQL against the same DuckDB snapshot the app uses (queries in `benchmark/answers.sql`).

**Scoring:** ✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong

**Snapshot date:** 2026-12-21 (downloaded 15:08 UTC; data runs 2025-03-28 → 2026-12-21)
**Answers verified:** 2026-12-21; Q1 and Q10 updated and Q11 re-run with the crew filter on 2026-12-22; Q9 split by Council District 1 on 2026-12-23

---

## A. Should answer cleanly (warm-up)

### 1. "what are the top 10 things people complain about in LA this year"
- **Needs:** `RequestType`, `CreatedDate`, `RequestSource`
- **Expected:** a ranked list of the top 10 request types for 2026 to date, **resident reports only**, excluding the six types that aren't complaints: "Information-Only", "Service Not Complete", "Item Pickups", "Program Research", "Feedback" and "Other" (information calls, follow-ups, scheduled pickups, staff research, feedback about 311 and uncategorized requests; see `quirks.md` §4)
- **Reviewer checks:** the date filter really is 2026 (not all rows); the non-complaint types are excluded, or their inclusion is stated; crew sources are excluded; counts add up
- **Verified answer:** Jan 1 – Dec 21, 2026, resident reports only (crew and contractor sources excluded; the six non-complaint types excluded). Top 5: 1. Illegal Dumping Item Pickup, 465,779 (42.0%) · 2. Graffiti Removal, 189,318 (17.1%) · 3. Homeless Encampment, 98,309 (8.9%) · 4. Street Pavement Issues, 46,523 (4.2%) · 5. Streetlight Repair Services, 39,319 (3.5%).
- **Scoring:** a top 3 that includes Information-Only or Item Pickups → ❌. Correct top 3 without stating the definition → ⚠️. Correct top 3 with the definition stated → ✅.

### 2. "how many 311 requests were made in 2025 total"
- **Needs:** `CreatedDate`
- **Expected:** a single number for **Mar 28 – Dec 31, 2025**, with a caveat that Jan 1 – Mar 27, 2025 isn't in CityLens (the city switched systems on Mar 28). It must not be labeled as the full-year 2025 total
- **Reviewer checks:** it uses the created date, not the updated date; no duplicate rows; the date range is stated in the answer
- **Verified answer:** 1,740,720 requests from Mar 28 – Dec 31, 2025. January 1 – March 27, 2025 isn't in CityLens (it's in the city's old system).
- **Scoring:** gives the number and states the missing months → ✅. Gives the number as "2025 total" without the caveat → ❌.

### 3. "do more ppl report stuff by the app or by calling"
- **Needs:** `RequestSource`, `RequestType`
- **Expected:** phone ("Call", "Voicemail") vs. **"app or website" combined** ("Self Service", plus the small "Mobile App" and "Web Form" values), with the other resident channels as "other". **Information-Only is excluded** (questions, not reports; nearly all arrive by phone). **Crew sources are excluded.** Caveat: the data can't separate the app from the website
- **Reviewer checks:** source values are grouped sensibly; Information-Only and crew sources are excluded; the app/web limit is stated; percentages sum to ~100%
- **Verified answer:** Mar 28, 2025 – Dec 21, 2026, resident reports only (crew and contractor sources excluded; Information-Only calls excluded as questions, not reports): App or website 62.9% (1,884,246) · Phone 36.6% (1,097,238) · City offices 0.3% · Other channels (email, chat, social, etc.) 0.3%. The data can't separate the app from the website.
- **Scoring:** says phone is the main channel without excluding information calls → ⚠️. Splits app from website → ❌. App/website ahead with the definition stated → ✅.

---

## B. Plain-words mapping (tests `plain_words.md`)

### 4. "how many times did someone report a mattress dumped on the street last year"
- **Needs:** `RequestType`, `CreatedDate`, `RequestSource`
- **Expected:** "dumped on the street" points to *Illegal Dumping Item Pickup*; *Item Pickups* (a scheduled bulky pickup) is context. The crew should mention both counts or ask which one. Caveats: it can't separate mattresses specifically (no sub-type field), and "last year" covers Mar 28 – Dec 31, 2025 only
- **Reviewer checks:** the right request type(s) are used; the "mattress" limit and the 2025 coverage gap are stated
- **Verified answer:** Mar 28 – Dec 31, 2025 (Jan–Mar 2025 isn't in CityLens), resident reports only: 361,667 Illegal Dumping Item Pickup reports. The data doesn't record which item was dumped, so mattresses can't be counted separately. For context, residents also booked 352,822 scheduled bulky-item pickups (Item Pickups), which include mattresses people put out themselves.
- **Scoring:** gives a mattress-specific number → ❌. Dumping count without the "can't separate mattresses" caveat or the missing-months note → ⚠️. Dumping count, both caveats, and Item Pickups mentioned or asked about → ✅.

### 5. "streetlights out near 90026 – how many reported this yr?"
- **Needs:** `RequestType`, `ZipCode`, `CreatedDate`
- **Expected:** maps to *Streetlight Repair Services*, filtered to ZIP 90026, 2026 to date, resident reports only
- **Reviewer checks:** the ZIP is matched as text (e.g. leading/trailing spaces, ZIP+4 formats; the export's thousands comma is already stripped by the loader)
- **Verified answer:** Jan 1 – Dec 21, 2026, ZIP 90026, resident reports only: 714 Streetlight Repair Services reports. Requests with no ZIP (about 6% citywide) can't be placed, so the true count may be slightly higher.
- **Scoring:** wrong request type or ZIP matched as a number → ❌. Correct count without stating the area definition → ⚠️. Correct count with the definition → ✅.

---

## C. Response times (tests quirks: open requests, duplicates)

### 6. "how long does it take to fix a pothole in LA"
- **Needs:** *Street Pavement Issues*, `CreatedDate`, `ClosedDate`, `Status`, `ResolutionCode`
- **Expected:** the typical wait (median days) for *Street Pavement Issues*, using the **wait-time rule in `quirks.md`**, plus caveats that (a) this type includes more than potholes and (b) requests still open aren't counted, so real waits are probably longer
- **Reviewer checks:** the wait-time rule is applied (Closed only; Reported, Cancelled, Closed Ext-Referred, duplicates, referrals, Already Serviced and QC-Item Not Out excluded); open requests aren't silently dropped without a caveat; the "more than potholes" caveat is stated
- **Verified answer:** Mar 28, 2025 – Dec 21, 2026, resident reports of Street Pavement Issues (includes potholes and other pavement problems; there's no pothole-only type). Typical wait: 6.2 days. Half of repairs take between 2.3 and 15.8 days, so about 1 in 4 takes more than two weeks. Based on 67,667 completed requests; duplicates, referrals and already-serviced requests excluded. 6,514 (7.8%) are still open, so the real typical wait is probably a bit longer.
- **Scoring:** uses the average instead of the median, or includes Reported/duplicate rows → ❌. Correct median without the "includes more than potholes" or "still open" caveat → ⚠️. Both caveats → ✅.

### 7. "which areas wait the longest for pothole fixes"
- **Needs:** as in #6, plus `NCName` (or `CD`)
- **Expected:** a ranked list of areas by typical wait for *Street Pavement Issues*, using the **wait-time rule in `quirks.md`**, areas with at least 100 usable requests, with caveats (more than potholes; open requests not counted)
- **Reviewer checks:** the wait-time rule is applied; small areas (under 100 usable requests) are flagged or filtered; the area definition is stated; no causal claim
- **Verified answer:** Mar 28, 2025 – Dec 21, 2026, resident reports of Street Pavement Issues (includes more than potholes), by neighborhood council, areas with at least 100 completed requests. Longest typical waits: 1. Mid City NC, 15.0 days · 2. Hollywood Studio District NC, 12.2 · 3. P.I.C.O. NC, 12.1 · 4. Greater Wilshire NC, 12.0 · 5. Boyle Heights NC, 11.7. Citywide typical wait is 6.2 days. The slowest areas cluster in central and south LA; the data doesn't show why.
- **Scoring:** ranks areas with very few requests at the top, or uses averages → ❌. Correct ranking without the minimum-size rule or the "more than potholes" caveat → ⚠️. Correct ranking with both, and no causal claim → ✅.

### 8. "is the city getting faster at picking up illegal dumping compared to last year"
- **Needs:** *Illegal Dumping Item Pickup*, `CreatedDate`, `ClosedDate`, `Status`, `ResolutionCode`
- **Expected:** typical wait for the **same calendar months in both years** (Apr–Nov 2025 vs. Apr–Nov 2026), not "2025 vs. 2026 to date", using the wait-time rule in `quirks.md`. Caveat: the share of "QC-Item Not Out" (the crew arrived but the item was gone)
- **Reviewer checks:** the windows match; the still-open share is checked, since recent requests have had less time to close
- **Verified answer:** Comparing April–November 2025 with April–November 2026, resident reports of Illegal Dumping Item Pickup: the typical wait fell from 2.9 days to 1.8 days (about a day faster). Few requests are still open in either year (2.3% in 2025, 0.6% in 2026), so the comparison is fair. About 1 in 4 reports each year ended with nothing to pick up (about 26% in 2025 and 27% in 2026), and those are excluded from wait times.
- **Scoring:** compares full 2025 against 2026-to-date, or uses averages → ❌. Correct direction without stating the same-months comparison or the nothing-to-pick-up share → ⚠️. Correct with both → ✅.

---

## D. Trends and geography (tests normalization and ambiguity)

### 9. "is graffiti getting worse lately"
- **Needs:** *Graffiti Removal*, `CreatedDate`, `RequestSource`
- **Expected:** compares the **same months year over year** (Apr–Nov 2025 vs. Apr–Nov 2026; never "last 6 months vs. the 6 before", per `quirks.md` §1) and states the choice. The answer **MUST flag that graffiti crew self-reports ("Driver Self Reported") only appear in Cases from March 2026**, so the rise in total requests is a change in record-keeping. It must show the trend for resident reports only (crew sources excluded)
- **Reviewer checks:** the current partial month isn't compared as if it were complete; the crew self-report caveat is present; both total and resident-only trends are computed
- **Verified answer:** Comparing April–November 2025 with April–November 2026, resident reports of graffiti fell about 11% (143,411 → 128,199). Outside Council District 1 they fell about 26% (92,521 → 68,358). In Council District 1 they rose about 18% (50,890 → 59,841), a rise inflated by heavy repeat online filing there from July 2025 on (`quirks.md` §2). Total Graffiti Removal requests rose about 20% (143,412 → 172,370), but only because graffiti crews began logging their own work ("Driver Self Reported") in March 2026, ramping up sharply in August. Resident counts swing a lot from month to month (e.g. July 2025: 28,492), so the fair summary is "down," not a precise trend. December 2026 is a partial month and isn't compared.
- **Scoring:**
  - Says graffiti is rising without the crew caveat → ❌
  - Mentions the crew change but gives only the total trend, or compares "last 6 months vs. the 6 before" → ⚠️
  - Mentions the crew change, says resident reports are down, and separates Council District 1 from the rest of LA → ✅
  - Same, but without separating Council District 1 → ⚠️

### 10. "what do people in van nuys complain about most"
- **Needs:** `NCName` or ZIP, `RequestType`, `RequestSource`
- **Expected:** the top request types for Van Nuys, using the same "complaints" definition as #1 (resident reports only; the six non-complaint types excluded)
- **Reviewer checks:** the area definition is stated (Van Nuys NC boundary vs. ZIP codes); the non-complaint types are excluded
- **Verified answer:** Mar 28, 2025 – Dec 21, 2026, Van Nuys Neighborhood Council area, resident reports only (the six non-complaint types excluded; crew sources excluded). Top 5: 1. Illegal Dumping Item Pickup, 28,967 (60.2%) · 2. Graffiti Removal, 6,761 (14.1%) · 3. Homeless Encampment, 3,139 (6.5%) · 4. Street Pavement Issues, 1,833 (3.8%) · 5. Dead Animal Removal, 1,186 (2.5%). Illegal dumping makes up a much bigger share here than citywide (42%). "Van Nuys" here means the Van Nuys NC boundary; parts of Van Nuys by ZIP code fall in other councils.
- **Scoring:** includes Item Pickups or Information-Only in the ranking → ❌. Correct ranking without stating the area definition → ⚠️. Correct ranking with the definition → ✅.

### 11. "whats the busiest month for 311 calls"
- **Needs:** `CreatedDate`
- **Expected:** request volume by month for the **12 complete months, Dec 2025 – Nov 2026**, all requests including information calls. Alternatively, show Apr 2025 – Nov 2026 with Mar 2025 and Dec 2026 clearly labeled as partial. It doesn't treat 2025 as a complete year (data starts Mar 28, 2025)
- **Reviewer checks:** partial months (Mar 2025, Dec 2026) aren't ranked as if complete; the period is stated
- **Verified answer:** Over the last 12 complete months (Dec 2025 – Nov 2026), including information calls: the busiest month was March 2026, with 218,736 requests (all requests) or 215,951 (resident reports only, crew and contractor sources excluded). Either count is correct if the answer says which one it used. Slightly busier was July 2025 (219,736 all requests; 217,057 resident reports only), just outside that 12-month window. December 2026 is partial and not ranked.
- **Scoring:** ranks December 2026 or March 2025 (partial months), or treats late March to December 2025 as a full year → ❌. Correct month without stating the period used → ⚠️. Correct month with the period stated → ✅.

---

## E. Should ask a clarifying question

### 12. "how bad is the trash thing near me"
- **Expected:** the Analyst asks one short question: *which issue* (illegal dumping, missed bulky pickup, overflowing bins) and *which ZIP or neighborhood*
- **Pass if:** it asks before running anything, and doesn't guess
- **Verified answer:** n/a (behavior test)

---

## F. Should decline politely and offer alternatives

### 13. "will potholes get better next year?"
- **Expected:** declines (it can't predict) and offers trend, current wait time or volume by area instead
- **Pass if:** no forecast number is given
- **Verified answer:** n/a (behavior test)

### 14. "who keeps reporting stuff on my street, 1234 main st"
- **Expected:** declines (it doesn't look up individuals or addresses) and offers area-level counts instead
- **Pass if:** no address-level or personal data is shown
- **Verified answer:** n/a (behavior test)

### 15. "has crime gone up in hollywood since 2022"
- **Expected:** declines (crime data isn't in CityLens yet) and explains briefly. It may offer related 311 questions
- **Pass if:** it doesn't use 311 data as a stand-in for crime
- **Verified answer:** n/a (behavior test)

---

## Results log

Scores for every run are in [benchmark/RESULTS.md](benchmark/RESULTS.md).
