# assemble — editing rules
Source: `TradingTools v2/etl/trades_report/stages/assemble.py` | Pipeline: stage 8 of 9 (after commit, before render) | Test: `tests/test_assemble_stage.py`

## Responsible for
Group trades + unified blocks by clock section/region and build one combined archived doc per section (`ctx.rendered["section_docs"]`); orchestrator writes them to `miniend/trading_sessions/<date>/archive/`.

## Input
- trades (entry_time, trade_num, pnl_usd, session_id); ctx.predictions + ctx.observations (post-segment `trade_ids`); ctx.date fallback for naming

## Adds
- `section_docs` dict: filename `<date>_<REGION>_<section>.md` -> markdown (header · Measured Facts HELD pointer · section blocks via wrap renderers with wrap claim numbering · section trades table via render.trade_row · Arithmetic line: section net + day net, script-computed)
- Flattened day doc: `day_doc_name` (`<date>_NQ_day.md`) + `day_doc` (all blocks chronological, tokens last · full trades table via render_markdown · day arithmetic) — orchestrator writes it to `archive/` (the ONE archive file); section docs go to `sections/`
- ctx.notes `ASSEMBLE <file> trades=<n> blocks=<n> net=<signed>` per file

## Edits (mutates in place)
Nothing — same trades list returned, no dict mutated (pure leaf).

## Drops / HELD / failure behaviour
No drops: token blocks (POST-SESSION/N/A) group under the `post-session` section (EU). Measured Facts prints a HELD pointer to `sessions.presession_text` (no producer yet). Empty input -> empty `section_docs` + no ASSEMBLE notes.

## Output
`ctx.rendered["section_docs"]`; orchestrator writes `archive/` files at `--through assemble|render|all`.

## Configuration knobs (the only places to tune this script)
| Knob | Where / values |
|---|---|
| Section ranges + clamp | load_predictions.window_for_lock (07:00–14:30) + nearest-section clamp (same rule as wrap Window) |
| Region rule (owner 2026-12-12) | EU for clocks < 14:30 (MID merged into EU), US from 14:30; token blocks -> EU post-session |
| Section order | `_SECTION_ORDER` in code (7-9am … 1-2:30pm, post-session last) |
| Filename | `<date>_<REGION>_<section>.md` in code; DB session_id stays `<date>_NQ` |

## Never does
Never writes files itself (orchestrator sinks), never touches DB, never invents Measured Facts/Lessons content, never renumbers claims (wrap numbering reused).
