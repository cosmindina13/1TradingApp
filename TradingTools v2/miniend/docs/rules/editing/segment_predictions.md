# segment_predictions — editing rules
Source: `TradingTools v2/etl/trades_report/stages/segment_predictions.py` | Pipeline: stage 5 of 8 | Test: `tests/test_segment_predictions_stage.py`

## Responsible for
Link trades to blocks: claim blocks by evidence window (cap+expiry), observation blocks by time sector (uncapped). Policy follows the loader's list placement (claim-bearing -> predictions, pure observation -> observations).

## Input
- trades (entry_time, trade_num); ctx.predictions (auto = trade_ids key ABSENT; explicit even [] always wins); ctx.observations (start_time/end_time/expected_count)
- pred-meta overrides on predictions: lock_start, outcome_at, planned_direction, max_trades, trade_ids

## Adds
- prediction `trade_ids` (sorted ints) + `overflow_count` (only when overflow non-empty); observation `trade_ids` (sector, uncapped)
- ctx.notes SEGMENT/OBSERVE lines (frozen formats in docstring)

## Edits (mutates in place)
- Auto prediction/observation dicts only: trade_ids (+overflow_count). Predictions list order untouched (sorted copy for windows).

## Drops / HELD / failure behaviour
- Observation bad start_time -> held {observation/<start>, bad start_time} + bad-start note, block skipped for linkage
- Observation expected_count mismatch -> held count mismatch (block still linked/rendered)
- Trades never mutated/dropped; empty predictions+observations -> single `SEGMENT predictions=0 assigned=0` note

## Output
Same trades list object.

## Configuration knobs (the only places to tune this script)
| Knob | Where / values |
|---|---|
| DEFAULT_EXPIRY_MINUTES | 15 (expiry from raw lock by ENTRY time; outcome_at does NOT extend) |
| DEFAULT_MAX_TRADES | 3 (per-prediction int>=1 max_trades overrides; explicit lists exempt) |
| TOLERANCE_SEC | 60s on minute-precision (HH:MM) lock/outcome edges; none for HH:MM:SS |
| Claim window | [eff_start, min(next eff_start, outcome_at_eff)); primary = min(full_end, expiry); overflow = candidates outside primary |
| Observation sector | [start-60s?, end minute inclusive] or [t, t+15min) if no end_time; no cap |
| Flags (notes only) | expired, capped, tail, direction-mismatch:<ids>; boundary = linked via tolerance before raw lock |

## Never does
Never mutates trades, never scores CONFIRMED/WRONG, never renders, never un-links explicit trade_ids.
