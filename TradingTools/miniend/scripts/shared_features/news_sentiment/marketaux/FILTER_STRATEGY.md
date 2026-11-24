# Marketaux Filter Strategy — fit 100 requests/day (live 2026-11-24)

## The problem
Market-wide 1 day = 548 articles = 183 calls > 100 budget. Need filters.

## Quotelinks cross-check (QQQ, live)
Publishers: Seeking Alpha 20, Stocktwits 16, 24/7 Wall St 10, ETF Trends 1, Barchart 1,
ETF.com 1, Zacks 1. 50 articles, avg score -0.011 (neutral). No API list — discovered by fetch.

## Filter cost (measured, calls = ceil(found/3))
| Filter combo | found | calls/day |
|---|---|---|
| market-wide, must_have_entities | 548 | 183 ❌ |
| + min_match_score 80 | 204 | 68 ✅ |
| + countries=us | 420 | 140 ❌ |
| **+ entity_types=index** | **37** | **13 ✅✅** |
| index + match80 + reputable domains | 2 | 1 ✅ |
| index + match80 (no domain) | 5 | 2 ✅ |
| symbols QQQ,SPY,NVDA,AAPL + match70 | 1 | 1 ✅ |

## KEY QUIRK
`domains=` + `symbols=` together → found=0 (Marketaux bug). Use EITHER domains OR symbols,
not both. `domains=` alone works (SA=474). `symbols=` alone works (QQQ=4).

## THE RECOMMENDED DAILY RECIPE (fits 100 easily)
1. **Broad market pulse**: `entity_types=index + min_match_score=80` → 5 articles, 2 calls.
   (Nasdaq/S&P/Dow index news = the NQ-relevant general metric.)
2. **Watchlist basket**: `symbols=QQQ,SPY,NVDA,AAPL,MSFT + min_match_score=70` → 1 call.
3. **Provenance dive**: `domains=seekingalpha.com,zacks.com + min_match_score=80` (no symbol)
   → ~2-5 calls, pull highlights for the top stories.
Total: **~5-10 calls/day**, leaving 90+ spare. No need to filter further — this is medium-small.

## VERDICT
- `entity_types=index` is the single biggest lever (548→37).
- `min_match_score=80` halves again (204).
- Use domains OR symbols, never both.
- Final daily budget: ~5-10 calls. The 100/day is plenty once filtered. No further cuts needed.