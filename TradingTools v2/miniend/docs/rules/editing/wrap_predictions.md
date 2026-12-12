# wrap_predictions — editing rules
Source: `TradingTools v2/etl/trades_report/stages/wrap_predictions.py (table leaf: render.trade_row)` | Pipeline: stage 6 of 8 | Test: `tests/test_wrap_predictions_stage.py`

## Responsible for
Render ctx.predictions + ctx.observations interleaved chronologically as `## 🎯 Predictions` markdown with linked-trade tables and script Facts lines. Pure.

## Input
- trades (trade_num -> row index); ctx.predictions (lock_time, status/status_note passthrough, window raw label, prediction, rationale, key_levels, scenario, risk_plan, rules_checked, outcome, trade_ids, overflow_count); ctx.observations (start/end_time, window, status/status_note, user_read, locked_read, key_levels, interpretation, scenario, risk_plan, rules_checked, outcome, expected_count, trade_ids)

## Adds
- ctx.rendered['predictions_md'] text (absent when no blocks)
- ctx.notes WRAP lines (+ duplicate-shared notes)

## Edits (mutates in place)
Nothing — same trades list, prediction/observation dicts never mutated (wrap SHA == enrich SHA). ctx.rendered/notes/held only.

## Drops / HELD / failure behaviour
- Unknown trade_id -> held {prediction#<n>/trade#<id> | observation/<start>/trade#<id>, trade_num not in session} + `⚠ trade #<id> not in session` line in block
- Trade without exit_price: no Facts fragment for it (still counted in k/W/L)

## Output
ctx.rendered['predictions_md']; orchestrator writes the file.

## Configuration knobs (the only places to tune this script)
| Knob | Where / values |
|---|---|
| Window rule (owner 2026-12-12) | **Window:** script section from lock clock FIRST (7-9am…1-2:30pm via loader window_for_lock) + source label in parens when present/different (`7-9am (London Open)`); outside 07:00-14:30 clamps to nearest section (pre-7 -> 7-9am, post-14:30 -> 1-2:30pm) so EVERY line leads with a section; label==section or N/A not repeated |
| Status line | passthrough as stored (loader canonicalizes fragment path); obs blocks render Status when present, Outcome when present (unified template) |
| Facts line | script-computed: net/W/L over FOUND linked trades + per-trade exit@price fragments (thousands commas); verdict prose is never written by the script |
| Numbering | predictions renumbered 1..N by (lock_time, input order) at render; observations unnumbered; same-lock ties: predictions before observations |
| Optional lines | rendered only when present/non-empty; Linked block only when trade_ids non-empty; +N more in window line from overflow_count |

## Never does
Never writes files/DB, never scores, never mutates dicts, never invents a verdict/window/status.
