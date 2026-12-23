# Replay data → DB pipeline (one command)

Status: CURRENT (2026-12-23, ported from v1 `TradingTools/etl/` into v2 `etl/`)
Entry point: `TradingTools v2/etl/run_replay_pipeline.py`

## TL;DR — the whole thing

1. Drop the day's NinjaTrader replay export at
   `TradingTools v2/data/raw/<YYYYMMDD>.csv`
   (semicolon-delimited `L1;`/`L2;` mixed export — no renaming needed, the
   filename date IS the session date).
2. Run the one command:

```bash
.venv/Scripts/python.exe "TradingTools v2/etl/run_replay_pipeline.py" --date 20261130
# every <YYYYMMDD>.csv sitting in data/raw/ at once:
.venv/Scripts/python.exe "TradingTools v2/etl/run_replay_pipeline.py" --all
```

That is the whole flow. Re-running a date is safe (every step deletes the
date's rows and rebuilds).

## What it does (7 steps, in order)

| # | script | reads | writes (in `replaydata.duckdb`) |
|---|---|---|---|
| 1 | `csv_to_parquet.py` | `data/raw/<date>.csv` | 4 parquet streams under `data/parquet/replay/`: `l1/`, `l2/`, `l1_trades/`, `l1_cumvol/` |
| 2 | `build_l1_1sec.py` | `parquet/replay/l1/<date>.parquet` | `bars_1sec_raw` (26-col schema: OHLCV, vwap, delta, cvd, trade stats, depth cols NULL) |
| 3 | `build_l2_1sec.py` | `parquet/replay/l2/<date>.parquet` | `l2_snapshots_1sec_raw` (top-of-book, depth 0-5/0-10, spread, OFI, large levels) |
| 4 | `build_trades.py` | `parquet/replay/l1_trades` + `l1_cumvol` | `trades_raw` (side-2 prints) + `cumvol_raw` (side-5 running total) |
| 5 | `rollup_l1_mtf.py` | `bars_1sec_raw` | `bars_5sec_raw`, `bars_15sec_raw`, `bars_1min_raw` |
| 6 | `build_obv_mfi.py` | `bars_1min` | `obv_mfi_1min` |
| 7 | `add_null_safe_views.py` | — | bare-name VIEWs `bars_1sec`, `bars_5sec`, `bars_15sec`, `bars_1min`, `l2_snapshots_1sec`, `trades`, `cumvol` (COALESCE over the `*_raw` tables) |

Flags: `--skip-csv` (parquet already exists), `--skip-views`, `--instrument`
(default `NQ`), `--csv-dir` (default `data/raw`), `--all`.

## Where the paths come from

`TradingTools v2/_paths.py` is the single resolver; `etl/config.py` derives
everything from it:

| name | path |
|---|---|
| `RAW_ROOT` | `TradingTools v2/data/raw` — **the drop zone** |
| `PARQUET_ROOT` | `TradingTools v2/data/parquet` (`replay/{l1,l2,l1_trades,l1_cumvol}`) |
| `REPLAY_DB` | `TradingTools v2/data/duckdb/replaydata.duckdb` |

The same 4 parquet streams already hold the 11-27 day, which is the reference
shape for any new day.

## Verify after a run

```bash
.venv/Scripts/python.exe -c "
import duckdb
c=duckdb.connect('TradingTools v2/data/duckdb/replaydata.duckdb', read_only=True)
for t,col in [('bars_1min','bucket'),('bars_1sec_raw','bucket'),('bars_5sec_raw','bucket'),
              ('bars_15sec_raw','bucket'),('l2_snapshots_1sec_raw','bucket'),('obv_mfi_1min','bucket')]:
    print(t, c.sql(f\"SELECT CAST({col} AS DATE) d, count(*) FROM {t} WHERE CAST({col} AS DATE) >='2026-11-27' GROUP BY 1 ORDER BY 1\").fetchall())
print('trades_raw:', c.sql('SELECT session_date, count(*) FROM trades_raw GROUP BY 1 ORDER BY 1').fetchall())
"
```

Expected for a full day: `bars_1min` ≈ 1,000-1,100 rows; `bars_1sec_raw`
≈ 56k-60k; `bars_5sec_raw` ≈ 13k; `bars_15sec_raw` ≈ 4.3k;
`l2_snapshots_1sec_raw` ≈ 62k-64k; `obv_mfi_1min` == `bars_1min`.
`trades_raw` is the count of `L1;2` rows in the CSV (a few thousand per day
for these exports; 427k for 11-27 — a fuller tape capture).

## Notes / gotchas (measured 2026-12-23)

- **Overnight spill:** a session runs 05:00 UTC → 04:59 UTC next day, so
  `bars_1sec_raw` and `l2_snapshots_1sec_raw` hold ~17k rows on the *next*
  calendar date (00:00-04:59) — that is the tail of the previous session, not
  a new day. `bars_*` rollups and `obv_mfi_1min` are bucketed on the session
  date only.
- **`session_metadata` and `volume_profile_1min` are empty** in the current DB
  and no step here fills them (no producer exists yet).
- `add_null_safe_views.py` is idempotent: a table already a VIEW is skipped;
  a bare table with an existing `*_raw` twin stops the run (partial migration).
- The 5-15min rollup reads `bars_1sec_raw` (not the bare VIEW) so it always
  sees raw bars.

## Proven runs

| date | bars_1min | bars_1sec_raw | l2 | trades_raw | obv |
|---|---:|---:|---:|---:|---:|
| 2026-11-27 (pre-existing) | 796 | 47,669 | 47,688 | 427,337 | 796 |
| 2026-11-30 | 1,081 | 56,552 | 62,925 | 1,223 | 1,081 |
| 2026-12-01 | 1,084 | 58,243 | 63,486 | 1,445 | 1,084 |
| 2026-12-02 | 1,081 | 57,968 | 62,855 | 1,772 | 1,081 |
| 2026-12-03 | 1,083 | 59,836 | 63,761 | 3,000 | 1,083 |
| 2026-12-04 | 1,022 | 58,412 | 60,662 | 2,782 | 1,022 |

## Related docs

- `miniend/docs/areas/raw.md` — the raw/ folder contents (drop zone + session corpus)
- `miniend/docs/operations/upload-session.md` — the *trades/lessons* upload (different:
  Grid CSV → perf.db, not bars)
- `docs/replay-data-pipeline.md` — this file
