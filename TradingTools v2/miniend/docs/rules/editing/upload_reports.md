# upload_reports (orchestrator) — editing rules
Source: `TradingTools v2/etl/trades_report/upload_reports.py` | Pipeline: entrypoint (not a stage) | Test: `tests/test_foundation.py (tracer golden)`

## Responsible for
Owns ctx construction, fixed stage execution, per-stage snapshots+SHAs, golden comparison, and ALL file writes (sinks).

## Input
- CLI flags (below); CSVs globbed from `miniend/raw/incoming/<date>/*.csv` (sorted; empty = PipelineError)
- `_paths.PERF_DB` (live perf.db, read-only backup source), `_paths.REPLAY_DB` (DuckDB, passed to enrich)

## Adds
- Context object (date, csv_paths, replay_db, perf_source, out_dir, reuse_test_db, held/notes/rendered, predictions, fragment_paths, observations)
- `<out>/snapshots/<stage>.json` canonical bytes + `STAGE <name> count=.. pnl=.. sha=..` line per executed stage
- GOLDEN PASS/FAIL verdict vs `golden_<date>.json` (count, pnl, stage_sha for GOLDEN_STAGES present in both)
- Rendered files to `miniend/trading_sessions/<date>/trades_render.md` + `predictions_render.md` (+ `.role` marker if absent) at `--through render|all`
- Section docs to `<date>/sections/`, flattened day doc to `<date>/archive/<date>_NQ_day.md` (assemble stage sinks, at assemble+), journal handoff to `miniend/processed/journal/<date>/handoff.md` (handoff stage sink, at all)

## Edits (mutates in place)
Nothing in row dicts. Writes snapshots/test DB only under `<out>`; rendered MD only to the sinks above (renders, sections/, archive day doc, journal handoff).

## Drops / HELD / failure behaviour
FAIL (exit 2) on golden count/pnl/stage-sha mismatch, only checked at commit or deeper; exit 1 PipelineError (no CSVs, unknown stage, unreadable --predictions, snapshot write mismatch).

## Output
Exit code 0/1/2; STAGE/CENSUS/RENDERED/NOTES/HELD stdout lines.

## Configuration knobs (the only places to tune this script)
| Knob | Where / values |
|---|---|
| `--date` | default 2026-11-26; selects incoming CSV dir + golden_<date>.json |
| `--through` | parse|load_predictions|normalize|sweep|enrich|segment_predictions|wrap_predictions|commit|assemble|render|verify|handoff|all (=handoff) |
| `--out` | default `miniend/processed/reconciliation/<date>_tracer` |
| `--reuse-test-db` | reuse existing <out>/test_perf.db instead of fresh copy (commit stage) |
| `--predictions PATH` | JSON list or {predictions:[...]} — TEST SCAFFOLD ONLY |
| `--fragments [PATH...]` | MD files or dirs (dirs -> sorted *.md, non-recursive); takes precedence over --predictions |
| GOLDEN_STAGES | tuple in code: parse, load_predictions, normalize, enrich, segment_predictions, wrap_predictions, render (commit sha not golden-compared) |
| ALL_STAGE | `"handoff"` (last stage; `--through all` resolves here — was `"render"` until BUILD_LOG 49, which silently skipped verify+handoff) |
| SINKS | ((trades_md,trades_render.md),(predictions_md,predictions_render.md)) in code |

## Never does
Never writes live perf.db; never lets a stage write files (stages are pure/provenance-only); never reorders stages.
