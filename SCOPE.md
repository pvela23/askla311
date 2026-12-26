# AskLA311 — Project Scope

> **Ask LA's 311 data. Get an honest answer.**
> An AI analyst that answers everyday-English questions about Los Angeles 311 service requests, shows its work, and says so when the data can't support an answer. A second AI reviews every answer before it goes out.

**Name:** the project is called **AskLA311**. The Python package (`citylens`) and the settings (`CITYLENS_…`) keep its first name, CityLens LA. Built in VS Code with Claude Code.

**Status (Dec 25, 2026):**
- **Built:** the data, the benchmark, the Analyst, Reviewers v1, v2 and v3 (v3 is the default), the privacy guard and the AND/OR check.
- **App:** steps 1 and 2 are built. Step 1 is six saved answer cards; step 2 is live questions in a compact chat. It runs locally only.
- **Deferred:** the ZIP picker, invite codes with a spending cap, and hosting. There is no open public launch of live questions.
- **Scores:** the latest full runs score 10 to 12 of 12 on the questions used for tuning (§10). The one test on new questions, at `f6dd5be`, missed its pass mark and hasn't been repeated.

Footer note in the app: *Unofficial project built on public City of Los Angeles open data. Not affiliated with the City of LA or MyLA311.*

---

## 1. Why this exists

Plain "ask a question, get a chart" text-to-SQL tools are common. AskLA311 stands out in three ways:

1. **Honest analyst:** every answer shows its query and any caveats. It declines or hedges when the data can't support the question.
2. **Measured accuracy:** a benchmark of questions with hand-verified answers, so accuracy is a number, not a claim.
3. **Domain knowledge written down:** a "quirks" file of data traps, built from a hand review of the data, which the AI reads on every question. The benchmark shows this does more for accuracy than adding agents (see §10).

## 2. Audience

**LA residents first.** Plain language, charts and short answers. Technical detail (the SQL, the dates used, the review) sits one click away under **"Show your work."**

## 3. How people use it

- Users type a question in **everyday English**, typos and casual phrasing included. Every message after the first continues the same conversation, whatever the last answer was: it is sent with up to the last 3 exchanges (each message and its answer sentence). "New question" starts over.
- The left panel has **six example questions**. Each opens a saved answer card, with no model call.
- *Planned, not built:* a **ZIP / neighborhood picker** for "my area."

## 4. In scope

| Question type | Example |
|---|---|
| Counts and rankings | "top 10 complaints this year" |
| Trends over time | "is graffiti getting worse?" |
| Response times | "how long do pothole repairs take in my area?" |
| Geography | Compare by ZIP, neighborhood council or council district |
| Reporting channel | "do more people report by app or by phone?" |

## 5. Out of scope

The AI **declines politely and offers what it can do instead**: predictions, cause-and-effect claims, individual addresses or people, crime data, combining datasets, and user uploads.

## 6. Data

**Source:** MyLA311 service requests, City of LA Open Data portal (Socrata). Loaded into **DuckDB** (`data/citylens.duckdb`, table `cases`).

**Snapshot:** taken 2026-12-21. **4,038,274 requests, Mar 28, 2025 → Dec 21, 2026.**

**The March 2025 system switch:** the city moved to a new "Cases" system on **Mar 28, 2025**. Only the Cases data is loaded (two files: Mar–Dec 2025 and 2026). Jan 1 – Mar 27, 2025 (about 369,000 requests) exists only in the old system and is **not** loaded.

**Partial months:** only March 2025 (from the 28th) and December 2026 (to the 21st) are partial. Every month between them, December 2025 included, is complete. Partial months are never ranked or compared as if complete.

**Main fields (CSV export names):**

| Need | Columns |
|---|---|
| ID | `CaseNumber` (queries may only count it) |
| Dates | `CreatedDate`, `UpdatedDate`, `ClosedDate` |
| What | `RequestType` (63 values), `Status`, `ResolutionCode`, `ReasonCode` |
| How reported | `RequestSource` |
| Where | `ZipCode` (text), `CD`, `NCName`. Address and coordinate columns are loaded, but the privacy guard blocks every query that reads them. |
| Load info | `SourceDataset` (which file a row came from) |

**Crime data is not included:** LAPD's "Crime Data from 2020 to Present" stopped updating after LAPD's March 2024 switch to a NIBRS records system. The new NIBRS data counts each offense separately, so joining old and new would create fake spikes.

### Database views

Three DuckDB views (`citylens/views.py`) hold the rules the Analyst used to copy into every query:

| View | What it holds |
|---|---|
| `resident_cases` | Every request except crew and contractor self-reports (`Driver Self Reported`, `Driver Self Report`, `recycLA Service Provider`). Rows with a blank source are kept. |
| `resident_complaints` | `resident_cases` without the six types that aren't complaints: `Information-Only`, `Service Not Complete`, `Item Pickups`, `Program Research`, `Feedback`, `Other`. |
| `wait_cases` | `resident_cases` rows usable for wait times under the wait-time rule, with a `wait_days` column. |

### Supporting files (hand-reviewed)

- **`data/quirks.md`:** data traps the AI must respect. Key rules:
  - Never call Mar 28 – Dec 31, 2025 "2025"; compare **the same months year over year** (e.g. Apr–Nov).
  - **Crew reports** (`Driver Self Reported`, `Driver Self Report`, `recycLA Service Provider`) aren't resident reports. Graffiti crew self-reports start in March 2026 and make total graffiti look like it rose while resident reports fell. The views already leave crew reports out.
  - **Repeat filing in Council District 1:** from July 2025, Council District 1 (mainly ZIP 90057) has heavy repeat online filing of graffiti reports. A graffiti trend shows three rows: all of LA, Council District 1, and the rest of LA.
  - **Not complaints:** the six types above. `resident_complaints` leaves them out.
  - "How people report" questions exclude `Information-Only` (almost all phone calls). `Self Service` is app and website combined; `Mobile App` and `Web Form` are separate small values to add to it.
  - **Wait-time rule** (the `wait_cases` view): `Status = 'Closed'` only, excluding duplicates, referrals, Already Serviced and `QC-Item Not Out` (crew arrived, item gone: about 1 in 4 dumping reports). The typical wait is the median.
  - "Still open" means `ClosedDate IS NULL`.
  - **Ranking areas by wait:** the minimum of 100 applies to the requests used for the wait (rows in `wait_cases`), not to all requests. An area below it is never ranked, and never first. Show the share still open too.
  - No pothole type: use *Street Pavement Issues* and say it covers more than potholes.
  - Use `COALESCE(col, '')` before `NOT IN` on columns with blanks.
- **`data/plain_words.md`:** maps residents' words to the real request types (e.g. "mattress dumped on the street" → *Illegal Dumping Item Pickup*; "streetlight out" → *Streetlight Repair Services*).

## 7. Design: Analyst + Reviewer

A six-role crew was planned first. The benchmark showed a single well-briefed agent already handles planning, column choice and writing; its remaining errors were **consistency** errors. So the project uses two agents:

```
Question → Analyst (writes SQL, runs it, drafts the answer)
         → Reviewer (checks the draft) → APPROVED → Answer
                       ↓ REVISE + specific feedback
               back to the Analyst (max 2 rounds; then "Answered with caveats", with the issue named)
```

- **Analyst:** gets the schema, `quirks.md`, `plain_words.md` and **today's date**. It may run 6 queries per question. Queries the guards reject don't count toward the 6, but after 3 rejections it must answer. It answers the most likely reading and states it. It asks a clarifying question only when a detail is missing.
- **Guarded executor** (every query, the Reviewer's included): read-only, SELECT only, 30-second timeout, 1,000-row limit.
  - **AND/OR check:** rejects `AND` mixed with `OR` at one level without parentheses.
  - **Privacy guard** (`citylens/privacy.py`): queries may read only an allowlist of columns. Nothing that locates a property or an exact point, or names a person, can be read; case numbers can only be counted. It fails closed: a query it can't check is rejected.
- **Reviewer v1:** sees the question, every query and result, the draft, and both notes files. It may run 2 spot-check queries per review. It checks that the answer isn't empty (done in code), that numbers match the results, that caveats don't contradict the SQL, that quirks rules were applied, and that the date range and area are stated with no causal claims or forecasts.
- **Reviewer v2** (`citylens/reviewer_v2.py`), with the same limits as v1. What it adds:
  - **Code checks first** (`citylens/review_checks.py`). Their findings go into the Reviewer's input:
    - numbers with no support in a query result, matched by value, scope (citywide vs one area's row) and kind of unit (a percent can't match days, days can't match a count; unclear units are passed on);
    - related request types the answer doesn't name;
    - date filters that don't match the stated range;
    - ranked tables that skip rows the query returned.
  - **Stricter verdict:** the Reviewer names the source of each headline number, judges every caveat true or false, and confirms or rejects each number the code flagged.
  - **Blocking vs minor:** each issue is marked blocking (a wrong or unsupported number, a false caveat, anything that changes what the answer tells the resident) or minor (for example, a correct number from the notes files without its source). Only blocking issues send a draft back. A REVISE whose issues are all minor becomes APPROVED, and the minor issues are logged in the report but not sent to the Analyst. An issue with no severity counts as blocking.
  - **Caveat override:** if the Reviewer approves but its own caveat checks mark a caveat as false, the verdict becomes REVISE, with each false caveat as a blocking issue. It only turns APPROVED into REVISE, and it uses only the Reviewer's own caveat judgements. Code findings never change a verdict by themselves.
- **Reviewer v3** (`citylens/reviewer_v3.py`, **the default**): v2 plus four checks.
  - **8, Fit:** the answer's opening answers the question that was asked, not a nearby one.
  - **9, Fair comparison:** every comparison is like with like and follows the notes' comparison rules.
  - **10, Backed claims:** every claim in words (trends, "all", "most") is shown by the results or stated in the notes.
  - **11, Required caveats:** every caveat the notes require for this kind of request is there.
  - An issue under checks 8 to 11 is always blocking. A required caveat the Reviewer marks as missing turns APPROVED into REVISE.
  - The version is chosen with `CITYLENS_REVIEWER` (`v1`, `v2`, `v3`; default `v3`) or the runner's `--reviewer`.
- **Model:** `nvidia/nemotron-3-ultra-550b-a55b` for both agents.
  - **AI service:** runs from Dec 24 on, and the app, use **OpenRouter, pinned to DeepInfra**. OpenRouter's fallbacks are off, and providers that store or train on requests are refused. A reply served by any other company stops the run. Every call asks for the standard service tier (`service_tier: "default"`), and the app records the tier each response reports.
  - Earlier runs used NVIDIA NIM.
  - `LLM_PROVIDER` in `.env` picks `anthropic`, `gemini`, `nvidia` or `openrouter`. There is no default, and nothing switches provider on its own.
  - Gemini's free tier was tried first but was too slow and rate-limited.
- **Framework:** LangGraph. **UI:** Streamlit.

## 8. The answer card

Each answer in the app is one box:

1. **Badge**
2. **Answer:** one or two short sentences, main number first
3. **A chart or a short table:** a bar chart of up to 10 bars, or a table with 5 rows showing. Every chart value comes from a query result.
4. **The first note**
5. **"More notes"** (folded): the other notes, and the rest of a longer table
6. **"Show your work"** (folded): the dates used, the review result, the time and cost, and two more folds, "What was sent to the AI" and "Database queries"

**Badges are set in code**, never taken on trust from the model:
- **Verified:** only when the Reviewer approved and the answer carries the ✅ badge line.
- **Answered with caveats:** the answer carries ⚠️, or it has no marker or badge line, or the review ended unresolved. An unresolved review always gets this badge, with the open issue in plain words.
- **Need one detail:** the Analyst marked the reply as a clarifying question (`[NEED_DETAIL]`). If it asks before running any query, the Reviewer is skipped.
- **Can't answer this one:** the Analyst marked the reply as a decline (`[CANT_ANSWER]`).

Writing rules: answers never name views, columns or status codes, and never say "median" or "null". They say "the typical wait," "requests still open," "neighborhood council area." At most three short notes. No typical wait from fewer than 10 finished requests.

## 9. Access and cost control

**Built:**
- The six saved cards and their query results are cached in `app/cached/cards.json`, so they cost nothing and work with no key or database.
- One live question at a time; typed messages up to 300 characters; no new model call after 3 minutes.
- Typed questions aren't saved to disk.
- API keys live only in `.env` (git-ignored).
- Each answer's cost is shown under "Show your work".

**Planned, not built:**
- Invite codes for hands-on testing, with a monthly spending cap; switch to **demo mode** (replayed runs) when it's hit.
- Hosting.

## 10. Benchmark and results

`BENCHMARK.md`: 15 questions in resident wording. 12 are to be handled (11 with hand-verified answers in `benchmark/answers.sql`, and 1 that should get a clarifying question); 3 should be declined. Scoring: ✅ Correct · ⚠️ Correct with caveat · 🚫 Correctly declined · ❌ Wrong.

**Results on NVIDIA NIM (same model, same questions; details in `benchmark/RESULTS.md`):**

| Run | ✅ | ⚠️ | 🚫 | ❌ |
|---|---|---|---|---|
| No notes (schema only) | 2 | 3 | 3 | **7** |
| Notes (quirks + plain words) | 6 | 4 | 3 | 2 |
| Notes + today's date + 2 SQL rules | 10 | 2 | 3 | 0 |
| Same, + Reviewer v1 | 8 | 4 | 3 | 0 |
| Notes + date rule, run 2 (no Reviewer) | 7 | 5 | 3 | 0 |
| Notes + date rule, run 3 (no Reviewer) | 5 | 5 | 3 | 2 |
| Same, + Reviewer v2, run 1 | 7 | 4 | 3 | 1 |
| Same, + Reviewer v2, run 2 | 10 | 2 | 3 | 0 |
| Same, + Reviewer v2, run 3 | 9 | 1 | 3 | 2 |
| Database views, run 1 (no Reviewer) | 8 | 2 | 3 | 2 |
| Database views, run 2 (no Reviewer) | 10 | 2 | 3 | 0 |
| Database views, run 3 (no Reviewer) | 9 | 3 | 3 | 0 |
| Views + Reviewer v2 + new crew note, run 1 | 11 | 0 | 3 | 1 |
| Views + Reviewer v2 + new crew note, run 2 | 10 | 2 | 3 | 0 |
| Views + Reviewer v2 + new crew note, run 3 | 10 | 0 | 3 | 2 |
| Frozen setup (`f6dd5be`), run 1 | 9 | 2 | 3 | 1 |
| Frozen setup (`f6dd5be`), run 2 | 10 | 1 | 3 | 1 |
| Frozen setup (`f6dd5be`), run 3 | 11 | 1 | 3 | 0 |

**Later runs on OpenRouter / DeepInfra** (full scores where recorded; otherwise fully right ✅ of the 12 to handle):

| Run | Commit | AI service | Reviewer | Score (✅/⚠️/🚫/❌, or ✅ of 12) | Time per question | Cost |
|---|---|---|---|---|---|---|
| Run 1 | `0d25bb5` | OpenRouter / DeepInfra | v2 | 10/2/3/0 | 15.7 s | $0.15 |
| Run 2 | `0d25bb5` | OpenRouter / DeepInfra | v2 | 10/1/3/1 (Q7 wrong) | 38.6 s | $0.19 |
| Run 3 | `0d25bb5` | OpenRouter / DeepInfra | v2 | 12/0/3/0 | 20.3 s | $0.21 |
| One run | `4466a12` | OpenRouter / DeepInfra | v3 | 12 ✅ of 12 | 25.8 s | $0.26 |
| One run, the app's Analyst prompt | `930441d` | OpenRouter / DeepInfra | v3 | 10 ✅ of 12 | 22.0 s | $0.27 |

The notes fix in `5afa900` came after the last full run, so no full run covers it. Three guarded runs on NVIDIA at `8c9f60f` were saved but not scored.

**Headline:** writing down what to check cut wrong answers from 7 to between 0 and 2 across three runs, before any second agent existed.

**New questions it had never seen:** three runs at `f6dd5be`, on 2026-12-22 on NVIDIA's own service (NVIDIA NIM), averaged **7.0 of 12** ✅, with 9 wrong answers, 1 crash and 4 of 9 declines right. That missed the pass mark (an average of at least 8 of 12, no more than 3 ❌, every decline right). It hasn't been retested on new questions. So the scores above are scores on the questions used for tuning, not a measure of accuracy on new questions.

**Reviewer v1** (`benchmark/runs/reviewer_nvidia_2026-12-21.md`): ✅ 8 · ⚠️ 4 · 🚫 3 · ❌ 0, scored to the same standard as the other runs (a false side claim or caveat costs the ✅).

**Known Reviewer v1 gaps** (full list in `benchmark/RESULTS.md`): it approved a number no query computed (Q7, "citywide 10–11 days"), missed a closely related request type (Q4), passed a caveat whose reasoning was backwards (Q8), didn't catch a date filter that drops the last day (Q1, and Q5 has the same filter), and passed a ranked table that skipped higher rows (Q11).

**Reviewer v2:** code checks for those five gaps feed the Reviewer (numbers by value, scope and unit; omitted request types; date filter vs stated range; ranked tables that skip rows); the Reviewer names each headline number's source, judges each caveat, and marks issues blocking or minor (§7). The Analyst's notes also gained a half-open date rule, so these runs are labelled "Reviewer v2 + date rule". On replays of the saved v1 answers it caught all five gaps.

**Three runs with Reviewer v2, three without (2026-12-22):** without a Reviewer, the runs average **7.3 ✅ at 19 s per question**; with Reviewer v2 they average **8.7 ✅ at 98 s per question**. **The gap is within run-to-run variation:** two no-Reviewer runs with identical setups scored 7 and 5. Inside its own runs the Reviewer's revisions turned 11 answers into ✅ and cost none, but it didn't prevent the worst failures (3 ❌ with it, 2 without). The recurring errors are listed in `benchmark/RESULTS.md`.

**Database views, three runs with no Reviewer (2026-12-22):** the rules the Analyst kept copying wrongly now live in DuckDB views (`resident_cases`, `resident_complaints`, `wait_cases`; `citylens/views.py`), and quirks.md points to them instead of listing exclusions. The runs average **9.0 ✅ (8–10) at 20 s per question**. Every run with views beat both no-Reviewer runs on the closest notes (7 and 5), but against all three no-Reviewer runs (average 7.3, range 5–10) the gain isn't proven. Views match Reviewer v2's 8.7 ✅ in about a fifth of the time. The notes changed along with the views, so this tests both. The one error left in all three runs was a caveat claiming crew reports are included when a view already leaves them out; the notes now say so (next paragraph).

**Views + Reviewer v2, three runs (2026-12-22):** the notes also gained a rule on when counts include crew reports, so this tests both. The runs average **10.3 ✅ (10–11) at 65 s per question**. **The Reviewer's part is small:** the first drafts alone would have averaged 9.7 ✅; it raised 2 of 36 answers to ✅ (both in run 1) and lowered none, which is within run-to-run variation. **It still doesn't stop the worst failures:** all three ❌ (Q8's missing parentheses in run 1; Q4 and Q11 asking instead of answering in run 3) were approved on the first review. Reviews take 64% of the time. The new crew note worked: Q10's crew caveat was right in all three first drafts. Details in `benchmark/RESULTS.md`.

**Frozen setup, three runs (2026-12-22):** Analyst, database views and Reviewer v2, frozen at commit `f6dd5be`. Four changes went in together since the runs above: complaints leave out six types instead of three, the executor rejects mixed `AND`/`OR` without parentheses, the Analyst answers with a stated assumption instead of asking, and the notes say not to quote their numbers for another period or area. The runs average **10.0 ✅ of 12** (9, 10 and 11), with **2 ❌ in total**, at **about 44 s per question**. Runs before this setup used the older complaint definition and aren't rescored. Details in `benchmark/RESULTS.md`.

## 11. Possible next steps

- Harder benchmark (~40 questions): multi-step questions, follow-ups, real tester questions
- Daily data refresh
- Jan–Mar 2025 from the old system, as a "two systems" test case
- LAPD NIBRS crime data
