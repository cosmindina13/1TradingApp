# PLAN — TradingTools v2 Architecture and Sectional Migration

**Date:** 2026-09-18 (UTC)  
**Workspace:** `E:/1TradingApp`  
**Planning runtime:** `nex-agi/nex-n2.5-pro:free` via OpenRouter  
**Planning constraint:** this pass changes only `PLAN.md`. No application, data, documentation, skill, or environment files are changed.

## Goal

Build TradingTools v2 as a small, coherent application around `miniend`, preserving the useful market-data and performance foundations while deliberately excluding deprecated UI, reporting, vision, and unused legacy features.

The migration will be sectional and compatibility-first: copy and adapt one useful capability at a time, prove it against the old behavior, then retire the old path. This is not a directory rename and not a one-shot rewrite.

## Executive Decision

1. **Create a new v2 codebase beside the legacy code; do not rewrite the legacy tree in place.**
2. **Make `miniend` the main application, but restructure it last.** First build the data, performance, analysis, CLI, and documentation boundaries it will consume.
3. **Use one canonical data root:** `E:/1TradingApp/TradingTools/data/`.
4. **Use DuckDB for market data, Parquet only as an ETL staging format, and CSV/TXT only as immutable ingestion inputs.**
5. **Preserve `perf.db` as the performance source of truth during the first v2 phase.** Its schema and data are useful; its old UI, report stack, filters, and many derived metrics are not.
6. **Transfer zero Streamlit and zero vision code into v2.** If either capability returns later, it will be rebuilt against v2 services rather than copied from v1.
7. **Use one parameterized CLI and one configuration mechanism.** Generic directories named `scripts` are prohibited.
8. **Archive uncertain or dormant features outside the active v2 import path.** Absence of evidence is not permission to tangle another dependency into the core.

## Success Definition

TradingTools v2 is successful when:

- every active command is reachable through one CLI and works independently of the current working directory;
- all active data reads and writes resolve through one path resolver and one canonical data root;
- market-data queries use DuckDB, not CSV, session SQLite files, or scattered legacy databases;
- performance queries use a documented `perf.db` service boundary rather than direct SQL scattered through UI and agent scripts;
- `miniend` orchestrates domain services without embedding ETL, schema, cache, and journal logic in its own directory;
- deprecated Streamlit, HTML reporting, and vision code has no v2 dependency;
- each migrated feature has tests, a command contract, an owner, and a rollback path;
- a new AI agent can start from `README.md` and `INSTRUCTIONS.md` without searching five directories for contradictory rules.

## Non-Goals For The Initial v2

- migrating every old script;
- preserving every old metric, filter, page, cache, or report;
- rebuilding Streamlit;
- transferring the vision pipeline;
- converting every database format in one phase;
- deleting the legacy tree before v2 parity is proven;
- guessing that a feature is active merely because it has a filename, plan, or generated output.

## Current Evidence And Confidence

The bounded inventory found approximately 90 Python files, 59 Markdown files, 49 JSON files, and several database stores. High-signal files were read across ETL, performance, Streamlit, `miniend`, event research, workflow documentation, schemas, and entry points.

The map is sufficient for an architecture decision, but it is not complete runtime telemetry. Exact usage of every script is unknown. Therefore, feature transfer decisions use this evidence hierarchy:

1. explicit user direction;
2. active command or skill reference;
3. recent successful execution evidence;
4. recent generated outputs with a known consumer;
5. static imports and path references;
6. file modification time;
7. user confirmation.

A feature with no active reference, no recent execution evidence, no known consumer, and no user-confirmed need is **archived, not transferred**. A suggested inactivity threshold is 90 days, but recency alone never overrides an explicit user requirement.

## Current Architecture Map

### 1. Market-Data ETL

**Current area:** `TradingTools/etl/`

Useful responsibilities:

- NinjaTrader replay CSV ingestion;
- historical tick TXT ingestion;
- CSV/TXT to Parquet staging;
- 1-second bar construction;
- 5-second, 15-second, and 1-minute rollups;
- replay microstructure extensions;
- DuckDB schema management;
- idempotent date processing;
- pipeline verification.

Important useful files:

- `TradingTools/etl/config.py`
- `TradingTools/etl/csv_to_parquet.py`
- `TradingTools/etl/historical_txt_to_parquet.py`
- `TradingTools/etl/build_l1_1sec.py`
- `TradingTools/etl/build_l2_1sec.py`
- `TradingTools/etl/build_historical_1sec.py`
- `TradingTools/etl/rollup_l1_mtf.py`
- `TradingTools/etl/run_replay_pipeline.py`
- `TradingTools/etl/run_historical_pipeline.py`
- `TradingTools/etl/setup_schema.py`

Useful data assets:

- `TradingTools/data/replaydata.duckdb`
- `TradingTools/data/historicaldata.duckdb`
- the unified bar schema documented in the `project-structure` skill; ETL workflow and verification are documented in the `db-data-pipeline` skill

Problems to remove:

- hardcoded source and output paths;
- several independent project-root calculations;
- root-level subprocess orchestration;
- legacy market SQLite compatibility mixed with DuckDB;
- intermediate and final stores without one lifecycle;
- optional L2 and feature stores with unclear active consumers;
- trade-view creation tied to an old reporting path;
- pipeline configuration mixed with executable logic.

### 2. Trade-Performance System

**Current areas:** `TradingTools/`, `TradingTools/etl/trades_report/`, and `TradingTools/data/perf.db`

Useful responsibilities:

- normalized trade facts;
- session identity;
- rule violations;
- trade patterns;
- reviewed Grid CSV import;
- session aggregation;
- canonical schema documentation;
- market-context snapshots in `daily_sessions`.

Useful files and assets:

- `TradingTools/data/perf.db`
- `TradingTools/data/perf.db.schema.md`
- `TradingTools/etl/trades_report/config.yaml`
- `TradingTools/etl/trades_report/parse_grid_csv.py`
- `TradingTools/etl/trades_report/review_trades.py`
- `TradingTools/etl/trades_report/commit_trades.py`
- `TradingTools/etl/trades_report/session_aggregator.py`
- `TradingTools/etl/trades_report/create_trades_schema.py`

Useful but migration-sensitive files:

- `migrate_index_md.py` — retain as a one-time historical backfill tool unless active use is proven.
- `session_queries.py` — preserve query intent, but replace direct UI coupling and any reliance on `metrics.trades_json`.
- `import_session.py` — archive unless the old session SQLite workflow has a confirmed active user.
- `create_perf_db.py` — replace with a versioned schema migration service.

Do not transfer:

- `generate_report.py`;
- `src/report_builder/`;
- `report.html` generation;
- Streamlit pages and components;
- UI-specific filters and presentation metrics;
- duplicated metrics with no defined decision use;
- `metrics.trades_json` as an active data contract;
- direct database access from an interface or agent tool.

### 3. Streamlit Application

**Current area:** `TradingTools/src/`

Decision: **do not transfer.**

The complete Streamlit application, pages, components, cache viewer, query lab, generic renderer, and `.streamlit/config.toml` remain v1-only. A future UI may be rebuilt after the v2 service boundaries are stable, but it will consume documented commands or read services; it will not inherit the current direct SQL, `sys.path`, subprocess, and filesystem polling patterns.

### 4. Vision

**Current area:** `TradingTools/vision/`

Decision: **do not transfer.**

No capture, chart reading, calibration, probe, grounding, or vision dependency enters v2. References in project instructions and skills will later be marked retired and removed from the active index. If chart understanding is revived, it will be an optional isolated plugin with explicit inputs, outputs, model ownership, and no core runtime dependency.

### 5. `miniend` Ecosystem

**Current area:** `TradingTools/miniend/`

Decision: **this becomes the main application, but it is reorganized last.**

Useful responsibilities to preserve:

- unified query intent and command catalog;
- session metrics;
- instrument discovery;
- trade-time analysis;
- market time-region analysis;
- performance-by-time-region analysis;
- spike analysis intent;
- session startup context;
- reusable agent query entry point;
- UTC event playbooks;
- trading rules and feedback workflow;
- validated event detectors and phase classification.

Important current paths:

- `TradingTools/miniend/_run_query.py`
- `TradingTools/miniend/query-catalog.md`
- `TradingTools/miniend/queries/`
- `TradingTools/miniend/scripts/09-10am_open/`
- `TradingTools/miniend/TradingWorkflow/`
- `TradingTools/miniend/TradingWorkflow/Trading sessons/`
- `TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/`

Problems to remove:

- application code, research code, agent utilities, journals, caches, findings, and playbooks sharing one tree;
- generated JSON and Markdown written into code directories;
- hardcoded database and output paths;
- query code reaching directly into Streamlit and legacy analysis modules;
- multiple session directory spellings and duplicate indexes;
- `pending_query.json` as a UI coupling mechanism;
- stale caches treated as durable records;
- hardcoded date ranges in reusable research scripts;
- several event variants without a clear canonical implementation;
- agent tooling mixed with trading domain logic.

Features that require explicit validation before transfer:

- `refine` — currently documented as unimplemented; do not transfer.
- old `queries/lib.py` helpers based on `trades_json` — preserve intent, reimplement over `trades`.
- event scanner variants — select one canonical implementation per event after comparing outputs and usage.
- event phase classifier — preserve multi-phase behavior and 1-minute-first analysis, but move configuration and outputs out of the code file.
- generated `findings/` — keep durable conclusions, archive raw experimental output, and do not import it as application code.

### 6. Trading Workflow And Coaching Records

**Current area:** `TradingTools/miniend/TradingWorkflow/`

Carry forward as domain knowledge and records:

- `TradingRuleBook.md`
- `TradingRuleBook-index.md`
- `trading-reference.md`
- `trade-analysis.md`
- `Daily_Events_UTC.md`
- session feedback records
- `Trading_Index.md` as historical import evidence, not an active application file

Move executable helpers out of this tree:

- session preparation into the workflow service;
- event scanning into the research service;
- agent query utilities into the `miniend` agent interface;
- operational utilities into project tooling or agent documentation.

## Target Architecture

The legacy code remains frozen while v2 grows beside it.

```text
E:/1TradingApp/
├── pyproject.toml
├── uv.lock
├── PLAN.md
├── STATUS.md
├── INSTRUCTIONS.md
├── TradingTools/
│   ├── README.md
│   ├── config/
│   │   └── tradingtools.toml
│   ├── src/
│   │   ├── tradingtools/
│   │   │   ├── __main__.py
│   │   │   ├── cli/
│   │   │   ├── core/
│   │   │   ├── config/
│   │   │   ├── market_data/
│   │   │   ├── performance/
│   │   │   ├── analysis/
│   │   │   ├── research/
│   │   │   ├── workflow/
│   │   │   └── tools/
│   │   └── miniend/
│   │       ├── __main__.py
│   │       ├── agent/
│   │       ├── commands/
│   │       └── workflows/
│   ├── pipelines/
│   ├── tools/
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   └── migration/
│   ├── docs/
│   ├── data/
│   └── legacy/
│       └── tradingtools_v1/
└── .venv/
```

### Boundary Rules

- `tradingtools` owns domain services, schemas, repositories, ETL, analysis, and CLI contracts.
- `miniend` owns orchestration, agent interaction, workflow composition, and user-facing command sequencing.
- `miniend` calls v2 services as libraries. It does not launch scattered scripts through subprocesses.
- `pipelines/` contains thin operational launchers only when an external scheduler needs one; business logic stays in `tradingtools`.
- `tools/` contains project maintenance utilities, not five unrelated `scripts` directories.
- `legacy/tradingtools_v1/` is a frozen compatibility snapshot. It is never imported by v2.
- Generated data never lives under `src`, `pipelines`, `tools`, or `docs`.

## Canonical Data Layout

All active trading data variants live under:

```text
E:/1TradingApp/TradingTools/data/
├── inbox/
│   ├── replay/YYYY-MM-DD/
│   ├── historical/YYYY-MM-DD/
│   └── trades/YYYY-MM-DD/
├── raw/
│   ├── replay/YYYY-MM-DD/
│   ├── historical/YYYY-MM-DD/
│   └── trades/YYYY-MM-DD/
├── staging/
│   ├── replay/YYYY-MM-DD/
│   └── historical/YYYY-MM-DD/
├── warehouse/
│   ├── market_replay.duckdb
│   └── market_historical.duckdb
├── performance/
│   └── perf.db
├── marts/
│   └── analysis.duckdb
├── cache/
│   └── miniend/<command>/<contract-version>/
├── exports/
│   ├── reports/
│   ├── research/YYYY-MM-DD/
│   └── sessions/YYYY-MM-DD/
├── sessions/YYYY-MM-DD/
├── archive/
├── schemas/
└── manifests/
```

### Data-Layer Definitions

| Layer | Contents | Queryable By v2? | Retention |
|---|---|---:|---|
| `inbox/` | Original CSV, TXT, and Grid exports copied into the app | No | Immutable; deduplicated by checksum |
| `raw/` | Losslessly normalized ingestion files | No | Rebuildable from inbox |
| `staging/` | Parquet and temporary transformation data | No | Rebuildable |
| `warehouse/` | Canonical DuckDB market-data stores | Yes | Durable |
| `performance/` | `perf.db` and future versioned migrations | Yes, through performance service | Durable |
| `marts/` | Curated analysis views or derived DuckDB stores | Yes | Rebuildable unless explicitly frozen |
| `cache/` | Query results and agent intermediates | Read-only after completion | Clearable; versioned |
| `exports/` | Human-readable reports and research outputs | No | Durable when marked final |
| `sessions/` | Session preparation, feedback, and journal records | Workflow reads only | Durable |
| `archive/` | Retired databases and migration snapshots | No | Read-only backup |
| `schemas/` | DDL and schema versions | Metadata only | Durable |
| `manifests/` | Source registry, checksums, run IDs, and lineage | Metadata only | Durable |

### Data Rules

1. CSV and TXT are ingestion inputs, never analytical sources.
2. Parquet is an ETL staging format, never the final query surface.
3. DuckDB is the canonical market-data query surface.
4. SQLite remains the compatibility performance store in early v2.
5. JSON is a command/cache contract, not the primary source of truth.
6. Every ingestion run records source path, checksum, run ID, timestamp, row counts, and output location.
7. Writes are atomic: write a temporary file, validate it, then replace the target.
8. Read-only commands never create caches unless explicitly requested.
9. Cache filenames include command name, parameters hash, schema version, and UTC execution date.
10. No command writes outside the canonical data root.

### Database Naming Decision

During the first migration phase, physical database filenames may remain unchanged behind the path resolver to reduce breakage:

- `data/replaydata.duckdb`
- `data/historicaldata.duckdb`
- `data/perf.db`

The logical target names are:

- `data/warehouse/market_replay.duckdb`
- `data/warehouse/market_historical.duckdb`
- `data/performance/perf.db`

The migration manifest records when each consumer switches. No phase performs an in-place database conversion without a verified backup and rollback.

## Uniform Technology Stack

### Runtime And Packaging

- Python 3.11
- one project virtual environment: `E:/1TradingApp/.venv`
- root `pyproject.toml`
- one lockfile: `uv.lock`
- `uv` preferred for reproducible sync and builds
- `python -m pip` retained as fallback
- package layout through `src/`
- one project name and version: `tradingtools` v2

### Core Libraries

- DuckDB for market data and analytical SQL
- PyArrow for Parquet staging
- standard-library `argparse`, `pathlib`, `logging`, `dataclasses`, `json`, and `sqlite3`
- SQLite only for the existing performance database boundary
- pytest for unit, integration, and migration tests
- Ruff for linting and import-boundary checks

### Deliberately Excluded From Core v2

- Streamlit
- Plotly
- Pandas unless a migrated slice proves it is the smallest correct option
- Hugging Face tooling unless explicitly reintroduced
- vision/model-serving dependencies
- duplicate requirements files
- multiple dependency managers
- multiple CLIs

### Configuration

- project packaging in root `pyproject.toml`;
- application settings in `TradingTools/config/tradingtools.toml`;
- secrets are never stored in configuration;
- paths are resolved relative to one project-root resolver;
- environment variables may override paths for tests and scheduled runs;
- command-specific thresholds live in versioned configuration, not Python constants;
- schema DDL lives under `data/schemas/`;
- query and cache contracts are versioned JSON or typed Python models.

## Uniform Commands

The canonical command surface is:

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" -m tradingtools <domain> <action> [options]
```

Planned command families:

```text
tradingtools data ingest --kind replay|historical --date YYYY-MM-DD
tradingtools data build --kind replay|historical --date YYYY-MM-DD
tradingtools data verify --kind replay|historical --date YYYY-MM-DD
tradingtools trades import --source PATH --format grid-csv
tradingtools trades review --input PATH
tradingtools trades commit --input PATH
tradingtools perf aggregate --session SESSION
tradingtools query session-metrics
tradingtools query instruments
tradingtools query time-region
tradingtools query perf-time-region
tradingtools query spike
tradingtools session prepare --date YYYY-MM-DD
tradingtools research events scan --date YYYY-MM-DD
tradingtools doctor
```

An optional `tt` executable may be added later. Documentation uses the explicit `python -m tradingtools` form until that shim is tested.

### Shared CLI Options

- `--config PATH`
- `--data-root PATH`
- `--date YYYY-MM-DD`
- `--instrument SYMBOL`
- `--dry-run`
- `--force`
- `--json`
- `--verbose`
- `--run-id ID`

### CLI Contracts

- zero exit code means success;
- nonzero exit code means failure, never silent partial success;
- machine output is stable JSON when `--json` is used;
- human output goes to stdout and diagnostics to stderr;
- every write reports run ID, target path, row count, and checksum where applicable;
- destructive options require explicit flags;
- commands are idempotent by default;
- commands do not depend on the caller’s working directory.

## Conventions

### Paths

- one project-root resolver;
- no hardcoded absolute paths in migrated code;
- no independent `Path(__file__).parents[n]` calculations;
- no writes into source directories;
- all trading data under `TradingTools/data/`;
- all timestamps and command filters use UTC.

### Naming

- Python packages and directories: lowercase snake case;
- one responsibility per directory;
- no generic `scripts`, `stuff`, `new`, `final`, or `test2` directories;
- one canonical spelling for session paths;
- dates use `YYYY-MM-DD`;
- database schema versions are explicit;
- generated files include run ID or parameter hash when collisions are possible.

### Code

- domain logic does not import interface code;
- interfaces depend on services, not filesystem implementation details;
- SQL is centralized in schema/repository modules;
- no direct database mutation from `miniend`;
- no `sys.path` mutation in application modules;
- no subprocess chaining for normal in-process work;
- no global mutable state;
- no silent exception swallowing;
- no duplicated configuration blocks;
- no unbounded data loads when SQL can aggregate first.

### Data Quality

Every ETL or import phase records:

- source checksum;
- input row count;
- rejected row count and reason;
- output row count;
- date and instrument coverage;
- schema version;
- duplicate count;
- null and range checks;
- run duration;
- output checksum.

A phase fails closed when required quality gates fail.

### Documentation

- `README.md` is the human start page;
- `INSTRUCTIONS.md` is the master index of all instruction-bearing files;
- skills contain behavior and routing, not duplicated schemas;
- schemas and data contracts live beside the data architecture;
- playbooks remain regular Markdown;
- module READMEs explain local operation only;
- global rules live in one conventions document;
- every documentation move updates `INSTRUCTIONS.md`;
- retired documents are marked retired with a replacement pointer before removal.

## Anti-Patterns Banned From v2

- copying the whole legacy tree because deletion feels risky;
- deleting the legacy tree before parity and rollback are proven;
- a generic `scripts` directory in every subsystem;
- hardcoded machine-specific paths;
- five independent project-root calculations;
- raw CSV queried directly by analysis code;
- JSON used as the primary trading database;
- generated caches stored beside source code;
- agent tools writing directly to `perf.db`;
- UI code embedding business calculations;
- ETL code embedding presentation logic;
- `miniend` becoming a catch-all for every new capability;
- subprocesses used where a function call is sufficient;
- unversioned caches;
- undocumented command parameters;
- duplicate schema definitions;
- ambiguous time zones;
- bare `python` and bare `pip` in canonical commands;
- `requirements.txt` competing with `pyproject.toml`;
- stale skills or docs presented as canonical;
- transferring a feature solely because it was difficult to build.

## Feature Transfer Matrix

| Area / Feature | Decision | v2 Destination | Notes |
|---|---|---|---|
| Unified 26-column bar schema | Transfer | `market_data` + `data/schemas/` | Preserve and version |
| Replay CSV to Parquet | Transfer | `market_data/ingestion/` | Canonical input path |
| Historical TXT to Parquet | Transfer | `market_data/ingestion/` | Canonical input path |
| L1 1-second builder | Transfer | `market_data/builders/` | Core market path |
| L2 1-second builder | Conditional | `market_data/optional/l2/` | Transfer only if an active consumer is proven; otherwise archive |
| Multi-timeframe rollup | Transfer | `market_data/builders/` | 1-minute-first validation |
| Replay/historical DuckDB stores | Transfer | `data/warehouse/` | Preserve data and verify counts |
| Legacy `market_data.db` | Do not transfer | `data/archive/` | Read-only compatibility snapshot |
| Session SQLite market stores | Do not transfer | Archive | DuckDB is canonical |
| `features/replay.duckdb` | Hold | Archive until owned | Do not import into v2 |
| `perf.db` | Transfer | `data/performance/` | Preserve schema/data first |
| Grid CSV parse-review-commit | Transfer | `performance/importers/` | Useful reviewed-trade workflow |
| Manual index backfill | Conditional | `tools/history/` | One-time/backfill only |
| Old session SQLite importer | Conditional | Archive | Transfer only with confirmed active use |
| Session aggregation | Transfer after audit | `performance/metrics/` | Recompute canonical metrics |
| `metrics.trades_json` | Do not transfer as contract | Compatibility only | Use normalized `trades` |
| Old derived metrics and filters | Do not transfer by default | Archive | Reintroduce only for a defined decision |
| Streamlit pages/components | Do not transfer | None | Rebuild later if needed |
| HTML report stack | Do not transfer | None | Deprecated |
| Vision module and dependencies | Do not transfer | None | Explicit user retirement |
| Query catalog and query intent | Transfer | `miniend` + analysis services | Reimplement against v2 repositories |
| `refine` | Do not transfer now | None | Documented as unimplemented |
| Session startup helper | Transfer | `workflow/sessions/` | Remove hardcoded paths and output coupling |
| Event phase classifier | Transfer | `research/events/` | Preserve multi-phase behavior; externalize windows |
| Event scanner variants | Selective | `research/events/` | One canonical detector per event |
| Trading rules and UTC playbooks | Transfer | `workflow/` + docs | Canonical knowledge |
| Session feedback and journals | Transfer | `data/sessions/` | Records, not code |
| Agent query utilities | Transfer | `miniend/agent/` | Separate from domain logic |
| `chunk_writer.py` | Transfer as project tooling | `tools/` or agent docs | Not trading application code |
| `TOOL-ISSUES.md` | Transfer and normalize | `docs/agents/tool-issues.md` | Living operational log |
| Stale `.agents` skill copies | Do not transfer | Retire | Canonical project skills only |

## Sectional Migration Plan

### Phase 0 — Decision And Freeze

**Objective:** lock the v2 boundary before moving code.

Actions:

1. Approve this architecture and transfer matrix.
2. Record database sizes, schemas, table counts, date coverage, and representative query outputs.
3. Create checksums for `perf.db`, `replaydata.duckdb`, and `historicaldata.duckdb`.
4. Mark the current `TradingTools` tree as the v1 baseline.
5. Create a migration manifest mapping every candidate feature to transfer, conditional, archive, or retire.
6. Do not edit application code in this phase.

Exit criteria:

- baseline outputs are reproducible;
- rollback snapshots are defined;
- every proposed feature has a decision status;
- no deprecated feature is accidentally treated as required.

### Phase 1 — Data Foundation And Operating Contract

**Objective:** establish the one data root, configuration, CLI shell, documentation hierarchy, and quality gates before migrating behavior.

Actions:

1. Define `TradingTools/config/tradingtools.toml` and one path resolver.
2. Define the canonical data directory contract.
3. Create schema and migration registries.
4. Add the command parser skeleton and `doctor` command.
5. Add UTC, naming, path, CLI, testing, and anti-pattern conventions.
6. Create the documentation tree and update `INSTRUCTIONS.md`.
7. Define ETL and import quality-gate records.
8. Add tests for path resolution, configuration, CLI parsing, and UTC normalization.

Exit criteria:

- commands work from any working directory;
- no command can accidentally write into a source directory;
- documentation has one canonical start page and index;
- the old application remains untouched and runnable.

### Phase 2 — Market-Data ETL Migration

**Objective:** separate useful ETL behavior from legacy orchestration and place every data variation under the canonical root.

Actions:

1. Copy selected ingestion and builder modules into `src/tradingtools/market_data/`.
2. Replace hardcoded paths with injected configuration and repositories.
3. Preserve the unified bar schema and create versioned DDL.
4. Introduce source manifests with checksums and row counts.
5. Route Parquet to `data/staging/`.
6. Route canonical market stores to `data/warehouse/`.
7. Keep original filenames behind compatibility configuration during the first run.
8. Reimplement replay and historical orchestration as service functions.
9. Expose them through the single CLI.
10. Archive root subprocess orchestration after parity.
11. Decide L2 ownership using active-consumer evidence.
12. Remove or quarantine unused feature stores and legacy market databases.

Exit criteria:

- old and new pipelines produce matching date/instrument coverage;
- table schemas match the versioned contract;
- row counts and checksums are recorded;
- rerunning a date is idempotent;
- no v2 command reads CSV as its analytical source;
- no v2 code imports `TradingTools/etl` directly.

### Phase 3 — Performance Data Service

**Objective:** preserve the useful `perf.db` while removing old UI, report, and metric coupling.

Actions:

1. Copy and version the canonical schema documentation.
2. Snapshot `perf.db` before any migration operation.
3. Create a performance repository with explicit read methods.
4. Create versioned schema migration tooling.
5. Move Grid CSV parsing, review, and commit logic into `performance/importers/`.
6. Replace direct SQL in query and agent code with repository calls.
7. Recompute session aggregates from normalized `trades`.
8. Define the small canonical metric set required by `miniend`.
9. Mark old UI-specific metrics as deprecated.
10. Remove `trades_json` from new query contracts while retaining it in the old database.
11. Decide the historical index and old session importers through the usage matrix.
12. Add row-count, P&L, violation, pattern, and session aggregation parity tests.

Exit criteria:

- existing `perf.db` remains readable;
- migrated import and aggregation outputs match approved baseline values;
- no v2 interface writes SQL directly;
- no Streamlit or HTML report dependency exists;
- rollback restores the original database exactly.

### Phase 4 — Analysis And Query Core

**Objective:** move reusable analysis out of Streamlit and scattered query scripts into domain services.

Actions:

1. Move time-region analysis into `analysis/time_regions/`.
2. Move performance-by-time-region analysis into `performance/analytics/`.
3. Move spike analysis into `analysis/spikes/`.
4. Reimplement session metrics over normalized trades.
5. Replace `trades_json` helpers with repository-backed trade queries.
6. Define versioned result schemas for each query.
7. Route caches to `data/cache/miniend/`.
8. Remove filesystem polling contracts such as `pending_query.json`.
9. Add golden-output tests using small synthetic databases and approved real-data snapshots.
10. Keep the old query runner as a compatibility wrapper until every command is replaced.

Exit criteria:

- each query has one implementation and one result contract;
- query commands are working-directory independent;
- caches are clearable and versioned;
- no analysis module imports Streamlit or `miniend`;
- old and new query results match within documented tolerances.

### Phase 5 — `miniend` Reorganization

**Objective:** turn `miniend` into a thin main application after stable services exist.

Actions:

1. Freeze current `miniend` command outputs and workflow artifacts.
2. Create `src/miniend/` with separate agent, command, and workflow boundaries.
3. Move the query catalog into a versioned command registry.
4. Move session preparation into `workflow/sessions/`.
5. Move validated event detectors into `research/events/`.
6. Move `_raccoon_query.py` and agent utilities into `miniend/agent/`.
7. Move trading rules and UTC playbooks into canonical workflow documentation.
8. Move session journals and feedback to `data/sessions/`.
9. Move durable research exports to `data/exports/research/`.
10. Remove generated caches and findings from the code tree.
11. Replace subprocess calls with service calls.
12. Remove hardcoded dates, paths, and output directories.
13. Preserve multi-phase event classification and the 1-minute-first workflow.
14. Retire duplicate session indexes and inconsistent path spellings.
15. Run the full `miniend` workflow against the v2 services.

Exit criteria:

- `miniend` has no ETL, schema, cache, or journal ownership outside its defined boundaries;
- all active commands resolve through v2 services;
- generated files land only in `data/`;
- no generic nested `scripts` tree remains active;
- the old `miniend` tree is frozen and can be removed after an agreed retention period.

### Phase 6 — Retirement And Cleanup

**Objective:** remove active ambiguity only after v2 parity is proven.

Actions:

1. Remove active references to Streamlit, HTML reporting, vision, and retired skills.
2. Retire `TradingTools/requirements.txt` after dependency ownership is finalized.
3. Remove root-level legacy entry points from canonical commands.
4. Archive unused scripts and databases outside the v2 import path.
5. Run import-boundary checks to prove v2 does not import `legacy/`.
6. Run the full test suite and `doctor` command.
7. Update `INSTRUCTIONS.md`, `README.md`, and migration status.
8. Keep a dated rollback snapshot until the user approves deletion.

Exit criteria:

- one active CLI;
- one data root;
- one configuration source;
- one canonical documentation index;
- no deprecated code in the active dependency graph;
- rollback evidence retained.

## Validation Strategy

### Unit Tests

- configuration loading and validation;
- path resolution from arbitrary working directories;
- UTC date and timestamp normalization;
- source checksum and manifest creation;
- bar schema creation;
- trade parsing and validation;
- metric calculations;
- event-window parsing and classification;
- CLI argument parsing and exit codes.

### Integration Tests

- replay CSV to DuckDB on a small known fixture;
- historical TXT to DuckDB on a small known fixture;
- Grid CSV parse-review-commit into a temporary `perf.db`;
- session aggregation parity;
- query result schema validation;
- cache invalidation and rerun behavior.

### Migration Tests

- source and target table counts;
- date and instrument coverage;
- schema compatibility;
- session P&L totals;
- trade counts;
- rule-violation counts and costs;
- pattern counts;
- representative time-region outputs;
- representative spike outputs;
- database checksums before and after rollback drills.

### Operational Checks

Run:

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" -m tradingtools doctor
"E:/1TradingApp/.venv/Scripts/python.exe" -m pytest
"E:/1TradingApp/.venv/Scripts/python.exe" -m pip check
```

The `doctor` command will eventually verify:

- expected directories;
- configuration;
- database availability;
- schema versions;
- path writability;
- required command registrations;
- cache cleanliness;
- deprecated-path references;
- dependency consistency.

## Rollback And Safety

- never modify the only copy of a database;
- snapshot before schema migration;
- copy first, migrate second, delete last;
- keep v1 commands available until v2 parity exits are met;
- use compatibility configuration for physical database names during early phases;
- write new outputs to new run IDs before replacing durable targets;
- retain checksums and row-count manifests;
- archive dormant features instead of silently discarding them;
- require explicit user approval before deleting a legacy feature or database;
- stop migration when parity tests fail, not after partial output is produced.

## Risks And Mitigations

| Risk | Mitigation |
|---|---|
| Usage telemetry is incomplete | Use the evidence hierarchy and archive uncertain features |
| ETL outputs differ subtly | Compare schemas, counts, coverage, and representative values before cutover |
| `perf.db` contains legacy inconsistencies | Preserve first, document quirks, migrate through versioned adapters |
| `miniend` remains a catch-all | Reorganize it only after services exist; enforce dependency boundaries |
| Old scripts are called by undocumented workflows | Keep compatibility wrappers until command references are audited |
| Data root migration breaks paths | Use one resolver and phased compatibility configuration |
| Cache results are mistaken for durable records | Separate `cache/`, `exports/`, and `sessions/` |
| Dependency cleanup removes a rare capability | Use dry runs, import scans, and explicit ownership decisions |
| Documentation drifts again | One master index, module-local READMEs, and mandatory index updates |
| A big-bang rewrite stalls | Fixed phase exit criteria and one vertical slice at a time |

## Open Decisions Before Implementation

1. Confirm the 90-day inactivity threshold as the default archive signal.
2. Confirm whether L2 book data has an active v2 use case.
3. Confirm whether the old session SQLite importer is still used.
4. Confirm whether `Trading_Index.md` is a one-time backfill source or an ongoing workflow.
5. Confirm the small canonical performance metric set required by `miniend`.
6. Confirm whether `analysis.duckdb` is needed immediately or can remain a future mart.
7. Confirm whether the optional future UI will be Streamlit rebuilt on v2 services or a different interface.
8. Confirm the retention period for the frozen v1 tree after successful cutover.

## Recommended First Implementation Section

Start with **Phase 1: Data Foundation And Operating Contract**, followed immediately by **Phase 2: Market-Data ETL Migration**.

Reason: this removes the largest source of path, format, and orchestration ambiguity before `miniend` is reorganized. It creates the rails every later section must follow and avoids teaching the future main application the old tangled habits.

## Current State

- architecture proposal updated for TradingTools v2;
- transfer, conditional, archive, and retirement decisions documented;
- canonical data layout proposed;
- uniform stack, commands, conventions, and anti-patterns defined;
- phased migration order defined;
- `miniend` intentionally scheduled last;
- no application source, data, documentation, skill, or environment files changed in this pass.

## Next Decision

Approve the proposal as the v2 migration contract, then choose whether the first implementation pass should:

1. create only the Phase 1 directory/config/documentation skeleton;
2. create the skeleton plus the `tradingtools doctor` command;
3. begin copying and adapting the market-data ETL modules.

The raccoon recommends option 1 first: lay the shiny rails, prove they are boringly reliable, then let the little thief start carrying useful scraps across one at a time. 🦝✨
