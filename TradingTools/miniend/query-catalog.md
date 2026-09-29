# 📚 miniend Query Catalog

> A living index of all available queries, filters, and complex query patterns.
> Updated as new commands are added to `_run_query.py`.
> **Last updated:** 2026-07-26

---

## 🚀 Available Commands

| Command | Description | Parameters | Cache Path | Status |
|---|---|---|---|---|
| `session_metrics` | P&L, win rate, Sharpe for sessions | `--session "name"` (optional) | `miniend/perf/session_metrics.json` | ✅ Working (schema+hints) |
| `instruments` | List instruments from both DBs | (none) | `miniend/data/available_instruments.json` | ✅ Working |
| `trade_time_distribution` | P&L by entry hour-of-day | (none) | `miniend/perf/trade_time_distribution.json` | ✅ Working |
| `time_region` | Price action by time-of-day windows | `--instrument`, `--timeframe`, `--regions`, `--start-date`, `--end-date` | `miniend/time_region/{instrument}_{date}.json` | ✅ Working |
| `perf_time_region` | Trade P&L grouped by entry time window | `--regions` (optional) | `miniend/perf_time/all_sessions.json` | ✅ Working (⚠️ see notes) |
| `spike` | 15-sec bar volatility spikes | `--db`, `--start`, `--end`, `--vol-multiplier` | `miniend/spike/{session_name}.json` | ✅ Working |
| `refine` | Generic JSON post-processor | `--input`, `--filter`, `--sort`, `--limit` | `miniend/perf/refined.json` | ⏳ Phase 3 (not implemented) |

---

## 🔍 Filter Reference

### `--session`
Filter session metrics by session name.
```bash
python _run_query.py session_metrics --session "07-23 2 NQ"
```

### `--instrument`
Filter market data queries by instrument (CL, NQ, ES, etc.).
```bash
python _run_query.py time_region --instrument CL --timeframe 1min
```

### `--timeframe`
Filter market data by timeframe (1min, 15sec, etc.).
```bash
python _run_query.py time_region --instrument NQ --timeframe 15sec
```

### `--regions`
Define time-of-day regions for analysis.
```bash
# Format: "HH:MM-HH:MM:Name,HH:MM-HH:MM:Name"
python _run_query.py time_region --instrument CL --timeframe 1min \
  --regions "07:00-08:00:Morning Open,12:00-13:00:Lunch,14:00-16:00:Close"
```

Also used with `perf_time_region` to group trades by entry time window:
```bash
python _run_query.py perf_time_region --regions "09:00-10:00:Early,10:00-12:00:Mid,12:00-14:00:Afternoon,14:00-16:00:Close,16:00-18:00:Late"
```

### `--start-date` / `--end-date`
Filter market data by date range.
```bash
python _run_query.py time_region --instrument CL --timeframe 1min \
  --start-date 2026-06-09 --end-date 2026-06-15
```

### `--db`
Specify a SQLite database for spike analysis. Can be either:
- `database/market_data.db` (central market data DB — auto-detects instrument)
- A session DB with a `bars` table (from `process_session.py`)

```bash
python _run_query.py spike --db "database/market_data.db"
```

### `--start` / `--end`
Time range filter for spike analysis (HH:MM format).
```bash
python _run_query.py spike --db "session.sqlite" --start 08:00 --end 12:00
```

### `--vol-multiplier`
Volatility threshold multiplier for spike detection (default: 1.04).
```bash
python _run_query.py spike --db "session.sqlite" --vol-multiplier 1.05
```

---

## 📊 Example Outputs

### session_metrics
```bash
python _run_query.py session_metrics
```
Returns all sessions with P&L, win rate, profit factor, Sharpe, drawdown, expectancy:
```json
[
  {
    "session_name": "07-23 2 NQ",
    "session_date": "2026-07-23",
    "instrument": "NQ",
    "total_trades": 38,
    "total_pnl": 2033.92,
    "win_rate": 73.7,
    "profit_factor": 1.41,
    "sharpe_ratio": 0.14,
    "expectancy_dollar": 53.52,
    "max_drawdown": 2530.8
  },
  {
    "session_name": "NQ 07-24",
    "session_date": "2026-07-24",
    "instrument": "NQ",
    "total_trades": 83,
    "total_pnl": 3761.08,
    "win_rate": 73.5,
    "profit_factor": 1.61,
    "sharpe_ratio": 0.17,
    "expectancy_dollar": 45.31,
    "max_drawdown": 2158.2
  }
]
```

### instruments
```bash
python _run_query.py instruments
```
Lists instruments available in both databases:
```json
{
  "market_data": [
    {"instrument": "CL", "timeframe": "15sec"},
    {"instrument": "CL", "timeframe": "1min"},
    {"instrument": "NQ", "timeframe": "15sec"},
    {"instrument": "NQ", "timeframe": "1min"}
  ],
  "perf": ["NQ"]
}
```

### trade_time_distribution
```bash
python _run_query.py trade_time_distribution
```
Groups all trades by entry hour-of-day:
```json
[
  {"hour": "Hour 09", "pnl": -802.56, "trades": 16},
  {"hour": "Hour 10", "pnl": -1120.96, "trades": 6},
  {"hour": "Hour 11", "pnl": 1590.52, "trades": 28},
  {"hour": "Hour 12", "pnl": 1618.4, "trades": 10},
  {"hour": "Hour 13", "pnl": 1442.6, "trades": 11},
  {"hour": "Hour 14", "pnl": 1033.08, "trades": 12},
  {"hour": "Hour 15", "pnl": 221.96, "trades": 19},
  {"hour": "Hour 16", "pnl": -111.12, "trades": 7},
  {"hour": "Hour 17", "pnl": 1139.36, "trades": 4},
  {"hour": "Hour 18", "pnl": 783.72, "trades": 8}
]
```

### time_region
```bash
python _run_query.py time_region --instrument CL --timeframe 1min
```
Analyzes price action by time-of-day windows. Returns per-region metrics including direction, return %, win rate, volatility, volume, and daily breakdowns.

### perf_time_region
```bash
python _run_query.py perf_time_region
```
Groups trade P&L by entry time-of-day window. Returns DataFrame with columns: region_name, start_time, end_time, total_pnl, trade_count, win_rate, avg_pnl, profit_factor, avg_etd, avg_bars.

⚠️ **Note:** Default regions are 09:00-18:00 (stock market hours). NQ evening session trades (15:00-18:30) may not be captured. Use `--regions` to specify evening session windows.

### spike
```bash
python _run_query.py spike --db "database/market_data.db"
```
Returns volatility spike analysis with 2-min retracement and 5-min outcome data.
Uses `market_data.db` (central DB) by default — auto-detects instrument (NQ).

---

## 🔧 Refine Subcommand (Phase 3)

Generic JSON post-processor for cached results. **Not yet implemented.**

### `--filter`
Simple comparison filter on JSON array of objects.
```bash
python _run_query.py refine --input miniend/perf/session_metrics.json --filter "total_pnl > 1000"
```

### `--sort`
Sort by column ascending or descending.
```bash
python _run_query.py refine --input miniend/perf/session_metrics.json --sort "win_rate desc"
```

### `--limit`
Limit results to top N.
```bash
python _run_query.py refine --input miniend/perf/session_metrics.json --sort "total_pnl desc" --limit 3
```

### Chained Filters
```bash
python _run_query.py refine --input miniend/perf/session_metrics.json \
  --filter "total_trades > 20" --sort "profit_factor desc" --limit 5
```

---

## 🔗 Complex Query Patterns

### Pattern 1: Session Filter → Refine
```bash
# Step 1: Get all sessions
python _run_query.py session_metrics
# → miniend/perf/session_metrics.json

# Step 2: Filter profitable sessions
python _run_query.py refine --input miniend/perf/session_metrics.json --filter "total_pnl > 2000"
# → miniend/perf/refined.json
```

### Pattern 2: Instruments → Time Region
```bash
# Step 1: Check what's available
python _run_query.py instruments
# → CL, NQ in market_data.db

# Step 2: Analyze CL time regions
python _run_query.py time_region --instrument CL --timeframe 1min \
  --regions "07:00-08:00:Morning,12:00-13:00:Lunch,14:00-16:00:Close"
```

### Pattern 3: Session Metrics → Spike Analysis
```bash
# Step 1: Find sessions with high drawdown
python _run_query.py session_metrics
# → miniend/perf/session_metrics.json

# Step 2: Refine to high-DD sessions
python _run_query.py refine --input miniend/perf/session_metrics.json --filter "max_drawdown > 2000"

# Step 3: Run spike analysis on those sessions (manual step)
python _run_query.py spike --db "database/market_data.db"
```

### Pattern 4: Trade Time Distribution → Best Hours
```bash
# Step 1: Get trade time distribution
python _run_query.py trade_time_distribution
# → miniend/perf/trade_time_distribution.json

# Step 2: Refine to profitable hours
python _run_query.py refine --input miniend/perf/trade_time_distribution.json \
  --filter "pnl > 0" --sort "pnl desc" --limit 3
```

### Pattern 5: Perf Time Region → Best Trading Windows
```bash
# Step 1: Get trade P&L by time region
python _run_query.py perf_time_region \
  --regions "09:00-10:00:Early,10:00-12:00:Mid,12:00-14:00:Afternoon,14:00-16:00:Close,16:00-18:00:Late"
# → miniend/perf_time/all_sessions.json

# Step 2: Refine to best regions
python _run_query.py refine --input miniend/perf_time/all_sessions.json \
  --filter "trade_count >= 3" --sort "total_pnl desc" --limit 3
```

---

## 📊 Cache Directory Index

```
miniend/
├── perf/
│   ├── session_metrics.json           ← All session metrics (2 sessions)
│   └── trade_time_distribution.json   ← Trade entry hour distribution (12h window)
├── time_region/
│   ├── CL_all.json                    ← CL market data time region results
│   └── NQ_all.json                    ← NQ market data time region results
├── perf_time/
│   └── all_sessions.json              ← Performance by time region (perf.db)
├── data/
│   └── available_instruments.json     ← Instruments in both DBs
├── spike/
│   └── market_data.db.json            ← Spike analysis results
└── comparisons/
    └── (empty — cross_session.json pending)
```

---

## 🦝 Raccoon Notes

- This catalog grows as new queries are added. Update it when you add a command.
- Each query is a "filter" — it narrows down data by instrument + time range (or session name).
- Complex queries chain 2+ simple queries via the cache.
- The `refine` subcommand is the Swiss Army knife for post-processing cached JSON (Phase 3).
- **perf_time_region bug:** Default regions (09:00-18:00) don't capture NQ evening session trades (15:00-18:30). Use `--regions` to specify evening windows.
- **You ask → I execute → I report.** No re-reading files needed. ✨