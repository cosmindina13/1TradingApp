# miniend Global Feature Layer

**Status:** Active measurement infrastructure  
**Scope:** Pre-US NQ research, `06:00–13:30 UTC`, taken literally (no ET conversion)

## Authority

`E:/1TradingApp/TradingTools/data/replaydata.duckdb` owns **raw bars** (`bars_1min`, `bars_15sec`) and is read-only: the feature builder opens it `read_only=True`.

`E:/1TradingApp/TradingTools/data/global_processed.duckdb` owns **derived/processed** output and is written only through `core/store.py` (`store.connect`, `store.init_db`, `store.write_row`). No tool writes it any other way.

## Data flow

```text
bars_1min (replaydata, read-only)
  → shared_features/features.py          one measurer, intervals 30m + 1h
  → global_processed.market_features     written via core/store.py
  → VIEW market_features_30m             the 30m slice, legacy column shape
  → market_regime_baselines_30m          SQL in tools/build_market_feature_baselines.py
  → shared/query_market_features_30m.py  the only feature reader
  → regime diagnostics / section readers
```

## Canonical window definitions

`shared_features/features.py` owns both constants:

- `DEFAULT_WINDOWS_30M` — 15 non-overlapping UTC windows from `06:00` to `13:30`, each with 30 expected one-minute bars and a `parent_regime`.
- `DEFAULT_REGIMES` — the 8 one-hour parent regimes those windows roll up into.

The 1h layer is **derived**, not a second hardcoded list: `derive_1h_windows()` collapses consecutive 30m children by `parent_regime` into 8 windows, and `WINDOWS_BY_INTERVAL` maps `"30m"` to the 15 windows and `"1h"` to those 8. Both intervals therefore run through the same measurer.

## Materialized feature rows

### `market_features`

Primary key `(instrument, session_date, interval, window_start_utc)`. One table holds the 30m and the 1h rows. Feature versions: `market_features_30m/1` and `market_features_1h/1`.

Each row stores coverage (`bar_count`, `expected_bars`, `missing_bars`, `duplicate_bars`, `coverage_status`), volume (`volume_total`, `volume_average`), the parent regime, build metadata, and the price measurements from `shared/measurements.segment_metrics`:

- `net_points` — baseline is the first bar OPEN and the last bar CLOSE, identical for both intervals
- `range_points` — highest high minus lowest low
- `path_points` — sum of per-bar high minus low
- `efficiency` — `|net| / range`
- `direction` — `UP` / `DOWN` / `FLAT` from the sign of `net_points`
- `strength` — `FLAT` / `LOW` / `MEDIUM` / `STRONG` from `TrendConfig` (`flat_pts=5`, `low_pts=20`, `strong_pts=50`, scaled by `scale_pts`)
- `bands` — JSON of the three strength cut points actually applied

Provenance on every row: `source_tool`, `tool_version`, `config_hash`, `derived_at_utc`.

Verified NQ build shape: 17 sessions, 255 rows for 30m (17 × 15 windows) and 136 rows for 1h (17 × 8 derived windows), 255 unique 30m keys, all complete.

### `market_features_30m` (VIEW)

`CREATE OR REPLACE VIEW market_features_30m` selects the 19 legacy columns from `market_features WHERE interval = '30m'`. It stores nothing; it exists so pre-merge readers keep working unchanged.

### `market_regime_baselines_30m`

Current version: `market_regime_baselines_30m/1`. One row per same 30-minute UTC window, built by the SQL in `tools/build_market_feature_baselines.py`: `COUNT(*)`, `MIN(session_date)`, `MAX(session_date)` for the sample plus `AVG` / `MEDIAN` / `MIN` / `MAX` / `STDDEV_POP` over `volume_average`, restricted to `coverage_status = 'COMPLETE'` rows with a non-null `volume_average`. **That SQL is the live baseline path**, not a description of one.

A session never enters its own baseline (causal clamp): causal consumers restrict the sample to dates strictly before the evaluated session, and `query_prior_session_rows()` enforces `session_date < current_session_date`.

## Shared query behavior

`shared/query_market_features_30m.py` reads exactly one feature table per call and defaults to `interval="30m"`. It returns only actual available rows and never fabricates missing dates. It is **not** a general bar loader — a shared `bars_1min` reader was considered and rejected 2026-11-17 (measured).

## Consumers

- Global volume/regime diagnostics read the `market_features_30m` view.
- Event analyzers may query only the feature rows inside their declared UTC window.
- Event analyzers use raw `bars_1min` or `bars_15sec` when exact anchors, microstructure, or event-specific price structure require them.
- Existing scanner output is adapted separately through `miniend.result/1.0`; event labels and thresholds remain event-owned.

## Retired

`shared/volume.py` was **retired 2026-11-18** and now lives at `shared/.retired/20261118_volume/volume.py`. Its three functions (`session_regime_metrics`, `build_prior_session_baselines`, `score_session_against_prior_baseline`) had zero production callers. `DEFAULT_WINDOWS_30M` and `DEFAULT_REGIMES` are canonical in `shared_features/features.py`.

## Rebuild and rollback

Rebuild both feature intervals (writes `global_processed.duckdb`):

```bash
E:/1TradingApp/.venv/Scripts/python.exe -m shared_features.features
```

`shared_features.features.build_all(conn)` is the same path from Python. (`tools/build_market_features.py` was a shim and was deleted 2026-11-22 with the merge.) Rebuild baselines from the view:

```bash
E:/1TradingApp/.venv/Scripts/python.exe TradingTools/miniend/scripts/tools/build_market_feature_baselines.py
```

`--check` verifies stored baselines against a fresh computation and writes nothing. Each writer deletes and reinserts only its own versioned derived rows in a transaction. Raw bar tables are not modified. Rollback removes the derived rows for that version (or drops the view/baseline table) or restores the pre-checkpoint database copy.
