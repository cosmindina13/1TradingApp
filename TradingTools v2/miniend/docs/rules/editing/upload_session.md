# upload_session (one-command upload) — editing rules
Source: `TradingTools v2/etl/trades_report/upload_session.py` | Pipeline: wraps upload_reports (tracer) + optional live promotion | Test: manual census + promote-on-scratch proof (BUILD_LOG 42)

## Responsible for
The ONE command that runs the full pipeline, uploads the proven result to a DB, and lands the flattened day doc in the archive.

## Input
- CLI: `--date` (default 2026-11-26), `--fragments [PATH...]`, `--out`, `--target test|live` (default test), `--stamp`
- Tracer outputs: `<out>/test_perf.db` + `<out>/snapshots/render.json` (canonical trades)

## Adds
- Tracer run output (snapshots, test DB, renders, `sections/` docs, `archive/<date>_NQ_day.md` — the ONE flattened archive file)
- `UPLOAD-TEST session=… trades=… pnl=… blocks=…` census line; on live promotion `UPLOAD-LIVE …` + verified counts

## Edits (mutates in place)
- **Live perf.db ONLY with `--target live --stamp`**: create_block_schema (Step 9 tables + bundle columns), commit_trades on canonical snapshot dicts, commit_blocks from proven TEST rows. Both replace=True (idempotent).
- Without `--stamp`, `--target live` refuses (exit 2) before anything runs.

## Drops / HELD / failure behaviour
- Tracer non-GOLDEN (exit != 0) -> refuse upload, propagate exit code. No variant/non-canonical shapes can reach an upload (owner rule: scripted filter first).
- Live counts != test counts after promotion -> exit 3 VERIFY FAIL.

## Output
Exit 0 (test done / live verified), 2 (refused: no stamp / tracer failed), 3 (verify fail).

## Configuration knobs (the only places to tune this script)
| Knob | Where / values |
|---|---|
| `--target` | test (default, TEST copy only) \| live (needs --stamp) |
| `--stamp` | boolean §6 owner-stamp gate for live writes |
| `--stamp-create` | post-review: writes `<out>/stamp.json` (SHA-256 of fragment files + render snapshot); later `--target live` runs VERIFY it — missing/mismatch refuses (exit 2) before promotion (BUILD_LOG 48) |
| `--fragments` | passed through to tracer (precedence over --predictions, which this wrapper does not expose) |
| Archive day doc | `archive/<date>_NQ_day.md` written by tracer/assemble; section docs go to `sections/` |

## Never does
Never writes live without --stamp; never uploads a non-GOLDEN snapshot; never re-implements pipeline stages (delegates to upload_reports) or DB writes (delegates to commit_trades leaf).
