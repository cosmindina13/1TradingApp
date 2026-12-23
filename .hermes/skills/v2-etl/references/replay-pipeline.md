# Replay data pipeline — how-to (v2-etl reference)

Ported from v1 `TradingTools/etl/` into `TradingTools v2/etl/` on 2026-12-23.
Full doc: `TradingTools v2/docs/replay-data-pipeline.md`.

## One command
```bash
.venv/Scripts/python.exe "TradingTools v2/etl/run_replay_pipeline.py" --date 20261130
.venv/Scripts/python.exe "TradingTools v2/etl/run_replay_pipeline.py" --all
```

## Drop zone
`TradingTools v2/data/raw/<YYYYMMDD>.csv` — semicolon-delimited NinjaTrader
replay export (L1; / L2; rows, 9-col mixed). Filename date = session date.

## 7 steps, in order
1. `csv_to_parquet.py`  CSV -> `data/parquet/replay/{l1,l2,l1_trades,l1_cumvol}/<date>.parquet`
2. `build_l1_1sec.py`   -> `bars_1sec_raw`
3. `build_l2_1sec.py`   -> `l2_snapshots_1sec_raw`
4. `build_trades.py`    -> `trades_raw`, `cumvol_raw` (+ bare views)
5. `rollup_l1_mtf.py`   -> `bars_5sec_raw`, `bars_15sec_raw`, `bars_1min_raw`
6. `build_obv_mfi.py`   -> `obv_mfi_1min`
7. `add_null_safe_views.py` -> bare VIEWs over `*_raw` (idempotent)

Knobs: `--skip-csv`, `--skip-views`, `--instrument NQ`, `--csv-dir data/raw`, `--all`.
Re-running a date is safe (delete-then-insert per date).

## Verify
```bash
.venv/Scripts/python.exe -c "
import duckdb
c=duckdb.connect('TradingTools v2/data/duckdb/replaydata.duckdb', read_only=True)
print(c.sql(\"SELECT CAST(bucket AS DATE) d, count(*) FROM bars_1min WHERE instrument='NQ' GROUP BY 1 ORDER BY 1 DESC LIMIT 6\").fetchall())
"
```
A full day: `bars_1min` ~1,000-1,100, `bars_1sec_raw` ~56k-60k,
`bars_5sec_raw` ~12.9k, `bars_15sec_raw` ~4.3k, `l2_snapshots_1sec_raw` ~62k-64k,
`obv_mfi_1min` == `bars_1min`.

## Pitfalls
- Session runs 05:00 UTC -> 04:59 UTC next day: `bars_1sec_raw`/`l2_snapshots_1sec_raw`
  carry ~17k next-calendar-day tail rows. Rollups and obv_mfi are bounded to the
  session date (that is by design; not a bug).
- `session_metadata` and `volume_profile_1min` are EMPTY in both v1 and v2
  (no producer ever existed).
- `bars_*` bare names are VIEWs; the `*_raw` tables are the base. rollup reads
  `bars_1sec_raw` on purpose.
- `trades_raw` for these exports = count of `L1;2` rows in the CSV (a few k/day).
