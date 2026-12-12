# parse — editing rules
Source: `TradingTools v2/etl/trades_report/stages/parse.py (leaf: csv_to_index_md.parse_csv)` | Pipeline: stage 1 of 8 | Test: `tests via tracer golden (parse sha)`

## Responsible for
Turn Grid CSV files into raw trade dicts, one parse per sorted path, concatenated in file order.

## Input
- ctx.csv_paths (sorted inside run); ctx.date only for the no-paths error

## Adds
- One dict per CSV trade row (29 keys on 11-26: session_id(filename-derived), trade_num, entry/exit_time ISO, direction, entry/exit_price, qty, ticks, pnl_usd+profit duplicate, commission_usd, exit_type, duration_sec, mae_usd, mfe_usd, grade='', rules_followed=[], rules_violated=[], pattern_tags=[], notes='', confidence=0.5, instrument, entry_name, exit_name, exit_timing_quality/max_adverse_2min/potential_* = None)
- ctx.notes `FILE <name> count=<n> pnl=<sum>` per file

## Edits (mutates in place)
Nothing — dicts are the leaf's pure output, no field rewritten (golden parse SHA depends on it).

## Drops / HELD / failure behaviour
Empty path list -> PipelineError. CSV columns with no dict key are dropped by the leaf (see csv_to_index_md doc): Account, Strategy, Cum. net profit, Clearing/Exchange/IP/NFA Fee, ETD, Bars.

## Output
List of trade dicts (new list).

## Configuration knobs (the only places to tune this script)
| Knob | Where / values |
|---|---|
| CSV parsing/mapping | NOT here — csv_to_index_md.parse_csv (see csv leaf doc) |
| File order | sorted(ctx.csv_paths), concatenated; normalize re-sorts later |

## Never does
Never adds provenance keys to rows; never dedupes/sorts/renumbers (normalize owns that).
