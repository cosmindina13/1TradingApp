# we_forgot_etl — the ETL gap reconciliation

**Created:** 2026-12-08 · **Status:** first pass complete; awaiting orca-hy4 second-pass review.

This folder holds everything found in the 2026-12-08 reconciliation pass that the S1–S6
production plans omitted. **The six plans name 0 of the 27 `TradingTools/etl/` scripts** — the word
"etl" appears in none of them. These docs close that gap.

## Read in this order

| # | File | What it answers |
|---|---|---|
| 1 | `ETL_CENSUS_MISSING_FROM_PLAN.md` | How many scripts, how many are data-processing, 0% coverage proof |
| 2 | `ETL_DISPOSITION_PLAN.md` | **Which 8 survive** (of 27) and why the other 19 are dropped |
| 3 | `ETL_ADJUSTMENT_PLAN.md` | **How the 8 must change** to fit S2 fragments / S3 DB path / S4 census |
| 4 | `SESSION_PLAN_SCRIBE_1126_BUILDORDER.md` | Scribe + 11-26 + build-order insertion (Step 0 / S5-G0 / S4 / S2) |
| 5 | `SCRIBE_AND_1126_INTEGRATION.md` | 11-26 vs 11-25 measured comparison; scribe integration mapping |
| 6 | `SCRIBE_FRAGMENT_PATCH.md` | The already-implemented fragment-write patch (verified) |

## The headline numbers
- **27 scripts / 6,572 lines** in `etl/`, **0% named** in S1–S6.
- **9 survive** (3,248 lines): 7 trades-report + `build_obv_mfi` + `config.py` (dependency).
- **18 excluded** — all report-building / tick-store / manual / Streamlit.
- **Root `TradingTools/*.py` is OUT of scope** (owner ruling): `run_daily.py` and friends build reports,
  not active trading. They are not deleted; this plan just does not own them.
- **Scope line (owner ruling 2026-12-08):** only scripts that serve **active trading → measurement →
  feedback → trade record** are in scope. Anything that *builds reports* (bars rebuild, daily pipeline,
  report generation) is OUT.

## Second pass
`REVIEW_SECOND_PASS.md` — verdict **YES-WITH-CHANGES**; 2 blockers raised. Both resolved by owner
ruling: the `bars_1min` leg is a **reporting** artifact (out), and the root folder is **reporting**
scope (out). Counts remain **9 KEEP / 18 EXCLUDE**.

## Build-order placement
All of this folds into the existing gate order — **no reordering**:
- **Step 0** (pre-production): formatting split + auto_grid retirement decision.
- **S5-G0**: add the 8 ETL tools to the tooling census; archive 19; apply the 8 adjustments.
- **S4**: 11-26's +40 fills after date-check.
- **S2**: fragment renderer; observation blocks; record_class mapping.
