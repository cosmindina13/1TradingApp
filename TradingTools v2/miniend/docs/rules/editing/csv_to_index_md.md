# csv_to_index_md (leaf) — editing rules
Source: `TradingTools v2/etl/trades_report/csv_to_index_md.py` | Pipeline: leaf used by parse / normalize / enrich (+ legacy CLI) | Test: `tests/test_legacy_index_pipeline.py`

## Responsible for
Grid CSV -> trade dicts, fingerprinting, DuckDB exit-quality enrichment, and Trading_Index MD read/write utilities.

## Input
- parse_csv(filepath): Grid CSV rows (see parse doc for the 29 output keys)
- make_fingerprint(trade): dedupe key (post-override dict)
- enrich_exit_quality(trades, duckdb_conn): fills the 4 enrich fields from replay bars

## Adds
- parse_csv dicts (drops CSV cols with no key: Account, Strategy, Cum. net profit, Clearing/Exchange/IP/NFA Fee, ETD, Bars; keeps instrument/entry_name/exit_name/profit in dict even though DB has no column for them)
- Legacy utilities: parse_index_md/parse_full_index_md (21-col MD -> dicts), parse_pattern_tags/parse_trade_refs, format_trade_row/write_index_md (dicts -> Trading_Index MD), clean_money/parse_timestamp/session-suffix helpers, find_latest_csv, main() CLI

## Edits (mutates in place)
enrich_exit_quality mutates the 4 enrich fields in place when called by the enrich stage.

## Drops / HELD / failure behaviour
CSV parse errors propagate to caller (parse stage has no per-file catch).

## Output
Tracer: dicts + enrich fields. Legacy CLI: Trading_Index MD files / JSON per main().

## Configuration knobs (the only places to tune this script)
| Knob | Where / values |
|---|---|
| Tracer-used functions ONLY | parse_csv, make_fingerprint, enrich_exit_quality |
| Legacy-only functions | parse_index_md, parse_full_index_md, parse_pattern_tags, parse_trade_refs, format_trade_row, write_index_md, find_latest_csv, main — used by legacy pipeline, not tracer stages |

## Never does
Never writes DB itself; enrich never writes DuckDB (caller opens read-only).
