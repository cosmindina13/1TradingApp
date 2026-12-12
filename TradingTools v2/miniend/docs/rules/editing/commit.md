# commit (stage) — editing rules
Source: `TradingTools v2/etl/trades_report/stages/commit.py (leaf: commit_trades.commit_trades)` | Pipeline: stage 7 of 8 | Test: `tests via tracer golden + legacy pipeline`

## Responsible for
Commit trades into a fresh TEST copy of perf.db and print the census from that copy.

## Input
- trades; ctx.perf_source (live perf.db — opened ONCE, `?mode=ro`, sqlite backup source only); ctx.out_dir; ctx.reuse_test_db; ctx.date

## Adds
- TEST_DB copied/reused line; COMMIT returned=<n>; CENSUS trades/sessions lines (count, pnl, total_trades, net_pnl)
- BLOCKS session_blocks count=<n> predictions=<p> observations=<o> + CENSUS session_blocks line (Step 9, BUILD_LOG 39): unified ctx blocks committed via leaf commit_blocks (replace=True, idempotent), tables created on the TEST copy by create_block_schema
- UNCLASSIFIED unclassified_blocks count=<n> + CENSUS line: loader-routed append-stubs via leaf commit_unclassified (replace=True)
- METRICS metrics=1 daily_sessions=1 + CENSUS lines: aggregator-computed rows via leaf commit_metrics (`metrics.session_id` = sessions.id FK resolved after trades commit; daily presession cols NULL until cluster A)

## Edits (mutates in place)
TEST copy DB rows only (via leaf, replace=True). Live DB never written.

## Drops / HELD / failure behaviour
Live source opened read-only exactly once; copy failure aborts stage (no fallback). Sessions census prints MISSING if the session row is absent after commit.

## Output
<out>/test_perf.db.

## Configuration knobs (the only places to tune this script)
| Knob | Where / values |
|---|---|
| Copy mode | sqlite3 online backup from ro source; fresh = unlink existing test_perf.db first |
| reuse_test_db | ctx flag; reuse only if file exists |
| replace | hardcoded True in stage call (leaf deletes same session_id+trade_num first) |
| Session key | census session_name = `<ctx.date>_NQ` |

## Never does
Never commits to live perf.db, never commits predictions/observations (no DB zones yet — Step 9), never renders.
