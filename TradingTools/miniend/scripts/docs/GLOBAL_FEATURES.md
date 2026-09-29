# miniend Global Feature Layer

**Status:** Active measurement infrastructure  
**Scope:** Pre-US NQ research, `06:00–13:30 UTC`

## Authority

`E:/1TradingApp/TradingTools/data/replaydata.duckdb` remains the database authority. Raw market data stays in `bars_1min` and `bars_15sec`; derived measurements are versioned separately.

## Data flow

```text
bars_1min
  → market_features_30m
  → market_regime_baselines_30m
  → shared query helpers
  → regime diagnostics
  → event-specific analysis
```

## Primary scope: 30 minutes

The global default is 15 non-overlapping UTC windows from `06:00` to `13:30`. Each window contains 30 expected one-minute bars and carries a parent one-hour regime.

Primary windows are defined in `shared/volume.py` as `DEFAULT_WINDOWS_30M`. One-hour regimes are parent context, not the primary feature granularity.

## Materialized tables

### `market_features_30m`

Current version: `market_features_30m/1`.

One row per instrument, session date, and 30-minute UTC window. It stores neutral volume and price measurements, coverage, parent regime, and build metadata. It does not store event labels, predictions, or trade decisions.

Verified NQ build:

- 17 sessions
- 15 windows per session
- 255 rows
- 255 complete rows
- 255 unique keys

### `market_regime_baselines_30m`

Current version: `market_regime_baselines_30m/1`.

One row per same 30-minute UTC window. It stores complete-session count, sample dates, mean, median, minimum, maximum, and standard deviation. The table is descriptive; causal consumers must restrict source sessions to dates strictly before the evaluated session.

## Shared query behavior

`shared/query.py` supports any positive calendar-day period, including 1, 2, 7, 14, and 30 days. It returns only actual available sessions and never fabricates missing dates.

`query_prior_session_rows()` enforces `session_date < current_session_date` for non-leaking comparisons.

## Consumers

- Global volume/regime diagnostics use `market_features_30m` by default.
- Event analyzers may query only the 30-minute rows required for their declared UTC window.
- Event analyzers use raw `bars_1min` or `bars_15sec` when exact anchors, microstructure, or event-specific price structure require them.
- Existing scanner output is adapted separately through `miniend.result/1.0`; event labels and thresholds remain event-owned.

## Rebuild and rollback

Build features:

```bash
E:/1TradingApp/.venv/Scripts/python.exe TradingTools/miniend/scripts/tools/build_market_features.py
```

Build baselines:

```bash
E:/1TradingApp/.venv/Scripts/python.exe TradingTools/miniend/scripts/tools/build_market_feature_baselines.py
```

Each writer replaces only its own versioned derived rows in a transaction. Raw bar tables are not modified. Rollback removes the derived table/version or restores the pre-checkpoint database copy.
