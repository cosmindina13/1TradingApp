# verify — editing rules
Source: `TradingTools v2/etl/trades_report/stages/verify.py` | Pipeline: stage 11 (after render, before handoff) | Test: `tests/test_verify_stage.py`

## Responsible for
End-prep verify ladder as code (S7 §8 stage 6): hard gate — any failed check raises PipelineError naming every problem, so a failed session never reaches stamp/live promotion (tracer exit != 0, upload_session refuses).

## Input
- trades (post-normalize), ctx.predictions/observations (trade_ids after segment), ctx.rendered (predictions_md, day_doc), ctx.unclassified, TEST db at `ctx.out_dir/test_perf.db` (read-only)

## Adds
- Note `VERIFY PASS checks=5 trades=<n> pnl=<x> blocks=<n>`; on failure `VERIFY FAIL checks=5 problems=<n>` in notes + PipelineError message

## Edits (mutates in place)
Nothing. Returns same trades list object.

## The 5 checks
1. trade_num contiguity (sorted == 1..N)
2. dangling refs: every block trade_id exists in trades
3. rendered labels: every clock-timed block segment has non-empty **Window:** (mid-line `| **Window:** …` supported) and **Time:**/**Lock:**; **Source:** non-empty when present. Token-headed blocks (N/A/POST-SESSION) exempt from Window — wrap omits it there by design
4. arithmetic: recomputed `Day net %+.2f (<n> trades)` present in day_doc
5. DB census vs ctx (TEST db, mode=ro): trades count+pnl, session_blocks count, unclassified count, metrics row == 1

## Drops / HELD / failure behaviour
No soft HELD — verify failure is fatal by design (that is the gate). Fix the upstream stage, rerun.

## Output
ctx.notes only; snapshot `snapshots/verify.json` (trades unchanged).

## Configuration knobs (the only places to tune this script)
| Knob | Where / values |
|---|---|
| Token exemption | heading clock regex `\d{2}:\d{2}` in check_labels — change only with wrap's contract |
| Census comparisons | session_name from trades[0].session_id; metrics expectation = exactly 1 row |

## Never does
Never writes DB/files; never repairs data; never warns-and-continues (fail = stop).
