# Trades Report Pipeline — `TradingTools/etl/trades_report/`

## Overview
This directory contains the complete pipeline for importing, reviewing, and committing trade data into the central performance database (`perf.db`). It supports two input sources:
1. **NinjaTrader Grid CSV exports** (live/replay sessions)
2. **Trading_Index.md** (manually curated historical trade log)

**New:** Also contains all session display logic (queries + Streamlit components) for the Performance Report page.

---

## File Map

| File | Purpose | Key Connections |
|------|---------|-----------------|
| **`config.yaml`** | Central configuration: violation severity levels, cost multipliers, DB paths | Read by `commit_trades.py`, `review_trades.py` |
| **`create_trades_schema.py`** | Creates normalized tables in `perf.db`: `trades`, `rule_violations`, `trade_patterns` | Run once during setup; enables `commit_trades.py` |
| **`parse_grid_csv.py`** | Parses NinjaTrader Grid CSV → `enriched_trades.json` (adds 15-sec bar exit quality from `replaydata.duckdb`) | Reads Grid CSV + `replaydata.duckdb`; writes `enriched_trades.json` |
| **`enriched_trades.json`** | Intermediate: raw Grid trades + exit quality metrics (`potential_ticks_2min`, `exit_timing_quality`, etc.) | Input to `review_trades.py` |
| **`review_trades.py`** | Interactive CLI to assign grades, rules followed/violated, pattern tags → `reviewed_trades.json` | Reads `enriched_trades.json`; writes `reviewed_trades.json` |
| **`reviewed_trades.json`** | Human-reviewed trades with grades, rules, patterns, notes | Input to `commit_trades.py` |
| **`commit_trades.py`** | Writes reviewed trades to `perf.db` (trades + normalized `rule_violations` + `trade_patterns` + `sessions`) | Reads `reviewed_trades.json` + `config.yaml`; writes to `perf.db` |
| **`migrate_index_md.py`** | Parses `Trading_Index.md` markdown tables → `migrated_trades.json` (enriches with 15-sec bar data from `replaydata.duckdb`) | Reads `Trading_Index.md` + `replaydata.duckdb`; writes `migrated_trades.json`; can `--commit` via `commit_trades.py` |
| **`migrated_trades.json`** | Output of migration: all trades from Index.md with exit quality metrics | Can be fed to `commit_trades.py` |
| **`session_aggregator.py`** | Computes session-level metrics from `perf.db.trades` → updates `sessions` + `metrics` tables | Reads `perf.db.trades`; writes `perf.db.sessions` + `perf.db.metrics` |
| **`session_queries.py`** | **NEW** — All DB queries for sessions/trades: `load_sessions()`, `load_session_trades()`, `get_grade_distribution()`, `get_rule_violation_summary()`, `get_pattern_summary()`, `get_exit_type_distribution()`, `get_session_summary_stats()`, `load_session_full()` | Used by `src/pages/2_Performance_Report.py` |
| **`session_display.py`** | **NEW** — All Streamlit display components: `render_session_table()`, `render_trade_details()`, `render_grade_distribution()`, `render_rule_violation_summary()`, `render_pattern_summary()`, `render_exit_type_distribution()`, `render_session_summary()`, `render_session_comparison()`, `render_session_header()`, `render_full_session_view()` | Used by `src/pages/2_Performance_Report.py` |

---

## Data Flow Diagram

```
┌─────────────────────┐
│ NinjaTrader Grid    │
│ CSV Export          │
└─────────┬───────────┘
          ▼
┌─────────────────────┐     ┌─────────────────────┐
│ parse_grid_csv.py   │────►│ enriched_trades.json│
│ (adds 15-sec bar    │     │ (exit quality)      │
│  exit quality)      │     └─────────┬───────────┘
└─────────────────────┘               ▼
                          ┌─────────────────────┐
                          │ review_trades.py    │
                          │ (interactive CLI)   │
                          └─────────┬───────────┘
                                    ▼
                          ┌─────────────────────┐
                          │ reviewed_trades.json│
                          │ (grades, rules,     │
                          │  patterns, notes)   │
                          └─────────┬───────────┘
                                    ▼
                          ┌─────────────────────┐
                          │ commit_trades.py    │
                          │ (writes to perf.db) │
                          └─────────┬───────────┘
                                    ▼
                          ┌─────────────────────┐
                          │ perf.db             │
                          │ • trades            │
                          │ • rule_violations   │
                          │ • trade_patterns    │
                          │ • sessions          │
                          │ • metrics           │
                          └─────────────────────┘

┌─────────────────────┐
│ Trading_Index.md    │
│ (manual trade log)  │
└─────────┬───────────┘
          ▼
┌─────────────────────┐     ┌─────────────────────┐
│ migrate_index_md.py │────►│ migrated_trades.json│
│ (parses markdown,   │     │ (exit quality)      │
│  adds 15-sec bars)  │     └─────────┬───────────┘
└─────────────────────┘               ▼
                          ┌─────────────────────┐
                          │ commit_trades.py    │
                          │ (--commit --replace)│
                          └─────────┬───────────┘
                                    ▼
                          ┌─────────────────────┐
                          │ perf.db (same)      │
                          └─────────────────────┘

┌─────────────────────┐
│ perf.db             │
│ (sessions, trades,  │
│  rule_violations,   │
│  trade_patterns)    │
└─────────┬───────────┘
          ▼
┌─────────────────────┐     ┌─────────────────────┐
│ session_queries.py  │────►│ session_display.py  │
│ (load_sessions,     │     │ (render_session_    │
│  load_session_      │     │  table, render_     │
│  trades,            │     │  trade_details,     │
│  aggregations)      │     │  grade_distribution,│
└─────────────────────┘     │  etc.)              │
                            └─────────┬───────────┘
                                      ▼
                          ┌─────────────────────┐
                          │ src/pages/          │
                          │ 2_Performance_      │
                          │ Report.py           │
                          └─────────────────────┘
```

---

## Usage

> **🐍 Interpreter:** ALL commands run with the project venv — `E:\1TradingApp\.venv\Scripts\python.exe` (has duckdb/pandas/pyarrow/plotly/streamlit). Wherever you see bare `python` below, use that full path.
> **📂 Working dir:** this folder (`TradingTools/etl/trades_report/`) unless stated otherwise.
> Example: `E:\1TradingApp\.venv\Scripts\python.exe parse_grid_csv.py "path/to/Grid.csv"`

### Which importer do I use?

| Situation | Use |
|-----------|-----|
| Just finished a live/replay session → have NinjaTrader Grid CSV export | **This folder:** `parse_grid_csv.py` → `review_trades.py` → `commit_trades.py` |
| Backfilling the old manual trade log (`Trading_Index.md`) | **This folder:** `migrate_index_md.py --commit --replace` |
| Analyzing raw session exports (`NinjaTrades_Temp.sqlite` workflow) | Root-level alternative: `../../import_session.py` |

### 1. One-time Setup
```bash
python create_trades_schema.py
```

### 2. Import from NinjaTrader Grid CSV
```bash
# Parse CSV + enrich with 15-sec bar exit quality
python parse_grid_csv.py "path/to/NinjaTrader Grid 2026-07-29 01-37 AM.csv"

# Interactive review: assign grades, rules, patterns
python review_trades.py enriched_trades.json

# Commit to perf.db
python commit_trades.py reviewed_trades.json
```

### 3. Import from Trading_Index.md (Historical)
```bash
# Parse markdown + enrich + commit in one step
python migrate_index_md.py --commit --replace

# Or just parse to JSON for inspection
python migrate_index_md.py
```

### 4. Recompute Session Metrics
```bash
python session_aggregator.py
```

### 5. Run Performance Report (Streamlit)
```bash
streamlit run src/pages/2_Performance_Report.py
```

---

## Database Schema (perf.db)

> Column-level truth for ALL tables (including `daily_sessions`, not covered here): **`TradingTools v2/data/duckdb/perf.db.schema.md`** (canonical, live-verified).

### `trades` (main table)
| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK | Auto-increment |
| `session_id` | TEXT | e.g., `2026-07-27_NQ_0815` |
| `trade_num` | INTEGER | Sequential within session |
| `entry_time` / `exit_time` | TEXT (ISO) | UTC timestamps |
| `direction` | TEXT | `Long` / `Short` |
| `entry_price` / `exit_price` | REAL | |
| `qty` | INTEGER | Default 1 |
| `ticks` | REAL | Net ticks (signed) |
| `pnl_usd` | REAL | Net P&L including commission |
| `commission_usd` | REAL | Default 5.16 |
| `exit_type` | TEXT | `Target1` / `Stop1` / `Close` |
| `duration_sec` | INTEGER | Hold time |
| `mae_usd` / `mfe_usd` | REAL | Max adverse/favorable excursion |
| `grade` | TEXT | `A+` through `F` |
| `rules_followed` | TEXT (JSON) | Array of rule IDs |
| `rules_violated` | TEXT (JSON) | Array of rule IDs |
| `pattern_tags` | TEXT (JSON) | Array of pattern names |
| `notes` | TEXT | Free-form |
| `potential_ticks_2min` | REAL | Exit quality: max favorable ticks in 2 min post-exit |
| `potential_pnl_2min` | REAL | Exit quality: max favorable P&L in 2 min |
| `max_adverse_2min` | REAL | Exit quality: max adverse P&L in 2 min |
| `exit_timing_quality` | TEXT | `early` / `just_right` / `late` / `neutral` |
| `confidence` | REAL | 1.0 = manually graded |
| `created_at` | TEXT | ISO timestamp |

### `rule_violations` (normalized)
| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK | |
| `trade_id` | INTEGER FK | → `trades.id` |
| `rule_id` | TEXT | e.g., `R-ENTRY-01` |
| `severity` | TEXT | `critical` / `major` / `minor` (from `config.yaml`) |
| `cost_usd` | REAL | Attributed cost (MAE × mult for entry rules, \|P&L\| × mult for mgmt/mistake) |
| `context` | TEXT (JSON) | `{mae_usd, mfe_usd, pnl_usd, exit_type}` |

### `trade_patterns` (normalized)
| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK | |
| `trade_id` | INTEGER FK | → `trades.id` |
| `pattern_name` | TEXT | e.g., `digestion-violation`, `revenge-cluster` |

### `sessions` (summary)
| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK | |
| `session_name` | TEXT UNIQUE | e.g., `2026-07-27_NQ_0815` |
| `session_date` | TEXT | `YYYY-MM-DD` |
| `instrument` | TEXT | Default `NQ` |
| `total_trades` | INTEGER | |
| `wins` / `losses` | INTEGER | |
| `net_pnl` | REAL | |
| `created_at` / `updated_at` | TEXT | |

### `metrics` (computed by `session_aggregator.py`)
100+ columns covering: P&L, win rate, Sharpe/Sortino/Calmar, expectancy, streaks, equity curve, time-bucket P&L, exit type distribution, P&L histogram, revenge trade detection, direction breakdown, MAE blowouts, etc.

---

## Config Reference (`config.yaml`)

```yaml
# Violation severity lookup
VIOLATION_SEVERITY:
  # Critical
  R-ENTRY-01: critical
  R-ENTRY-03: critical
  R-ENTRY-07: critical
  R-MISTAKE-02: critical
  R-MISTAKE-03: critical
  # Major
  R-ENTRY-02: major
  R-ENTRY-04: major
  R-ENTRY-05: major
  R-ENTRY-06: major
  R-MGMT-01: major
  R-MGMT-03: major
  R-MGMT-04: major
  R-MGMT-06: major
  # Minor
  R-MGMT-02: minor
  R-MGMT-05: minor
  R-LIQ-01: minor
  R-LIQ-02: minor
  R-LIQ-03: minor
  R-LIQ-04: minor
  R-LIQ-05: minor
  R-LIQ-06: minor
  R-LIQ-07: minor
  R-SESSION-01: minor
  R-SESSION-02: minor
  R-SESSION-03: minor

# Cost multipliers by severity
VIOLATION_COST_MULTIPLIER:
  critical: 1.0
  major: 0.75
  minor: 0.5
```

---

## Adjacent Files (Outside This Directory)

| File | Location | Relationship |
|------|----------|--------------|
| `Trading_Index.md` | `../miniend/TradingWorkflow/Trading sessons/` | Source for `migrate_index_md.py` |
| `replaydata.duckdb` | `../../data/` | 15-sec bar data for exit quality enrichment |
| `perf.db` | `../../data/` | Target database for all commits |
| `create_perf_db.py` | `../../` | Creates `sessions` + `metrics` tables (run before `create_trades_schema.py`) |
| `import_session.py` | `../../` | Alternative importer for session SQLite DBs |
| `generate_report.py` | `../../` | Reads `perf.db` → HTML performance dashboard |
| `run_daily.py` | `../../` | Full pipeline orchestrator (ETL → import → report → spike) |
| `src/pages/2_Performance_Report.py` | `../../src/pages/` | Streamlit page using `session_queries` + `session_display` |
| `src/components/` | `../../src/components/` | Shared components (filters, charts, metrics, tier2, nav) |

---

## Common Issues & Fixes

| Issue | Cause | Fix |
|-------|-------|-----|
| Trades missing from Session 2 | Empty `rules_violated` cell → markdown row has 16 not 17 cells | Parser now pads missing cells (fixed in `migrate_index_md.py:56-59`) |
| Duplicate session `2026-08-04` | Migration run before Index.md used consistent session IDs | Delete via SQL or re-run with `--replace` |
| `review_trades.py` hangs | No `enriched_trades.json` exists | Run `parse_grid_csv.py` first |
| `commit_trades.py` fails on FK | `create_trades_schema.py` not run | Run schema creation first |
| Pattern tags not showing | `commit_trades.py --replace` doesn't clean `trade_patterns` | Manually delete or update commit logic |

---

## Quick Verification

```bash
# Check trade counts per session
sqlite3 ../../data/perf.db "SELECT session_id, COUNT(*) FROM trades GROUP BY session_id;"

# Verify all 81 trades from Index.md
sqlite3 ../../data/perf.db "SELECT session_id, COUNT(*) FROM trades GROUP BY session_id;"
# Expected: 2026-07-27_NQ=13, 2026-07-27_NQ_0815=52, 2026-07-28_NQ=16
```

---

## Architecture Summary (2026-08-05)

```
TradingTools/
├── etl/trades_report/           ← ALL session logic here
│   ├── session_queries.py       ← Data layer (DB queries)
│   ├── session_display.py       ← UI layer (Streamlit components)
│   ├── session_aggregator.py    ← Metrics computation
│   ├── commit_trades.py         ← ETL commit
│   ├── migrate_index_md.py      ← Index.md migration
│   ├── parse_grid_csv.py        ← Grid CSV parsing
│   ├── review_trades.py         ← Interactive review
│   ├── create_trades_schema.py  ← Schema creation
│   ├── config.yaml              ← Violation config
│   └── README.md                ← This file
│
├── src/pages/
│   └── 2_Performance_Report.py  ← Thin page (~180 lines)
│       ├── imports from etl.trades_report.session_queries
│       ├── imports from etl.trades_report.session_display
│       └── imports from src.components (shared)
│
└── src/components/              ← Shared reusable components
    ├── filters.py
    ├── charts.py
    ├── metrics.py
    ├── tier2.py
    └── nav.py
```

**Status:** All queries and display components functional; Streamlit page loads. Trade counts change with every import — check live: `SELECT session_name, total_trades FROM sessions ORDER BY session_date;`

---

*Last updated: 2026-08-24 (added env/interpreter guide + importer decision table + canonical schema pointer)*  
*Pipeline version: Trading_Index.md migration complete (81 trades committed)*  
*Refactor: Session display logic moved to etl/trades_report/ (session_queries.py + session_display.py)*