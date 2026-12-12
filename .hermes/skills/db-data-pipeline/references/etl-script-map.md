# ETL Script Map

This is the canonical compact index for the ETL scripts under `E:/1TradingApp/TradingTools/etl/`.

- **In scope:** 18 Python scripts.
- **Excluded by request:** the entire `trades_report/` subsystem (10 scripts).
- **Detailed reviews:** `E:/1TradingApp/TradingTools/etl/references/etl-script-reviews.md`.
- **Architecture/schema reference:** `E:/1TradingApp/architecture/ARCHITECTURE.md` and the embedded `## Contract` in `.hermes/skills/db-data-pipeline/SKILL.md`.
- **ETL workflow/reference:** `E:/1TradingApp/.hermes/skills/db-data-pipeline/SKILL.md`.
- **Production code changed during this review:** none.

## Pipeline shape

```text
Replay CSV
  -> csv_to_parquet.py
  -> build_l1_1sec.py  -> rollup_l1_mtf.py
  -> build_l2_1sec.py  -> add_null_safe_views.py
  -> build_trades.py   (side 2/5 Parquet -> trades_raw, cumvol_raw)
  -> create_trade_view.py (optional trade integration)

Historical tick TXT
  -> historical_txt_to_parquet.py
  -> build_historical_1sec.py
  -> rollup_l1_mtf.py

Shared support
  -> config.py
  -> setup_schema.py
  -> support_tools/audit_ninjatrader_replay.py
```

## Script index

| Script | Short description and connections | Status | Detailed review |
|---|---|---|---|
| `config.py` | Central paths, compression defaults, timeframe sizes, unified bar schema, and UTC bucket helpers. Used by schema setup, builders, rollup, views, and both orchestrators. | **Needs update** — legacy timezone/path/database assumptions and split DDL ownership. | `references/etl-script-reviews.md#batch-1--foundation-and-replay-staging` |
| `setup_schema.py` | Creates replay and historical DuckDB schemas, including bar, L2, profile, and metadata tables. Consumed before database writes. | **Needs update** — replay DDL duplicates `config.py`; replay/historical table contracts need reconciliation. | `references/etl-script-reviews.md#batch-1--foundation-and-replay-staging` |
| `csv_to_parquet.py` | Converts NinjaTrader replay CSV into L1 and L2 Parquet staging files, including mixed L1/L2 exports. Feeds both replay builders. | **Needs update** — silent malformed-row suppression and missing L1-only summary; add an audit preflight. | `references/etl-script-reviews.md#batch-1--foundation-and-replay-staging` |
| `build_l1_1sec.py` | Aggregates replay L1 Parquet into 1-second OHLCV, VWAP, delta, trade statistics, and CVD bars. Feeds the shared rollup. | **Needs update** — writes `bars_1sec_raw` while schema/view contracts use `bars_1sec`. | `references/etl-script-reviews.md#batch-2--1-second-builders` |
| `build_l2_1sec.py` | Builds 1-second L2 snapshots with top-of-book, spread, depth, OFI, and large-level features. Optional branch for mixed L1/L2 replay data. | **Needs update** — own DDL and `*_raw` naming need alignment with `setup_schema.py` and the view layer. | `references/etl-script-reviews.md#batch-2--1-second-builders` |
| `build_historical_1sec.py` | Aggregates historical Last-tick Parquet into 1-second OHLCV/VWAP bars with replay extension fields set to NULL. Feeds the shared rollup. | **Needs update / verify** — structurally current, but UTC and source timestamp semantics should be explicit. | `references/etl-script-reviews.md#batch-2--1-second-builders` |
| `historical_txt_to_parquet.py` | Converts historical bid/ask/last tick `.txt` files to separate Parquet staging files. Feeds the historical 1-second builder. | **Needs update** — hardcoded source directory, first-file-only selection, and permissive CSV error handling. | `references/etl-script-reviews.md#batch-3--historical-staging-shared-rollup-and-replay-views` |
| `rollup_l1_mtf.py` | Shared multi-timeframe rollup from 1-second bars to 5-second, 15-second, and 1-minute bars in either replay or historical DuckDB. | **Needs update** — source/table-name mismatch, calendar-day overnight exclusion, and weak verification. | `references/etl-script-reviews.md#batch-3--historical-staging-shared-rollup-and-replay-views` |
| `add_null_safe_views.py` | Migrates replay bar/L2 base tables to `*_raw` and creates NULL-safe bare-name views for query compatibility. | **Needs update** — current builders already write raw tables; migration is not in the orchestrator and lacks transactional rollback. | `references/etl-script-reviews.md#batch-3--historical-staging-shared-rollup-and-replay-views` |
| `run_replay_pipeline.py` | Canonical replay orchestrator: CSV → Parquet → L1/L2 builders → rollup → optional trade view. | **Needs update** — missing schema/view gate, audit gate, L1-only handling, and source/target verification. | `references/etl-script-reviews.md#batch-4--orchestrators-and-trade-integration` |
| `run_historical_pipeline.py` | Canonical historical orchestrator: tick TXT → Parquet → 1-second bars → rollup. | **Needs update** — missing schema setup, explicit UTC contract, and source/target verification. | `references/etl-script-reviews.md#batch-4--orchestrators-and-trade-integration` |
| `create_trade_view.py` | Imports NinjaTrader Grid trades into `perf.db.trades` and creates a replay-DuckDB microstructure view joined to 1-second bars. | **Needs update** — latest-file selection, destructive rebuild, exact-second join assumption, and no date/instrument validation. | `references/etl-script-reviews.md#batch-4--orchestrators-and-trade-integration` |
| `_diag_cols.py` | One-off diagnostic for fixed replay CSVs and DuckDB-inferred columns. No production output. | **Deprecated** — fixed paths/dates and superseded by reusable validation. | `references/etl-script-reviews.md#batch-6--diagnostics-repair-and-support-tool` |
| `_check_db.py` | One-off read-only count of replay `bars_1sec_raw` rows by date. | **Recommend joining together** — narrow overlap with `_verify_db.py`; consolidate into a parameterized verifier. | `references/etl-script-reviews.md#batch-6--diagnostics-repair-and-support-tool` |
| `_verify_db.py` | Read-only report of replay bar ranges, rollup counts, L2 counts, and missing dates. | **Recommend joining together** — useful checks, but needs CLI parameters, UTC/date contracts, and source-to-target checks. | `references/etl-script-reviews.md#batch-6--diagnostics-repair-and-support-tool` |
| `_fix_rollup.py` | Historical patch script that added a next-day upper bound to rollup delete clauses. | **Deprecated** — the change is already present in `rollup_l1_mtf.py`; do not run it again. | `references/etl-script-reviews.md#batch-6--diagnostics-repair-and-support-tool` |
| `support_tools/audit_ninjatrader_replay.py` | Streaming replay CSV preflight: L1/L2 counts, timestamp range/open offset, gaps, ordering, duplicates, malformed rows, and readiness status. | **Up to date** — keep as an explicit on-demand gate before `csv_to_parquet.py`; it does not modify data. | `references/etl-script-reviews.md#batch-6--diagnostics-repair-and-support-tool` |

## Relationship and maintenance findings

1. **Replay contract mismatch:** `build_l1_1sec.py`, `build_l2_1sec.py`, and `rollup_l1_mtf.py` use different assumptions about `*_raw` versus bare table names. `add_null_safe_views.py` expects to perform the migration, while `setup_schema.py` currently creates bare replay tables. Resolve this before the next production import.
2. **Orchestrators are too thin:** both runners stop on subprocess failure but do not verify source counts, timestamp ranges, schema contracts, or stale rows. Add a shared verification helper rather than duplicating checks.
3. **Historical and replay staging duplicate behavior:** both converters use permissive CSV parsing and separate path/error conventions. Share validation and Parquet-writing utilities while preserving their source-specific CLIs.
4. **Diagnostics should be consolidated:** `_check_db.py` and `_verify_db.py` should become one reusable verifier; `_diag_cols.py` and `_fix_rollup.py` should remain documentation-only historical examples or be removed from the active ETL directory.
5. **Trade integration is optional:** `create_trade_view.py` should run only after replay data is verified and should be parameterized by the intended date/instrument or supplied Grid file.

## Review batches

| Batch | Scripts |
|---|---|
| 1 | `config.py`, `setup_schema.py`, `csv_to_parquet.py` |
| 2 | `build_l1_1sec.py`, `build_l2_1sec.py`, `build_historical_1sec.py` |
| 3 | `historical_txt_to_parquet.py`, `rollup_l1_mtf.py`, `add_null_safe_views.py` |
| 4 | `run_replay_pipeline.py`, `run_historical_pipeline.py`, `create_trade_view.py` |
| 5 | `_diag_cols.py`, `_check_db.py`, `_verify_db.py` |
| 6 | `_fix_rollup.py`, `support_tools/audit_ninjatrader_replay.py` |

The detailed review file is the source for implementation-level notes. This map is intentionally short so it can be used as the first lookup before opening a script.
