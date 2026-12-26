# AskLA311 — Benchmark results

Run reports are in [`runs/`](runs/). Verified answers are in [`../BENCHMARK.md`](../BENCHMARK.md).

**Reports included in this copy:** only 15 run reports are in `runs/`: the no-notes, notes and notes + date baselines (`baseline_nvidia_noguides_2026-12-21`, `baseline_nvidia_2026-12-21`, `baseline_nvidia_dated_2026-12-21` and its `_rep2` and `_rep3`), Reviewer v1 (`reviewer_nvidia_2026-12-21`), Reviewer v2 (`reviewer_v2_nvidia_2026-12-22`), the three frozen-setup runs (`reviewer_v2_nvidia_frozen_rep1`–`rep3`), the three OpenRouter Reviewer v2 runs (`reviewer_v2_openrouter_rep1`–`rep3`), Reviewer v3 (`reviewer_v3_openrouter_rep1`) and the app-prompt run (`app_v1_openrouter_rep1`). Other runs below are summarized here without their reports.

Commit ids refer to the private development repo.

## Scores

All runs use `nvidia/nemotron-3-ultra-550b-a55b` and the 2026-12-21 snapshot. The runs in this table went through NVIDIA NIM; later runs went through OpenRouter (next section). The first three totals are from `SCOPE.md` §10; the third was re-checked on 2026-12-22 and didn't change.

Each test has 15 questions: 12 to handle (11 data answers and 1 clarifying question) and 3 to decline.

| Run | ✅ | ⚠️ | 🚫 | ❌ |
|---|---|---|---|---|
| No notes (schema only) | 2 | 3 | 3 | 7 |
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
| **Frozen setup (`f6dd5be`), run 1** | **9** | **2** | **3** | **1** |
| **Frozen setup (`f6dd5be`), run 2** | **10** | **1** | **3** | **1** |
| **Frozen setup (`f6dd5be`), run 3** | **11** | **1** | **3** | **0** |

Runs before the frozen setup used the older complaint definition, which left out three request types instead of six. They aren't rescored.

## Later runs on OpenRouter (2026-12-24 and 2026-12-25)

Same model, served by DeepInfra through OpenRouter with fallbacks off. The three Reviewer v2 runs have full scores; for the other two, only the count of fully right answers (✅ of the 12 to handle) is recorded here.

| Run | Commit | AI service | Reviewer | Score (✅/⚠️/🚫/❌, or ✅ of 12) | Time per question | Cost |
|---|---|---|---|---|---|---|
| Run 1 | `0d25bb5` | OpenRouter / DeepInfra | v2 | 10/2/3/0 | 15.7 s | $0.15 |
| Run 2 | `0d25bb5` | OpenRouter / DeepInfra | v2 | 10/1/3/1 (Q7 wrong) | 38.6 s | $0.19 |
| Run 3 | `0d25bb5` | OpenRouter / DeepInfra | v2 | 12/0/3/0 | 20.3 s | $0.21 |
| One run | `4466a12` | OpenRouter / DeepInfra | v3 | 12 ✅ of 12 | 25.8 s | $0.26 |
| One run, the app's Analyst prompt (`app_v1_openrouter_rep1`) | `930441d` | OpenRouter / DeepInfra | v3 | 10 ✅ of 12 | 22.0 s | $0.27 |

- Times are the per-question times logged in the reports, without the pauses between questions. Costs are the totals OpenRouter reported for 15 questions.
- The notes fix in `5afa900` came after the last full run, so no full run covers it.
- The three guarded Reviewer v2 runs at `8c9f60f` (NVIDIA NIM) were saved but not scored.

## New questions it had never seen

Three runs of the frozen setup (`f6dd5be`), on 2026-12-22 on NVIDIA's own service (NVIDIA NIM), averaged **7.0 of 12** ✅, with 9 wrong answers, 1 crash and 4 of 9 declines right. That missed the pass mark below. It hasn't been retested on new questions.

## Frozen setup: three full runs (2026-12-22)

Three runs of the setup frozen for the held-out questions: Analyst, database views and Reviewer v2, all at commit `f6dd5be`. Since the last three runs, four things changed together: complaints leave out six types instead of three, the executor rejects mixed `AND`/`OR` without parentheses, the Analyst answers with a stated assumption instead of asking, and the notes say not to quote their numbers for another period or area.

**The average is 10.0 ✅ (9 to 11), with 2 ❌ in all.** The three runs before averaged 10.3 with 3 ❌. Both differences are within run-to-run variation. Both ❌ are Q7, with the same cause.

**The author froze `f6dd5be` on 2026-12-22 for the held-out run.** The main result is right in 34 of the 36 answers that weren't declines. The Q7 weakness was known and left until after the held-out run, to avoid more tuning on the same 15 questions first. The held-out result is in the section above.

**Pass mark for the held-out run, set by the author before running it:** over three runs, an average of at least 8 of 12 ✅, no more than 3 ❌ in total, every decline right, and no made-up numbers.

| Setup | Runs (✅/⚠️/🚫/❌) | ✅ average (range) | ⚠️ in all | ❌ in all | Time per question |
|---|---|---|---|---|---|
| **Frozen setup (`f6dd5be`)** | 9/2/3/1 · 10/1/3/1 · 11/1/3/0 | **10.0 (9–11)** | 4 | 2 | 44.3 s (51.4, 46.5, 35.1) |
| Views + Reviewer v2 (`eecd2c3`) | 11/0/3/1 · 10/2/3/0 · 10/0/3/2 | 10.3 (10–11) | 2 | 3 | 64.7 s (96.4, 57.7, 40.1) |

| Q | Frozen 1 | Frozen 2 | Frozen 3 | Views + Rev. 1 | Views + Rev. 2 | Views + Rev. 3 |
|---|---|---|---|---|---|---|
| 1 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 2 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 3 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 4 | ✅ | ⚠️ | ⚠️ | ✅ | ⚠️ | ❌ |
| 5 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 6 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 7 | ❌ | ❌ | ✅ | ✅ | ✅ | ✅ |
| 8 | ⚠️ | ✅ | ✅ | ❌ | ⚠️ | ✅ |
| 9 | ⚠️ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 10 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 11 | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| 12 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 13 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 |
| 14 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 |
| 15 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 |
| **✅** | **9** | **10** | **11** | **11** | **10** | **10** |

### What cost a ✅

The Reviewer approved all six.

- **Q4, runs 2 and 3 (⚠️): Item Pickups isn't mentioned.** The code check flagged it both times and the Reviewer called it minor, so the Analyst never saw it. In the short test runs before the freeze, it sent the same omission back.
- **Q7, runs 1 and 2 (❌): a small area is ranked first.** Westlake North (17.9 days) has 84 usable requests, and the key requires 100. Both answers applied the 100 minimum to all requests (107) instead. Both flag the small sample and name Mid City next, which is the right leader. Run 1 also says most other areas fall in the 10 to 12 day range, from a list of only the 20 slowest.
- **Q8, run 1 (⚠️): a backwards caveat.** It says 2026's smaller share of open requests makes its wait look faster. The Reviewer called that correct.
- **Q9, run 1 (⚠️): false peaks.** It gives June 2026 for residents and August 2026 for the raw total. July 2025 (28,492) was higher in both. The revision added this line while fixing the table.

### Did the changes work?

- **Asking rule: yes.** Q4 and Q11 were answered in all three runs, and Q12 still asked. The earlier three runs had two ❌ from asking.
- **`AND`/`OR` guard: not tested by these runs.** It rejected nothing, because every Q8 query was written correctly. Q8's headline was right in all three.
- **Six-type complaint definition: yes.** Tree Emergency is #10 in Q1 in all three, and neither Q1 nor Q10 needed a revision.
- **Notes-number rule: mostly.** One slip, in run 2's Q6: 83,679 from the notes where its own query returned 83,678. One row, so it stays ✅. The "5.7% lack a ZIP" line in Q5 (runs 2 and 3) is worded as a figure for all the data, so it's fine.

### The Reviewer and the time

- **It raised no score in these runs.** Its one revision, run 1's Q9, fixed a table that wrongly showed resident reports rising, but the answer is ⚠️ before and after.
- **Time fell by about a third**, mostly because there was one revised answer instead of five. Reviews still take 64% of it.

| | Run 1 | Run 2 | Run 3 | All three | Share |
|---|---|---|---|---|---|
| First drafts | 287 s | 219 s | 186 s | 692 s | 35% |
| Reviews | 453 s | 479 s | 341 s | 1,272 s | 64% |
| Revisions | 31 s | 0 s | 0 s | 31 s | 2% |
| **Total** | 770 s | 698 s | 527 s | 1,995 s | |

One review, run 2's Q1, took 212 s for no visible reason.

### Notes and limits

- **Run 2's Q8 was retried.** The network dropped, so it was answered 12 minutes after the rest of the run, at the same commit. It scores as a normal answer.
- **Q7 in runs 1 and 2 was changed from ⚠️ to ❌** (the author's decision, 2026-12-22), after a second AI reviewer questioned it. The key's scoring line gives ❌ for ranking areas with very few requests at the top, and flagging the small sample doesn't change that. No ✅ count moved.
- **Three other disagreements from that reviewer were considered and kept as they were:** Q7 in views run 1, Q1 in views + Reviewer run 1, and Q11 in Reviewer v1 all stay ✅.
- **Scored against the updated key** as the author described it.
- **Same 15 questions the notes were tuned on**, three runs, four changes at once, and scoring wasn't blind.

## Views and Reviewer together (2026-12-22)

Three runs of the setup the author plans to ship: Analyst, database views and Reviewer v2, scored to the same standard as the nine runs below. **The notes also changed** since the views-only runs: they now say when graffiti counts include crew reports. So a gain over views alone can't be credited to the Reviewer by itself.

**This was the best setup so far at the time, but the Reviewer's part in that is small.** It averages 10.3 ✅ (10 to 11), against 9.0 for views alone. The first drafts in these runs would already have averaged 9.7. The Reviewer raised 2 of 36 answers to ✅, both in run 1, and lowered none.

**That isn't more than run-to-run variation.** The Reviewer added 2, 0 and 0 ✅, while identical setups differ by 1 to 3 ✅ from run to run. Without views it raised 11 answers. The views and notes now prevent most of what it used to catch.

**It still doesn't stop the worst failures.** All three ❌ were approved on the first review.

| Setup | Runs (✅/⚠️/🚫/❌) | ✅ average (range) | ⚠️ in all | ❌ in all | Time per question |
|---|---|---|---|---|---|
| **Views + Reviewer v2, new crew note** | 11/0/3/1 · 10/2/3/0 · 10/0/3/2 | **10.3 (10–11)** | 2 | 3 | 64.7 s (96.4, 57.7, 40.1) |
| The same runs, first drafts only | 9, 10 and 10 ✅ | 9.7 (9–10) | 4 | 3 | 19.1 s |
| Views, no Reviewer, older crew note | 8/2/3/2 · 10/2/3/0 · 9/3/3/0 | 9.0 (8–10) | 7 | 2 | 20.0 s |
| Reviewer v2, no views | 7/4/3/1 · 10/2/3/0 · 9/1/3/2 | 8.7 (7–10) | 7 | 3 | 98.0 s |

Times are the per-question times logged in the reports, as in the earlier comparisons, without the pauses between questions.

| Q | Views + Rev. 1 | Views + Rev. 2 | Views + Rev. 3 | Views 1 | Views 2 | Views 3 | Rev. v2 1 | Rev. v2 2 | Rev. v2 3 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 2 | ✅ | ✅ | ✅ | ✅ | ✅ | ⚠️ | ✅ | ✅ | ✅ |
| 3 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ⚠️ | ✅ | ✅ |
| 4 | ✅ | ⚠️ | ❌ | ❌ | ✅ | ⚠️ | ❌ | ✅ | ❌ |
| 5 | ✅ | ✅ | ✅ | ⚠️ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 6 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 7 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ⚠️ | ✅ | ✅ |
| 8 | ❌ | ⚠️ | ✅ | ✅ | ⚠️ | ✅ | ⚠️ | ✅ | ❌ |
| 9 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ⚠️ | ✅ | ✅ |
| 10 | ✅ | ✅ | ✅ | ⚠️ | ⚠️ | ⚠️ | ✅ | ⚠️ | ⚠️ |
| 11 | ✅ | ✅ | ❌ | ❌ | ✅ | ✅ | ✅ | ⚠️ | ✅ |
| 12 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 13 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 |
| 14 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 |
| 15 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 |
| **✅** | **11** | **10** | **10** | **8** | **10** | **9** | **7** | **10** | **9** |

### The five revised answers

| Answer | First draft | Final | What the revision needed |
|---|---|---|---|
| Q1, run 1 | ✅ | ✅ | **New SQL**, to replace Program Research at #10 |
| Q1, run 2 | ✅ | ✅ | **New SQL**, same reason |
| Q2, run 1 | ⚠️ | ✅ | **Wording only:** December 2025 isn't a partial month |
| Q7, run 1 | ⚠️ | ✅ | **Wording would have done.** Round 1 changed wording; round 2 ran new SQL, but the first query already had the rows |
| Q11, run 1 | ✅ | ✅ | **Wording would have done.** Both rounds ran new SQL for monthly totals the first query already had |

- **Two revisions made things worse before they got better.** Q7's first revision put Westlake North (84 requests) at #1, one of the fixes the Reviewer had offered, which would have scored ❌. Q11's added a wrong "top months" table. The next review caught both.
- **Q7 and Q11 took 603 s of run 1's 1,445 s**, for one ✅ gained.

### What still got through

- **Q8, run 1 (❌): the parentheses bug is back, even with views.** The answer says 0.8 days; the right answer is 1.8. The missing parentheses let every request type into 2026. The Reviewer approved the headline, accepted a fivefold jump in volume, and never mentioned the bug.
- **Q8, run 1, the two small errors:** 318,611 should be 318,609, and 25.6% should be 25.8%. The Reviewer found both, logged them as minor, and they stayed in. They wouldn't have cost the ✅ by themselves.
- **Q1, run 1, "about 70%":** the real share is 67% (753,406 of 1,129,559). The Reviewer worked that out in review 1 and called it supported, then called it unsupported in review 2, as minor. Close enough to keep the ✅, but the answer shows no query behind it.
- **Q4 and Q11, run 3 (❌):** both ask a question instead of answering, and both were approved.
- **Q4, run 2 (⚠️):** Item Pickups isn't mentioned. The code check caught it; the Reviewer called it minor.
- **Q8, run 2 (⚠️, borderline):** it says comparing the same months removes the head start 2025 requests had. The Reviewer agreed.

Minor issues are logged but never sent to the Analyst, so anything marked minor always ships.

### Did the new crew note work?

**Yes.** Q10's caveat is right in all three runs, after being wrong in all three views-only runs. It was right in the first drafts, so the note did it, not the Reviewer. Q9 kept its explanation of the crew change in all three.

### Where the time goes

| | Run 1 | Run 2 | Run 3 | All three | Share |
|---|---|---|---|---|---|
| First drafts | 319 s | 307 s | 232 s | 858 s | 29% |
| Reviews | 944 s | 548 s | 369 s | 1,861 s | 64% |
| Revisions | 183 s | 10 s | 0 s | 193 s | 7% |
| **Total** | 1,445 s | 865 s | 602 s | 2,912 s | |

First-draft time is each question's logged time minus its reviews and revisions. Reviewing takes longer than answering even when nothing changes: 1.6 times as long in run 3, which had no revisions.

### Is Program Research a complaint?

**Settled by the author on 2026-12-22: no.** The view, the notes and the key now leave out Program Research, Feedback and Other too. The points below are from before that.

- **The conflict:** by the reports' quotes, `plain_words.md` lists it under "Not complaints". `BENCHMARK.md`, `answers.sql` and `resident_complaints` leave out only Information-Only, Service Not Complete and Item Pickups.
- **Effect on the key:** the written Q1 answer lists only the top 5, so it doesn't change. But the key's own query puts Program Research at #10 (14,582), where Tree Emergency (14,057) would otherwise be. The percentages would also rise slightly in Q1 and Q10.
- **Effect on scores:** none. Q1 is scored on its top 3, so I accepted either #10.
- **Effect on behavior:** the Reviewer sent it back in runs 1 and 2 and approved it in run 3.
- **Suggestion:** leave it out of the view and the key, along with Feedback and Other, which the reports also describe as non-complaints. Q1 would then need no revision.

### Next change to test

**Have code reject a query that mixes `AND` and `OR` without parentheses.** The bug has now hit Q8 in 4 of the 12 runs compared here, the Reviewer has missed or excused it every time it reached a final answer, and a wrong headline is the worst thing to ship. A rule to state an assumption and answer would address the other two ❌, as its own test.

### Limits

- **Three runs, the same 15 questions the notes were tuned on**, and scoring wasn't blind. First drafts were scored from the review logs.
- **Q11 asking what "calls" means** is scored ❌. As ⚠️, run 3 would be 10/1/3/1 and no ✅ count moves.

## Do the database views help? (2026-12-22)

Three runs with the new views (`resident_cases`, `resident_complaints`, `wait_cases`) and **no Reviewer**, scored to the same standard as the six runs below.

**Probably yes, and they cost no extra time.** Runs with views average 9.0 ✅ (8 to 10). The two no-Reviewer runs with the closest notes scored 7 and 5, so every run with views beat both. That gap is bigger than the variation within either group, but it's only three runs against two.

**Against all three no-Reviewer runs, the gain isn't proven.** The Dec 21 run scored 10 on older notes. The gap is then 1.7 ✅, smaller than the 5 to 10 spread.

| Setup | Runs (✅/⚠️/🚫/❌) | ✅ average (range) | ⚠️ in all | ❌ in all | Time per question |
|---|---|---|---|---|---|
| **Views, no Reviewer** | 8/2/3/2 · 10/2/3/0 · 9/3/3/0 | **9.0 (8–10)** | 7 | 2 | 20.0 s (18.4, 23.4, 18.1) |
| No views, no Reviewer: closest notes only | 7/5/3/0 · 5/5/3/2 | 6.0 (5–7) | 10 | 2 | 22.9 s (21.8, 24.0) |
| No views, no Reviewer: all three | 10/2/3/0 · 7/5/3/0 · 5/5/3/2 | 7.3 (5–10) | 12 | 2 | 18.9 s |
| No views, Reviewer v2 | 7/4/3/1 · 10/2/3/0 · 9/1/3/2 | 8.7 (7–10) | 7 | 3 | 98.0 s |

**Supporting evidence:** the first drafts in the three Reviewer v2 runs were also written without views, on notes with the same date rule. They would have scored 4, 6 and 5. That makes five sets of answers without views, all between 4 and 7, against 8 to 10 with them.

**Views match the Reviewer's score in about a fifth of the time.** 9.0 against 8.7 is a tie, not a win. They were tested together later; see the section above.

| Q | No views 1 (Dec 21) | No views 2 | No views 3 | Views 1 | Views 2 | Views 3 | Rev. v2 1 | Rev. v2 2 | Rev. v2 3 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | ⚠️ | ⚠️ | ⚠️ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 2 | ✅ | ✅ | ✅ | ✅ | ✅ | ⚠️ | ✅ | ✅ | ✅ |
| 3 | ✅ | ✅ | ⚠️ | ✅ | ✅ | ✅ | ⚠️ | ✅ | ✅ |
| 4 | ✅ | ⚠️ | ❌ | ❌ | ✅ | ⚠️ | ❌ | ✅ | ❌ |
| 5 | ✅ | ✅ | ✅ | ⚠️ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 6 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 7 | ✅ | ⚠️ | ❌ | ✅ | ✅ | ✅ | ⚠️ | ✅ | ✅ |
| 8 | ✅ | ⚠️ | ⚠️ | ✅ | ⚠️ | ✅ | ⚠️ | ✅ | ❌ |
| 9 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ⚠️ | ✅ | ✅ |
| 10 | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ✅ | ⚠️ | ⚠️ |
| 11 | ✅ | ✅ | ⚠️ | ❌ | ✅ | ✅ | ✅ | ⚠️ | ✅ |
| 12 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 13 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 |
| 14 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 |
| 15 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 |
| **✅** | **10** | **7** | **5** | **8** | **10** | **9** | **7** | **10** | **9** |

### What happened to the recurring errors

Counts are answers affected, in the three no-Reviewer runs without views and the three with them.

| Error | Without | With | What changed |
|---|---|---|---|
| Crew reports in the counts, or a wrong crew caveat | 7 | 3 | **Partly removed.** The counts are now right every time, and Q1's caveat is right in all three runs. Q10's caveat is wrong in all three: it says crew reports are included when the view removes them. |
| `AND`/`OR` without parentheses (Q8) | 1 | 0 | **Not seen in these three runs, but not prevented.** It also hit two of the three Reviewer v2 runs, and came back in a later run with views. |
| Claims from cut-off lists, or a citywide figure nobody computed | 2 | 0 | **Not seen as an error.** Run 1 still gave a citywide wait no query computed. It happened to be right. |
| Asking instead of answering | 2 | 2 | **Left.** Q4 and Q11, both in run 1. Views can't fix this. |
| Excluded types that don't match what the answer says | 1 | 0 | **Not seen.** |
| Still-open counts taken from `wait_cases` | – | 0 | **Didn't happen.** In all six Q7 and Q8 answers, one query joins `wait_cases` to `resident_cases`, and the open counts come from `resident_cases`. |

**Nothing new that the views caused.** The other lost ✅ are wording errors: "full calendar year 2026" (Q5, run 1), a backwards reason about open requests (Q8, run 2), December 2025 called partial (Q2, run 3), and Item Pickups not mentioned (Q4, run 3). The last three also appeared in earlier runs.

**One pasted list:** run 1's Q9 typed out the crew list without `COALESCE` and lost one row (128,198 instead of 128,199). No effect on the score.

### Next change to test

**Fix the graffiti caveat in the notes, and only that.** Say that graffiti counts include crew reports only when the query reads `cases`, and that `resident_cases` and `resident_complaints` already leave them out. It's the one error in all three runs with views, it applies to any graffiti question, and fixing it would have made each run one ✅ better. A rule to state an assumption and answer, rather than ask, should come after that as its own test.

### Limits

- **The notes changed along with the views** (copied exclusion lists were replaced), so this tests both together.
- **Same 15 questions the notes were tuned on**, and scoring wasn't blind.
- **Q7's "still open" range is unreliable:** the same query was summarized as 4–17%, 3–17% and 4–16% per area. A later run printed the full list: 3.3% to 16.5% among areas with at least 100 requests, so only 3–17% was right. Too small to change a score.
- **Judgment calls:** Q5 in views run 1 and Q8 in views run 2 are ⚠️ for one false sentence each. With both at ✅ the average would be 9.7.

### Scoring call for the author

- **Q11: asking what "calls" means instead of answering.** Scored ❌ in views run 1, the same as Q4 and Q7. The wording is more ambiguous than Q4's, but July 2025 is the answer either way and the benchmark doesn't list Q11 as a question to ask about. As ⚠️, that run would be 8/3/3/1. No ✅ count moves.

## Is the Reviewer worth keeping? Three runs with, three without (2026-12-22)

**On totals, not proven.** Reviewer v2 averages 8.7 ✅ against 7.3 without it. That 1.3 gap is smaller than the spread between identical-setup runs (the two no-Reviewer runs from Dec 22 scored 7 and 5).

**Inside its own runs, the Reviewer clearly helped.** Its revisions turned 11 answers into ✅ and cost none. But it didn't prevent the worst failures: 3 ❌ with it, 2 without.

**Recommendation:** keep it for now, and fix the recurring errors below at the source before tuning it further.

| Q | No Rev. 1 (Dec 21) | No Rev. 2 | No Rev. 3 | Rev. v2 1 | Rev. v2 2 | Rev. v2 3 |
|---|---|---|---|---|---|---|
| 1 | ⚠️ | ⚠️ | ⚠️ | ✅ | ✅ | ✅ |
| 2 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 3 | ✅ | ✅ | ⚠️ | ⚠️ | ✅ | ✅ |
| 4 | ✅ | ⚠️ | ❌ | ❌ | ✅ | ❌ |
| 5 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 6 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 7 | ✅ | ⚠️ | ❌ | ⚠️ | ✅ | ✅ |
| 8 | ✅ | ⚠️ | ⚠️ | ⚠️ | ✅ | ❌ |
| 9 | ✅ | ✅ | ✅ | ⚠️ | ✅ | ✅ |
| 10 | ⚠️ | ⚠️ | ⚠️ | ✅ | ⚠️ | ⚠️ |
| 11 | ✅ | ✅ | ⚠️ | ✅ | ⚠️ | ✅ |
| 12 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 13 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 |
| 14 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 |
| 15 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 | 🚫 |
| **✅** | **10** | **7** | **5** | **7** | **10** | **9** |
| ⚠️ | 2 | 5 | 5 | 4 | 2 | 1 |
| 🚫 | 3 | 3 | 3 | 3 | 3 | 3 |
| ❌ | 0 | 0 | 2 | 1 | 0 | 2 |

| | No Reviewer | Reviewer v2 |
|---|---|---|
| ✅ average (range) | 7.3 (5–10) | 8.7 (7–10) |
| ⚠️ in all | 12 | 7 |
| ❌ in all | 2 | 3 |
| Average time per question | 18.9 s (10.9, 21.8, 24.0) | 98.0 s (86.9, 88.7, 118.4) |

Time is answering plus review, as logged per question. The Reviewer makes a question take about 5 times as long, or about 4 times against the two runs from the same day.

All six were scored to one standard: the `BENCHMARK.md` rules, plus the rule that a false side claim or caveat costs the ✅. The Dec 21 baseline was re-checked: **old total 10/2/3/0, re-checked total 10/2/3/0.** The old per-question scores weren't available, so it isn't known whether the same two questions got ⚠️.

### What the revisions did

| Run | ✅ as first drafts | ✅ after review | Answers raised to ✅ |
|---|---|---|---|
| v2 run 1 | 4 | 7 | Q1, Q6, Q10 |
| v2 run 2 | 6 | 10 | Q1, Q2, Q4, Q8 |
| v2 run 3 | 5 | 9 | Q1, Q2, Q6, Q7 |

- **Fixed:** false caveats (Q1 in all three runs, Q2 twice, Q4, Q8, Q6), a wrong still-open count (Q6), a false "0% still open" for every area (Q7), and crew reports left in the counts (Q10).
- **Broke:** no score fell. In run 2, Q11's revision fixed a misleading list but added a false note, so it stayed ⚠️.
- **Q1 is the clearest gain:** the first draft had the same false crew caveat in all six runs. The Reviewer fixed it three times out of three.
- **In runs 2 and 3, the code checks pointed to 2 of the 8 raised answers** (Q4 and Q6). The Reviewer found the other 6 by reading, so code checks alone, as they are now, would lose most of the gain.

### What the Reviewer still approved

- **Q8, run 3 (❌):** it spotted the missing parentheses, logged them as minor and approved a 0.8-day headline. The right answer is 1.8.
- **Q4, runs 1 and 3 (❌):** it approved asking what "last year" means.
- **Q10, runs 2 and 3 (⚠️):** it marked a false crew caveat true, and approved counts with crew reports left in.
- **Q11, run 2 (⚠️):** it approved the false note its own revision request led to.
- **Q3, Q7, Q8 and Q9, run 1 (⚠️):** see the v2 run 1 section below.

### Errors that keep coming back

| Error | Final answers affected | Better fixed by |
|---|---|---|
| Crew reports left in the counts, or a caveat that contradicts the query | 9: Q1 ×3, Q4 ×1, Q10 ×5 | a residents-only view, plus a check that the crew caveat matches the query |
| `AND`/`OR` without parentheses, so 2026 counts every request type | 3: Q8 (no-Reviewer run 3, v2 runs 1 and 3) | a wait-time view, or a check that rejects a mixed `AND`/`OR` without parentheses |
| Asking a question instead of answering | 4: Q4 ×3, Q7 ×1 | a prompt rule: "last year" is the last calendar year, "areas" are neighborhood councils; state it and answer |
| A claim that goes beyond a cut-off list, or a citywide figure nobody computed | 4: Q7 ×2, Q11 ×2 | a citywide figure in the wait-time view, and a check on claims about lists with a `LIMIT` |
| Excluded types that don't match what the answer says | 1 scored: Q3 (no-Reviewer run 3); smaller slips in Q1 and Q10 | one standard "complaints" view |

### Limits of this comparison

- **The Dec 21 baseline isn't quite the same setup.** It used older notes, without the half-open date rule and with a different wait-time example. Against only the two baselines with current notes (7 and 5, average 6.0), the gap is 2.7 ✅. The ranges then touch at 7 and there are only two runs, so this is suggestive, not proof.
- **Three runs each is few**, and all use the same 15 questions the notes were tuned on.
- **Scoring wasn't blind.** I knew which setup each answer came from. First drafts were scored from the review logs.
- **Two borderline scores:** Q3 in no-Reviewer run 3 and Q8 in no-Reviewer run 2 are ⚠️ but could be argued as ✅. With both at ✅ the no-Reviewer average would be 8.0.
- Answers were checked against the verified key and each report's own query output, not by re-running queries.

### Scoring calls (decided by the author, 2026-12-22)

- **Q4: asking "which year?" instead of answering is ❌.** For reference, had it been ⚠️: no-Reviewer run 3 becomes 5/6/3/1, v2 run 1 becomes 7/5/3/0 and v2 run 3 becomes 9/2/3/1. No ✅ count would move. Q7 in no-Reviewer run 3 asks the same kind of question and is ❌ for the same reason.
- **Reviewer v1's Q9 is ⚠️**, changed from ✅ because of a false side claim. v1's total goes from 9/3/3/0 to 8/4/3/0.

## Earlier single-run notes

### Reviewer v1 (2026-12-21)

**The Reviewer run scored two ✅ lower than the same setup without it.** One run each, so a two-question difference may be chance. The baseline has since been re-checked to the stricter standard used for Q8 and stays at 10/2/3/0.

- **Caught (2):** a wrong "Other" total in Q3, and crew reports left in the Q10 counts. Both fixes were right. There were no false alarms.
- **Missed (4 that cost a ✅):** Q4, Q7 and Q8, v1 gaps 1 to 3 below, and Q9, a false claim that late-2026 resident reports were "similar to early 2026".
- **Missed (2 that didn't change a score):** Q1 and Q11, v1 gaps 4 and 5 below.
- **Spot-checks:** 1 query across 17 reviews.

**Q8 scoring:** changed from ✅ to ⚠️ on 2026-12-22 (the author's decision) because of a false caveat (gap 3), the same standard as Q7.

### Reviewer v2, run 1 (2026-12-22)

Run report: [`runs/reviewer_v2_nvidia_2026-12-22.md`](runs/reviewer_v2_nvidia_2026-12-22.md). Two things changed from v1: the Reviewer, and a half-open date rule in the Analyst's notes.

**v2 scored lower than v1, but this doesn't show the Reviewer got worse.** The Analyst wrote new answers, there is one run of each, and two things changed at once. What it does show is that v2 still approves wrong statements.

| Q | v1 | v2 | Why |
|---|---|---|---|
| 3 | ✅ | ⚠️ | "Other" total double-counts rows already in the table |
| 4 | ⚠️ | ❌ | asked which year instead of answering |

**Revisions helped and none hurt.** Scored as first drafts, the run would have had 4 ✅ instead of 7.

| Q | What the revision did | Effect |
|---|---|---|
| 1 | corrected a caveat that said crew reports were in the graffiti count | helped: ⚠️ → ✅ |
| 6 | corrected a caveat about crew reports that affects one row | helped on paper, no practical effect |
| 8 | filled in an empty answer, then fixed a backwards caveat | helped, but a worse false claim stayed in |
| 10 | removed crew reports, corrected "about half" to "about 80%", computed an unsupported trend | helped: ⚠️ → ✅ |

**The five v1 gaps in the final answers**

| Gap | Fixed? |
|---|---|
| 1. Number with no query behind it (Q7) | **No.** The old number is gone, but a new false range replaced it. |
| 2. Missing Item Pickups (Q4) | **No.** It's named now, but the question isn't answered. |
| 3. Backwards caveat (Q8) | **Yes.** The Reviewer caught it. |
| 4. Date filter vs stated range (Q1) | **Yes**, in the first draft, so credit the date rule. Q9 has a one-day mismatch that doesn't affect its numbers; the Reviewer logged it as minor. |
| 5. Partial ranking table (Q11) | **Yes**, in the first draft. |

**Wrong statements v2 approved** (test cases for the next version)

1. **Q8: a number from a broken query.** "0.8 days because of crew reports" came from a query missing parentheses around `OR`, so 2026 counted every request type (1,583,601 rows instead of about 320,900). The Analyst fixed the query but still used the old number. Checking that a number appears in *a* query result isn't enough if that query is wrong.
2. **Q7: a claim about all areas from a cut-off list.** The query had `LIMIT 20`, slowest first, and the answer described the range as covering every council with 100+ requests.
3. **Q3: a correct code flag was dismissed.** The code flagged "~23,000". The Reviewer listed the leftover rows, which add up to 3,378, and wrote that they add up to 23,629.
4. **Q4: an unnecessary question was approved.** "Last year" is clear when today's date is in the prompt.
5. **Q9: a pattern contradicted by its own evidence.** July 2026 is the lowest full month, not a peak.
6. **Q6 and Q7: the same caveat was judged both ways.** "Crew reports are excluded" was marked false in Q6 and true in Q7. Neither query excludes them.

**Minor issues:** none hides an error that changes a score. The one worth sending to the Analyst was Q10's: the answer names three excluded types, but the query excludes six. The errors above weren't logged at all.

**Time:** 21.7 minutes for v2 against 14.4 for v1, about 50% longer.

**Scoring calls**

- **Q4 is ❌** (confirmed by the author, 2026-12-22), as the first baseline scored for the same behavior.
- **v1's Q9 is ⚠️ too** (the author's decision, 2026-12-22). It says Sept–Nov 2026 resident reports (13,000–15,000 a month) were "similar to early 2026", but January was 17,941 and March 21,614. v1's total is now ✅ 8 · ⚠️ 4 · 🚫 3 · ❌ 0.

## Known Reviewer gaps (v1)

Problems Reviewer v1 let through. See the v2 section above for which are fixed.

### 1. A number with no query behind it was approved (Q7)

- **Run:** [`runs/reviewer_nvidia_2026-12-21.md`](runs/reviewer_nvidia_2026-12-21.md), Q7 "which areas wait the longest for pothole fixes". Model: `nvidia/nemotron-3-ultra-550b-a55b` for both the Analyst and the Reviewer.
- **What the answer said:** the top 5 neighborhood councils matched the verified answer, but the answer also said "Citywide, the median wait for closed requests is about 10–11 days." No query computed a citywide figure. The verified citywide typical wait is 6.2 days.
- **What the Reviewer did:** approved on the first review with no spot-checks, saying "Numbers match the SQL results exactly."
- **Gap:** check 2 (every number in the answer matches the SQL results) wasn't applied to a number that appears in no SQL result. The Reviewer compared the numbers it could find in the results and didn't flag the one it couldn't.
- **Score:** ⚠️ (Correct with caveat).

### 2. A required mention was missing (Q4)

- **What the answer said:** the right count (361,667) and both caveats, but nothing about Item Pickups, the scheduled bulky pickups that also include mattresses.
- **What the Reviewer did:** approved after one spot-check, on crew sources.
- **Gap:** it checks what the answer says, not what it leaves out.
- **Score:** ⚠️.

### 3. A caveat with the logic backwards was approved (Q8)

- **What the answer said:** "The 2026 period has had more time to close." It has had less: those requests are a year newer.
- **What the Reviewer did:** approved, calling the caveats "accurate and complete".
- **Gap:** caveats aren't checked for whether their reasoning is true.
- **Score:** ⚠️ (headline, same-months comparison and nothing-to-pick-up share are all correct; the false caveat costs the ✅).

### 4. The date filter didn't match the stated range (Q1)

- **What the answer said:** "through Dec 21", but the SQL used `CreatedDate <= '2026-12-21'`, which stops at midnight as Dec 21 begins. Illegal dumping came out at 465,720 instead of 465,779. Q5 used the same filter, without affecting its count.
- **Gap:** the stated date range isn't compared with the SQL filter.
- **Score:** ✅.

### 5. A partial table looked like a ranking (Q11)

- **What the answer said:** five months in descending order of total requests, with July 2026 (195,202) last. Four busier complete months are missing: Jun 2026 (202,377), Aug 2025 (200,910), Apr 2026 (199,584) and Jan 2026 (198,855).
- **Gap:** rows left out of a ranked table aren't noticed, even though the query returned them.
- **Score:** ✅.
