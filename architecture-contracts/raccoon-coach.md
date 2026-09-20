---
kind: section-contract
section: raccoon-coach
status: active-v1
last_audited: 2026-09-20
skill: E:/1TradingApp/.hermes/skills/raccoon-coach/SKILL.md
architecture: E:/1TradingApp/ARCHITECTURE.md
development: E:/1TradingApp/DEVELOPMENT.md
---

# raccoon-coach Contract

## Purpose

Own the locked live-coaching workflow: session startup, UTC time locking,
future-data prevention, playbook-guided questions, trade scans, and decision
support. The coach interprets verified context; it does not predict the future.

## Current Locations

- Canonical skill: `E:/1TradingApp/.hermes/skills/raccoon-coach/SKILL.md`
- Locked query tool: `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/_raccoon_query.py`
- Session startup: `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/session_startup.py`
- Playbooks: `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/`
- Trade index: `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/Trading_Index.md`
- Performance authority: `E:/1TradingApp/TradingTools/data/perf.db`
- Market-data authority: `E:/1TradingApp/TradingTools/data/replaydata.duckdb`

## Data Map

| Need | Authority | Rule |
|---|---|---|
| Open-trade and session state | `perf.db` plus declared session context | Lock to the user-provided UTC timestamp |
| Bars and levels | `replaydata.duckdb` | Never read bars after the lock time |
| Playbook rules | `TradingWorkflow/` Markdown | Read only the sections needed for the current decision |
| Trade uploads | `Trading_Index.md` and the import pipeline | Never manually parse around the pipeline |

## Owns

- UTC session-start protocol;
- live lock and no-future-data enforcement;
- guided coaching questions before opinion;
- playbook and rule-book references;
- locked trade scans and decision-support framing;
- session-context preparation.

## Does Not Own

- market-data ingestion or bar construction;
- DuckDB or `perf.db` schema ownership;
- event-research algorithms;
- vision capture or chart interpretation;
- automatic trade execution or financial guarantees.

## AI Procedure

1. Load `raccoon-coach` for live behavior and hard locks.
2. Read this contract for data authority and section boundaries.
3. Confirm the UTC date and lock timestamp before querying anything.
4. Use `_raccoon_query.py` for bar context and the declared session tool for
   startup; do not create a new per-trade script.
5. Read only the relevant playbook sections.
6. Ask guiding questions before offering the raccoon opinion.
7. Record the verified result in the session record or active task status.

## Relationships

- `miniend` provides command and query orchestration.
- `db-data-pipeline` supplies canonical market-data stores.
- `daily-events` can provide verified event context, not a coaching decision.
- `project-structure` routes architecture questions; it does not own coaching.

## Exclusions

`vision-live` is incomplete and is not an active section. Do not add vision
ownership or automatic vision routing to this contract. `session-continuity` is
not an application section and is not part of this hub.

## Future Catalog

The generated catalog should identify the locked query entry point, startup
tool, playbook references, data stores, and tests. It must not duplicate the
coaching procedure already held by the skill. See `CATALOG_POLICY.md`.

## Verification

A live-coaching result is complete only when the date and lock time are
explicit, no future bars or outcomes are exposed, the data source is named, and
the response distinguishes observed facts from coaching interpretation.
