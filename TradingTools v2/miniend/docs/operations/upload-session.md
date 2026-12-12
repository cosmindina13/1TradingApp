# Upload a session (one command) — how-to
Status: CURRENT (2026-12-12, BUILD_LOG 42–43). Script: `TradingTools v2/etl/trades_report/upload_session.py`
Rules: [../rules/editing/upload_session.md](../rules/editing/upload_session.md) · Matrix: [../rules/editing/INDEX.md](../rules/editing/INDEX.md)

## Commands
```bash
# TEST target (default): full pipeline + TEST-copy DB + flattened archive. Live untouched.
.venv/Scripts/python.exe "TradingTools v2/etl/trades_report/upload_session.py" \
  --date 2026-11-26 --fragments "TradingTools v2/tests/fixtures/fragments/2026-11-26"

# LIVE target (owner §6 stamp = --stamp flag; without it the command refuses, exit 2):
.venv/Scripts/python.exe "TradingTools v2/etl/trades_report/upload_session.py" \
  --date 2026-11-26 --fragments "TradingTools v2/tests/fixtures/fragments/2026-11-26" \
  --target live --stamp
```
Run from repo root `E:/1TradingApp` with the project `.venv` python. `--fragments` accepts files or dirs.

## What good looks like
```
GOLDEN PASS
BLOCKS session_blocks count=23 predictions=6 observations=17
UPLOAD-LIVE session=2026-11-26_NQ trades=40 (live 40) pnl=3518.60 blocks=23 (live 23)
DONE (live target): verified live counts match proven test counts.
```
No GOLDEN PASS = no upload (canonical-shape gate). Re-running is safe: replace=True everywhere (idempotent).

## Outputs
| Output | Path |
|---|---|
| TEST db + snapshots | `TradingTools v2/miniend/processed/reconciliation/<date>_tracer/` |
| Flattened archive day doc (ONE file in archive/) | `TradingTools v2/miniend/trading_sessions/<date>/archive/<date>_NQ_day.md` |
| Per-section working docs | `.../trading_sessions/<date>/sections/<date>_EU_<section>.md` |
| Renders | `.../trading_sessions/<date>/trades_render.md`, `predictions_render.md` |
| DB zones (live after stamp) | perf.db: `trades`, `sessions`, `session_blocks`, `lessons`, `unclassified_blocks` |

## Before a LIVE run (checklist)
1. Backup live perf.db copy first (e.g. scratch `live_backups/`) — done for the first stamp run 2026-12-12.
2. TEST run first, read the census lines (expect `SWEEP … new=0` and `VERIFY PASS` notes before GOLDEN PASS).
3. Review the renders + archive day doc, then stamp: same command with `--stamp-create` (writes `<out>/stamp.json` hashing fragments + render).
4. Live run with `--target live --stamp` — it VERIFIES the stamp first (changed inputs since approval = refusal, exit 2), then promotes and you verify (next section). Re-run is idempotent if anything looks off.

## Verify live (read-only census)
Open perf.db (`TradingTools v2/data/duckdb/perf.db`) read-only and check:
- `trades` for the session: count + `sum(pnl_usd)` match UPLOAD-TEST line
- `session_blocks` by kind/status for the session (predictions+observations = BLOCKS count)
- `unclassified_blocks` for the session = UNCLASSIFIED count (append-stubs; must NOT appear in session_blocks)
- `sessions` row exists (total_trades/net_pnl); `presession_text`/`lessons_text` columns exist (NULL until producers land)
- every block's `trade_ids` JSON references existing trade_nums (no dangling refs)
