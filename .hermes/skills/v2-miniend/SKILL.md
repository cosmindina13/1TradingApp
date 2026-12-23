---
name: v2-miniend
description: "Query routing for v2 trade/session data (perf.db, duckdb)."
whenToUse: Load when a task asks to query trades, sessions, findings, bars, or market data in TradingTools v2 — the command-center entry point for v2 data questions.
trigger_keywords:
  - "v2 query"
  - "query trades"
  - "trade data"
  - "session data"
  - "perf.db"
  - "replaydata.duckdb"
  - "historicaldata.duckdb"
  - "global_processed.duckdb"
  - "findings"
  - "analyzing trades"
  - "trade analysis"
  - "market data"
  - "spike analysis"
  - "session metrics"
  - "data analysis"
  - "query execution"
# nav metadata (navigation engagement — keep)
section: v2-miniend
contract: .hermes/skills/v2-miniend/SKILL.md
focus_roots:
  - TradingTools v2/scripts/live/query-ai
  - TradingTools v2/scripts/core
  - TradingTools v2/data/duckdb
seed_hints:
  - TradingTools v2/scripts/live/query-ai/_raccoon_query.py
  - TradingTools v2/scripts/live/query-ai/TOOL-ISSUES.md
  - TradingTools v2/_paths.py
  - architecture/docs/v2-navigation.md
seed_protocol: architecture/contracts/SEED_PROTOCOL.md
provenance_source: "project-store: E:/1TradingApp/.hermes/skills"
provenance_version: "1.0"
provenance_verified_utc: "2026-12-20"
---

# v2-miniend — the v2 data query router

The v1 `miniend` skill described the command center over `TradingTools/miniend/`
and `TradingTools/data/`. **Both paths are frozen reference now.** This skill is
its v2 successor: same job (query routing over the canonical stores), new home.

The v1 original is preserved, untouched, at
`.hermes/skills/_v1-reference/miniend/SKILL.md` — read it only when you need the
legacy mechanics; it is not the default router.

## The one rule

**The canonical databases are `TradingTools v2/data/duckdb/` and the resolver is
`TradingTools v2/_paths.py`.** `CANONICAL_DATA = DUCKDB_ROOT` there; the five DBs
(`perf.db`, `historicaldata.duckdb`, `replaydata.duckdb`, `global_processed.duckdb`,
`news_sentiment.duckdb`) are copied-in-full and sha256-verified. Never query the v1
`TradingTools/data/` copies for live answers — they are reference.

Import it, don't hard-code a path:

```python
from _paths import PERF_DB, REPLAY_DB, HISTORICAL_DB, GLOBAL_DB, NEWS_DB
```

## What lives where

| Need | v2 home |
|---|---|
| Replay bar query (the reusable template) | `TradingTools v2/scripts/live/query-ai/_raccoon_query.py` |
| Session startup / daily checks | `TradingTools v2/scripts/live/query-ai/session_startup.py` |
| Tool-failure pre-flight (read before fighting a tool) | `TradingTools v2/scripts/live/query-ai/TOOL-ISSUES.md` |
| Canonical DB resolver (the only file allowed an absolute path) | `TradingTools v2/_paths.py` |
| Derived store: `section_findings`, `market_features`, `spike_recurrence`, `structure` | `global_processed.duckdb` (single writer `scripts/core/store.py`) |
| Rule/lesson cards, citation checks | `TradingTools v2/scripts/core/` (`facet_query.py`, `card_project.py`, `citation_shape.py`) |

## Query shape (same as v1, new path)

```bash
python "TradingTools v2/scripts/live/query-ai/_raccoon_query.py" \
  --date 2026-11-26 --from 07:50 --lock 07:55        # live, no future data
python "TradingTools v2/scripts/live/query-ai/_raccoon_query.py" \
  --date 2026-11-26 --from 07:50 --to 08:10         # post-session review
```

Run with the project venv: `E:/1TradingApp/.venv/Scripts/python.exe`.

## What this skill does NOT own

- The six time-window sections → load `v2-sections`.
- ETL (NinjaTrader → DuckDB) → load `v2-etl`.
- The full pipeline orchestrator → load `v2-pipeline-run`.
- Per-section contracts → `architecture/docs/v2-sections.md`.

## Verification

```bash
python -c "import sys; sys.path.insert(0,'E:/1TradingApp/TradingTools v2'); import _paths; print(_paths.CANONICAL_DATA)"
```
must print a path under `TradingTools v2/data/duckdb`.
