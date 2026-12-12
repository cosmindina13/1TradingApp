# Slice S02
Area: TradingTools v2/etl/trades_report/ (root files only; subdirs `stages/` and `__pycache__/` excluded)
Date: 2026-12-12 UTC
Status: candidate — **COORDINATOR VERIFIED 2026-12-12** (file list complete 18/18 vs disk; docstring quotes spot-checked verbatim; discrepancies confirmed true). Coordinator note: upload_reports.py docstring's stage list predates sweep/verify/handoff — code truth is stages/__init__.py STAGE_ORDER (12 stages).

## Census

| path | type | purpose | evidence |
|---|---|---|---|
| commit_trades.py | file | Commits reviewed trades to perf.db (trades, rule violations, patterns, session metadata) | docstring: "Commit reviewed trades to perf.db." |
| config.yaml | file | Central configuration for the trades report pipeline (data sources, DB paths, cost multipliers) | top comment: "# Trades Report Pipeline Configuration" |
| create_trades_schema.py | file | Creates/migrates trades, rule_violations, trade_patterns, sessions tables in perf.db (idempotent) | docstring: "Create/migrate the trades, rule_violations, trade_patterns, and sessions tables in perf.db." |
| csv_to_index_md.py | file | Converts NinjaTrader Grid CSV to Trading_Index.md format (fingerprint-merge preserving manual edits) | docstring: "Convert NinjaTrader Grid CSV to Trading_Index.md format." |
| export_normalized_fills.py | file | Exports every trade into the canonical shape as staging files only (never writes any DB) | docstring: "export_normalized_fills.py — export every trade into the canonical shape as a staging FILE." + "NOTHING IS WRITTEN TO ANY DATABASE." |
| golden_2026-11-26.json | file | NO SOURCE FOUND | (JSON data; no docstring/comment — contains date, session_id, count, pnl, stage_sha map) |
| migrate_index_md.py | file | Migrates historical trades from Trading_Index.md into perf.db (parses markdown tables, enriches with exit-quality metrics, outputs JSON for commit_trades.py) | docstring: "Migrate historical trades from Trading_Index.md into perf.db." |
| migrated_trades.json | file | NO SOURCE FOUND | (JSON data; no docstring/comment — trade rows with session_id, prices, grade, exit quality) |
| parse_grid_csv.py | file | Parses NinjaTrader Grid CSV export and enriches with bar data context (BST→UTC, derived metrics, 15-sec bar exit scanning) | docstring: "Parse NinjaTrader Grid CSV export and enrich with bar data context." |
| PLAN.md | file | Feasibility plan for automated rule violation detection (which rules are auto-detectable vs. human-judgment) | title: "# Automated Rule Violation Detection — Feasibility Plan" |
| README.md | file | Overview and file map of the trades report pipeline (CSV + Trading_Index.md sources into perf.db) | title: "# Trades Report Pipeline — `TradingTools/etl/trades_report/`" |
| review_trades.py | file | Manual CLI review of enriched trades (grade, rules followed/violated, pattern tags, notes, confidence) | docstring: "Manual CLI review of enriched trades." |
| serialize.py | file | The one canonical serialization for S7 stage snapshots (sorted-key JSON, utf-8, no indent, no trailing newline) | docstring: "The ONE canonical serialization for S7 stage snapshots." |
| session_aggregator.py | file | Aggregates session-level metrics from individual trades in perf.db (P&L, win rate, profit factor, violations, patterns) | docstring: "Aggregate session-level metrics from individual trades in perf.db." |
| session_queries.py | file | Database query functions for session and trade data against perf.db | docstring: "Session Queries — Database query functions for session and trade data." |
| trade_format_filter.py | file | Canonicalises every trade to ONE shape before anything enters the DB; writes a report, never the DB | docstring: "trade_format_filter.py — canonicalise every trade to ONE shape before anything enters the DB." + "It NEVER writes to the DB." |
| upload_reports.py | file | S7 orchestrator + CLI — the only entrypoint; runs fixed stage order parse→normalize→enrich→segment_predictions→wrap_predictions→commit→assemble→render with per-stage canonical snapshots | docstring: "S7 thinnest vertical tracer -- orchestrator + CLI (the ONLY entrypoint)." |
| upload_session.py | file | One command: full pipeline (golden-pass gate) + DB upload + flattened archive; live write requires explicit --stamp | docstring: "upload_session — ONE command: full pipeline + DB upload + flattened archive." |

## Discrepancies / uncertain

- `parse_grid_csv.py`, `session_aggregator.py`, `session_queries.py`: their module docstrings contain lines that look like imports (`import sys`, `from pathlib import Path`, `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))`, `import _paths`) as *text inside the docstring*; the real imports are duplicated after the docstring (e.g. parse_grid_csv.py line 19/35, session_aggregator.py line 19/33, session_queries.py line 21/32). Purposes were quoted from the docstring prose, not the embedded import text.
- `golden_2026-11-26.json` and `migrated_trades.json` are JSON data files with no docstring or top comment — `NO SOURCE FOUND` (purpose not asserted).
- README.md header references the v1 path `TradingTools/etl/trades_report/` (no "v2"), and its file map lists `enriched_trades.json` and `reviewed_trades.json`, which do not exist as root files in this folder (they are intermediate artifacts, not present on disk).
- config.yaml contains stale v1 paths (`E:/1TradingApp/TradingTools/...` instead of `TradingTools v2/`).
