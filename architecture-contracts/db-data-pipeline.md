---
kind: section-contract
section: db-data-pipeline
status: active-v1
last_audited: 2026-09-20
skill: E:/1TradingApp/.hermes/skills/db-data-pipeline/SKILL.md
architecture: E:/1TradingApp/ARCHITECTURE.md
development: E:/1TradingApp/DEVELOPMENT.md
---

# db-data-pipeline Contract

## Purpose

Own replay and historical market-data ingestion, Parquet staging, bar
construction, rollups, schema setup, and post-write verification. This section
turns source files into queryable market-data stores.

## Current Locations

- ETL code: `E:/1TradingApp/TradingTools/etl/`
- Replay store: `E:/1TradingApp/TradingTools/data/replaydata.duckdb`
- Historical store: `E:/1TradingApp/TradingTools/data/historicaldata.duckdb`
- Replay source folder: `E:/1TradingApp/NinjaTrader Data/NQ Replay data/`
- Audit helper: `E:/1TradingApp/TradingTools/etl/support_tools/audit_ninjatrader_replay.py`
- Canonical skill: `E:/1TradingApp/.hermes/skills/db-data-pipeline/SKILL.md`

There is no verified ETL-wide `TradingTools/etl/PLAN.md` or `STATUS.md` at this
time. Do not invent one; use the active task document or create a bounded one
when work starts.

## Data Map

| Stage | Authority | Notes |
|---|---|---|
| Raw replay CSV / historical TXT | Immutable source | Preserve originals |
| Parquet staging | Generated intermediate | Rebuildable from source |
| `replaydata.duckdb` | Canonical replay bars | Verify base tables and views separately |
| `historicaldata.duckdb` | Canonical historical bars | Bare historical tables are authoritative |
| `perf.db` | Trade performance, not market-data ETL | Owned by the performance boundary |

## Owns

- source validation and timestamp integrity checks;
- replay and historical ingestion paths;
- L1/L2 and multi-timeframe bar builders;
- DuckDB schema and NULL-safe replay views;
- post-import counts, ranges, and stale-window checks.

## Does Not Own

- trade-performance imports or `perf.db` schema;
- live coaching decisions;
- event-research algorithms;
- vision capture or chart interpretation;
- project-wide packaging and dependency policy.

## AI Procedure

1. Load `db-data-pipeline` for operational behavior.
2. Read this contract for ownership and data authority.
3. For a coding task, read `DEVELOPMENT.md`, then the exact ETL file named by
   the task; query a database only when the task concerns its schema or data.
4. Gate suspicious replay sources before the first DB write.
5. Verify source/target counts, timestamp ranges, table types, and stale rows.
6. Record the verified result in the active task `STATUS.md`.

## Relationships

- `miniend` consumes canonical market-data stores through query contracts.
- `daily-events` consumes bars for measurement and phase research.
- `raccoon-coach` consumes locked bar results for coaching, not raw ETL.
- `project-structure` routes architecture questions here; it does not own ETL.

## Future Catalog

Do not manually list every ETL script here. The future generated catalog should
describe verified entry points, data stores, dependencies, and tests. See
`E:/1TradingApp/architecture-contracts/CATALOG_POLICY.md`.

## Verification

A change is complete only when the relevant source-to-Parquet-to-DuckDB path is
exercised, counts and ranges agree, no stale buckets remain, and the result is
recorded. Use the project venv: `E:/1TradingApp/.venv/Scripts/python.exe`.
