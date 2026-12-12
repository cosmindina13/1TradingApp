# Alpha Vantage — Live Assessment (2026-11-24)

Key: 5L69LNR70CKYXO6C · Free tier: **25 requests/day, 1 req/sec** (limit hit fast).

## The 25/day is REAL — and brutal
- Hit the cap within ~5 calls. Free = 25/day, 1 request/second.
- Rate-limit body: "Please consider spreading out your free API requests more sparingly
  (1 request per second)". No header quota — it's in the JSON `Information` field.

## What's FREE vs PREMIUM (measured)
| Endpoint | Free? | Note |
|---|---|---|
| GLOBAL_QUOTE | ✅ | 10 fields: symbol, open, high, low, price, volume, latest day, prev close, change, change% |
| MARKET_STATUS | ✅ | global market open/close |
| NEWS_SENTIMENT | ❌ PREMIUM | "This is a premium endpoint" |
| TIME_SERIES_INTRADAY | ❌ PREMIUM | premium |
| SYMBOL_SEARCH | ⚠️ counts vs 25 | works but burns quota |
| TOP_GAINERS_LOSERS | ⚠️ counts vs 25 | works but burns quota |

## News metrics? NO — NEWS_SENTIMENT is premium.
The "news sentiment" the Notes.md wanted is LOCKED behind paid. Free Alpha Vantage gives
only price/quote + market status. No news, no sentiment, no Nasdaq-specific news metric.

## Can we stack metrics in one request? NO.
- 1 function per request (function= param is single). No batching.
- GLOBAL_QUOTE = 1 symbol, 10 price fields (no sentiment).
- So 25/day = 25 symbol-quotes, or a mix. NOT a news-metric source.

## Tauric Research
Alpha Vantage is operated by Tauric Research (the company behind it). No special free
news access via them — same 25/day free wall.

## VERDICT: NOT viable for news/sentiment.
Free tier = price quotes only (25/day). NEWS_SENTIMENT (the only news metric) is premium.
No stacking. Add to NOT_LIKELY for sentiment; keep GLOBAL_QUOTE as a cheap price fallback
if we ever need quotes (but Danelfin/StockTwits already cover us).

## Comparison (QQQ/NQ lens)
| Platform | news/sentiment free? | free cap | stackable? |
|---|---|---|---|
| Danelfin | ✅ 5 scores | 500/mo | 1 ticker/call |
| StockTwits | ✅ crowd | soft | 1 ticker/call |
| AlphaVantage | ❌ premium | 25/day | no |