---
name: miniend
description: "The raccoon's command center. Activated when the user asks for data analysis, query execution, session processing, or performance reporting."
trigger_keywords:
  - "miniend"
  - "command center"
  - "analysing trades"
  - "analyze trades"
  - "queries from db"
  - "query from db"
  - "data analysis"
  - "query execution"
  - "session processing"
  - "performance reporting"
  - "trade analysis"
  - "market data"
  - "spike analysis"
  - "time region"
  - "session metrics"
  - "trade time distribution"
  - "perf_time_region"
  - "perf.db"
  - "historicaldata.duckdb"
  - "replaydata.duckdb"
  - "instruments"
  - "performance"
  - "database"
  - "query"
  - "analyze"
  - "analyse"
# nav metadata (navigation engagement — keep)
section: miniend
contract: .hermes/skills/miniend/SKILL.md
focus_roots:
  - TradingTools/miniend
seed_hints:
  - TradingTools/miniend/_run_query.py
  - TradingTools/miniend/query-catalog.md
seed_protocol: architecture/contracts/SEED_PROTOCOL.md
---

# miniend

# miniend

`miniend` is the agent-facing command center for query routing, analysis, and
performance reporting. It coordinates work over the canonical data stores; it
does not own ETL, event algorithms, vision, or project-wide dependency policy.

## Navigation

- This section's entry points: `TradingTools/miniend/_run_query.py` (query
  routing), `TradingTools/miniend/query-catalog.md` (query catalog).
- For any path or data-source route, use the `project-structure` skill and
  `architecture/tools/nav.py`. Authority: `architecture/ARCHITECTURE.md`; the embedded
  **Contract** below is this section's authority. Load `references/operational.md`
  only for command parameters, schemas, or troubleshooting.

Live trading/query sessions do not scan the project or generate a focus map.


## Contract

### Data authority

| Need | Authority | Rule |
|---|---|---|
| Trade performance | `TradingTools/data/perf.db` | Trade questions use this store only. |
| Replay bars | `TradingTools/data/replaydata.duckdb` | Query through the market-data boundary. |
| Historical bars | `TradingTools/data/historicaldata.duckdb` | Query through the market-data boundary. |
| Session context | `TradingTools/miniend/TradingWorkflow/Trading sessons/` | Read only the current task context. |
| Generated results | Task-scoped output | Never durable business truth. |

### Entry points

- Query runner: `TradingTools/miniend/_run_query.py`
- Query catalog: `TradingTools/miniend/query-catalog.md`
- Event scripts: `TradingTools/miniend/scripts/`
- Agent helpers: `TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/`
- Evidence artifacts validate against `architecture/contracts/schemas/` via `python architecture/tools/validate_artifact.py` (`--list` shows the registry). An unknown `schema` id is INVALID, never skipped. Frozen scanners are never edited by a schema change.


## Detailed Reference

`references/operational.md` retains the previous command list, schema map,
query examples, troubleshooting notes, and raccoon workflow details. Load it
on demand rather than paying for it on every `miniend` trigger.

# miniend

## 🗺️ miniend — Data Analysis Command Center

> **All data lives in `E:\1TradingApp\TradingTools\data\`** — no external directories needed.
>
> **🚫 SCOPE RULE (hard, user-mandated Aug 2026):** Answer ALL trade questions ONLY from this directory — perf.db is authoritative. NEVER roam to Desktop folders (`OldTradingData`, `NinjaTrader Data`) or raw NinjaTrades sqlite exports; they are old, mislabeled, and off-limits. If perf.db has no trades for a date ⇒ no trading session happened that day. Period.
>
> **📐 PERF.DB SCHEMA:** Full column-level reference lives at `E:\1TradingApp\TradingTools\data\perf.db.schema.md` (verified against live DB Aug 2026). Read it before writing any non-trivial SQL against perf.db. Table map below; behavioral gotchas here because they change HOW you query:
>
> **🕳️ Empty-husk gotcha:** a `sessions` row can exist with ZERO `trades` rows — that's an empty/partial import, NOT a traded day. Always verify with `COUNT(*) FROM trades WHERE session_id=X`. Join quirk: `trades.session_id` is TEXT while `metrics.session_id` is INTEGER — cast before joining.
## ⚡ Available Queries

| Query | What It Does | Parameters |
|-------|-------------|------------|
| **session_metrics** | P&L, win rate, Sharpe for a session | session_name (optional, defaults to all) |
| **trade_time_distribution** | P&L by entry hour-of-day | (none) |
| **time_region_analysis** | Price action by time-of-day windows | instrument, timeframe, regions |
| **perf_time_region** | Trade P&L grouped by entry time window | (none) |
| **spike_analysis** | 15-sec bar volatility spikes | db_path, optional start/end time |
| **event_measurer.py** | **Resolution-agnostic event measurement** — any event spec, `--bars 1min/15sec/5sec/hybrid`. See `event-pattern-detection` skill. | event_name, --date, --bars |
| **event_london_open_v1.py** | **Multi-resolution 09:00 event engine** — 5/15/1-min bars, `--bars`, `--aggregate`, `--normalized` (clean 0%=baseline timeline), `--min-range N`. `--normalized` caps drop% at ±200% for <50-tick events and floors peak at 40 ticks for <40-tick events. | --date, --bars, --aggregate, --normalized, --min-range |
| **event_london_open_normalized.py** | **Normalized 09:00 timeline** — 0% baseline (08:58), peak=100%, drop%/recovery %. ≥14 tick noise floor, index-based baseline. Capping for <40-tick events (floor peak at 40), ±200% cap for 40-50 tick range. See `event-pattern-detection` pitfall #15. | --all-dates |
| **measure_event_bars.py** | Average buildup/sell durations across resolutions | — |
| **measure_0900_event.py** | Per-day direction, surge, timing for 09:00 UTC event | — |
| **available_instruments** | List instruments in both DuckDB databases | (none) |

## 🗄️ Database Schema Reference

### historicaldata.duckdb → `bars_*` tables

| Column | Type | Example |
|--------|------|---------|
| `instrument` | TEXT | "NQ" |
| `bucket` | TIMESTAMP | "2026-07-27 08:00:00" |
| `open` | REAL | 28690.00 |
| `high` | REAL | 28715.00 |
| `low` | REAL | 28685.00 |
| `close` | REAL | 28708.75 |
| `volume` | INTEGER | 15420 |
| `vwap` | REAL | 28695.50 |
| `delta` | INTEGER | 3200 |
| `book_imbalance_0_5` | REAL | 0.15 |

### replaydata.duckdb → `bars_*` tables (same schema + extensions)

Same 26-column schema as historicaldata.duckdb, but with real microstructure data in extension columns (vwap, delta, book_imbalance, spread, etc.).

### perf.db — SQLite (6 tables)

Full column reference: `E:\1TradingApp\TradingTools\data\perf.db.schema.md`

| Table | Role |
|-------|------|
| `sessions` | One row per imported trading day (summary stats incl. net_pnl, W/L, violations) |
| `trades` | Per-trade detail — **QUERY THIS FIRST** (pnl_usd, mae/mfe, grade, exit_type, 2-min potential) |
| `metrics` | Derived aggregates per session (~65 cols; legacy `trades_json` inside) |
| `rule_violations` | Rule breaks keyed by `trade_id` (rule_id, severity, cost_usd) |
| `trade_patterns` | Setup tags keyed by `trade_id` |
| `daily_sessions` | Market-context snapshot per day (overnight levels, S/R, journal fields) |

## 📋 Query Examples

### 1. session_metrics
**Source:** perf.db → sessions + metrics tables
**Returns:** P&L, win rate, profit factor, Sharpe, drawdown, expectancy per session
```bash
python miniend/_run_query.py session_metrics
```

### 2. trade_time_distribution
**Source:** perf.db → metrics.trades_json
**Returns:** P&L grouped by entry hour-of-day
```bash
python miniend/_run_query.py trade_time_distribution
```

### 3. time_region_analysis
**Source:** historicaldata.duckdb → bars_1min table
**Parameters:** `--instrument`, `--timeframe`, `--regions`
**Returns:** Price direction, return %, win rate, volatility, volume per time region
```bash
python miniend/_run_query.py time_region --instrument CL --timeframe 1min --regions "07:00-08:00:Morning,12:00-13:00:Lunch"
```

### 4. perf_time_region
**Source:** perf.db → metrics.trades_json
**Returns:** Trade P&L grouped by entry time-of-day window
```bash
python miniend/_run_query.py perf_time_region
```

### 5. spike_analysis
**Source:** historicaldata.duckdb or replaydata.duckdb → bars_15sec table
**Parameters:** `--db`, optional `--start` and `--end` time filters
**Returns:** Volatility spike events with timestamps, magnitude, and context
```bash
python miniend/_run_query.py spike --db "data/historicaldata.duckdb" --instrument NQ
```

### 6. available_instruments
**Source:** historicaldata.duckdb + replaydata.duckdb + perf.db
**Returns:** Distinct instruments and timeframes available in each database
```bash
python miniend/_run_query.py instruments
```
## 🧠 Memory Map (No Re-Loading Needed)

| File | Key Functions | DB Used | Return Type |
|------|--------------|---------|------------|
| `src/time_region_analysis.py` | `analyze_time_regions(instr, tf, regions)` | historicaldata.duckdb | list[dict] |
| `src/time_region_perf.py` | `analyze_perf_time_regions()` | perf.db | DataFrame |
| `spike_analyzer.py` | `analyze_to_dict(db_path)` | historicaldata.duckdb / replaydata.duckdb | dict |
| `import_session.py` | `calc_metrics(trades, name)` | perf.db | dict |
| `create_perf_db.py` | `create_perf_db(session_path)` | perf.db | None |

## 🔍 Ad-Hoc Exploration Routing (absorbed from data-investigator)

| Need | Go To |
|------|-------|
| Pre-built query commands, params, `refine` post-processor | `TradingTools/miniend/query-catalog.md` |
| perf.db columns | `TradingTools/data/perf.db.schema.md` (canonical) |
| DuckDB bars schema / ETL architecture | `project-structure` and `db-data-pipeline` skills |
| ETL scripts & batch commands | `db-data-pipeline` skill |
| Directory tree, DB file locations | `project-structure` skill |

**Ad-hoc connection snippets:** SQLite `PRAGMA table_info(<t>)`; DuckDB `SHOW TABLES; DESCRIBE <table>; SELECT column_name, column_type FROM information_schema.columns WHERE table_name='<t>';`

## 🧰 Tools in `query-ai-scripts/` (your AI toolkit)

All live in **`E:\\1TradingApp\\TradingTools\\miniend\\TradingWorkflow\\Trading sessons\\query-ai-scripts\`** — alongside `_raccoon_query.py` and `session_startup.py`. Run them with the project venv (`E:/1TradingApp/.venv/Scripts/python.exe`), never bare `python`.

| Tool | What It Is / What It Does | When To Use |
|------|---------------------------|-------------|
| **`TOOL-ISSUES.md`** | **Living log of tool failures & fixes** — symptom / root cause / fix / prevention per issue. | **CLOCK IT IN FIRST.** Before fighting any tool >2 attempts, consult this. It catalogs the free-tier arg-drop disease, `patch` non-unique traps, `execute_code`≠bash, venv-vs-system-python, `read_file` dedup — and the exact switch-mechanism + verify-by for each. |
| **`chunk_writer.py`** | **Automated chunked file writer** for models that drop large tool-call args. One call splits at safe paragraph/table boundaries, writes each chunk, verifies byte-count + content, reassembles, and cleans up. `--content`, `--from-file`, stdin pipe, or `--reassemble`. Tested 22.9KB → 4 chunks → byte-perfect. | **ANY file write >8KB** (or >6KB to be safe) on free/preview models. Do NOT try `write_file` first and switch after it drops — route to chunk_writer immediately. **It is a standalone tool — NEVER import it into other scripts or integrate it.** |

> Memory note: `_raccoon_query.py` & `session_startup.py` are documented in the **`raccoon-coach`** skill (live coaching / session startup), since that's who consumes them. miniend owns the *data* side; raccoon-coach owns the *execution* side. Clean division.

## 🛠️ Troubleshooting

| Problem | Solution |
|---------|----------|
| `UnicodeEncodeError` on emoji print | Use `python -c "...; print(json.dumps(r, indent=2))"` instead of functions that print emoji |
| `ModuleNotFoundError` | Ensure `sys.path.insert(0, 'src')` is in the command for src/ modules |
| `FileNotFoundError` | Use absolute paths: `r'E:\\1TradingApp\\TradingTools\\data\\perf.db'` |
| `market_data.db not found` | The old `market_data.db` has been replaced by `historicaldata.duckdb` and `replaydata.duckdb` |

## 🦝 Raccoon Logic

- If the user asks for data, miniend finds the fastest path to answers
- If the data is missing, miniend knows what to import next
- If something's broken, miniend logs the bug and suggests a fix
- All roads lead through `E:\1TradingApp\TradingTools\data` — that's the shiny trash pile we guard
- **You ask → I execute → I report.** No re-loading needed.
- For chart capture / vision reads → `vision-live` skill (split out 2026-09-05).
