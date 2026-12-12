# Trading-Session Skills & References — reading list

Generated 2026-12-04 by Hermes (raccoon). Canonical skill store: `E:\1TradingApp\.hermes\skills` (single source; `.agents\skills` is a junction to it).

**Purpose:** everything a reader needs for TRADING SESSION work, and nothing else. Dev skills, script runners, project-organisation and UI skills are excluded on purpose (see §6).

## 0. Hard scope rules — read before anything

1. **Trading data authority:** `E:\1TradingApp\TradingTools\data\` only (`perf.db`, `replaydata.duckdb`, `historicaldata.duckdb`).
2. **OFF-LIMITS:** `E:\1TradingApp\NinjaTrader Data\` (21 GB, old/mislabeled) and any `Desktop\OldTradingData`. Never open them.
3. **Times are UTC, taken literally** — never convert to ET.
4. **Every rate needs count + denominator** (e.g. 7/9 = 0.78), never a bare percentage.
5. **Session folders are ISOLATED.** A new dated session inherits RULES/DOCTRINES only — never another session's records, trades, CSVs or P&L.
6. **Never read `.venv/`, `__pycache__/`, `node_modules/`, `.git/`.**

## 1. The trading skills (3 of 9) — read these first

| Skill | Path (absolute) | Bytes | ~Tokens |
|---|---|---|---|
| **miniend** | `E:\1TradingApp\.hermes\skills\miniend\SKILL.md` | 13,012 | 4,066 |
| **raccoon-coach** | `E:\1TradingApp\.hermes\skills\raccoon-coach\SKILL.md` | 17,696 | 5,530 |
| **daily-events** | `E:\1TradingApp\.hermes\skills\daily-events\SKILL.md` | 11,378 | 3,556 |

### miniend
- **What it is:** Data analysis command center: query catalog, DuckDB/perf.db schema, session metrics, spike analysis.
- **Load when:** Any data analysis, query execution, session processing or performance question.
### raccoon-coach
- **What it is:** Live trading co-pilot: session start protocol, time-jump lock, in-trade analysis, post-session review.
- **Load when:** An open trade, a timestamp, session start, or a request for live coaching.
### daily-events
- **What it is:** NQ daily event patterns: two-pass resistance detection on 15-sec bars, buildup length, sell-off measurement.
- **Load when:** Event pattern questions, pre-London / 09-10 / 10-11 sections.

## 2. Reference files that ship INSIDE the skills

| File | Owner skill | Bytes | ~Tokens | What it gives |
|---|---|---|---|---|
| `E:\1TradingApp\.hermes\skills\daily-events\references\operational.md` | daily-events | 8,100 | 2,531 | Operational detail: how the three components are measured. |
| `E:\1TradingApp\.hermes\skills\daily-events\references\quick-checklist.md` | daily-events | 3,002 | 938 | Fast checklist for running/reading an event scan. |

## 3. Trading reference docs in the repo

| Doc | Bytes | ~Tokens | What it gives |
|---|---|---|---|
| `E:\1TradingApp\TradingTools\miniend\TradingWorkflow\TradingRuleBook.md` | 69,486 | 21,714 | The trading rulebook — rules and doctrines for entries/exits. |
| `E:\1TradingApp\TradingTools\miniend\TradingWorkflow\TradingRuleBook-index.md` | 9,457 | 2,955 | Index into the rulebook (use to jump, not to read blind). |
| `E:\1TradingApp\TradingTools\miniend\TradingWorkflow\Daily_Events_UTC.md` | 22,665 | 7,083 | Event window definitions in UTC. |
| `E:\1TradingApp\TradingTools\miniend\TradingWorkflow\trading-reference.md` | 8,476 | 2,649 | Trading reference material. |
| `E:\1TradingApp\TradingTools\miniend\TradingWorkflow\trade-analysis.md` | 16,044 | 5,014 | Trade analysis method. |
| `E:\1TradingApp\TradingTools\miniend\TradingWorkflow\Trading sessons\Trading_Index.md` | 6,579 | 2,056 | Index of the per-session folders. |
| `E:\1TradingApp\TradingTools\miniend\TradingWorkflow\Trading sessons\event-list.md` | 2,807 | 877 | The event list (canonical event naming/ordering). |
| `E:\1TradingApp\TradingTools\miniend\query-catalog.md` | 10,320 | 3,225 | Catalog of the available queries + what each returns. |

## 4. Data sources — QUERY these, do not try to "read" them

| Source | Size | Note |
|---|---|---|
| `E:\1TradingApp\TradingTools\data\perf.db` | 372 KB | SQLite. 6 tables — session_metrics, trade_time_distribution, time_region_analysis, perf_time_region, spike_analysis, available_instruments. |
| `E:\1TradingApp\TradingTools\data\perf.db.schema.md` | 6 KB | Human-readable schema for perf.db — READ this, don't introspect the db. |
| `E:\1TradingApp\TradingTools\data\replaydata.duckdb` | 391.5 MB | DuckDB. All NQ SESSION data (bars_* tables). 24 dates 07-30..11-27. |
| `E:\1TradingApp\TradingTools\data\historicaldata.duckdb` | 11.0 MB | DuckDB. Historical bars (bars_* tables). |

Token counts do not apply — these are binaries. Reach them with a query (`_raccoon_query.py` / `_run_query.py`), never by text-ingesting the file.

## 5. Tools the skills invoke (execute, don't read as prose)

| Script | Bytes | Role |
|---|---|---|
| `E:\1TradingApp\TradingTools\miniend\TradingWorkflow\Trading sessons\query-ai-scripts\_raccoon_query.py` | 14,974 | The raccoon query tool (live lock / post-session / whole-session modes). |
| `E:\1TradingApp\TradingTools\miniend\TradingWorkflow\Trading sessons\query-ai-scripts\session_startup.py` | 11,422 | Session start dashboard dump, --date YYYY-MM-DD. |
| `E:\1TradingApp\TradingTools\miniend\_run_query.py` | 22,252 | Query runner behind the catalog. |

## 6. Excluded — deliberately NOT trading-session reading

| Skill | Why excluded |
|---|---|
| `db-data-pipeline` | ETL / ingestion pipeline — running scripts, not session reading. |
| `run-daily` | Full-pipeline orchestrator (ETL→import→report→spike) — script running. |
| `project-structure` | Path/navigation bootstrap — project organization. |
| `session-continuity` | Dev session continuity (PLAN.md/STATUS.md) — dev workflow. |
| `free-worker-dispatch` | opencode worker dispatch — agent orchestration. |
| `modern-web-guidance` | Web/CSS/HTML best practices — UI development. |

## 7. Dangling references (verified missing on disk — do not hunt)

- `TradingRuleBook-checklist.md` — referenced by `raccoon-coach`; no such file anywhere in the repo.
- `market-feedback.md` — referenced by `raccoon-coach`; no such file anywhere in the repo.

## 8. Reading budget (measured, 3.20 chars/token)

| Pass | Contents | Bytes | ~Tokens | Fits 90K ctx? |
|---|---|---|---|---|
| 1 | 3 SKILL.md + 2 skill reference files | 53,188 | 16,621 | yes |
| 2 | repo trading docs (§3) | 145,834 | 45,573 | yes |
| **all** | passes 1+2 | 199,022 | **62,194** | yes, single 90K window |

Scripts in §5 excluded from the read budget (48,648 B ≈ 15,202 tok) — they are runnable, not prose.
