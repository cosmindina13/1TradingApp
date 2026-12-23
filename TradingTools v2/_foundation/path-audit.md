# Path audit — `TradingTools v2/`

**Status: CURRENT · re-measured 2026-12-21 · replaces the 2026-12-08 `miniend/` snapshot**

Scope: every `.py` file under `E:/1TradingApp/TradingTools v2/` **except** the frozen
v1 byte-copy at `scripts/pipeline/` (see `docs/p1_1.md`).

## The v2 method — one resolver, one anchor

`_paths.py` at the v2 root is the **only** module allowed to hold an absolute path
literal. Every script bootstraps it from its own `__file__` and imports a named
constant; nothing re-derives a DB path.

```python
REPO_ROOT = Path(__file__).resolve().parents[0]   # this file sits at the v2 root
APP_ROOT  = REPO_ROOT.parent                      # '1TradingApp'
```

Exports (measured from `_paths.py`):

| name | resolves to | purpose |
|---|---|---|
| `REPO_ROOT` | `E:/1TradingApp/TradingTools v2` | v2 root |
| `APP_ROOT` | `E:/1TradingApp` | parent (NinjaTrader exports only) |
| `DATA_ROOT` / `RAW_ROOT` / `DUCKDB_ROOT` | `<v2>/data` · `raw` · `duckdb` | v2-owned data tree |
| `CANONICAL_DATA` | `<v2>/data/duckdb` | the ONLY DB root |
| `FORBIDDEN_DATA` | `E:/1TradingApp/data` | decoy root — never for DBs |
| `REPLAY_DB` | `<v2>/data/duckdb/replaydata.duckdb` | bars |
| `GLOBAL_DB` | `<v2>/data/duckdb/global_processed.duckdb` | `section_findings` etc. |
| `HISTORICAL_DB` / `PERF_DB` / `NEWS_DB` | `<v2>/data/duckdb/{historicaldata.duckdb,perf.db,news_sentiment.duckdb}` | |
| `SESSION_CONTAINERS` | `<v2>/miniend/trading_sessions` | the v2 session corpus |

`python _paths.py` prints the resolver's own check and currently reports
`replay_db_exists: True`, `canonical_exists: True`.

The single-writer store for `global_processed.duckdb` is `scripts/core/store.py`; its
`_assert_db_path()` enforces that the resolved path ends `.../data/duckdb/<file>.duckdb`.

## Measured state — 2026-12-21

**Dead v1 paths in code: 0 executable sites.**

A sweep this session fixed the bulk: 61 `.py` files re-pointed from the deleted
`TradingTools/data/{replaydata,global_processed}.duckdb` to
`TradingTools v2/data/duckdb/...`, including `core/store.py` (anchor corrected from
`parents[3]` to `parents[2]`, guard relaxed to `data/duckdb/`), the two shared
renderers, the `shared_features` joins, the charttool payload builders and every
section tool/pipeline under `scripts/sections/`. Two escaped-backslash literals
(`build_section_chart.py`) and the `data/raw` sample script were re-pointed as well.

Residual non-executable mentions (documentation strings, not paths):

- `scripts/pipeline/**` — frozen v1 copy (798 files), deliberately untouched.
- `scripts/shared/.retired/20261117_price_normalizer/price_normalizer.py` — retired.
- `tests/_scan_literals.json` — a generated scan snapshot; regenerating it is a
  separate task (it records historical literals).

## Retired constants (2026-12-21)

The v1 tree is gone and the old v1 corpus was **absorbed** into v2 session
containers, so these `_paths.py` names were **removed** (they resolved to
non-existent dirs):

`SRC_ROOT`, `TRADING_SESSIONS`, `TRADING_SESSONS`, `V2_TRADING_WORKFLOW_ROOT`,
`V2_TRADING_SESSIONS`, `V2_INDEX_MD`, `GRID_CSV_DIR`.

Replaced by `SESSION_CONTAINERS = REPO_ROOT / "miniend" / "trading_sessions"`.
Consumers updated: `etl/trades_report/{csv_to_index_md,parse_grid_csv,migrate_index_md,
review_trades}.py` — `CSV_DIR` now scans `data/raw/sessions-*`, `INDEX_MD` is
`OUT_ROOT / "Trading_Index.md"`. `upload_reports.py`'s `TRADING_SESSIONS_ROOT`
(`miniend/trading_sessions`) is a live v2 dir and stays.

## Fixed since the 2026-12-08 snapshot

- The three `TRADING_TOOLS_DIR` three-`dirname` climbs (`csv_to_index_md.py`,
  `migrate_index_md.py`, `parse_grid_csv.py`) now import `_paths` (P1.2) and scan the
  v2 session containers.
- `tests/test_paths_resolve.py` now asserts the resolved paths exist (59 passed,
  0 failed) and checks `RAW_ROOT` + `SESSION_CONTAINERS` as the v2 corpora.
- All six sections pass `run_section.py --check` (exit 0). Procedure:
  `docs/SECTION-PATH-FIX-RUNBOOK.md`.

## Historical (2026-12-08 snapshot, retained for the record)

The original audit covered the then-existing `miniend/` tree and found the three
`dirname`-climb defects listed above. Those paths are retired; the current version of
this document supersedes the file classification table. The snapshot's own wording
("`miniend/` does not exist under the target root; canonical DB external") is what
the P1.2 path sweep + `_paths.py` resolution replaced.
