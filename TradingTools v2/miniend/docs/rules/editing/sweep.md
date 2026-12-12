# sweep — editing rules
Source: `TradingTools v2/etl/trades_report/stages/sweep.py` | Pipeline: stage 4 (after normalize, before enrich) | Test: `tests/test_sweep_stage.py`

## Responsible for
Final auto-grid sweep (S7 §8 stage 1): re-parse the incoming Grid CSVs and fingerprint-compare against the current normalized trades. NEW rows (in CSV, not in pipeline) and MISSING rows (in pipeline, not in CSV) become HELD entries — merging is never done here; merging = rerun the full pipeline (idempotent replace).

## Input
- ctx.csv_paths (same paths parse consumed), ctx.date, current trades (post-normalize session override)

## Adds
- HELD entries `sweep/<fingerprint>` with reason `sweep: new grid rows not in pipeline — rerun full pipeline` / `sweep: pipeline trade has no incoming CSV row`
- Note `SWEEP incoming=<n> current=<n> new=<n> missing=<n> other_date=<n>`

## Edits (mutates in place)
Nothing in trades (returns same list object). Other-date incoming rows excluded exactly like normalize (counted in the note).

## Drops / HELD / failure behaviour
Delta is HELD, never silently merged or dropped. Pure core: `delta_report(current_fps, incoming_fps) -> (new, missing)`.

## Output
ctx.held + ctx.notes only; snapshot `snapshots/sweep.json` (trades unchanged).

## Configuration knobs (the only places to tune this script)
| Knob | Where / values |
|---|---|
| Fingerprint | `csv_to_index_md.make_fingerprint` (session_id, entry_time, entry_price, exit_price, direction) — shared with normalize, never fork a copy |
| Session override | `session_id = <ctx.date>_NQ` applied to re-parsed rows before fingerprinting (mirrors normalize) |

## Never does
Never merges new rows into trades; never writes files/DB; never invents rows.
