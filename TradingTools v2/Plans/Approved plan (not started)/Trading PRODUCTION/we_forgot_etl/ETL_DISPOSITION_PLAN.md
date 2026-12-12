# ETL DISPOSITION PLAN — v1 (scripts that serve OUR plan)

**Written:** 2026-12-08 · **Scope:** classify every `TradingTools/etl/*.py` by whether it serves the
plan's data flow — **daily trading → measurement → feedback → data management** — versus NinjaTrader
data-pack ingestion or other app areas that the production plan does not use.

**Rule applied:** KEEP only what touches the live decision loop:
`Grid CSV / bars_1min → trade record + OBV/MFI indicators → md → perf.db → session metrics`.
Everything that builds a tick-store (Parquet/L1/L2), renders Streamlit, or audits packs is OUT.

---

## THE ANSWER: **9 scripts survive** (of 27)

| # | Script | Lines | Role in our flow | Verdict |
|---|---|---:|---|---|
| 1 | `trades_report/parse_grid_csv.py` | 277 | Grid CSV → enriched trades (money clean, bar context; legacy -1h 'BST->UTC' shift **REJECTED** 2026-12-10 — already UTC) | **KEEP (reference only — superseded as parser by `csv_to_index_md`)** |
| 2 | `trades_report/csv_to_index_md.py` | 935 | Grid CSV → Markdown (fingerprint merge, MAE/MFE) | **KEEP** |
| 3 | `trades_report/migrate_index_md.py` | 445 | Markdown → perf.db (the governed import) | **KEEP** |
| 4 | `trades_report/commit_trades.py` | 247 | reviewed JSON → perf.db | **KEEP** |
| 5 | `trades_report/create_trades_schema.py` | 190 | perf.db trades/rules/patterns/sessions tables | **KEEP** |
| 6 | `trades_report/session_aggregator.py` | 326 | session-level metrics from perf.db | **KEEP** |
| 7 | `trades_report/session_queries.py` | 479 | perf.db query functions (drop Streamlit binding) | **KEEP** |
| 8 | `build_obv_mfi.py` | 145 | **OBV + MFI(14) from bars_1min** — the indicator series | **KEEP** |
| 9 | `config.py` | 204 | **shared path/config import for all 8 above** (sys.path hack) | **KEEP (dependency)** |
| | **TOTAL** | **3,248** | | **9 scripts** |

> **Correction (R4, second-pass review):** `config.py` was "optional 9th" in v1 — it is **required**.
> Measured: 12 etl scripts `from config import …`; every keeper sys.path-hacks it. Exclude it and all
> 9 break on `ImportError`. It is now KEEP #9; the excluded total is **18**, so **9 + 18 = 27**. ✅

### ✅ RESOLVED (owner decision 2026-12-08) — the 1-min leg is OUT

**Owner ruling:** the `bars_1min` build chain (`build_l1_1sec` → `rollup_l1_mtf` → `add_null_safe_views`,
driven by `run_replay_pipeline`) exists to **build reports**, not to serve active trading. **It stays
EXCLUDED.** `bars_1min` is therefore a **frozen external artifact**: the live trading flow *reads* it
(`build_obv_mfi` KEEP #8) but **nothing in the trading tool census rebuilds it** — and that is correct,
because rebuilding bars is a reporting concern, not a trading one.

Measured for the record (so nobody re-opens this without a measurement):
```
build_l1_1sec.py → bars_1sec → rollup_l1_mtf.py → bars_1min_raw
→ add_null_safe_views.py:119  ALTER TABLE bars_1min_raw RENAME TO bars_1min
```
`bars_1min` today is a VIEW over `bars_1min_raw` (22,984 rows, max 2026-11-27 18:15). If a *report*
ever needs rebuilding, that chain is where it lives — **in the report scripts, not the trading tools.**

**Consequence:** the count is **9 KEEP / 18 EXCLUDE** (unchanged). The v1 "genuine hole" claim is deleted;
there was never a hole in the *trading* flow — only a mis-scoped question.

---

## EXCLUDED — 19 scripts, with the reason (so nothing is "lost" by accident)

### A. NinjaTrader data-pack / tick-store ingestion — 8 files, ~1,431 lines — **OUT (not our flow)**
These build a Parquet/L1/L2 tick-store. Our plan reads `bars_1min` and Grid CSVs, never Parquet.
Confirmed: **no plan mentions "Parquet", "L2", or "l1_1sec";** no live consumer outside
`src/time_region_analysis.py` (a different app area).

| Script | Lines | Why out |
|---|---:|---|
| `build_l1_1sec.py` | 172 | L1 1-sec feature bars (tick-store) |
| `build_l2_1sec.py` | 359 | L2 1-sec snapshots (tick-store) |
| `build_historical_1sec.py` | 141 | historical 1-sec bars (tick-store) |
| `rollup_l1_mtf.py` | 154 | MTF rollup from 1-sec (tick-store) |
| `csv_to_parquet.py` | 228 | CSV → Parquet (pack conversion) |
| `historical_txt_to_parquet.py` | 138 | TXT ticks → Parquet (pack conversion) |
| `build_trades.py` | 118 | trade-tape from L1 side-2/5 Parquet |
| `run_historical_pipeline.py` | 116 | historical pack orchestrator |

### B. Orchestrators for the pack pipeline — 1 file
| `run_replay_pipeline.py` | 147 | replay pack orchestrator (drives the L1/L2 builds above) |

### C. Microstructure view — 1 file
| `create_trade_view.py` | 205 | joins trades to **1-sec** bars — needs the tick-store we're excluding |

### D. DB schema for the market store — 2 files
| `setup_schema.py` | 148 | creates DuckDB schema for bar/tick tables |
| `add_null_safe_views.py` | 174 | NULL-safe views over the tick-store |

> ⚠️ **Exception to check:** if `bar_1min` is *loaded* by anything in group A, it would be a hidden
> dependency. Measured: `build_obv_mfi` reads `bars_1min` **directly** (line 93, `from bars_1min`),
> and `bars_1min` already has 22,984 rows in `replaydata.duckdb` — so OBV/MFI does **not** depend on
> the Parquet chain. Group A is safely out.

### E. Streamlit display — 1 file
| `trades_report/session_display.py` | 542 | Streamlit UI (fact #66: deprecate). Query logic kept in #7; only the rendering retires |

### F. Manual CLI / diagnostic — 5 files
| `trades_report/review_trades.py` | 320 | manual CLI review (optional: keep if you still hand-grade) |
| `trades_report/fix_schema.py` | 44 | one-off schema patch |
| `support_tools/audit_ninjatrader_replay.py` | 243 | pack audit |
| `_check_db.py` | 9 | DB spot-check |
| `_verify_db.py` | 66 | DB verify |

**Excluded total: 18 scripts** (after config.py moved to KEEP #9; the 19 below minus config).

---

## ✅ ROOT FOLDER — `TradingTools/*.py` — OUT of scope (owner ruling 2026-12-08)

**Owner ruling:** the root scripts are **report-building / pipeline orchestration**, not active trading.
They are **not part of the trading-tool census** and **not in the KEEP set.** This closes the R2
question definitively.

`TradingTools/run_daily.py` orchestrates `create_perf_db → run_replay_pipeline → run_historical_pipeline
→ import_session → generate_report → spike_analyzer` — i.e. it builds **reports and DB snapshots**.
That is a reporting concern. **The live trading flow does not call it**; it consumes `perf.db` and the
session file that the 9 keepers write.

| Root script | Role | Scope verdict |
|---|---|---|
| `run_daily.py` | report/pipeline orchestrator | **OUT — reporting** |
| `create_perf_db.py` | ensures perf.db schema | **OUT** (schema comes from `create_trades_schema`, KEEP #5) |
| `import_session.py` | legacy trades → perf.db | **OUT — legacy reporting path** |
| `generate_report.py` | report generation | **OUT — reporting** |
| `spike_analyzer.py` | spike analysis | **OUT — research/reporting** |
| `compare_historical_replay.py` | historical comparison | **OUT — research/reporting** |

**Consequence:** no root script is added to the keep set. The trading census stays **9 KEEP / 18 EXCLUDE**
within `etl/`. The root behaves like the bar-build chain: it exists, it builds reports, and it is
**deliberately outside** this plan's scope.

> Note for whoever runs the archive: the root scripts are NOT being deleted — they keep building
> reports. This plan simply does not own them. If a report build breaks later, that is a
> reporting-scope fix, not a trading-scope one.

---

## Sanity check — what the 8 cover

```
Grid CSV ──parse_grid_csv──┐
                           ├──csv_to_index_md──▶ session .md ──migrate_index_md──▶ perf.db
                           │                                                    │
bars_1min ──build_obv_mfi──▶ obv_mfi tables ─────────────┐                        ├─session_aggregator─▶ metrics
                                                          └─(scribe reads)        └─session_queries────▶ queries
                                                          
perf.db schema: create_trades_schema     JSON path: commit_trades
```

Every arrow the plan names (S2 day file, S3 evidence→DB, S4 fills census, S5 scripts) is served by
one of the 8. **No gap.**

---

## What this drops from the "27" and why it's safe

- **8 tick-store builders** — the plan uses `bars_1min`, not 1-sec/L1/L2. Dead for our flow.
- **2 market-store schema** — belongs to the tick-store, not the trades flow.
- **1 Streamlit display** — deprecated UI.
- **1 microstructure view** — requires the 1-sec join we excluded.
- **5 manual/diagnostic** — not in the automated loop.

**Nothing load-bearing is dropped.** The 19 excluded are either (a) a different data product
(tick-store), (b) a deprecated UI, or (c) manual/diagnostic helpers.

---

## Open decisions before S5 (2 only)

| # | Question | Blocks |
|---|---|---|
| D1 | Is `bars_1min` itself *loaded* by a pack script (so excluding group A breaks the source)? **Measured lean: no** — bars_1min is already populated (22,984 rows) and `build_obv_mfi` reads it directly. Confirm the loader if you want 100%. | S5 census |
| D2 | Keep `review_trades.py` (manual hand-grading) or retire? You said you grade manually sometimes. | Tier-2 disposition |

---

## Placement in the build order

Fold into **S5-G0 (scripts extract)** as: *"Extract 8 tools (list above) + `config.py`; archive 19."*
This is the corrected scripts census — the plan had 0 of 27; after this plan it has 8 named + 19 explicitly archived.
