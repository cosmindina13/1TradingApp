# ETL CENSUS — the folder the Production plan never mentioned

**Measured:** 2026-12-08 · `wc -l` over `etl/**/*.py` (excl. `__pycache__`) → **27 files, 6,572 lines**
**Cross-check:** `grep -l "<script>" S1..S6_FINAL.md` → **ZERO of 27 named. The word "etl" appears in none of the six plans.**

> Count note (corrected after second-pass review R10): authoritative line count is **`wc -l` = 6,572**
> (a `splitlines()` walk reads 6,582 because it counts final unterminated lines; `wc -l` is the standard
> every other plan uses). Use **27 / 6,572 / 24 data-processing**.
> **Scope note (R2):** this census covers `etl/` only. `TradingTools/*.py` root scripts (`run_daily.py`
> etc.) are a *separate, also-missing* census — see ETL_DISPOSITION_PLAN §"TradingTools root".

You were right. The ETL folder is invisible to the production plan. This is the largest single
omission found in this reconciliation pass.

---

## The 3 groups (by function, from the docstrings) — VERIFIED SUMS (wc -l)

| Group | Files | Lines |
|---|---:|---:|
| **A — market data build** | 14 | 2,449 |
| **B — trades report (CSV→md→DB)** | 10 | 3,805 |
| **C — support / diagnostic** | 3 | 318 |
| **TOTAL** | **27** | **6,572** |
| **data-processing (A+B)** | **24** | **6,254 (95%)** |

### Group A — MARKET DATA BUILD (bars, features, DB schema) — 14 files, 2,453 lines
| Script | Lines | Does |
|---|---:|---|
| `setup_schema.py` | 148 | Creates the DuckDB schema |
| `config.py` | 204 | Pipeline config (shared by all) |
| `csv_to_parquet.py` | 228 | CSV → Parquet converter |
| `historical_txt_to_parquet.py` | 138 | TXT ticks → Parquet |
| `build_l1_1sec.py` | 172 | L1 1-second feature bars |
| `build_l2_1sec.py` | 359 | L2 1-second snapshots |
| `build_historical_1sec.py` | 141 | Historical 1-sec feature bars |
| `rollup_l1_mtf.py` | 154 | Multi-timeframe rollup from 1-sec |
| `build_obv_mfi.py` | 145 | **OBV + MFI(14) 1-min tables — the indicator series scribe queries** |
| `build_trades.py` | 118 | Trade-tape tables from L1 parquet |
| `create_trade_view.py` | 205 | Trade integration view |
| `add_null_safe_views.py` | 174 | NULL-safe views |
| `run_replay_pipeline.py` | 147 | Replay orchestrator |
| `run_historical_pipeline.py` | 116 | Historical orchestrator |

*(13 core + config.py counted here; the two orchestrators make the "pipeline" real.)*

### Group B — TRADES REPORT (Grid CSV → Markdown → DB) — 10 files, ~3,810 lines
| Script | Lines | Does |
|---|---:|---|
| `csv_to_index_md.py` | **935** | **Grid CSV → Trading_Index.md** (fingerprint merge, MAE/MFE, `--commit`) |
| `session_display.py` | 542 | Streamlit components (rendering) |
| `session_queries.py` | 479 | perf.db query functions |
| `migrate_index_md.py` | 445 | **Trading_Index.md → perf.db** (LIMITATIONS §4 names this as "the governed pipeline") |
| `session_aggregator.py` | 326 | Session-level metrics from perf.db |
| `review_trades.py` | 320 | Manual CLI review of enriched trades |
| `parse_grid_csv.py` | 277 | Grid CSV → enriched_trades.json (legacy -1h 'BST->UTC' shift **REJECTED** 2026-12-10 — timestamps already UTC; bar context) |
| `commit_trades.py` | 247 | reviewed_trades.json → perf.db |
| `create_trades_schema.py` | 190 | perf.db trades/rules/patterns/sessions tables |
| `fix_schema.py` | 44 | schema patch |

### Group C — SUPPORT / DIAGNOSTIC — 3 files, ~318 lines
| Script | Lines | Does |
|---|---:|---|
| `support_tools/audit_ninjatrader_replay.py` | 243 | Audit mixed L1/L2 replay CSVs |
| `_check_db.py` | 9 | DB spot check |
| `_verify_db.py` | 66 | DB verification |

**Count directly relevant to "data processing":**
- **Group A (market data): 13** — these *build the bars/indicators* the whole app reads.
- **Group B (trades report): 10** — these *are* the trade-record pipeline (CSV → md → DB).
- **Group C (support): 3** — diagnostics, not in the data path.

**→ 24 of 27 scripts are data processing. 3,805 of 6,572 lines (58%) are the trades-report layer alone.**

---

## What this means for the production plan

### The plans that *name* ETL functions but never the scripts
- **S3** (evidence → DB) references the *governed import* but names only `migrate_index_md.py --commit` — one of 10.
- **S4** (fills census) parses Grid CSVs **itself** (`csv.DictReader`) — re-implementing `parse_grid_csv.py` 277 lines of money-cleaning (its 'BST->UTC' -1h shift is a rejected legacy bug — erratum 2026-12-10; CSV already UTC).
- **S5** §2.3 says "15 CSVs / 504 fills" but the parser that has computed that for months is `parse_grid_csv.py`.
- **S1** pins the DB root but never says how bars get *into* it — that's `run_replay_pipeline.py` / `build_obv_mfi.py`.
- **S2** needs OBV/MFI per bar (`06_signs_missed`) — the table is built by `build_obv_mfi.py`, unnamed.

### The concrete risk if unaddressed
1. **Duplicate re-implementation** — S4's ad-hoc CSV parser will drift from `parse_grid_csv.py` exactly
   as `auto_grid()` drifted from `csv_to_index_md.py` (that's how 11-26 got 4 P&L sign formats).
2. **Indicator provenance lost** — `build_obv_mfi.py` defines OBV/MFI. If the plan assumes those columns
   "exist" without owning their build, a schema rebuild silently breaks `06_signs_missed`.
3. **Two DB writers** — `migrate_index_md.py` / `commit_trades.py` already own perf.db. S3/S4 inventing a
   second path = the same "two writers" bug S2 N1 forbids, but at the DB layer.
4. **Streamlit residue** — `session_display.py` (Streamlit) was in the DEPRECATE list (fact #66), but it's
   in the same folder the plan needs — extraction must separate keep (queries/aggregator) from retire (display).

### Classification the plan needs (proposed)
| Class | Scripts | Disposition |
|---|---|---|
| **KEEP — market data build** | `build_obv_mfi`, `build_l1/l2_1sec`, `rollup_l1_mtf`, `build_trades`, `create_trade_view`, `add_null_safe_views`, `setup_schema`, `run_*_pipeline` | live scripts → S5 extract |
| **KEEP — trade record** | `parse_grid_csv`, `csv_to_index_md`, `migrate_index_md`, `commit_trades`, `create_trades_schema`, `session_aggregator`, `session_queries` | live scripts → S5 extract; these ARE the CSV authority |
| **RETIRE** | `session_display` (Streamlit), `fix_schema`, `_check_db`, `_verify_db` | archive (deprecated UI / one-off) |
| **REFERENCE** | `support_tools/audit_ninjatrader_replay`, `review_trades` | archive, keep for audits |

---

## The headline numbers you asked for

- **27 scripts** in `etl/` (verified `pathlib` walk).
- **24 are data processing** (14 market-data build + 10 trades-report) — **95% of the folder**.
- **27 of 27 are unmentioned** in S1–S6. **0% coverage.** The word "etl" is absent from all six plans.
- **6,572 lines** — larger than the entire `scribe_v1/` (797) by 8×, and bigger than any single section's
  own scripts the plan does describe.

**This should be a numbered item in the production plan, not a footnote** — most naturally folded into
**S5 (scripts extract)**, which is the section that owns "what live code exists." ETL is the biggest piece
of live code and it was missing from the census entirely.
