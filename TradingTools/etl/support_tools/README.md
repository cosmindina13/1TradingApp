# NinjaTrader Replay Audit Support Tool

`audit_ninjatrader_replay.py` is a project-local, on-demand preflight for NinjaTrader replay CSV files. It is not part of the normal day-to-day ETL path and does not modify source files, Parquet, or DuckDB data.

## Location

```text
E:/1TradingApp/TradingTools/etl/support_tools/audit_ninjatrader_replay.py
```

Use the project venv:

```text
E:/1TradingApp/.venv/Scripts/python.exe
```

## What it checks

The helper streams the file with Python's `csv` module, so it can inspect large replay files without loading them all into memory. It checks:

- L1 and L2 row counts
- L1-only versus mixed L1/L2 content
- First and last timestamps
- Expected session-open offset in UTC
- Gaps greater than the configured threshold
- Out-of-order and adjacent duplicate timestamps
- Unknown record types and malformed required fields
- File size for reporting

It does not repair timestamps, fill gaps, rewrite CSVs, or rebuild database tables. It is a diagnostic and gate, not a migration script.

## CLI

```bash
E:/1TradingApp/.venv/Scripts/python.exe E:/1TradingApp/TradingTools/etl/support_tools/audit_ninjatrader_replay.py E:/1TradingApp/NinjaTrader\ Data/NQ\ Replay\ data/20260902.csv --expected-open 05:00:00
```

Useful options:

- `--expected-open HH:MM:SS` — expected UTC open; default `05:00:00`
- `--gap-seconds N` — maximum expected gap; default `5.0`
- `--json` — emit one JSON object per input file
- `--strict` — return exit code `2` when a file needs review or must not be imported

A directory may be passed instead of a single file; the helper audits each matching CSV in sorted order.

## Statuses

| Status | Meaning | Strict-mode behavior |
|---|---|---|
| `READY` | Mixed L1/L2, valid structure, expected open, no material gap/order warning | Allowed |
| `L1_ONLY` | Valid L1 data with no L2 rows; usable for bars but not book microstructure | Allowed with explicit classification |
| `WARNING` | Nonzero expected-open offset, gaps, or ordering anomaly requiring review | Blocked |
| `QUARANTINE` | Malformed or unknown rows | Blocked |
| `ERROR_NO_L1` | No usable L1 records | Blocked |

The `20260902` five-hour bucket issue is already resolved in the ETL/UTC conversion path. The helper remains useful as a regression check if a future source unexpectedly starts at `00:00` instead of the expected UTC open.

## Pipeline placement

The normal replay orchestrator remains unchanged. Invoke this support tool explicitly before a replay import when source quality, timestamp integrity, or L1/L2 coverage needs verification. After it returns an acceptable status, continue with the normal replay pipeline and perform source-to-Parquet-to-DuckDB verification.
