---
kind: section-contract
section: miniend
status: active-v1-target-v2
last_audited: 2026-09-20
skill: E:/1TradingApp/.hermes/skills/miniend/SKILL.md
architecture: E:/1TradingApp/ARCHITECTURE.md
development: E:/1TradingApp/DEVELOPMENT.md
---

# miniend Contract

## Purpose

`miniend` is the agent-facing command center and thin orchestration layer. It
coordinates commands, query routing, session preparation, and workflow
composition over stable domain services.

This root contract is the temporary canonical navigation contract. The existing
`TradingTools/miniend/README.md` remains a useful implementation detail, but it
must not be treated as a second authority while the v2 layout is being tested.

## Current Locations

- Application code: `E:/1TradingApp/TradingTools/miniend/`
- Query runner: `E:/1TradingApp/TradingTools/miniend/_run_query.py`
- Query catalog: `E:/1TradingApp/TradingTools/miniend/query-catalog.md`
- Event scripts: `E:/1TradingApp/TradingTools/miniend/scripts/`
- Workflow and playbooks: `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/`
- Agent helpers: `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/`
- Canonical data: `E:/1TradingApp/TradingTools/data/`
- Canonical skill: `E:/1TradingApp/.hermes/skills/miniend/SKILL.md`

## Data Map

| Data | Authority | miniend role |
|---|---|---|
| Trade performance | `TradingTools/data/perf.db` | Query and present |
| Replay bars | `TradingTools/data/replaydata.duckdb` | Query through market-data boundary |
| Historical bars | `TradingTools/data/historicaldata.duckdb` | Query through market-data boundary |
| Session records | `TradingWorkflow/Trading sessons/` | Read current context |
| Generated query results | Task-scoped output | Never durable business truth |

## Owns in v2

- command registry and user-facing command sequencing;
- agent query entry points and result contracts;
- session preparation workflow;
- workflow composition over domain services;
- links to UTC playbooks and session records;
- clear versioned output schemas.

## Does Not Own

- market-data ingestion or bar construction;
- DuckDB schema ownership;
- `perf.db` schema ownership;
- event algorithms and phase classification;
- vision capture or chart interpretation;
- caches, durable journals, or project-wide dependency policy.

## AI Procedure

1. Load `miniend` for data/query behavior.
2. Read this contract for ownership and boundaries.
3. For coding work, read `DEVELOPMENT.md`, then the exact command, query, or
   source file named by the task.
4. Use `query-catalog.md` for current command parameters, not as a reason to
   scan every query file.
5. Keep generated output outside the code tree unless a contract explicitly
   declares it.
6. Test the bounded command and update the active `STATUS.md`.

## Relationships

- `db-data-pipeline` supplies canonical market-data stores.
- `daily-events` supplies research results and event specifications.
- `raccoon-coach` consumes locked session context and playbooks.
- `project-structure` routes component questions to this contract.

## Future Catalog

The future generated catalog should describe commands, query contracts, entry
points, dependencies, and tests. It should be section-scoped and generated from
source, not manually maintained. See `CATALOG_POLICY.md`.

## Verification

A miniend change is complete only when the exact command or query runs against
the declared data source, its result contract is checked, and no unrelated data
or code tree was modified. Use the project venv for Python commands.
