# Task: consolidate all 30-minute market measurement into ONE shared tool

**Authority:** `TradingTools/miniend/scripts/shared_features/PLAN.md` — read it FIRST. Where this brief
and PLAN.md disagree, **PLAN.md wins**. Do not restate its figures; reference it by path.

## Goal (one line)

`shared/market_features.py` and `30min_map_prototype/` are one measurement with two views — merge them
into `shared_features/` as the single 30m measurer, extend the grid to cover all six sections (07:00→14:30),
move every artifact into DuckDB, and delete what is left.

## Read first (in this order)

1. `TradingTools/miniend/scripts/shared_features/PLAN.md` ← **the authority, all 10 work packages**
2. `TradingTools/miniend/scripts/07-09am_open/run_section.py` ← the orchestrator shape to copy (WP-4)
3. `TradingTools/miniend/scripts/shared/market_features.py` ← the measurer being absorbed (WP-1)
4. `TradingTools/miniend/scripts/30min_map_prototype/scan_grade_scale.py` ← the grading being lifted (WP-2)
5. `TradingTools/miniend/scripts/shared/measurements.py` ← the atom layer, UNCHANGED

## Scope of THIS dispatch

**WP-1, WP-2, WP-3 only.** These are the three packages with no unresolved dependencies:

- **WP-1** — grid + measurer + `market_features/2` version bump
- **WP-2** — `grading.py` / `nulls.py` / `transitions.py` + ported tests + saturation assertion
- **WP-3** — `coverage.py` as a gate, not prose

**Do NOT start WP-4…WP-9.** They depend on WP-1/2/3 landing and being reviewed by the coordinator first.
Deleting `shared/market_features.py` or `30min_map_prototype/` in this run is a **failure**, not initiative.

## Hard constraints (violating any of these fails the run)

1. **Never delete `shared/market_features.py`** — deletion is WP-8, after review.
2. **Never delete or modify `30min_map_prototype/`** — read-only source for WP-2.
3. **Never overwrite feature version `/1`** — `tools/build_market_feature_baselines.py` pins
   `SOURCE_FEATURE_VERSION = "market_features_30m/1"`. New version is `market_features/2`.
4. **Never change a grading rung value** or `N_TRIALS = 5000` (WP-2). If a rung looks wrong, report it.
5. **Do not run `build_all`** and do not write to `global_processed.duckdb` (WP-1). `build_features()`
   is pure — it returns rows; only `build_all()` writes.
6. **`shared/` is untouched.** All new code goes in `shared_features/`.
7. Every rate carries its denominator. Every zero denominator is a blank, never a `0`.

## Deliverables (exact paths)

```
TradingTools/miniend/scripts/shared_features/__init__.py
TradingTools/miniend/scripts/shared_features/features.py          (WP-1)
TradingTools/miniend/scripts/shared_features/grading.py           (WP-2)
TradingTools/miniend/scripts/shared_features/nulls.py             (WP-2)
TradingTools/miniend/scripts/shared_features/transitions.py       (WP-2)
TradingTools/miniend/scripts/shared_features/coverage.py          (WP-3)
TradingTools/miniend/scripts/shared_features/tests/test_grading.py (WP-2)
TradingTools/miniend/scripts/shared_features/WP1_NOTES.md         (WP-1: what you changed + the migration note)
TradingTools/miniend/scripts/shared_features/WP2_NOTES.md         (WP-2: provenance of every lifted function)
TradingTools/miniend/scripts/shared_features/WP3_NOTES.md         (WP-3: coverage contract)
```

## Acceptance (each must exit 0 — run all three and paste real output)

```bash
cd "E:/1TradingApp/TradingTools/miniend/scripts"

# WP-1
"E:/1TradingApp/.venv/Scripts/python.exe" -c "
import duckdb, sys; sys.path.insert(0,'E:/1TradingApp/TradingTools/miniend/scripts')
from shared_features import features as f
assert len(f.DEFAULT_WINDOWS_30M)==15, len(f.DEFAULT_WINDOWS_30M)
assert f.DEFAULT_WINDOWS_30M[-1]['start']=='14:00'
r=duckdb.connect(f.REPLAY_DB_PATH, read_only=True)
rows=f.build_features(r,'NQ',f.DEFAULT_WINDOWS_30M,'30m','market_features/2')
days={str(x['session_date']) for x in rows}
assert len(days)==17, len(days)
assert len(rows)==15*17, len(rows)
assert all(x['bar_count']==30 for x in rows), 'bar count drift'
assert {x['coverage_status'] for x in rows}=={'COMPLETE'}, 'coverage not complete'
print('WP-1 OK', len(rows), 'rows', len(days), 'days')"

# WP-2
"E:/1TradingApp/.venv/Scripts/python.exe" -m pytest "E:/1TradingApp/TradingTools/miniend/scripts/shared_features/tests" -q

# WP-3
"E:/1TradingApp/.venv/Scripts/python.exe" -m shared_features.coverage --check
```

## Measured facts (verified by SQL 2026-11-22 — do not re-derive, but do not contradict)

- Grid: **15 windows** at 30m, `06:00_06:30` … `14:00_14:30`. Every one holds **510 bars / 17 days**.
- Rows: `15 * 17 = 255`. Assert exactly this.
- The 17 usable sessions are all of `bars_1min` for NQ in 06:00–14:30. The 3 rollover days
  (2026-07-31, 2026-08-05, 2026-08-11) have no intraday session and are **not missing data**.
- `path_points` = **Σ(per-bar high − low)**. Never close-to-close — that is a different quantity.
- Only two external consumers exist: `09-10am_open/pipelines/volume_context.py` (reads the table)
  and `tools/volume_regime_diagnostics.py` (reads `shared/query_market_features_30m.py`). Neither is yours to edit.

## Report

End with the REVIEW block (DONE:/PARTIAL:/BLOCKED: + WORK/FILES/VERIFIED/UNCERTAIN/NEXT).
In `UNCERTAIN`, name anything you changed that you could not verify.