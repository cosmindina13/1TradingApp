---
name: db-data-pipeline
description: Route NinjaTrader replay and historical ETL into DuckDB.
version: 2.0.0
author: cosmin, Hermes Agent
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [db, etl, duckdb, replay, parquet, data-pipeline]
    related_skills: [data-quality-gate]
trigger_keywords:
  - data pipeline
  - ETL
  - parquet
  - DuckDB
  - replay data
  - historical data
  - CSV import
  - build bars
  - rollup
  - L1
  - L2
  - validate replay
# nav metadata (navigation engagement — keep)
section: db-data-pipeline
contract: .hermes/skills/db-data-pipeline/SKILL.md
focus_roots:
  - TradingTools/etl
seed_hints:
  - TradingTools/etl/run_replay_pipeline.py
  - TradingTools/etl/support_tools/audit_ninjatrader_replay.py
seed_protocol: architecture/contracts/SEED_PROTOCOL.md
provenance_source: "project-store: E:/1TradingApp/.hermes/skills"
provenance_version: "2.0"
provenance_verified_utc: "2026-12-09"
---

# db-data-pipeline

# DB Data Pipeline

Use this skill for replay CSV or historical tick ETL, Parquet staging, DuckDB
writes, bar construction, rollups, and post-import verification. Load
`data-quality-gate` first for completeness, gaps, decimation, or corruption
questions.

## Navigation

- This section's entry points: `TradingTools/etl/run_replay_pipeline.py` (replay
  ETL), `TradingTools/etl/support_tools/audit_ninjatrader_replay.py` (audit).
- For any path or data-source route, use the `project-structure` skill and
  `architecture/tools/nav.py`. Authority: `architecture/ARCHITECTURE.md`; the embedded
  **Contract** below is this section's authority. Load `references/operational.md`
  only for the full pipeline, issue catalog, and script reviews.

## Contract

### Purpose and ownership

- Owns source validation, replay and historical ingestion, Parquet staging,
  L1/L2 and multi-timeframe bar builders, DuckDB schemas and views, and
  post-write verification.
- Does not own trade-performance imports, `perf.db`, live coaching, event
  algorithms, vision, or project-wide packaging.
- Current code: `TradingTools/etl/`.
- Current sources and stores: `NinjaTrader Data/NQ Replay data/`,
  `TradingTools/data/replaydata.duckdb`, and
  `TradingTools/data/historicaldata.duckdb`.

### Data authority

| Stage | Authority | Rule |
|---|---|---|
| Raw replay CSV / historical TXT | Immutable source | Preserve originals. |
| Parquet staging | Generated intermediate | Rebuildable from source. |
| Replay DuckDB | `TradingTools/data/replaydata.duckdb` | Verify base tables and NULL-safe views separately. |
| Historical DuckDB | `TradingTools/data/historicaldata.duckdb` | Bare historical tables are authoritative. |
| Performance | `TradingTools/data/perf.db` | Not market-data ETL authority. |

### Entry points

- Replay pipeline: `TradingTools/etl/run_replay_pipeline.py`
- Replay audit: `TradingTools/etl/support_tools/audit_ninjatrader_replay.py`
- Historical and rollup scripts live under `TradingTools/etl/`.
- Audit support documentation: `TradingTools/etl/support_tools/README.md`.


## Detailed Reference

`references/operational.md` retains the complete pipeline sequence, hard rules,
known issues, audit procedure, and script-map references. Load it only when the
task needs those details.

## When To Use

- Importing or regenerating replay CSV data.
- Importing historical NinjaTrader tick `.txt` data.
- Building or repairing `bars_1sec`, L2 snapshots, or rollup tables.
- Investigating missing dates, timestamp shifts, orphan tables, or stale DB rows.
- Auditing an already-imported DuckDB against source files.

Do not use this skill for raw-file quality decisions alone. Load `data-quality-gate` first when checking completeness, gaps, decimation, or corruption.

## Canonical Locations

- Project venv: `E:/1TradingApp/.venv/Scripts/python.exe`
- Replay DB: `E:/1TradingApp/TradingTools/data/replaydata.duckdb`
- Historical DB: `E:/1TradingApp/TradingTools/data/historicaldata.duckdb`
- Replay CSV source: `E:/1TradingApp/NinjaTrader Data/NQ Replay data/`
- ETL code: `E:/1TradingApp/TradingTools/etl/`
- ETL task state: `E:/1TradingApp/TradingTools/etl/PLAN.md` and `E:/1TradingApp/TradingTools/etl/STATUS.md` only when those task files exist
- Replay audit support tool: `E:/1TradingApp/TradingTools/etl/support_tools/audit_ninjatrader_replay.py`
- Trade-tape tables (added 2026-11-30): `replaydata.duckdb` → `trades_raw` (side 2 = real
  prints) and `cumvol_raw` (side 5 = **sequence index, NOT volume** — historical name, never
  sum it). Parquet: `data/raw/replay/l1_trades/`, `data/raw/replay/l1_cumvol/`. Built by
  `TradingTools/etl/build_trades.py` (idempotent — deletes the date before inserting).
- Issue catalog: `E:/1TradingApp/.hermes/skills/db-data-pipeline/references/known-issues.md`
- Source-folder pointer: `E:/1TradingApp/NinjaTrader Data/NQ Replay data/KNOWN_ISSUES.md`
- Detailed script reviews: `E:/1TradingApp/.hermes/skills/db-data-pipeline/references/etl-script-reviews.md`
- Canonical script catalog: `E:/1TradingApp/.hermes/skills/db-data-pipeline/references/etl-script-map.md` (description of script functionality)


## Procedure

1. **Read the current task state and script map.** Read the `E:/1TradingApp/TradingTools/etl/etl-script-map.md` to select the relevant script and its detailed review. Inspect only the named source, scripts, and DB.
2. **Gate the raw file.** For replay CSVs, run `E:/1TradingApp/TradingTools/etl/support_tools/audit_ninjatrader_replay.py` before the first DB write when source quality or timestamp integrity is in question. Use `data-quality-gate` for the general completeness, gaps, decimation, and corruption rules. A successful pipeline exit is not a completeness check.
3. **Establish source truth.** Compare the raw CSV with its Parquet outputs using integer timestamps and independent L1/L2 counts. Do not assume a DB timestamp shift proves the CSV changed.
4. **Choose the pipeline.**
   - Replay: `csv_to_parquet.py` → `build_l1_1sec.py` → `build_l2_1sec.py` → `build_trades.py` → `rollup_l1_mtf.py` → `add_null_safe_views.py` → optional `create_trade_view.py`.
   - Historical: `historical_txt_to_parquet.py` → `build_historical_1sec.py` → `rollup_l1_mtf.py`.
   - Use `--skip-csv` or `--skip-txt` only when the corresponding Parquet already exists.
5. **Write one DB at a time.** Run one date/writer sequentially. Do not run concurrent writers against the same DuckDB.
6. **Verify after every write.** Check table existence/type, row counts, date coverage, source/target min/max timestamps, and L1/L2 agreement. For replay, verify both base `*_raw` tables and the NULL-safe bare-name views.
7. **Check stale windows.** A rebuild must remove wrong buckets outside the source range, including pre-05:00 ghost buckets. Verify zero stale rows after the rebuild.

## Hard Rules

- Use the project venv, not bare `python`.
- Use UTC-only date/session language. Do not introduce ET, BST, or local-time assumptions.
- Do not use timezone-sensitive `to_timestamp()` for epoch-nanosecond bucketing. Use `config.bucket_1sec_expr()` or `config.rollup_bucket_expr()`.
- Replay storage is `*_raw` base tables; bare replay names are NULL-safe views. Historical bars are bare base tables; do not apply the replay view-layer assumption there.
- Keep source and target verification separate. Never repair a DB by guessing from a shifted display timestamp.
- Preserve source files. Regenerate only the requested Parquet/DB stages and record what changed.
- Treat unusual volume, partial coverage, and gaps as quality decisions, not automatic proof of filesystem corruption.

## Active Caveats

- **v2 population (sample-first).** Never bulk-copy `TradingTools/` into `TradingTools v2/`.
  Copy one small real slice per group into `TradingTools v2/data/raw/` (e.g. `TradingWorkflow/`
  95 files, `sessions-11_26/` 23 files) and prove each script group against it. Bulk import only
  after the whole pipeline passes. Always `cp -a` — never `mv`, never `rm`; verify the source file
  count is unchanged after every run (a cut looks identical to a copy until it isn't).
- **Use `py`, not `python`.** Bare `python` in this shell has no `duckdb`; `parse_grid_csv` silently
  degrades ("Bar data enrichment skipped") while still exiting 0. `py` (C:\Python314) has duckdb.
  0-exit + skipped enrichment looks like success and is not.
- **Pass ABSOLUTE paths for CSV inputs.** `csv_to_index_md.py` joins a relative `csv_file` onto
  `CSV_DIR` (the v1 corpus), so a v2-relative sample path produces a dead concatenated path.
  `--index <abs>` overrides the merge target; both flags now exist in the argparse block.
- `TRADING_SESSIONS` in `_paths.py` deliberately points at the v1 tree read-only until the corpus is
  migrated — a v2 path appearing in output is not automatically a bug.
- The current rollup uses a calendar-day filter and excludes the overnight UTC tail from `bars_5sec_raw`, `bars_15sec_raw`, and `bars_1min_raw`. See the canonical issue reference before changing it.
- `config.py` still contains legacy `SESSION_TZ = "America/New_York"`; verify whether any active path consumes it before changing it.
