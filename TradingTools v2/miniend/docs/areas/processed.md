# processed — miniend area doc
Status: CURRENT (2026-12-12, BUILD_LOG 44) · Area path: `TradingTools v2/miniend/processed/` · Template: Purpose · Contents · Inputs · Outputs · Scripts · Rules · Verify (same in every area)

## Purpose
Working/output area between raw evidence and archived sessions: tracer snapshots, TEST database copies, reconciliation and test artifacts. Everything here is regenerable by re-running the pipeline.

## Contents
| Path | What it holds |
|---|---|
| `reconciliation/<date>_tracer/` | tracer `<out>`: `snapshots/<stage>.json` (canonical bytes + SHA per stage), `test_perf.db` (TEST copy — never live) |
| `reconciliation/legacy_index_test/` | legacy pipeline test artifacts (Trading_Index_test.md, test db, snapshot) |
| `journal/<date>/` | session journal dirs (2026-11-24, 2026-11-25) — future producer |
| `fills/, findings/, observations/` | consolidation dirs (2026-12-10), currently empty — future producers |

## Inputs
- snapshots + test DBs written by upload_reports/commit stages
- journal/findings: no producer wired yet

## Outputs
Regenerable pipeline evidence. Safe to delete a `<date>_tracer` dir and rebuild it by re-running.

## Scripts responsible
- - [upload_reports](../rules/editing/upload_reports.md) owns `<out>` layout + snapshots
- - [commit](../rules/editing/commit.md) owns test_perf.db (TEST copy only)
  - [verify](../rules/editing/verify.md) cross-checks TEST db census vs ctx (read-only)

## Rules
- - `test_perf.db` is NEVER the live database — live is `TradingTools v2/data/duckdb/perf.db`, written only by upload_session --target live --stamp
- - Snapshot SHAs are the golden evidence chain; do not hand-edit snapshot JSON

## Verify
Run tests in `TradingTools v2/tests/` (all PASS expected); re-run tracer and compare snapshot SHAs to `golden_<date>.json`.
