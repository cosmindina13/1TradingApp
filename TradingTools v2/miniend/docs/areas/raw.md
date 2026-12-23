# raw — miniend area doc
Status: CURRENT (2026-12-12, BUILD_LOG 44) · Area path: `TradingTools v2/miniend/raw/` · Template: Purpose · Contents · Inputs · Outputs · Scripts · Rules · Verify (same in every area)

## Purpose
Untouched evidence entering the app: Grid CSV exports and session notes, exactly as received. Nothing in raw/ is normalised, renamed or deleted — scripts read from here, never write back.

## Contents
| Path | What it holds |
|---|---|
| `incoming/<date>/` | per-date drop zone: `*.csv` Grid exports (tracer globs these) + `*.note.md` decision logs (not yet loaded by the tracer) |
| `<YYYYMMDD>.csv` | **NinjaTrader replay export (L1/L2 mixed, semicolon) — the market-data drop zone.** Read ONLY by `etl/run_replay_pipeline.py` (CSV → parquet → replaydata.duckdb). Drop the day's file here, then run the one command. See `docs/replay-data-pipeline.md`. |
| `fills/raw/` | raw fill files (currently empty) |
| `backlog/MANIFEST.tsv` | backlog manifest (what still waits to be processed) |
| `archive/old-model/` | superseded raw material from the old model — ARCHIVED, nothing current |

## Inputs
- NinjaTrader Grid CSV exports per session date (filename date = export date, NOT session date — scripts derive the session from entry_time)
- `*.note.md` decision-log fragments (e.g. pattern_0915_0922.note.md)

## Outputs
Nothing written by scripts. Reads only.

## Scripts responsible
- - [parse](../rules/editing/parse.md) reads `incoming/<date>/*.csv`
  - [sweep](../rules/editing/sweep.md) re-reads the same CSVs after normalize (fingerprint delta)
- - [upload_session](../rules/editing/upload_session.md) is the only sanctioned entry command

## Rules
- - Raw files are never edited in place; corrections land as new stages downstream (processed/)
- - A `.note.md` in incoming is evidence, not yet a block: loader routes go through fragments, not this folder (gap logged BUILD_LOG 39/D4)

## Verify
`ls raw/incoming/<date>` shows the CSVs a run will consume; tracer NOTES print per-file counts at parse.
