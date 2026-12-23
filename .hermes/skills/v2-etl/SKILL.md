---
name: v2-etl
description: "v2 ETL: NinjaTrader replay/historical into DuckDB, trades report."
whenToUse: Load when a task touches NinjaTrader CSV/txt ingestion, replaydata/historicaldata DuckDB builds, or the trades report upload in TradingTools v2.
trigger_keywords:
  - "etl"
  - "replay pipeline"
  - "replay stock"
  - "market data pipeline"
  - "csv to parquet"
  - "l1 l2 parquet"
  - "build_l1_1sec"
  - "rollup_l1_mtf"
  - "historical pipeline"
  - "ninjatrader"
  - "bars_1min"
  - "bars_15sec"
  - "grid csv"
  - "trades report"
  - "upload reports"
  - "upload_session"
  - "import trades"
  - "obv mfi"
section: v2-etl
contract: .hermes/skills/v2-etl/SKILL.md
focus_roots:
  - TradingTools v2/etl
  - TradingTools v2/etl/trades_report
  - TradingTools v2/scripts/core
seed_hints:
  - TradingTools v2/etl/trades_report/README.md
  - TradingTools v2/etl/trades_report/upload_reports.py
  - TradingTools v2/etl/trades_report/config.yaml
  - TradingTools v2/miniend/docs/operations/upload-session.md
seed_protocol: architecture/contracts/SEED_PROTOCOL.md
provenance_source: "project-store: E:/1TradingApp/.hermes/skills"
provenance_version: "1.0"
provenance_verified_utc: "2026-12-20"
---

# v2-etl — the v2 ETL / trades-report lane

The v1 `db-data-pipeline` skill taught the ETL over `TradingTools/etl/` and
`TradingTools/data/`. Those are frozen reference; this is the v2 successor.

v1 original preserved at `.hermes/skills/_v1-reference/db-data-pipeline/SKILL.md`
(its `references/etl-script-map.md` and `known-issues.md` still describe the v1
tree — treat as history).

## Two halves, two homes

| Half | v2 home | Entry |
|---|---|---|
| **Market-data ETL** (NinjaTrader replay CSV → parquet → `replaydata.duckdb`) | `TradingTools v2/etl/` (now holds the ported builders) | **`run_replay_pipeline.py`** — THE one command |
| Trades report pipeline (Grid CSV / Trading_Index.md → `perf.db`) | `TradingTools v2/etl/trades_report/` | `upload_reports.py` (orchestrator), `upload_session.py` |

### The replay data pipeline (ported 2026-12-23, v1-free)

Drop the day's NinjaTrader export at **`data/raw/<YYYYMMDD>.csv`** (semicolon
`L1;`/`L2;` mixed) then:

```bash
.venv/Scripts/python.exe "TradingTools v2/etl/run_replay_pipeline.py" --date 20261130
.venv/Scripts/python.exe "TradingTools v2/etl/run_replay_pipeline.py" --all
```

One command runs 7 steps: `csv_to_parquet.py` → `build_l1_1sec.py` →
`build_l2_1sec.py` → `build_trades.py` → `rollup_l1_mtf.py` (5s/15s/1min) →
`build_obv_mfi.py` → `add_null_safe_views.py`. Full how-to + verify query:
`TradingTools v2/docs/replay-data-pipeline.md` (proven on 2026-11-30…12-04).

Reference: `references/replay-pipeline.md` (same how-to, offline copy).

No v1 dependency: all paths resolve through `_paths.py` / `etl/config.py`
(`RAW_ROOT = data/raw`, `PARQUET_ROOT = data/parquet`, `REPLAY_DB = data/duckdb/replaydata.duckdb`).
`--skip-csv` (parquet exists) and `--skip-views` are the only knobs.

## The canonical DB rule (same as v2-miniend)

`TradingTools v2/_paths.py` → `CANONICAL_DATA = TradingTools v2/data/duckdb/`.
Never write to the v1 `TradingTools/data/` copies.

## Trades-report path (the S7 chain)

`miniend/docs/operations/upload-session.md` and
`miniend/docs/operations/pipeline.md` are the current how-tos. Shape:

```
parse CSV -> measure/enrich -> build fragments -> stamp-check -> commit --replace -> render+verify
```

`upload_reports.py --date <YYYY-MM-DD> [--dry-run]` is the trigger; a review stamp
(`processed/reconciliation/<date>_review.tsv`, sha256 of each approved fragment)
gates the commit. `--replace` is per-session. Never commit without the stamp.

## ETL script map

`TradingTools v2/etl/trades_report/README.md` carries the file map
(`parse_grid_csv.py`, `commit_trades.py`, `migrate_index_md.py`,
`session_aggregator.py`, …). Check the v2 copy first; the v1
`etl/etl-script-map.md` is a frozen snapshot.

## Pitfalls carried over (still true in v2)

- `scripts/` package dirs need an `__init__.py` (Hermes injects a regular `tools`
  package on PYTHONPATH; a namespace dir loses the import).
- DuckDB writes: delete-the-date-then-insert is the idempotency pattern.
- Never bulk-copy `TradingTools/` into `TradingTools v2/` — sample-first.

## What this skill does NOT own

- The six section pipelines → `v2-sections`.
- Query routing → `v2-miniend`.
- Full orchestrator run → `v2-pipeline-run`.

## Verification

```bash
python -c "import sys; sys.path.insert(0,'E:/1TradingApp/TradingTools v2'); import _paths; print(_paths.PERF_DB.exists(), _paths.REPLAY_DB.exists())"
```
