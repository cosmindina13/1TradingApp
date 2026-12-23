# Pipeline — run stages one by one

> **Two pipelines exist — don't mix them up.**
> - **Market data (bars/L2/trades):** drop `data/raw/<YYYYMMDD>.csv` then
>   `.venv/Scripts/python.exe "TradingTools v2/etl/run_replay_pipeline.py" --date <YYYYMMDD>`
>   → `replaydata.duckdb`. Full how-to: [../../docs/replay-data-pipeline.md](../../docs/replay-data-pipeline.md).
> - **Session record (trades/lessons):** the upload_session stages below → `perf.db`.

Status: CURRENT (2026-12-12, BUILD_LOG 44). Rules per stage: [../rules/editing/INDEX.md](../rules/editing/INDEX.md)

## The one-command path (normal use)
```bash
.venv/Scripts/python.exe "TradingTools v2/etl/trades_report/upload_session.py" \
  --date 2026-11-26 --fragments "TradingTools v2/tests/fixtures/fragments/2026-11-26"
# live: add --target live --stamp (see upload-session.md)
```

## Stage[stage] map (fixed order, --through stops after the named stage)
| # | Stage | Adds | Where output lands |
|---|---|---|---|
| 1 | parse | trade dicts from CSVs | `snapshots/parse.json` |
| 2 | load_predictions | ctx predictions/observations (unified Status gates) | `snapshots/load_predictions.json` (= parse sha) |
| 3 | normalize | canonical session_id, sort, renumber | `snapshots/normalize.json` |
| 4 | sweep | fingerprint delta vs incoming CSVs (new/missing -> HELD) | `snapshots/sweep.json` |
| 5 | enrich | 4 exit-quality fields (DuckDB read-only) | `snapshots/enrich.json` |
| 6 | segment_predictions | trade_ids linkage (cap-3 claims / sector obs) | `snapshots/segment_predictions.json` |
| 7 | wrap_predictions | predictions_md (in ctx only until render sinks) | `snapshots/wrap_predictions.json` |
| 8 | commit | TEST db trades + session_blocks, census | `<out>/test_perf.db` |
| 9 | assemble | section docs + flattened day doc (in ctx) | `snapshots/assemble.json` |
| 10 | render | trades_md | `snapshots/render.json` |
| 11 | verify | 5-check gate (contiguity, refs, labels, arithmetic, DB census) — failure stops the run | `snapshots/verify.json` |
| 12 | handoff | journal handoff doc from `**Kind:** handoff` blocks (none -> note only) | `snapshots/handoff.json` + sink below |

Run one stage: `upload_reports.py --date <d> --fragments <dir> --through <stage>` (add `--out <dir>` to isolate outputs).

## Sinks (written at --through render|all, plus assemble sinks from assemble on)
- `trading_sessions/<date>/trades_render.md`, `predictions_render.md`
- `trading_sessions/<date>/sections/<date>_EU_<section>.md`
- `trading_sessions/<date>/archive/<date>_NQ_day.md` (the ONE archive file)
- `processed/journal/<date>/handoff.md` (only when kind=handoff blocks exist)

## Golden gate
`GOLDEN PASS` compares count/pnl/per-stage SHAs (trades dicts) to `golden_<date>.json` in `etl/trades_report/`. Render-only changes (wrap/assemble text) do not break golden; trade-dict changes do — re-baseline only with evidence recorded in BUILD_LOG.
