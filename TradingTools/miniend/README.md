# miniend — Section Contract

**Status:** v1 legacy section; v2 migration plan prepared  
**Last updated:** 2026-09-18 (UTC)  
**Section root:** `E:/1TradingApp/TradingTools/miniend/`  
**Parent plan:** `E:/1TradingApp/architecture/PLAN.md`  
**Section plan:** `E:/1TradingApp/TradingTools/miniend/PLAN.md`  
**Status log:** `E:/1TradingApp/TradingTools/miniend/STATUS.md`

## Purpose

`miniend` is the intended main application and agent-facing command center for TradingTools v2. It coordinates session preparation, queries, workflow composition, and agent interaction. It must become a thin orchestration layer over stable domain services, not a catch-all directory for data, research, caches, journals, and utilities.

## Read First

1. `E:/1TradingApp/architecture/INSTRUCTIONS.md`
2. `E:/1TradingApp/architecture/PLAN.md`
3. `E:/1TradingApp/TradingTools/miniend/PLAN.md`
4. `E:/1TradingApp/TradingTools/miniend/STATUS.md`
5. The relevant schema or playbook only when the current task needs it

Do not scan the whole section at the start of a task. Read the smallest contract that changes the next action, then record the result in `STATUS.md`.

## Owns In v2

- command registry and user-facing command sequencing;
- agent query entry points and tool routing;
- session preparation workflow;
- workflow composition over domain services;
- links to UTC playbooks and session records;
- clear, versioned result contracts.

## Does Not Own

- market-data ingestion or bar construction;
- DuckDB schema ownership;
- `perf.db` schema ownership;
- research algorithms and event detectors;
- cache storage or durable journals;
- Streamlit, HTML reporting, or vision;
- project-wide dependency and packaging policy.

Those responsibilities belong to the market-data, performance, research, workflow, data, interface, and project-tooling boundaries defined in the parent plan.

## Data Boundary

Trade questions use only:

```text
E:/1TradingApp/TradingTools/data/
```

`perf.db` is authoritative for trade-performance questions. A missing `perf.db` row for a date means no trading session is established for that date; do not roam to external or legacy data folders.

Market-data queries use the canonical DuckDB stores through the path resolver. Raw CSV/TXT and Parquet are ingestion or staging inputs, not analytical sources.

## Current v1 Entry Points

- `TradingTools/miniend/_run_query.py`
- `TradingTools/miniend/query-catalog.md`
- `TradingTools/miniend/queries/`
- `TradingTools/miniend/scripts/09-10am_open/`
- `TradingTools/miniend/TradingWorkflow/`
- `TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/`

These are discovery references only. They are not proof that every file should be transferred.

## Target v2 Entry Points

```text
TradingTools/src/miniend/
├── __main__.py
├── agent/
├── commands/
└── workflows/
```

`miniend` calls v2 services as libraries. Normal operation must not launch scattered scripts through subprocesses, mutate `sys.path`, poll `pending_query.json`, or write generated files into the code tree.

## Commands

Current v1 commands are documented in `query-catalog.md`. The target command surface is:

```text
python -m tradingtools query <command> [options]
python -m tradingtools session prepare --date YYYY-MM-DD
python -m tradingtools research events scan --date YYYY-MM-DD
python -m tradingtools doctor
```

The exact command registry and result schemas are defined during the miniend migration tasks.

## Documentation Rules

- `README.md` is the stable section entry point.
- `PLAN.md` contains small sequential tasks and acceptance tests.
- `STATUS.md` contains the current task, blockers, and last verified result.
- `INSTRUCTIONS.md` is the master index and must be updated when a document is added, moved, or retired.
- Large schemas and playbooks remain regular Markdown beside their data; they are not duplicated inside a skill.
- All dates and command filters use UTC.

## Anti-Patterns

Do not:

- create another generic `scripts` directory;
- hardcode machine-specific paths;
- read the entire section before choosing a bounded task;
- treat generated JSON as durable truth;
- let agent tools write directly to `perf.db`;
- copy Streamlit, HTML reporting, or vision code;
- move `miniend` before upstream data and performance services have stable contracts;
- leave a task without a test and a rollback note.

## Next Action

Prepare the miniend baseline and command contract before moving code. Do not reorganize the section until the parent plan's data, performance, and analysis boundaries are available.
