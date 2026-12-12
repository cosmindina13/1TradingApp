# enrich — editing rules
Source: `TradingTools v2/etl/trades_report/stages/enrich.py (leaf: csv_to_index_md.enrich_exit_quality)` | Pipeline: stage 4 of 8 | Test: `tests via tracer golden (enrich sha)`

## Responsible for
Add DuckDB replay exit-quality metrics to each trade. Never aborts the tracer.

## Input
- trades; ctx.replay_db (DuckDB path, opened read_only=True)

## Adds
- potential_ticks_2min, potential_pnl_2min, max_adverse_2min, exit_timing_quality on every trade (leaf-computed)

## Edits (mutates in place)
- Those 4 fields in place. On ANY exception: snapshot restored key-for-key (fields left as parse left them) + verbatim traceback appended to ctx.notes.

## Drops / HELD / failure behaviour
Failure is non-fatal by design (note `ENRICH failed: ...` + traceback); stage always returns trades.

## Output
Same trades list.

## Configuration knobs (the only places to tune this script)
| Knob | Where / values |
|---|---|
| ENRICH_FIELDS | the 4 field names above (tuple in code) |
| Failure policy | snapshot/restore; missing duckdb module counts as failure |
| Metric definitions | csv_to_index_md.enrich_exit_quality — see leaf doc |

## Never does
Never writes DuckDB, never drops trades, never invents values on failure.
