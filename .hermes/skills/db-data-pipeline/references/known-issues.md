# DB / Replay Known Issues

Last reviewed: 2026-09-19 UTC

**Scope:** canonical operational issues for NinjaTrader replay CSV → Parquet → DuckDB ingestion.
This file is loaded on demand by `db-data-pipeline`; the source-folder `KNOWN_ISSUES.md` is only a pointer.

## Normal replay format

- Mixed replay CSVs contain L1 rows with 6 fields and L2 rows with 9 fields.
- L1 = trade prints; L2 = book-depth rows.
- Timestamp is column 2 as `YYYYMMDDHHMMSS`; nanoseconds are column 3.
- Use an explicit 9-column DuckDB schema with `null_padding=true`, or the deterministic Python audit helper.
- Do not reject a file based on byte size alone.

## Active issues

### 1. Mixed-row DuckDB sniffing

**Symptom:** `read_csv_auto` reports only L2 rows, fails to sniff the CSV, or appears to ignore L1 rows.

**Cause:** L1 and L2 rows have different field counts (6 vs 9), confusing automatic CSV inference.

**Fix:** use explicit columns and padding:

```sql
read_csv_auto('file.csv',
  delim=';', header=false,
  columns={'col0':'VARCHAR', ..., 'col8':'VARCHAR'},
  null_padding=true, ignore_errors=true)
```

`E:/1TradingApp/TradingTools/etl/csv_to_parquet.py` already uses this approach.

### 2. Compact timestamp interpreted as Unix epoch

**Symptom:** a supporting audit helper raises `OSError: [Errno 22] Invalid argument` or `OverflowError: date value out of range`.

**Cause:** a helper treated `20260902050000` as Unix epoch seconds instead of `YYYYMMDDHHMMSS`.

**Fix:** keep ordering and gap checks integer-based; parse/format timestamps only for reporting. The corrected helper is:

```text
E:/1TradingApp/TradingTools/etl/support_tools/audit_ninjatrader_replay.py
```

This is a supporting-tool issue, not evidence that the NinjaTrader CSV changed.

### 3. Full coverage with unusually low volume

**Symptom:** the file spans the expected session and has both L1/L2, but L1 row count and volume are far below nearby same-contract days.

**Cause:** source-side decimation or a filtered NinjaTrader capture.

**Decision:** keep price/OHLC data queryable, but exclude the date from volume, liquidity, velocity, CVD, trade-count, and book-depth baselines. `20260901.csv` is a confirmed decimated full-session file and must not be used as a volume baseline.

### 4. Partial recording

**Symptom:** only a few hours are present, such as `00:00–04:00 UTC`, with a small file and low total volume.

**Cause:** NinjaTrader stopped recording before the main session or exported only part of the session.

**Decision:** inspect timestamps and calendar expectations before importing. A short file is not automatically corrupt, but it is not a full-session comparison.

### 5. Timestamp gaps and ordering

**Symptom:** the audit reports gaps greater than 5 seconds or out-of-order timestamps.

**Cause:** dropped segments, export ordering, or duplicate/irregular replay records.

**Decision:** inspect the affected interval. Do not blindly reject a file because gaps exist; quarantine only when gaps are large, repeated, or accompanied by malformed/unknown rows.

### 6. Rollup excludes the overnight UTC tail

**Symptom:** replay `bars_1sec_raw` and `l2_snapshots_1sec_raw` can run `05:00 → next-day 04:59 UTC`, while `bars_5sec_raw`, `bars_15sec_raw`, and `bars_1min_raw` stop at the session date's `23:59`.

**Cause:** `rollup_l1_mtf.py` filters source and target rows with `bucket >= date::DATE AND bucket < next_date::DATE`. The `00:00–04:59` spillover belongs to the next calendar day and is excluded.

**Action:** treat this as an active design issue. Do not call it an isolated import failure. Any window change requires an explicit dataset-wide decision and a full affected-date verification.

### 7. Legacy timezone configuration

**Symptom:** `config.py` contains `SESSION_TZ = "America/New_York"` while the project and replay pipeline use UTC-only conventions.

**Cause:** legacy configuration that has not been proven consumed by the active ETL path.

**Action:** do not silently change or remove it. Search active code first, then test any change against replay and historical data.

## General ETL troubleshooting

These entries were migrated from the former monolithic skill. Keep them here because each one changes repair behavior.

| Symptom | Action |
|---|---|
| `unable to open database file` | Verify the configured DB path exists and is not locked. Current replay/historical paths are under `E:/1TradingApp/TradingTools/data/`; `PERF_DB` is `TradingTools/data/perf.db`. |
| `strpetime does not exist` | Use DuckDB's `STRPTIME` spelling, not `STRPETIME`. Prefer explicit parsing only when the source type cannot be declared directly. |
| `Could not parse string '$414.84'` | Clean monetary strings before casting, for example `REPLACE(REPLACE(REPLACE(col, '$', ''), '(', '-'), ')', '')`. |
| `No function matches date_trunc(TIMESTAMP, VARCHAR)` | Cast the string to `TIMESTAMP` before `DATE_TRUNC`, or use a typed column. |
| `Could not convert string "2026-07-27 08:39:37"` | Declare/cast the source column explicitly as `TIMESTAMP`; do not rely on ambiguous CSV auto-parsing. |
| `Unimplemented type for cast (BIGINT -> INTERVAL)` | Use `config.rollup_bucket_expr(seconds)` for epoch bucketing instead of `BIGINT::INTERVAL` or timezone-sensitive `to_timestamp()`. |
| `aggregate function calls cannot contain window function calls` | Compute the window result in one CTE, then aggregate in a second CTE. |
| Instrument mismatch in a join | Normalize the root symbol first, for example `SPLIT_PART(t.instrument, ' ', 1) = r.instrument`, and verify the contract naming convention. |
| Historical directory contains bar `.txt` files | Do not feed derived bar files into the historical tick pipeline; isolate or remove them from the source set and regenerate from tick files. |

## Resolved issues

### Replay and historical table layers differ

**Status: CLARIFIED 2026-09-19.** The replay database stores bar/L2 data in `*_raw` base tables and exposes NULL-safe bare-name views. The historical database currently stores bare `bars_*` names as base tables. Do not apply the replay `*_raw` write rule to historical ETL.

### 5-hour L1 bucket shift

**Status: FIXED 2026-09-19.** Source CSV/Parquet files are healthy and start at `05:00:00 UTC`. Wrong `00:00` L1 buckets in the DB were stale rows from the old `to_timestamp(ts_ns / 1000000000.0)` conversion, which is timezone-laden and fails without `pytz` under `SET TIMEZONE='UTC'`.

**Fix applied:**

- `config.py` exposes `bucket_1sec_expr()` → `date_trunc('second', make_timestamp(ts_ns // 1000))`.
- `config.py` exposes `rollup_bucket_expr(seconds)` → `make_timestamp(CAST(EXTRACT(EPOCH FROM bucket) AS BIGINT) // N * N * 1000000)`.
- `build_l1_1sec.py`, `build_l2_1sec.py`, `build_historical_1sec.py`, and `rollup_l1_mtf.py` use these helpers.
- `build_l1_1sec.py` widens its DELETE window by −6 hours to remove stale ghost buckets.

Canary `20260902` was rebuilt successfully: L1 and L2 both start at `05:00:00`, with zero pre-05:00 ghosts.

## Import and verification procedure

1. Run `E:/1TradingApp/TradingTools/etl/support_tools/audit_ninjatrader_replay.py` against the candidate CSV.
2. Confirm L1 count is non-zero and inspect L1/L2 coverage.
3. Compare file size, L1 count, timestamp range, and hourly volume with nearby same-contract days.
4. For a new date, run the full pipeline; use `--skip-csv` only when that date's Parquet files already exist.
5. Run one date at a time against `E:/1TradingApp/TradingTools/data/replaydata.duckdb` to avoid concurrent DuckDB writes.
6. Verify `bars_1sec_raw`, `l2_snapshots_1sec_raw`, and every rollup table contain the expected date/range.
7. Compare source and target minimum/maximum timestamps independently for L1 and L2.

```bash
cd E:/1TradingApp
.venv/Scripts/python.exe TradingTools/etl/run_replay_pipeline.py --date 20260902 --no-trade-view
```

## Quality labels

- `READY`: normal mixed L1/L2, valid timestamps, no material anomaly.
- `READY_WITH_WARNING`: usable price data, but gaps, unusual coverage, or source-decimation warning.
- `L1_ONLY`: valid L1 with no L2; usable for bars, not book microstructure.
- `QUARANTINE`: no L1, malformed rows, unknown record types, or unexplained severe corruption.

---

## KI-12 · L1 side codes 2/5 are NOT corruption (measured 2026-11-30)

`audit_ninjatrader_replay.py` used to report these as `malformed_rows`, which forced
`STATUS=QUARANTINE` on every modern pack. Measured across four packs (20261124, 20261125,
20261126, 20261127 — 0.88 GB to 4.66 GB): the L1 stream carries **four** side codes, and the
extra two are structural, not damage.

| side | rows (20261126) | price | size | meaning |
|---|---|---|---|---|
| 0 / 1 | 590,278 / 2M lines | real | 1–25 | quote sides (what the L1 parquet keeps) |
| **2** | 8,716 / 2M | real | 1–14 | **trade print** — time & sales |
| **5** | 8,716 / 2M | **0** | +1 per row | **sequence index**, one per print, NOT volume |
| 3 / 4 / 8 | 2,509 / 107 / 2 (whole pack) | — | — | rare, ignore |

Proof it is not volume: `sum(bars_1min.volume)` = 7,582,529 vs side-5 span = 124,936 (~60× off),
and the delta histogram is `+1` for 92 % of rows.

**Do not reject a pack for `QUARANTINE`.** The audit now counts these as `l1_other` (a separate
field, not `malformed`), so a clean pack reads `READY`. If `unknown_rows > 0` or `malformed_rows`
> 0 on a *known* type, that is a real defect — those still block.

Baseline for comparison (bad-row rate): 20260916 = 2.82 %, 20261124 = 1.69 % — the newer pack is
*cleaner*. QUARANTINE was the normal state of this source all along.
