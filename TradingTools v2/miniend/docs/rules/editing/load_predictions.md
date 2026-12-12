# load_predictions — editing rules
Source: `TradingTools v2/etl/trades_report/stages/load_predictions.py` | Pipeline: stage 2 of 8 (after parse) | Test: `tests/test_load_predictions_stage.py`

## Responsible for
Parse scribe MD fragments into unified prediction/observation dicts in ctx — the ONLY place block type is decided (heading + Status gates).

## Input
- ctx.fragment_paths (list[str]); empty/absent -> ctx.predictions untouched, trades returned unchanged (same object)
- Fragment files: `### Prediction #N — HH:MM UTC (window)` blocks and `### 🕕 HH:MM[–HH:MM] UTC — Observation logged` blocks, labeled lines, optional pred-meta footer

## Adds
- ctx.predictions: {lock_time, window?, status(canonical icon+word), status_note?, prediction, rationale?, key_levels?, scenario?, risk_plan?, rules_checked?, outcome?, footer keys?}
- ctx.observations: {start_time, end_time?, window?, user_read?, locked_read?, interpretation?, rationale?, key_levels?, scenario?, risk_plan?, rules_checked?, outcome?, status(default 🕕 OBSERVATION), status_note?, expected_count?, trade_ids(added later by segment)}
- ctx.notes `LOAD predictions=<n> sources=<files attempted>`

## Edits (mutates in place)
ctx.predictions/ctx.observations/ctx.held/ctx.notes only. Trades list/dicts untouched.

## Drops / HELD / failure behaviour
- Missing/unreadable file -> held {load:<path>, missing file}, continue
- Prediction block missing lock_time/status/prediction -> held {load:<path>#<N>, missing <field>}, block skipped
- Bad pred-meta JSON -> held {load:<path>#<N>, bad pred-meta}, footer ignored
- UNIFIED STATUS GATES (owner 2026-12-12): 🕕 block with **Prediction:** + claim/no status -> PROMOTED to predictions (rationale=user_read fallback, scenario=interpretation fallback, end_time dropped)
- 🕕 block with **Prediction:** + observation status -> held `observation status with prediction`
- 🕕 block with claim status + no Prediction -> held `claim status without prediction`
- Prediction heading + observation status -> held `observation status on prediction block`
- Loose 🕕 headings parse too (owner 2026-12-12): date-prefixed ranges (`2026-11-26 10:00-10:05`) and token headings (`POST-SESSION` -> default 🌙 POST-SESSION; `N/A` with N/A reads -> ⚪ FILLS ONLY, else 🕕). Token blocks get no sector linkage in segment (`flags=no-start`, no HELD spam). 11-26 fixture now parses 17/17 observations (was 9/17)
- Append-stub routing (owner option (c), BUILD_LOG 45): blocks with N/A user/locked reads + `<N> new grid fill(s) appended to the Trades table (...); session totals updated` interpretation route to `ctx.unclassified` -> DB `unclassified_blocks`, never rendered as observations (11-26: 6 stubs incl. timed 09:41; substantive N/A-read blocks never match)
- Kind routing (BUILD_LOG 48): `**Kind:** handoff` blocks route to `ctx.handoff` (stage 10 writes the journal handoff doc) — never observations, never DB blocks
- Source label dropped on observations; pred-meta keys other than the 5 passthrough keys dropped; check_routes stray Time/Lock/Source/User's read etc. on prediction blocks

## Output
ctx.predictions (file order), ctx.observations; trades returned same object.

## Configuration knobs (the only places to tune this script)
| Knob | Where / values |
|---|---|
| Status vocabulary | CLAIM: ⏳ PENDING (legacy ⏸️ OBSERVING + bare PENDING normalize here), ✅ CONFIRMED, ⚠️ PARTIAL, ❌ WRONG — scored, REQUIRE Prediction line |
|  | OBSERVATION: 🕕 OBSERVATION, ⏸️ NO ACTION, 🌙 POST-SESSION, ⚪ FILLS ONLY — unscored, sector linkage; unknown status words pass through unchanged |
| Labeled lines | Status:, Prediction (≤10/≤15 words): / Prediction:, Entry rationale:, Key levels:, Scenario:/Scenario analysis:, Risk plan:, Rules checked:, Outcome:, Lock:, Time:, Window:, User's read:, Locked read:, Interpretation:, Source: (both plain and **bold** forms) |
| pred-meta footer | only lock_start, outcome_at, planned_direction, max_trades, trade_ids pass through |
| Window fallback | heading (window) else window_for_lock ranges 7-9am/9-10am/10-11am/11-12am/12-1pm/1-2:30pm (07:00-14:30); wrap later clamps outside hours (see wrap doc) |
| Status split | first ` — ` or ` → ` -> status + status_note (note omitted if empty) |

## Never does
Never scores outcomes, never links trades (segment owns linkage), never writes files/DB, never edits a block's prose meaning.
