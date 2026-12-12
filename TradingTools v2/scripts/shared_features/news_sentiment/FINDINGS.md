# Marketaux Free-Tier Assessment — 2026-11-24

Source notes: `07-09am_open/reports/Notes.md`. Account: Free, 100 req/day.

## TL;DR
The Notes.md "best-case" (general metrics in <5 requests/day) is **FALSE on free Marketaux**.
All aggregate endpoints are gated. Only `news/all` works, and it is capped at **3 articles/call**.
A usable tool IS buildable: 1 call = a per-entity sentiment snapshot across all your symbols.

## Measured facts (live, 2026-11-24)
- Free plan: `x-usagelimit-limit: 100`/day, `x-ratelimit-limit: 30` (burst). 403s STILL cost quota.
- `news/all` free cap: **limit max = 3** (requested 1000 -> returned 3). `page` param works (no overlap).
- `meta.found` = true total matching; quota cost = `ceil(found/3)` calls.
- Market-wide 1-day (must_have_entities=true, en): **found = 482** -> 161 calls needed > 100 budget.
- Single symbol/day is cheap: AAPL found=9 -> 3 calls; TSLA found=3 -> 1 call.

## Endpoint access matrix (free)
| Endpoint | Path | Free |
|---|---|---|
| News feed | /news/all | ✅ (limit 3) |
| Similar / by-uuid / sources / entity search / type / industry | — | ✅ (not yet tested) |
| Market stats aggregation | /entity/stats/aggregation | ❌ 403 restricted |
| Market stats intraday | /entity/stats/intraday | ❌ 403 |
| Trending aggregation | /entity/trending/aggregation | ❌ 403 (Standard+) |

## Data shape (news/all)
Per article: uuid,title,description,source,published_at,url,entities[].
Per entity: symbol,name,country,industry,match_score,sentiment_score(-1..+1),highlights[].
Noise: symbol match returns foreign dupes (AAPL.BA, AAPLD.BA...). Filter by country/exchange.

## Implications for the tool
- Free tier = PER-ARTICLE sentiment only. "General metric" must be COMPUTED (avg sentiment,
  doc count, pos/neg ratio) from a bounded article sample per symbol.
- Best free strategy: 1 scheduled daily run, symbols watchlist (~20-30), published_on=today,
  filter_entities=true, country=us. ~20-30 calls. Store computed metrics in DuckDB -> perpetuity.
- To unlock true aggregates (1 call = whole-market metric): paid plan required ($29/mo tier).