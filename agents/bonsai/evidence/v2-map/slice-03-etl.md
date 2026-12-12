# Slice S03
Area: TradingTools v2/etl/ (top-level files only; do NOT recurse into trades_report/ or any subfolder)
Date: 2026-12-12 UTC
Status: candidate — **COORDINATOR VERIFIED 2026-12-12** (entries exact vs disk; all quotes verbatim; NO SOURCE FOUND discipline correct).

Immediate subfolder names (listed only, not recursed): `__pycache__`, `trades_report`

## Census

| path | type | purpose | evidence |
|---|---|---|---|
| .role | file | Declares the folder's role: ETL code at ROOT (was miniend/etl/) | .role text: "C4: ETL code at ROOT (was miniend/etl/)" |
| _run_obv_test.py | file | NO SOURCE FOUND | (no docstring / top comment; code only) |
| build_obv_mfi.py | file | Builds OBV + MFI(14) 1-minute tables from bars_1min, writing the obv_mfi_1min table per instrument + session | docstring: "Build OBV + MFI(14) 1-minute tables from bars_1min" |
| config.py | file | Centralized paths, constants, and schema definitions for the ETL pipeline (all paths derived from _paths.py) | docstring: "Configuration for TradingTools ETL Pipeline" + "Centralized paths, constants, and schema definitions." |

## Discrepancies / uncertain

- `_run_obv_test.py`: no docstring or top comment, so `NO SOURCE FOUND` (not asserted). The code itself shows it runs `build_obv_mfi.py` via `runpy.run_path` with `sys.argv = ["build_obv_mfi.py", "--date", "20261127", "--instrument", "NQ"]` and points `_paths.REPLAY_DB` at `_obv_test.duckdb` — i.e., a one-off test harness — but that is a code observation, not a docstring, and is therefore not asserted as the purpose.
- `trades_report/` and `__pycache__/` are subfolders, listed by name only per the S03 scope; no recursion performed.
