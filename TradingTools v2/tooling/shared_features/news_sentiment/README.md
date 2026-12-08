# news_sentiment — multi-platform daily sentiment for NQ (QQQ proxy)

Locked stack: **6 platforms, ~31 metrics/day**. NQ futures aren't tracked free anywhere,
so **QQQ is the shared proxy** (NDX/SPY as backup). UTC only. The product is the
**divergence between lenses**, not any single average.

## The 2 triggers

| Trigger | Command | Platforms | Writes |
|---|---|---|---|
| **Daily** | `python run_daily.py` | all 6, today (UTC) | `data/daily_<date>.jsonl` + `data/<platform>.jsonl`, `REPORT.md`, DuckDB |
| **Sent-i-meter only** | `python run_sentimeter.py [--date D] [--check]` | 1 (browser) | `data/sentimeter.jsonl`, DuckDB |
| **Historical** | `python run_historical.py --date 2026-09-15` | Danelfin + Marketaux only | `data/historical_<date>.jsonl`, `HISTORICAL_<date>.md`, DuckDB |

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/shared_features/news_sentiment

E:/1TradingApp/.venv/Scripts/python.exe run_daily.py                  # today
E:/1TradingApp/.venv/Scripts/python.exe run_daily.py --date 2026-09-15 # explicit day, all 6
E:/1TradingApp/.venv/Scripts/python.exe run_daily.py --no-store        # skip DuckDB

E:/1TradingApp/.venv/Scripts/python.exe run_historical.py --date 2026-09-15
E:/1TradingApp/.venv/Scripts/python.exe run_historical.py --date 2026-09-15 --no-store

E:/1TradingApp/.venv/Scripts/python.exe store.py --dump   # summary + all rows
```

Why the historical trigger only runs 2 platforms: `HISTORY_REACH.md` measured that
StockTwits (~2h), Quotelinks (archive 404), TipRanks (current snapshot) and
Sent-i-meter (browser-only) **cannot be backfilled**. Only Danelfin (years) and
Marketaux (days) can. Past-date divergence is therefore the **2-lens** AI-vs-news
divergence; the full 3-lens (AI/crowd/news) accumulates forward from `run_daily.py`.

`--date` in the future is rejected; `>10y` back warns (Danelfin may not have it).

## Storage

**DuckDB** `TradingTools/data/news_sentiment.duckdb` (central, beside `global_processed`,
`replaydata`, `historicaldata`), table `sentiment_daily` (append + upsert). Override the
path with `NEWS_SENTIMENT_DB` (tests). A pre-2026-11-25 local copy is migrated once.

| column | type | note |
|---|---|---|
| `date` | VARCHAR | `YYYY-MM-DD`, UTC — the measured day |
| `platform` | VARCHAR | danelfin · stocktwits · quotelinks · marketaux · tipranks · sentimeter · derived |
| `symbol` | VARCHAR | `QQQ` / `NDX` / `SPY` / `^IXIC`, or the Marketaux **mode** (`index_pulse`/`provenance`) |
| `metric` | VARCHAR | metric name, e.g. `bullish_pct`, `divergence` |
| `value` | VARCHAR | numeric metrics stored as their number, labels as text |
| `raw_json` | VARCHAR | full platform row, always — nothing is lost |
| `ingested_at` | TIMESTAMP | write time (UTC) |

Writes are **idempotent**: `upsert_rows` deletes that date+platform first, so a
re-run never duplicates. JSONL is still written on every run (unchanged behaviour).

```python
from store import upsert_rows, query, summary
summary()
query("SELECT date, value FROM sentiment_daily WHERE metric='divergence' ORDER BY date")
```

## The ~31 metrics

Raw, per platform (see `METRIC_TALLY.md`):

- **Danelfin** (6): aiscore, technical, fundamental, sentiment, low_risk (+ full history)
- **StockTwits** (4/symbol × QQQ,NDX,SPY): bullish_pct, watchlist_count, messages/tagged, bullish/bearish
- **Quotelinks** (4): avg_score, articles (velocity), publishers (mix), dispersion
- **Marketaux** (5): index-pulse avg sentiment, per-entity score, highlight provenance, source diversity, entity co-occurrence
- **TipRanks** (3): sentiment label, investorScore, portfoliosHolding
- **Sent-i-meter** (4): composite 0-100, label, 180d trend, breakdown

Derived, 0 extra calls (written to DuckDB as `platform='derived'`):

- **divergence** — max−min of AI (Danelfin ÷10) / crowd (StockTwits bullish%) / news (Quotelinks avg)
- ai_norm, crowd, news inputs · plus planned news-velocity z, attention shock, dispersion risk, provenance flag

## Keep / drop

**Keep (all 6 run daily):** Danelfin (1 call = 5 scores + history, 500/mo) · StockTwits (free crowd leg) · Quotelinks (free, 50 articles/call — best article volume) · Marketaux (**demoted to provenance only** — its average is redundant and the free tier caps at 3 articles/call, but it is the only source showing *which words* drove a score) · TipRanks (1 call/day contrarian pulse, 50/mo cap) · Sent-i-meter (manual/Playwriter scrape, context only).

**Drop entirely:** AlphaVantage (NEWS_SENTIMENT is premium; free = price only) · StockTitan (no API, 429s, web-only). See `NOT_LIKELY.md`.

## Files

`prototype.py` (all fetch logic — triggers import from it, never duplicate) · `run_daily.py`
· `run_historical.py` · `store.py` · `META.json` · `REPORT.md` · `HISTORICAL_<date>.md`
· `data/` · decision docs: `FINAL_METRICS.md`, `METRIC_TALLY.md`, `STACK.md`,
`HISTORY_REACH.md`, `NOT_LIKELY.md`, `PROTOCOL.md`, `FINAL_REVIEW.md`.

Daily cost ≈ 11–16 API calls + 1 browser scrape — inside every free quota.

## Testing

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts && E:/1TradingApp/.venv/Scripts/python.exe -m pytest shared_features/ -q
```

44 passed. Note: the repo-root `pyproject.toml` already sets `addopts = "-q"`, so passing
another `-q` yields `-qq` and the summary line is suppressed (you only see the dots and
`[100%]`). To print the count explicitly, override it:
`E:/1TradingApp/.venv/Scripts/python.exe -m pytest shared_features/ -o addopts="" -q`
→ `44 passed`.
