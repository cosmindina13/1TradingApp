# commit_trades (leaf) — editing rules
Source: `TradingTools v2/etl/trades_report/commit_trades.py` | Pipeline: leaf used by commit stage; CLI writes LIVE perf.db | Test: `tests/test_legacy_index_pipeline.py (db_commit + idempotent recommit)`

## Responsible for
Insert reviewed trade dicts into perf.db tables: trades, rule_violations, trade_patterns, sessions (basic stats); Step 9 zones: session_blocks/lessons/unclassified_blocks DDL (create_block_schema, single DDL home) + commit_blocks + commit_unclassified + commit_metrics/create_metrics_schema (metrics/daily_sessions DDL copied from live schema).

## Input
- trades list of dicts (session_id, trade_num required — KeyError if absent); conn to a perf.db copy or live DB; replace flag

## Adds
- trades rows (INSERT OR REPLACE, 26 cols; rules/patterns JSON-text cols or NULL when empty)
- rule_violations rows per rules_violated (severity + cost computed here)
- trade_patterns rows per pattern_tags
- sessions row per session_id: session_name/date/instrument (from session_id split)/total/wins/losses/net_pnl/created/updated ONLY (win_rate/gross/profit_factor etc. stay NULL until session_aggregator)

## Edits (mutates in place)
- replace=True: DELETE same session_id+trade_num first (child-row cleanup contract is owned by the legacy test path)
- sessions: DELETE existing session_name then INSERT fresh

## Drops / HELD / failure behaviour
Missing session_id/trade_num raises KeyError (caller aborts). grade='' / exit_type='Entry' rows only insert because live perf.db schema lacks the CHECKs in create_trades_schema.py — fresh-schema trap, see legacy doc.

## Output
Returns count committed (len(trades)). CLI main prints per-session summary.

## Configuration knobs (the only places to tune this script)
| Knob | Where / values |
|---|---|
| VIOLATION_SEVERITY | dict in code: critical/major/minor by rule id (default minor) |
| VIOLATION_COST_MULTIPLIER | critical 1.0, major 0.75, minor 0.5; entry rules cost=|MAE|*mult, others |P&L|*mult |
| rules parsing | parse_json_list: JSON list/string or comma fallback |
| CLI main | python commit_trades.py reviewed_trades.json [--replace] -> writes LIVE PERF_DB from _paths (NOT the tracer test copy) |

## Never does
Never creates schema (create_trades_schema owns DDL), never commits predictions/observations, never computes session metrics beyond basic counts.
