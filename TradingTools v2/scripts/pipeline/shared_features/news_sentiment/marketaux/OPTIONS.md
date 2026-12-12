# Marketaux — Options, Restrictions & Refined 100-Request Strategy

Account: Free · 100 requests/day · token on dashboard. Probed live 2026-11-24.
Goal: maximise usable market-sentiment signal per request; store in perpetuity.

## 1. What is RESTRICTED on free (hard 403 — measured)
| Endpoint | Path | Free |
|---|---|---|
| Market stats aggregation | /entity/stats/aggregation | ❌ 403 endpoint_access_restricted |
| Market stats intraday | /entity/stats/intraday | ❌ 403 |
| Trending aggregation | /entity/trending/aggregation | ❌ 403 (Standard+ plan) |

These are the "one call = whole-market metric" endpoints. They are the paid ($29/mo) tier.
**403 still costs quota** — a probe burns a request. Never probe blindly.

## 2. What is TECHNICALLY VIABLE on free
Only `/news/all`. Rules measured:
- `limit` hard-capped at **3** (ask 1000, get 3).
- `page` works, zero overlap → can page through `meta.found`.
- `filter_entities=true` trims noise; `country=us` kills foreign dupes (AAPL.BA…).
- `published_on=YYYY-MM-DD` = clean 1-day snapshot; `published_after` = rolling.
- Quota cost per symbol = `ceil(found / 3)` calls.

## 3. Refined process — squeezing 100 requests
The naive "market-wide 1 day" = 482 articles = 161 calls → OVER budget.
Refinements that fit:
1. **Watchlist, not market.** ~25 symbols × ~1-3 calls = 25-75 calls. Fits.
2. **`filter_entities=true` + `country=us`** → fewer, cleaner articles, sometimes fewer pages.
3. **`min_match_score`** (e.g. 60) drops weak matches → fewer pages per symbol.
4. **Stagger symbols across days** if watchlist > 30: 15 today, 15 tomorrow.
5. **One scheduled daily run** → 1 general snapshot/symbol/day, stored forever.
6. **Never re-fetch** — append to JSONL/DuckDB; analytics read the store, not the API.

### Best-case budget table (per symbol, 1 day)
| found | calls | notes |
|---|---|---|
| 0-3 | 1 | cheap |
| 4-9 | 2-3 | typical mid-cap |
| 10-30 | 4-10 | heavy news day |
| 30+ | 10+ | cap pages at 34 (102 calls) safety |

**Verdict:** free Marketaux can deliver a real per-symbol daily sentiment metric for a
~20-30 name watchlist inside 100 calls. It CANNOT deliver whole-market aggregates.

## 4. The metric we compute (since no aggregate endpoint)
Per symbol per day: `sentiment_avg`, `pos/neg/neu` counts, `total_documents`.
This is our "general metric" — one row per symbol, built from ≤N articles.
See `fetch_sentiment.py`.