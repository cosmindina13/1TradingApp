# normalize — editing rules
Source: `TradingTools v2/etl/trades_report/stages/normalize.py (leaf helper: csv_to_index_md.make_fingerprint)` | Pipeline: stage 3 of 8 | Test: `tests via tracer golden + legacy pipeline`

## Responsible for
Canonicalize the trade list for one session date: session_id override, HELD exclusion, dedupe, sort, renumber.

## Input
- trades from parse (dicts in place); ctx.date

## Adds
- ctx.notes: SESSION_FILENAME census BEFORE override; DEDUPE removed fp=.. per duplicate
- ctx.held entry per wrong-date trade

## Edits (mutates in place)
- `session_id` overwritten to `<entry_time date>_NQ` on every dict (filename-derived ids are wrong by design of the export names)
- list order: sorted by entry_time
- `trade_num` renumbered 1..N (contiguity asserted)

## Drops / HELD / failure behaviour
Wrong-date trades excluded (held fingerprint uses post-override dict). Duplicates removed keep-first-seen by fingerprint.

## Output
New list (same dicts). PipelineError if fingerprint uniqueness violated after dedupe or renumber contiguity fails.

## Configuration knobs (the only places to tune this script)
| Knob | Where / values |
|---|---|
| Session id rule | `%s_NQ` % entry_time[:10] — hardcoded suffix NQ in code |
| Dedupe key | csv_to_index_md.make_fingerprint(trade) |
| Order of ops | fixed a-f in docstring; do not reorder (fingerprint must be post-override) |

## Never does
Never parses files, never touches prices/P&L, never merges sessions across dates.
