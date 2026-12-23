---
name: run-daily
description: "TradingTools pipeline: ETL, import, report, spike."
whenToUse: Load when the user asks to run the full TradingTools pipeline or any subset of its ETL/import/report/spike steps.
trigger_keywords:
  - "run daily"
  - "pipeline"
  - "full pipeline"
  - "orchestrator"
  - "skip"
  - "daily run"
  - "automate"
  - "all-in-one"
  - "run_daily"
  - "run_daily.py"
  - "run the app"
  - "run the pipeline"
  - "process session"
  - "process new session"
  - "refresh data"
  - "refresh pipeline"
provenance_source: "project-store: E:/1TradingApp/.hermes/skills"
provenance_version: "2.0"
provenance_verified_utc: "2026-12-09"
---

# run-daily

## Overview

The full pipeline runs the entire TradingTools pipeline in sequence:

1. **Create perf.db schema** — ensures `data/perf.db` exists with `sessions` and `metrics` tables
2. **ETL: Replay data** — `etl/run_replay_pipeline.py` converts NinjaTrader replay CSV → `data/replaydata.duckdb` (if replay CSV exists)
3. **ETL: Historical data** — `etl/run_historical_pipeline.py` converts NinjaTrader historical .txt → `data/historicaldata.duckdb` (if historical .txt exists)
4. **Import performance** — `import_session.py` imports trades → `data/perf.db`
5. **Generate report** — `generate_report.py` creates `report.html` from `data/perf.db`
6. **Spike analysis** — `spike_analyzer.py` analyzes price spikes in 15-sec bars from both `data/historicaldata.duckdb` and `data/replaydata.duckdb`

## Databases

| Database | Path | Format | Purpose |
|----------|------|--------|---------|
| `data/historicaldata.duckdb` | `TradingTools/data/historicaldata.duckdb` | DuckDB | Market data (bars_15sec, bars_1min, etc.) |
| `data/perf.db` | `TradingTools/data/perf.db` | SQLite | Trade performance (sessions, metrics, trades) |
| `data/replaydata.duckdb` | `TradingTools/data/replaydata.duckdb` | DuckDB | Replay data with full microstructure |

## Supported Timeframes & Tables

- **Timeframes**: 1sec, 5sec, 15sec, 1min
- **Bar columns**: `instrument`, `bucket`, `open`, `high`, `low`, `close`, `volume`
- **Deduplication**: Automatic via `PRIMARY KEY (instrument, bucket)` in DuckDB

## Quick Start

### Run the Full Pipeline

```bash
cd E:/1TradingApp/NinjaTrader Data
python E:/1TradingApp/TradingTools/run_daily.py
```

### Flags

| Flag | Description |
|------|-------------|
| `--skip-spike` | Skip spike analysis |
| `--skip-report` | Skip HTML report generation |
| `--skip-perf` | Skip performance import (perf.db) |
| `--skip-etl` | Skip ETL pipeline (use existing DBs) |
| `--no-process` | Skip session processing (use existing session folder) |
| `--session <name>` | Specific session folder name to use |

### Examples

```bash
# Full pipeline (auto-detects session, CSV, and .txt files)
python run_daily.py

# Skip spike analysis
python run_daily.py --skip-spike

# Skip ETL (use existing databases)
python run_daily.py --skip-etl

# Use a specific session
python run_daily.py --session "07-23 2 NQ"

# Skip everything except ETL
python run_daily.py --skip-perf --skip-report --skip-spike
```

## Tool Catalog

### ETL Pipeline

| Tool | Purpose |
|------|---------|
| `etl/historical_txt_to_parquet.py` | Convert NinjaTrader historical tick .txt → Parquet |
| `etl/build_historical_1sec.py` | Build 1-second bars from historical tick Parquet |
| `etl/rollup_l1_mtf.py` | Roll up `bars_1sec` → `bars_5sec/15sec/1min` (shared, both DBs) |
| `etl/run_historical_pipeline.py` | Master orchestrator for historical data processing |
| `etl/run_replay_pipeline.py` | Master orchestrator for replay data processing |
| `etl/create_trade_view.py` | Import Grid CSV trades → `perf.db` + `my_trades_with_microstructure` VIEW |
| `etl/csv_to_parquet.py` | Convert NinjaTrader replay CSV → Parquet (L1 + L2) |
| `etl/build_l1_1sec.py` | Build 1-second bars from replay Parquet → `replaydata.duckdb.bars_1sec` (full extensions) |
| `etl/build_l2_1sec.py` | Build 1-second L2 book snapshots from L2 Parquet |
| `etl/setup_schema.py` | Create/recreate both DuckDB databases with all required tables |

### Trade Performance

| Tool | Purpose |
|------|---------|
| `create_perf_db.py` | Create `data/perf.db` with `sessions` and `metrics` tables |
| `import_session.py` | Import a session's trades, calculate full metrics suite, write to `data/perf.db` |
| `generate_report.py` | Generate a self-contained HTML performance dashboard from `data/perf.db` |

### Spike Analysis

| Tool | Purpose |
|------|---------|
| `spike_analyzer.py` | Analyze large buy spikes in 15-sec bars: does price hold, retrace, or get destroyed? |

### Orchestrator

| Tool | Purpose |
|------|---------|
| `run_daily.py` | Full-pipeline orchestrator: ETL → import performance → generate report → spike analysis |

### miniend Query Runner

| Tool | Purpose |
|------|---------|
| `miniend/_run_query.py` | Unified CLI query runner — routes commands, caches results to `miniend/` |

## Requirements

- Python 3.8+
- pandas>=2.0.0
- streamlit>=1.30.0
- plotly>=5.18.0
- duckdb>=1.0.0
- sqlite3 (built-in)