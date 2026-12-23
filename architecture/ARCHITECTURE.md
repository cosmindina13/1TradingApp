---
kind: architecture
status: active
last_audited: 2026-12-20
root: E:/1TradingApp
---

# 1TradingApp Architecture

## Purpose and Scope

This document describes the stable component boundaries and data flow of
`E:/1TradingApp`. It is an orientation document, not a file inventory. It
should change only when a component's responsibility, ownership, or data flow
changes.

The current repository contains a v1 implementation alongside the realized v2
sectional migration (`TradingTools v2/`, see pointer below). Legacy files remain available until parity and rollback
are proven. This document distinguishes current ownership from target
ownership without treating every existing file as active.

## v2 realization pointer (2026-12-12, orientation added 2026-12-20)
The v2 sectional migration exists as `TradingTools v2/` (built beside frozen v1).
Its **tree spec** (frozen ownership, not an orientation map) is
`TradingTools v2/Plans/Approved plan (not started)/Trading PRODUCTION/S1_FINAL.md`
+ MANIFEST in the same folder — do not duplicate or paraphrase them. v2 enforcement:
`.role` markers + `test_tree_frozen` (P2.4 gate) + `root_manifest.json`; documentation
home: `TradingTools v2/miniend/docs/INDEX.md`. The contracts/schema registry below
(`miniend.*`) governs v1 areas only, until a v2 section emits evidence artifacts
needing schema gates.

**Where to read v2** — each file has one job, one direction:
| Question | Read |
|---|---|
| where do I go first for v2 work | `architecture/docs/v2-navigation.md` (start-here routing) |
| what owns what across the v2 tree | `architecture/docs/v2-map.md` (whole-area map) |
| what does section X measure / how do I run it | `architecture/docs/v2-sections.md` (per-section table) |
| what is the frozen tree spec | `S1_FINAL.md` + MANIFEST (spec + proof, not a map) |
| internal miniend docs (areas/operations/rules) | `TradingTools v2/miniend/docs/INDEX.md` |

The v2 area has **no owning skill `## Contract`** yet; `architecture/config/contracts.toml`
registers `v2-miniend` unadopted (evidence is DuckDB rows + rendered MD, no JSON artifacts).

## Logical Components

| Component | Current location | Target ownership | Responsibility |
|---|---|---|---|
| Project tooling | root files, `.venv`, `architecture/tools/` | `pyproject.toml`, one config source, project tools | Runtime, packaging, path resolution, maintenance commands |
| Market-data ETL | `TradingTools/etl/` | `src/tradingtools/market_data/` | Replay/historical ingestion, Parquet staging, bar builders, rollups, verification |
| Market-data stores | `TradingTools/data/*.duckdb` | `data/warehouse/` behind a path resolver | Canonical queryable replay and historical bars |
| Trade performance | `TradingTools/etl/trades_report/`, `TradingTools/data/perf.db` | `src/tradingtools/performance/` | Import, review, normalized trades, sessions, metrics, rule violations |
| Analysis and queries | `TradingTools/miniend/`, `TradingTools/src/` | `src/tradingtools/analysis/` plus service repositories | Reusable analysis, query contracts, versioned results |
| Research | event scripts and findings under `TradingTools/miniend/` | `src/tradingtools/research/events/` | Event detection, phase classification, durable findings |
| Trading workflow | `TradingTools/miniend/TradingWorkflow/` | `src/tradingtools/workflow/` plus canonical docs/data | Session preparation, playbooks, coaching workflow, session records |
| Application orchestration | `TradingTools/miniend/` | `src/miniend/` | Thin command and agent-facing orchestration over domain services |
| Agent tooling | `TradingTools/miniend/.../query-ai-scripts/` | `architecture/tools/` or `miniend/agent/` | Reusable agent commands, tool limits, operational helpers |
| Legacy/archive | current v1 trees and excluded UI/vision code | `legacy/` or `data/archive/` | Compatibility and rollback only; never imported by v2 |
| Trading sessions pipeline (v2) | `TradingTools v2/etl/trades_report/`, `TradingTools v2/miniend/trading_sessions/` | realized in v2 (see pointer above) | Grid CSV + scribe fragments → 12-stage tracer → DB zones + flattened archive docs; stamp-gated live promotion |
| v2 tree enforcement | `TradingTools v2/root_manifest.json`, `.role` markers, `TradingTools v2/tests/test_tree_frozen.py` | realized in v2 | Frozen-tree spec proof (P2.4 gate); S1_FINAL is the spec, the test is the proof |
| v2 documentation | `TradingTools v2/miniend/docs/` (INDEX map); `TradingTools v2/docs/preserved/` (history) | realized in v2 | Operations/rules/areas docs; foundational plan history archive |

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
| Canonical declared paths/data | `architecture/config/data-sources.json` through `architecture/tools/path_data_resolver.py` |
| Stable component meaning | `architecture/ARCHITECTURE.md` and the owning skill's embedded `## Contract` |
| Shared protocols | `architecture/contracts/` | Shared path, seed, navigation, and catalog protocols |
| Canonical instructions | `architecture/INSTRUCTIONS.md` and document metadata |
| Behavioral routing | Project skills such as `db-data-pipeline`, `miniend`, and `raccoon-coach` |
| Current Git changes | Git status and diff, when the project is a repository |

Raw CSV/TXT and Parquet are ingestion or staging inputs, not analytical
sources. Generated data does not live under source directories.

## Canonical Path Resolver

`architecture/config/data-sources.json` declares section-owned aliases and canonical project
resources. `architecture/tools/path_data_resolver.py` resolves them on demand with a
persistent fingerprinted cache; it never scans the whole application.

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" \
  "E:/1TradingApp/architecture/tools/path_data_resolver.py" \
  --section miniend
```

Use `--alias` for one resource, `--refresh` to rebuild, or `--strict` for
stronger validation. Full CLI, Python, cache, and failure instructions live in
`architecture/contracts/PATH_RESOLVER.md`.

## Section Contract Convention

Active section contracts are embedded in the owning skill's `## Contract`
section. The skill is the first authority for ownership, data authority, entry
points, relationships, invariants, and verification.

| File | Role |
|---|---|
| `.hermes/skills/<section>/SKILL.md` | Active section contract plus lean operational behavior |
| `.hermes/skills/<section>/references/operational.md` | Detailed command, schema, troubleshooting, and workflow reference |
| `architecture/contracts/` | Shared protocols, exclusions, and retrieval order |
| `architecture/contracts/PATH_RESOLVER.md` | Canonical path/data resolution protocol |
| `architecture/contracts/SEED_PROTOCOL.md` | Bounded focus-map and seed protocol |
| `architecture/contracts/schemas/` | **Artifact schema registry** — one JSON Schema per artifact shape; validated inside each section's `--check` |
| Section `PLAN.md` / `STATUS.md` | Optional task state while a section is being actively changed |
| `docs/` and `tests/` | Detailed runbooks/schemas and verification evidence when needed |
| `SECTION_ORG_ASSESSMENT.md` (repo root) | **Section adoption blueprint** — the five-phase restructuring procedure, its mechanical gates, the R1–R9 production-readiness scorecard and the seven-verdict tool taxonomy. Required reading before restructuring any `miniend/scripts/<window>_open/` section |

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
3. Open the owning skill and read its embedded `## Contract`.
4. Load that skill's `references/operational.md` only when detailed behavior is needed.
5. Use Git changes as task seeds when Git is available.
6. Generate or request a focus map only when routing or current inventory is unclear.
7. Inspect only the named source files and query a database only when the task concerns its data or schema.
8. Test the bounded change and update `STATUS.md`.

## Development and Git

Coding-task orientation, repository verification, Git search commands, seed
policy, and end-of-task diff/commit rules live in `architecture/DEVELOPMENT.md`.

The repository was initialized by the user. Before using Git, verify the work
tree with the repository gate in `architecture/DEVELOPMENT.md`; do not assume a remote or a
commit history exists.

## Change Protocol

| Change | Update |
|---|---|
| Add an ordinary implementation file | Nothing unless it becomes public or changes ownership |
| Add a command or entry point | Owning skill contract and `architecture/config/data-sources.json` |
| Move a declared path | Owning skill contract, `architecture/config/data-sources.json`, and resolver tests |
| Change active work | Section `STATUS.md` |
| Discover a recurring failure mode | Canonical issue reference |
| Add a database table | Live introspection; update this document only if ownership changes |

## Retrieval Rule

Never pass a complete project inventory to the model. Pass a generated focus
view or a small set of explicitly selected paths. The architecture document
is a floor plan; owning skill contracts are room labels; generated maps are
temporary flashlights.
