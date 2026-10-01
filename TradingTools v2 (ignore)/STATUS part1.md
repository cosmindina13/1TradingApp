# STATUS — TradingTools v2 Data Pipeline

**Last updated:** 2026-09-18 (UTC)
**Current mode:** First compatibility-first proposal ready for user review

## Completed

- Compared the current replay, historical, and performance data lanes.
- Recorded the existing scripts and stage ownership in `PLAN.md`.
- Verified the three database contracts from read-only inspection.
- Defined v2 as an orchestration and observability layer only.
- Made database/table/column/view preservation an explicit acceptance criterion.
- Proposed one parameterized entry point, sidecar manifests, preflight/postflight checks, idempotent reruns, and parity tests.

## Current decision

Proceed only with the first implementation slice after user approval:

1. `SCHEMA_FREEZE.md`
2. `CURRENT_SYSTEM.md`
3. `run_pipeline.py` dry-run and manifest support
4. Read-only schema fingerprint
5. No database writes

## Hard guardrails

- Do not change `TradingTools/data/replaydata.duckdb`.
- Do not change `TradingTools/data/historicaldata.duckdb`.
- Do not change `TradingTools/data/perf.db`.
- Do not rename, merge, split, or add trading-data tables.
- Do not alter existing views or column contracts.
- Use UTC in new documentation and commands.

## Next action

User evaluates the first proposal in `TradingTools v2/PLAN.md`.
