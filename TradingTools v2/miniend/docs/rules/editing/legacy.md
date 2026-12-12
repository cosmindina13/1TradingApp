# legacy scripts (not in tracer order) — editing rules
Source: `TradingTools v2/etl/trades_report/{migrate_index_md,review_trades,create_trades_schema,session_aggregator,parse_grid_csv}.py` | Pipeline: legacy Trading_Index pipeline (BUILD_LOG 26), Step 9 frozen target | Test: `tests/test_legacy_index_pipeline.py`

## Responsible for
The pre-tracer route: Trading_Index MD <-> dicts <-> perf.db, manual review grading, schema DDL, session metrics aggregation.

## Input
- migrate_index_md: Trading_Index.md tables (incl. manual grades/rules/patterns) -> reviewed dicts/JSON, enriches exit quality from DuckDB; --commit [--replace] hands to commit_trades
- review_trades: manual CLI grading of enriched trades (grade, rules followed/violated, patterns, notes, confidence) — no automatic rule detection
- create_trades_schema: CREATE/ALTER trades, rule_violations, trade_patterns, sessions (idempotent)
- session_aggregator: perf.db trades grouped by session -> metrics table rows (win rate, profit factor, violation costs, distributions, phase breakdown)
- parse_grid_csv: Grid CSV -> enriched_trades.json for review_trades

## Adds
Legacy DB/files only; the tracer never calls these except commit_trades leaf + csv_to_index_md utilities.

## Edits (mutates in place)
Legacy test PASS is the contract (21-col index, canonical session_id end-to-end, idempotent recommit).

## Drops / HELD / failure behaviour
—

## Output
Legacy artifacts under miniend/processed/reconciliation/legacy_index_test/.

## Configuration knobs (the only places to tune this script)
| Knob | Where / values |
|---|---|
| KNOWN TRAP (fresh DB) | create_trades_schema fresh `sessions` uses session_id PK while commit_trades writes session_name; its trades CHECKs reject grade='' and exit_type='Entry' — import is only proven against a copy of existing perf.db. Fix before any fresh-DB/Step 9 use. |
| metrics/daily_sessions tables | exist in perf.db; tracer commit does NOT populate them (aggregator/presession work, queue items) |

## Never does
Never run legacy commit paths against live perf.db without owner stamp.
