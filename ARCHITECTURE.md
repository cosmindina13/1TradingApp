---
kind: architecture
status: active
last_audited: 2026-09-20
root: E:/1TradingApp
---

# 1TradingApp Architecture

## Purpose and Scope

This document describes the stable component boundaries and data flow of
`E:/1TradingApp`. It is an orientation document, not a file inventory. It
should change only when a component's responsibility, ownership, or data flow
changes.

The current repository contains a v1 implementation and a planned v2
sectional migration. Legacy files remain available until parity and rollback
are proven. This document distinguishes current ownership from target
ownership without treating every existing file as active.

## Logical Components

| Component | Current location | Target ownership | Responsibility |
|---|---|---|---|
| Project tooling | root files, `.venv`, future `tools/` | `pyproject.toml`, one config source, project tools | Runtime, packaging, path resolution, maintenance commands |
| Market-data ETL | `TradingTools/etl/` | `src/tradingtools/market_data/` | Replay/historical ingestion, Parquet staging, bar builders, rollups, verification |
| Market-data stores | `TradingTools/data/*.duckdb` | `data/warehouse/` behind a path resolver | Canonical queryable replay and historical bars |
| Trade performance | `TradingTools/etl/trades_report/`, `TradingTools/data/perf.db` | `src/tradingtools/performance/` | Import, review, normalized trades, sessions, metrics, rule violations |
| Analysis and queries | `TradingTools/miniend/`, `TradingTools/src/` | `src/tradingtools/analysis/` plus service repositories | Reusable analysis, query contracts, versioned results |
| Research | event scripts and findings under `miniend/` | `src/tradingtools/research/events/` | Event detection, phase classification, durable findings |
| Trading workflow | `TradingTools/miniend/TradingWorkflow/` | `src/tradingtools/workflow/` plus canonical docs/data | Session preparation, playbooks, coaching workflow, session records |
| Application orchestration | `TradingTools/miniend/` | `src/miniend/` | Thin command and agent-facing orchestration over domain services |
| Agent tooling | `TradingTools/miniend/.../query-ai-scripts/` | project `tools/` or `miniend/agent/` | Reusable agent commands, tool limits, operational helpers |
| Legacy/archive | current v1 trees and excluded UI/vision code | `legacy/` or `data/archive/` | Compatibility and rollback only; never imported by v2 |

## Stable Data Flow

```text
NinjaTrader replay CSV / historical TXT / Grid CSV
                         │
                         ▼
                 ingestion and staging
                         │
          ┌──────────────┴──────────────┐
          ▼                             ▼
  replay DuckDB store          historical DuckDB store
          └──────────────┬──────────────┘
                         ▼
                 analysis/query services
                         │
          ┌──────────────┴──────────────┐
          ▼                             ▼
       perf.db performance       workflow/coaching
          │                             │
          └──────────────┬──────────────┘
                         ▼
                  miniend orchestration
```

The target layout separates domain services from orchestration. `miniend`
calls services as libraries; it does not become the owner of ETL, schemas,
caches, journals, or presentation code.

## Authority and Ownership

| Question | Source of truth |
|---|---|
| Original ingestion files | Immutable source/inbox files |
| Replay and historical bars | Canonical DuckDB stores |
| Trade performance | `TradingTools/data/perf.db` |
| Current section task | Section `PLAN.md` and `STATUS.md` |
| Stable component meaning | `ARCHITECTURE.md` and the matching contract in `architecture-contracts/` |
| Contract hub | `architecture-contracts/README.md` | Active sections, exclusions, and retrieval order |
| Canonical instructions | `INSTRUCTIONS.md` and document metadata |
| Behavioral routing | Project skills such as `db-data-pipeline`, `miniend`, and `raccoon-coach` |
| Current Git changes | Git status and diff, when the project is a repository |

Raw CSV/TXT and Parquet are ingestion or staging inputs, not analytical
sources. Generated data does not live under source directories.

## Section Contract Convention

Active section contracts live temporarily in `architecture-contracts/` so the
layout can be tested before code is moved. The hub is the canonical contract
index; individual contracts are not duplicated into the old section trees yet.

| File | Role |
|---|---|
| `architecture-contracts/README.md` | Hub index, active/excluded sections, and AI navigation |
| `architecture-contracts/<section>.md` | Stable purpose, ownership, data map, entry points, relationships, invariants, and verification |
| `architecture-contracts/CATALOG_POLICY.md` | Future generated script-reference policy |
| Section `PLAN.md` / `STATUS.md` | Optional task state while a section is being actively changed |
| `docs/` and `tests/` | Detailed runbooks/schemas and verification evidence when needed |

A contract describes public responsibilities and important entry points. It
does not describe every implementation file. Detailed structure belongs in a
focused generated map, a runbook, or source code.

## Agent Navigation

### Live trading or query session

Do not scan the project or generate a focus map. Load the relevant skill,
verify the session in `perf.db`, run the existing session-startup/query tool,
and read only the playbook sections needed for the current UTC timestamp.

### Coding or architecture task

1. Classify the request by component.
2. Read this document only when the component boundary is unclear.
3. Open the matching contract in `architecture-contracts/`.
4. Read its section `PLAN.md` and `STATUS.md` only when those task files exist.
5. Use Git changes as task seeds when Git is available.
6. Generate or request a focus map only when routing or current inventory is unclear.
7. Inspect only the named source files and query a database only when the task concerns its data or schema.
8. Test the bounded change and update `STATUS.md`.

## Development and Git

Coding-task orientation, repository verification, Git search commands, seed
policy, and end-of-task diff/commit rules live in `DEVELOPMENT.md`.

The repository was initialized by the user. Before using Git, verify the work
tree with the repository gate in `DEVELOPMENT.md`; do not assume a remote or a
commit history exists.

## Change Protocol

| Change | Update |
|---|---|
| Add an ordinary implementation file | Nothing unless it becomes public or changes ownership |
| Add a command or entry point | Section contract |
| Change component ownership or data flow | This document |
| Add a canonical document | Document metadata and `INSTRUCTIONS.md` |
| Move a declared path | Section contract and verification |
| Change active work | Section `STATUS.md` |
| Discover a recurring failure mode | Canonical issue reference |
| Add a database table | Live introspection; update this document only if ownership changes |

## Retrieval Rule

Never pass a complete project inventory to the model. Pass a generated focus
view or a small set of explicitly selected paths. The architecture document
is a floor plan; section contracts are room labels; generated maps are
temporary flashlights.
