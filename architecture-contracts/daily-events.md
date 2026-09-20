---
kind: section-contract
section: daily-events
status: active-research-v1
last_audited: 2026-09-20
skill: E:/1TradingApp/.hermes/skills/daily-events/SKILL.md
architecture: E:/1TradingApp/ARCHITECTURE.md
development: E:/1TradingApp/DEVELOPMENT.md
---

# daily-events Contract

## Purpose

Own repeatable market-event measurement, phase classification, and durable
research findings. This section answers what happened and how often; it does
not make live trading decisions.

## Current Locations

- Event scripts: `E:/1TradingApp/TradingTools/miniend/scripts/`
- 09:00 research scripts: `E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open/`
- Event schedule: `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Daily_Events_UTC.md`
- Event checklist: `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/event-list.md`
- Findings: `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/findings/`
- Canonical skill: `E:/1TradingApp/.hermes/skills/daily-events/SKILL.md`

The current scripts are v1 research candidates. A path being listed here does
not prove that every script is complete, tested, or safe to run.

## Data Map

| Input | Source | Use |
|---|---|---|
| Replay bars | `TradingTools/data/replaydata.duckdb` | Primary market-data source |
| Historical bars | `TradingTools/data/historicaldata.duckdb` | Historical comparison |
| Event specifications | Skill and event scripts | Windows, phases, thresholds |
| Findings | `TradingWorkflow/.../findings/` | Durable research notes |

`perf.db` is not the primary event-measurement source. It may provide trade
context only when a research question explicitly joins performance to an event.

## Owns

- event windows and phase definitions;
- measurement engines across 1-minute, 15-second, and 5-second bars;
- normalized event timelines;
- phase classification and aggregate statistics;
- durable findings with dates, assumptions, and limitations.

## Does Not Own

- live coaching or exit decisions;
- market-data ingestion and bar construction;
- `perf.db` ownership;
- vision capture;
- a permanent claim that a pattern is predictive without validation.

## AI Procedure

1. Load `daily-events` for event behavior and time-window rules.
2. Read this contract to choose the research boundary and data source.
3. Read the exact event script and its current `PLAN.md`/`STATUS.md` when one
   exists.
4. Run the smallest date/bar-resolution experiment needed.
5. Preserve raw measurements separately from interpretation.
6. Record the result and limitations in the relevant finding or task status.

## Relationships

- `db-data-pipeline` supplies canonical bars.
- `miniend` provides query entry points and research orchestration.
- `raccoon-coach` may consume a verified event result as context, but the event
  section does not coach the trade.
- `project-structure` routes architecture questions; it does not own research.

## Future Catalog

Do not manually duplicate all event scripts in this contract. The generated
catalog should mark each script as verified, candidate, legacy, or excluded and
link its tests and data dependencies. See `CATALOG_POLICY.md` in this folder.

## Verification

Use UTC dates and explicit bar resolutions. A result is not complete until the
command, date range, source database, output counts, and classification rules
are recorded. Never treat a single session as proof of a recurring event.
