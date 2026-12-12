# render — editing rules
Source: `TradingTools v2/etl/trades_report/stages/render.py` | Pipeline: stage 8 of 8 (also exports trade_row used by wrap) | Test: `tests/test_render_trades_stage.py`

## Responsible for
Render the reduced `## 📊 Trades` markdown table from enriched trades. Pure.

## Input
- trades dicts (trade_num, entry/exit_time, direction, ticks, pnl_usd, potential_ticks_2min, potential_pnl_2min, max_adverse_2min, exit_timing_quality, session_id)

## Adds
- ctx.rendered['trades_md'] text; exports HEADER/SEPARATOR/trade_row shared with wrap

## Edits (mutates in place)
Nothing — same list object, no dict mutation (render SHA == enrich SHA).

## Drops / HELD / failure behaviour
No failure path by design: None/missing/'' numerics render as empty cells; `|` in string cells escaped.

## Output
ctx.rendered['trades_md'] with footer `Total (N trades): <signed 2dp>`.

## Configuration knobs (the only places to tune this script)
| Knob | Where / values |
|---|---|
| Columns (frozen, 11) | #, Entry, Exit, Dir, Ticks, P&L, Pot2m ticks, Pot2m $, MaxAdv2m, ExitQual, Ref (=<session_id>#<trade_num>) |
| Formats | P&L signed 2dp; Pot2m $/MaxAdv2m unsigned 2dp; ticks int if integral else %g; Entry/Exit = text after first T |
| Notes | exactly one: `RENDER rows=<n>` |

## Never does
Never writes files/DB, never re-sorts (normalize order is dict order), never recomputes P&L.
