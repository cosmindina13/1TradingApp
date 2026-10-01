# PLAN — TradingTools v2 Data Pipeline

**Date:** 2026-09-18 (UTC)
**Revision:** 1.0 — compatibility-first operational control layer
**Target:** `E:/1TradingApp/TradingTools v2/`
**Current system:** `E:/1TradingApp/TradingTools/`
**Approval state:** first proposal ready for user evaluation; no pipeline code or database changes yet.

## Goal

Create a compatibility-first v2 control layer around the existing data pipeline. v2 must make ingestion, validation, reruns, and failure diagnosis clearer without changing `replaydata.duckdb`, `historicaldata.duckdb`, `perf.db`, or any existing trading-data tables.

## Non-negotiable constraint

The following are immutable for this proposal:

- Database filenames and locations.
- Existing table names.
- Existing column names, types, and ordering.
- Existing primary keys and relationships.
- Existing replay and historical naming conventions.
- Existing views.
- Existing empty tables.
- Existing consumer queries and applications.

v2 may add sidecar manifests, logs, tests, and orchestration code. It may not add metadata tables to the three databases or redesign the stored trading data.

---

# 1. Current system map

The current system has three data lanes coordinated by `run_daily.py`.

```text
                         TradingTools/run_daily.py
                                   |
          -----------------------------------------------------
          |                         |                         |
 Replay market data          Historical market data       Performance data
          |                         |                         |
 replaydata.duckdb          historicaldata.duckdb             perf.db
```

## 1.1 Replay market-data lane

### Current entry point

`E:/1TradingApp/TradingTools/etl/run_replay_pipeline.py`

### Current stages

```text
NinjaTrader replay CSV
        |
        v
etl/csv_to_parquet.py
        |
        v
etl/build_l1_1sec.py
        |
        +-----------------------------+
        |                             |
        v                             v
etl/build_l2_1sec.py          etl/rollup_l1_mtf.py
        |                             |
        v                             v
replaydata.duckdb          replaydata.duckdb
        |
        v
etl/add_null_safe_views.py
etl/create_trade_view.py
        |
        v
validation, comparison, reports, miniend
```

### Current scripts

| Script | Current responsibility |
|---|---|
| `etl/config.py` | Path constants, instruments, bar schema, database paths |
| `etl/setup_schema.py` | Creates or verifies DuckDB structures |
| `etl/csv_to_parquet.py` | Converts replay CSV into Parquet |
| `etl/build_l1_1sec.py` | Builds one-second L1 bars |
| `etl/build_l2_1sec.py` | Builds one-second L2 snapshots |
| `etl/rollup_l1_mtf.py` | Builds 5-second, 15-second, and 1-minute bars |
| `etl/add_null_safe_views.py` | Maintains compatibility views |
| `etl/create_trade_view.py` | Creates the trade/microstructure view |
| `validate_replay.py` | Checks replay coverage and consistency |
| `compare_historical_replay.py` | Compares replay and historical stores |
| `spike_analyzer.py` | Reads replay data for analysis |

### Current replay database contract

Physical base tables observed in `replaydata.duckdb`:

- `bars_1sec_raw`
- `bars_5sec_raw`
- `bars_15sec_raw`
- `bars_1min_raw`
- `l2_snapshots_1sec_raw`
- `session_metadata`
- `volume_profile_1min`

Compatibility views observed:

- `bars_1sec`
- `bars_5sec`
- `bars_15sec`
- `bars_1min`
- `l2_snapshots_1sec`

At the baseline inspection, `session_metadata` and `volume_profile_1min` were empty. They remain part of the contract and must not be removed.

## 1.2 Historical market-data lane

### Current entry point

`E:/1TradingApp/TradingTools/etl/run_historical_pipeline.py`

### Current stages

```text
NinjaTrader historical tick TXT
        |
        v
etl/historical_txt_to_parquet.py
        |
        v
etl/build_historical_1sec.py
        |
        v
etl/rollup_l1_mtf.py
        |
        v
historicaldata.duckdb
        |
        v
comparison, reports, miniend, analysis
```

### Current scripts

| Script | Current responsibility |
|---|---|
| `etl/config.py` | Shared paths and bar schema |
| `etl/setup_schema.py` | Creates or verifies historical structures |
| `etl/historical_txt_to_parquet.py` | Converts historical tick TXT into Parquet |
| `etl/build_historical_1sec.py` | Builds historical one-second bars |
| `etl/rollup_l1_mtf.py` | Builds historical rollups |
| `etl/add_null_safe_views.py` | Maintains compatibility views where used |
| `compare_historical_replay.py` | Compares historical and replay stores |
| `spike_analyzer.py` | Reads historical data for analysis |

### Current historical database contract

Observed tables in `historicaldata.duckdb`:

- `bars_1sec`
- `bars_5sec`
- `bars_15sec`
- `bars_1min`

Unlike replay, the historical database currently uses the non-`_raw` names. That difference is an existing compatibility fact, not something v2 should normalize away.

## 1.3 Performance and trade-data lane

The performance lane is separate from market-data ETL.

### Grid CSV route

```text
NinjaTrader Grid CSV
        |
        v
etl/trades_report/parse_grid_csv.py
        |
        v
enriched_trades.json
        |
        v
etl/trades_report/review_trades.py
        |
        v
reviewed_trades.json
        |
        v
etl/trades_report/commit_trades.py
        |
        v
perf.db
        |
        v
etl/trades_report/session_aggregator.py
```

### Manual index route

```text
Trading_Index.md
        |
        v
etl/trades_report/migrate_index_md.py
        |
        v
migrated_trades.json
        |
        v
etl/trades_report/commit_trades.py
        |
        v
perf.db
```

### Existing compatibility route

- `create_perf_db.py`
- `import_session.py`

These remain supported until explicitly retired by a separate decision.

### Current performance scripts

| Script | Current responsibility |
|---|---|
| `create_perf_db.py` | Initializes the performance database |
| `import_session.py` | Legacy or alternate session import |
| `etl/trades_report/config.yaml` | Trade-review configuration |
| `etl/trades_report/create_trades_schema.py` | Creates performance tables |
| `etl/trades_report/parse_grid_csv.py` | Parses and enriches Grid CSV trades |
| `etl/trades_report/review_trades.py` | Interactive trade review |
| `etl/trades_report/commit_trades.py` | Commits reviewed trades |
| `etl/trades_report/migrate_index_md.py` | Imports the manual trade index |
| `etl/trades_report/session_aggregator.py` | Recomputes session metrics |
| `etl/trades_report/session_queries.py` | Reads performance data |
| `etl/trades_report/session_display.py` | Renders performance-report data |

### Current performance database contract

Observed tables in `perf.db`:

- `daily_sessions`
- `metrics`
- `rule_violations`
- `sessions`
- `trade_patterns`
- `trades`
- `sqlite_sequence`

---

# 2. Current versus proposed v2

| Area | Current system | Proposed v2 |
|---|---|---|
| Entry point | Several scripts and `run_daily.py` subprocess calls | One parameterized v2 entry point |
| Stage visibility | Mostly implicit in script execution | Explicit stage manifest and status |
| Schema protection | Schema code is embedded in scripts | Frozen schema contract checked before writes |
| Validation | Separate validation scripts and manual checks | Preflight and postflight checks around every stage |
| Reruns | Date-based skipping exists, but state is implicit | Date/source-hash/stage-aware idempotency |
| Failure diagnosis | Logs and database state must be interpreted manually | Sidecar run log records stage, input, output, and error |
| Database structure | Existing conventions differ between stores | Preserve those conventions exactly |
| Rollback evidence | Limited operational metadata | Source hashes, manifests, and parity reports |
| Consumer compatibility | Depends on current paths and names | Existing paths and names remain unchanged |
| Data model | Already working | No data-model change in v2 |

## What v2 is

v2 is an **operational control layer**:

- one reusable command;
- explicit stage contracts;
- source and schema checks;
- sidecar run manifests;
- idempotent reruns;
- parity tests;
- clear classification of active, optional, diagnostic, and legacy scripts.

## What v2 is not

v2 is not:

- a new market-data schema;
- a table rename;
- a database merge;
- a migration of `perf.db`;
- a replacement for the existing query layer;
- a change to the existing bar or trade semantics.

---

# 3. Proposed v2 architecture

```text
TradingTools v2/run_pipeline.py
        |
        v
configuration + frozen schema contract
        |
        v
preflight checks
        |
        v
existing replay / historical / performance stage implementations
        |
        v
postflight checks
        |
        v
sidecar manifest + log
```

The existing ETL scripts remain the first implementation backend. v2 initially wraps and observes them rather than rewriting their data transformations.

## Proposed command

```text
E:/1TradingApp/.venv/Scripts/python.exe ^
  E:/1TradingApp/TradingTools v2/run_pipeline.py ^
  --lane replay|historical|performance ^
  --date YYYY-MM-DD ^
  --input PATH ^
  --stage all|preflight|ingest|rollup|validate|aggregate ^
  --dry-run ^
  --force
```

The exact flags can be adjusted, but the important requirement is one reusable entry point instead of separate hardcoded commands.

## Proposed sidecar files

These files live under `TradingTools v2/` and never inside the three databases:

```text
TradingTools v2/
├── manifests/
│   └── <run-id>.json
├── logs/
│   └── <run-id>.log
├── SCHEMA_FREEZE.md
├── CURRENT_SYSTEM.md
├── PLAN.md
└── STATUS.md
```

A manifest records:

- run ID;
- lane;
- source path;
- source hash;
- date and instrument;
- stage name;
- UTC start and finish;
- status;
- expected output database;
- expected tables;
- row-count and duplicate checks;
- error details when applicable.

---

# 4. Why this proposal is better

The existing pipeline already knows how to build the data. The main weakness is not the bar math; it is operational clarity.

v2 is better because it provides:

1. **A single place to start a run.**
2. **A visible record of what happened.**
3. **Schema checks before a write can damage an existing store.**
4. **Safe reruns without duplicate bars or trades.**
5. **A clear distinction between a failed stage and a failed source.**
6. **Evidence that v2 produces the same database contract as the current system.**
7. **No forced migration risk for existing consumers.**

The proposal is only considered better after parity tests pass. If v2 changes a table, column, view, row count, or query result, it fails the acceptance test.

---

# 5. First implementation proposal

## Slice 1 — Freeze and observe

**Objective:** Document and verify the existing contract without changing data.

**Files:**

- Create: `TradingTools v2/SCHEMA_FREEZE.md`
- Create: `TradingTools v2/CURRENT_SYSTEM.md`
- Create: `TradingTools v2/run_pipeline.py`
- Create: `TradingTools v2/manifests/`
- Create: `TradingTools v2/logs/`

**Work:**

1. Record the three database paths and observed table contracts.
2. Record the current script-to-stage map.
3. Add a read-only schema-fingerprint command.
4. Add a dry-run mode that prints the stages it would execute.
5. Add a manifest writer that does not touch the databases.

**Acceptance tests:**

- Dry-run exits successfully without opening a database for writing.
- Schema fingerprint reports the existing tables and columns.
- No row count changes in any of the three databases.
- The manifest contains the requested lane, date, source, and stage list.

## Slice 2 — Wrap replay ingestion

**Objective:** Run the existing replay pipeline through v2 with preflight and postflight checks.

**Backend scripts preserved:**

- `etl/csv_to_parquet.py`
- `etl/build_l1_1sec.py`
- `etl/build_l2_1sec.py`
- `etl/rollup_l1_mtf.py`
- `etl/add_null_safe_views.py`
- `etl/create_trade_view.py`

**Checks:**

- source file exists;
- source hash is recorded;
- expected date/instrument are present;
- required columns are present;
- target tables match the frozen schema;
- duplicate `(instrument, bucket)` keys are checked;
- rollup row counts are recorded;
- existing views still resolve.

**Acceptance test:**

Run the current replay pipeline and the v2 wrapper against the same disposable input copy, then compare:

- table names;
- column names and types;
- row counts;
- primary-key uniqueness;
- representative query results.

## Slice 3 — Wrap historical ingestion

Apply the same control pattern to:

- `historical_txt_to_parquet.py`;
- `build_historical_1sec.py`;
- `rollup_l1_mtf.py`.

Preserve the historical non-`_raw` table names.

## Slice 4 — Wrap performance ingestion

Add explicit stage tracking for:

- Grid CSV parse;
- trade review output;
- commit;
- session aggregation;
- manual-index migration.

Do not alter `perf.db` tables or the review workflow.

## Slice 5 — Replace only the top-level coordination

After slices 1–4 pass, make `run_pipeline.py` the preferred entry point. Keep the old scripts available as compatibility backends. Do not delete or rename them during the first release.

---

# 6. Acceptance criteria for the first proposal

The first v2 release is successful only when:

- [ ] All three database filenames remain unchanged.
- [ ] All existing table names remain unchanged.
- [ ] All existing columns and types remain unchanged.
- [ ] Replay `_raw` tables remain physical base tables.
- [ ] Historical bare table names remain unchanged.
- [ ] Existing views remain queryable.
- [ ] `perf.db` remains a SQLite database with its existing tables.
- [ ] A dry-run performs no database writes.
- [ ] A failed preflight stops before ingestion.
- [ ] A rerun does not duplicate existing bars or trades.
- [ ] A sidecar manifest records every completed stage.
- [ ] Parity tests compare current and v2 outputs.
- [ ] Existing miniend, reporting, and analysis queries continue to work.

---

# 7. Current decision

The first proposal is now:

> **Preserve the data model. Add a controlled, observable, idempotent orchestration layer around the existing scripts. Prove parity before replacing any current entry point.**

This is a raccoon-proof plan: we keep the food that already feeds us, stop rearranging the plates, and add a label to every bin so the next midnight raid is repeatable. 🦝✨
