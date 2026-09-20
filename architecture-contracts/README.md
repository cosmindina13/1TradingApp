---
kind: architecture-contract-hub
status: active
last_audited: 2026-09-20
root: E:/1TradingApp
---

# Architecture Contract Hub

This is the temporary root-level home for the active application contracts.
Keep the contracts here until the v2 layout and ownership boundaries have been
validated by real use. Do not move or split them during this discovery phase.

## Active Contracts

| Contract | Responsibility | Related skill |
|---|---|---|
| `db-data-pipeline.md` | Market-data ingestion, staging, bar construction, and DuckDB verification | `.hermes/skills/db-data-pipeline/SKILL.md` |
| `daily-events.md` | Event measurement, phase classification, and durable research findings | `.hermes/skills/daily-events/SKILL.md` |
| `miniend.md` | Agent-facing commands, query routing, and workflow orchestration | `.hermes/skills/miniend/SKILL.md` |
| `raccoon-coach.md` | Locked live coaching, session startup, and playbook-guided decisions | `.hermes/skills/raccoon-coach/SKILL.md` |

## Explicit Exclusions

- `vision-live` is incomplete and is not an active application section.
- `session-continuity` is not an application section and is not part of this
  active architecture map.

Excluded skills may remain installed, but they must not be presented as active
application ownership or loaded automatically for normal app navigation.

## How an AI Uses This Folder

1. Read `E:/1TradingApp/ARCHITECTURE.md` only when a component boundary or
   data-flow question is unclear.
2. Select the matching contract in this folder.
3. Load the related skill for behavioral rules and run procedures.
4. For coding work, read `E:/1TradingApp/DEVELOPMENT.md` for Git, seeds, and
   end-of-task verification.
5. Read only the exact source files, schema, runbook, or test named by the
   contract. Do not scan the whole project.

## What Belongs in a Contract

- stable purpose and status;
- current and target ownership;
- canonical data locations and authority;
- public entry points;
- relationships with neighboring sections;
- hard invariants and exclusions;
- the AI navigation sequence;
- verification expectations;
- a pointer to the future generated script catalog.

Contracts do not contain a complete file tree, every script description, or a
duplicated copy of a skill. Those details belong in generated catalogs, focused
maps, schemas, runbooks, or source code.

## Future Catalog Policy

See `CATALOG_POLICY.md`. The future catalog is generated from source code and
tests, not manually maintained by the AI. DuckDB stores runtime data and schema;
it is not the source of truth for script documentation.

## Update Rules

- Add or move a contract only after the architecture has been validated.
- Update `INSTRUCTIONS.md` whenever a canonical document is added, moved, or
  retired.
- Update a contract when ownership, entry points, data authority, or hard
  invariants change.
- Do not update it for every ordinary implementation file.
- Keep `PLAN.md` and `STATUS.md` at the root for this architecture-discovery
  task until the contracts are proven.
