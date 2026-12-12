# handoff — editing rules
Source: `TradingTools v2/etl/trades_report/stages/handoff.py` | Pipeline: stage 10 (after render, end-prep last) | Test: `tests/test_handoff_stage.py`

## Responsible for
End-prep stage 10 (S7 §8): build the journal handoff doc from loader-routed `**Kind:** handoff` blocks — BUG/OBS + tomorrow pointer, knowledge only, NO trade records (isolation rule).

## Input
- ctx.handoff list (loader: pure-observation blocks with `**Kind:** handoff`), ctx.date, ctx.notes/rendered

## Adds
- `rendered["handoff_doc"]` + `rendered["handoff_name"]` = `handoff.md` (header, isolation line, per-block time + User's read/Locked read/Interpretation bullets)
- Note `HANDOFF blocks=<n> -> processed/journal/<date>/handoff.md`; orchestrator writes the file there (only when blocks exist; none -> `HANDOFF none` note, no file)

## Edits (mutates in place)
Nothing. Pure stage: returns the same trades list object, dicts untouched.

## Drops / HELD / failure behaviour
No handoff blocks -> no doc (not an error). Fields absent on a block are skipped, never invented.

## Output
`processed/journal/<date>/handoff.md` via orchestrator sink + `snapshots/handoff.json` (trades unchanged).

## Configuration knobs
| Knob | Where / values |
|---|---|
| Kind label | `**Kind:** handoff` in a 🕕 block (loader `_LABELS` + `_parse_observation` whitelist); other/missing kind = normal observation |
| File name | fixed `handoff.md` in `processed/journal/<date>/` |

## Never does
Never carries trade records/P&L between session folders; never writes files itself (orchestrator sink); never touches DB.
