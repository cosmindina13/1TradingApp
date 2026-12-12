# STATUS — NQ 09:50–10:20 UTC Movement-Shape Investigation

> **HISTORICAL — audited 2026-11-22.** This file predates the current build.
> Live state: `section.meta.json`, `run_section.py --check`, `git log`. Do not
> resume work from this file without re-measuring.

Last updated: 2026-09-24 UTC

> The V1 scanner below is frozen and verified. Its original issue and next-step entries are preserved as historical context, not active implementation work.

## Current Step
The late-hour MVP measurement layer is implemented and verified. The active work is the separate **resistance-outcome study**: compare resisted and unresisted cohorts using post-contest travel at 5, 10, and 15 minutes, while preserving all MVP labels and outputs.

The unified orchestrator is explicitly excluded from this workstream and belongs to a separate plan.

Final verification for the frozen tool:
- Full repository tests: **47 passed**.
- Layer 2 focused tests: **8 passed**.
- Syntax compilation: **passed**.
- Generated JSON invariant check: **passed** for all 17 sessions.
- All 16 complete pairs contain four complete 10-minute current segments, four complete previous segments, comparisons, and preserved V1 labels.

The updated plan recommends committing to a **measurement layer first**, not a hard-coded event/prediction classifier.

## Verified V1 State
- Focused scanner tests: 7 passed.
- Full repository test suite: passed.
- Real paired run: 17 valid sessions at both resolutions.
- Paired primary-scenario agreement: 8/17 sessions, or 47.1%.
- JSON consistency checks: all passed.
- Scanner source and generated JSON are preserved as the V1 baseline.

## Historical Scanner Plan
The original pending items remain below in ~~`docs/PLAN.md`~~ as the historical V1 record. They are preserved intentionally and are not active implementation work.

## Confirmed Decisions
- Core: **09:50–10:20 UTC**; context: **09:45–10:25 UTC**.
- Scan all complete NQ sessions in `replaydata.duckdb`; exclude incomplete coverage.
- Report both 1-minute and 15-second results.
- Stabilize 1-minute definitions first, then map them to 15-second bars.
- Shape is primary; direction is secondary.
- Use established terms such as impulse, rejection, continuation, reversal, consolidation, acceleration, counter-leg, and breakout, with the user’s labels retained as aliases.

## Historical Scanner Issues (preserved)
| Issue | Status | Next action |
|---|---|---|
| Exact valid-session counts at 1m and 15s | Unchecked | Query expected bar counts and timestamp continuity |
| Subjective constructs need reproducible rules | Open | Implement distribution-calibrated 1m v1 definitions |
| 1m may hide fast rejection/acceleration | Known | Run 15s refinement after 1m stabilization |
| 10:00 may not be a true boundary | Hypothesis | Permit phases to cross 10:00 and compare boundary-free results |
| Existing 09–10 scripts | Frozen | New scanner only; no edits to calibrated production scripts |

## Layer 2 Verified Result
- Focused Layer 2 tests: **8 passed**.
- Corrected single-day pilot: `2026-08-04` is `COMPLETE`, with 10 bars in every 10-minute segment and 40/40 bars for the full 09:50-10:30 UTC window.
- All-date run: **17 scanner sessions**, **16 complete previous/current pairs**, **1 missing previous day**, **0 missing current sessions**.
- V1 resolution agreement across complete pairs: **8/16 = 50.0%**.
- Current full-window direction: DOWN **10/16 = 62.5%**, UP **5/16 = 31.2%**, FLAT **1/16 = 6.2%**.
- Previous-to-current full-window direction: same direction **10/16 = 62.5%**, flipped **5/16 = 31.2%**, directional-to-flat **1/16 = 6.2%**.
- Current strength: WEAK **8/16 = 50.0%**, MODERATE **4/16 = 25.0%**, STRONG **3/16 = 18.8%**, FLAT **1/16 = 6.2%**.
- Conditional observation: `CHOPPY_NO_CLEAR_LEG` occurs on **5/10 DOWN days (50.0%)** and **5/8 WEAK days (62.5%)**. This is descriptive only.
- Conditional observation: UP days contain `MIXED` on **3/5 (60.0%)**, but the denominator is too small for a rule.
- First-segment direction repeats on **10/16 = 62.5%**; the aftermath flips on **8/16 = 50.0%**.
- No thresholds, scanner logic, or V1 outputs were changed.

## Where Information Lives
| What | Where |
|---|---|
| Plan | `E:/1TradingApp/TradingTools/miniend/scripts/10-11am_open/~~docs/PLAN.md`~~ |
| New scanner target | `E:/1TradingApp/TradingTools/miniend/scripts/10-11am_open/tools/shape_0950_1020.py` |
| Data source | `E:/1TradingApp/TradingTools/data/replaydata.duckdb` |
| Evidence notebook | `E:/1TradingApp/TradingTools/miniend/scripts/10-11am_open/docs/10-11am_event_evidence.md` |
| Volume baseline | `E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open/volume_filter_scanner.py` |

## Active Next Steps (late-hour only; in order)
1. Keep the verified 09:50-10:30 UTC baseline and late-hour MVP frozen; do not tune parameters without new evidence.
2. Build the separate **resistance-outcome study** for post-contest travel at 5, 10, and 15 minutes.
3. Run the outcome module against all available late-hour sessions and inspect cohort counts, denominators, medians, ranges, and missing coverage.
4. Keep the current sample descriptive only: **17 valid sessions** (population corrected 2026-09-30; the old hardcoded range silently measured 14) and one resisted session cannot support recurrent-event or future-likelihood language.
5. Return later to a separate market-tempo module for non-clock-bound whole-hour constructs.
6. Do not start a unified orchestrator in this workstream; integration belongs to a separate plan.

## Historical V1 Next Steps (preserved; not active)
1. Validate 1m/15s coverage and choose the valid-session denominator.
2. Implement and unit-test 1m phase segmentation plus compact aggregation.
3. Run all valid 1m sessions and inspect representative classifications.
4. Freeze v1 thresholds and add the 15s overlay.
5. Compare the proposed grammar with simpler reframes.
6. Update the evidence notebook only after verified results exist.

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `docs/PLAN.md` | retired in `365a4ec` (2026-11-24) |
