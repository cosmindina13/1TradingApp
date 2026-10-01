# ETL Script Reviews

These notes are deliberately short. They record purpose, connections, and maintenance status; open the referenced script for implementation details.

## Batch 1 — Foundation and replay staging

### `config.py`
- **Does:** Central source for project/data paths, compression defaults, timeframe sizes, unified bar schema, and UTC-safe bucket expressions.
- **Connects to:** Every schema, builder, rollup, verifier, and orchestrator that needs paths or schema helpers.
- **Status:** **Needs update.** `SESSION_TZ`, the hardcoded historical source directory, and legacy `market_data.db` are stale-looking; DDL types are split between this module and `setup_schema.py`.
- **Relationship note:** Make this the single schema/path contract before further consolidation.

### `setup_schema.py`
- **Does:** Creates replay and historical DuckDB databases and their bar/L2/profile/metadata tables.
- **Connects to:** `config.py`; consumed by both replay and historical pipelines before builders write.
- **Status:** **Needs update / duplicate risk.** Replay DDL is duplicated here instead of using `config.py`; historical DDL is generated from `config.py`; historical DDL is generated here instead of using `config.py`; historical DDL uses `config.py`.
- **Relationship note:** Centralize DDL or generate both database schemas from one contract; preserve the replay-only L2/profile tables.

### `csv_to_parquet.py`
- **Does:** Converts NinjaTrader replay CSV into separate L1 and L2 Parquet files; supports 6-column L1-only and 9-column mixed exports.
- **Connects to:** Source CSV → `data/raw/replay/l1/*.parquet` and `l2/*.parquet`; inputs for `build_l1_1sec.py` and `build_l2_1sec.py`.
- **Status:** **Needs update.** `ignore_errors=true` can silently discard bad rows; L1-only mode skips the final file-size summary because of indentation; it should call or be paired with the replay audit before import.

## Batch 2 — 1-second builders

### `build_l1_1sec.py`
- **Does:** Aggregates replay L1 Parquet into 1-second OHLCV bars plus VWAP, delta, trade statistics, and CVD.
- **Connects to:** Reads `csv_to_parquet.py` output; writes replay `bars_1sec_raw`; feeds `rollup_l1_mtf.py`.
- **Status:** **Needs update.** It writes `bars_1sec_raw`, but `setup_schema.py` currently creates `bars_1sec`; confirm/align the raw-table contract before normal use.
- **Relationship note:** L2 book columns remain NULL for L1-only input; the view layer should expose the intended bare-name surface.

### `build_l2_1sec.py`
- **Does:** Builds 1-second L2 snapshots with top-of-book, spread, depth, OFI, and large-level features from replay L2 Parquet.
- **Connects to:** Reads `csv_to_parquet.py` output; writes replay `l2_snapshots_1sec_raw`; complements `build_l1_1sec.py`.
- **Status:** **Needs update.** It has its own DDL and writes `*_raw`, while `setup_schema.py` creates a different bare table name; L1-only dates skip this stage intentionally.
- **Relationship note:** Keep as a separate optional branch, but centralize its schema and make the L1-only path explicit in verification.

### `build_historical_1sec.py`
- **Does:** Aggregates historical Last-tick Parquet into 1-second OHLCV/VWAP bars with replay extensions set to NULL.
- **Connects to:** Reads `historical_txt_to_parquet.py` output; writes historical `bars_1sec`; feeds `rollup_l1_mtf.py`.
- **Status:** **Needs update / verify.** It is structurally current and uses the unified schema, but it does not explicitly set UTC and relies on the historical converter’s timestamp semantics.
- **Relationship note:** This is the historical counterpart to `build_l1_1sec.py`; shared aggregation/bucket logic is a future consolidation candidate, not an immediate merge.

## Batch 3 — Historical staging, shared rollup, and replay views

### `historical_txt_to_parquet.py`
- **Does:** Converts NinjaTrader historical tick `.txt` files into separate bid, ask, and last Parquet files, parsing the 23-character timestamp and ignoring pre-aggregated bar files.
- **Connects to:** Historical `.txt` source → `data/raw/historical/tick/{bid,ask,last}/{date}.parquet` → `build_historical_1sec.py`.
- **Status:** **Needs update.** The default source directory is hardcoded, only the first matching file per side is used, and `ignore_errors=true`/`strict_mode=false` can silently discard malformed rows. It also does not set UTC explicitly or report source row counts before conversion.
- **Relationship note:** Keep this as the historical staging entry point, but share validation and Parquet-writing helpers with `csv_to_parquet.py` rather than duplicating error-handling behavior.

### `rollup_l1_mtf.py`
- **Does:** Builds idempotent 5-second, 15-second, and 1-minute bars from `bars_1sec`, aggregating OHLCV, VWAP, delta, CVD, and replay extension fields.
- **Connects to:** `bars_1sec` in either DuckDB → `bars_5sec_raw`, `bars_15sec_raw`, and `bars_1min_raw`; called by both pipeline orchestrators.
- **Status:** **Needs update.** It assumes a bare `bars_1sec` source while replay builders write `bars_1sec_raw`; it writes raw rollup tables but its verification reads bare `bars_1min`; the calendar-day filter excludes the overnight UTC tail; and the `source` argument is mostly informational.
- **Relationship note:** This is the main shared aggregation stage. Consolidate bucket/schema helpers with the 1-second builders, but retain one rollup CLI for both databases.

### `add_null_safe_views.py`
- **Does:** Migrates replay bar and L2 base tables to `*_raw` tables and creates NULL-safe bare-name views for query compatibility.
- **Connects to:** Replay schema/builders → raw storage plus query-facing `bars_*` and `l2_snapshots_1sec` views.
- **Status:** **Needs update / contract mismatch.** It expects bare tables to exist and no raw counterpart; current builders write raw tables directly. It is not called by `run_replay_pipeline.py`, uses hardcoded database paths, and has no transaction/partial-migration rollback.
- **Relationship note:** This is the highest-priority contract to resolve: choose raw-first schema creation plus views, or make this migration an explicit pre-rollup step.

## Batch 4 — Orchestrators and trade integration

### `run_replay_pipeline.py`
- **Does:** Runs replay CSV → Parquet → L1/L2 1-second builders → multi-timeframe rollup → optional trade integration view through subprocesses.
- **Connects to:** `csv_to_parquet.py`, `build_l1_1sec.py`, `build_l2_1sec.py`, `rollup_l1_mtf.py`, and `create_trade_view.py`; uses `config.py` for paths.
- **Status:** **Needs update.** It does not call `setup_schema.py` or `add_null_safe_views.py`, runs the L2 stage even for L1-only input, has no replay audit gate or source/target verification, and imports the latest Grid CSV rather than a date-specific file. A failed step can leave partial Parquet/DB outputs.
- **Relationship note:** Keep this as the canonical replay entry point, but make it call the agreed schema/view contract and share common runner/error-handling code with the historical orchestrator.

### `run_historical_pipeline.py`
- **Does:** Runs historical tick `.txt` → Parquet → historical 1-second bars → multi-timeframe rollup.
- **Connects to:** `historical_txt_to_parquet.py`, `build_historical_1sec.py`, and `rollup_l1_mtf.py`; uses `config.py` for paths.
- **Status:** **Needs update.** It does not call `setup_schema.py`, has no source/target count/range verification, does not explicitly set UTC, and only skips the converter when requested. It is structurally useful but less safe than its orchestration role requires.
- **Relationship note:** Reuse a common subprocess/verification helper with `run_replay_pipeline.py`; keep separate source-specific entry points.

### `create_trade_view.py`
- **Does:** Imports NinjaTrader Grid trades into `perf.db.trades`, then creates `my_trades_with_microstructure` in the replay DuckDB by joining trades to `bars_1sec` and calculating slippage/profit fields.
- **Connects to:** Grid CSV → `data/perf.db` → `replaydata.duckdb`; depends on the replay bar surface and `config.py`.
- **Status:** **Needs update.** Automatic Grid selection is latest-file rather than date-specific, it drops/rebuilds the entire trades table, does not validate timestamps or source rows, and assumes an exact-second bare `bars_1sec` join. It belongs after replay data is verified and should be parameterized by date/instrument or separated from the core bar pipeline.
- **Relationship note:** Treat as an optional post-pipeline integration stage, not as part of bar completeness.

## Batch 6 — Diagnostics, repair, and support tool

### `_diag_cols.py`
- **Does:** Hardcoded diagnostic that prints the first CSV rows and DuckDB-inferred columns for two fixed replay dates.
- **Connects to:** Replay CSV inspection only; no pipeline outputs.
- **Status:** **Deprecated.** It is a one-off investigation artifact with fixed paths/dates and should not be used as an ETL component.

### `_check_db.py`
- **Does:** Hardcoded read-only count of `bars_1sec_raw` rows grouped by date in the replay database.
- **Connects to:** Replay DB verification only.
- **Status:** **Deprecated / recommend joining together.** Its narrow check overlaps `_verify_db.py`; fold it into a parameterized verifier instead of maintaining another standalone script.

### `_verify_db.py`
- **Does:** Hardcoded read-only report of replay bar dates, ranges, rollup counts, L2 counts, and missing calendar dates.
- **Connects to:** Replay DB post-import verification; overlaps the intended verification stage of both orchestrators.
- **Status:** **Deprecated / recommend joining together.** Useful logic, but it needs CLI parameters, explicit UTC/date contracts, and source-to-target checks before it can be a production verifier.

### `_fix_rollup.py`
- **Does:** Historical patch script that added a next-day upper bound to rollup delete clauses.
- **Connects to:** `rollup_l1_mtf.py` only as a historical repair.
- **Status:** **Deprecated.** The change is already present in the current rollup script; do not run this patch again.

### `support_tools/audit_ninjatrader_replay.py`
- **Does:** Streams replay CSV files and reports L1/L2 counts, timestamp range/open offset, gaps, ordering, duplicates, malformed rows, and a readiness status without modifying source data.
- **Connects to:** Intended preflight before `csv_to_parquet.py`; independent of DuckDB and Parquet writes.
- **Status:** **Up to date.** It is a useful support tool with a clear CLI and strict-mode behavior; optional cleanup includes removing the unused `calendar` import and documenting the intentional `L1_ONLY` classification.
- **Relationship note:** Keep it on-demand and separate from the normal orchestrator; invoke it explicitly when source quality or timestamp integrity matters.
