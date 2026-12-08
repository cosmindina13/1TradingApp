# Platform Free-Tier Capability Map — LIVE probe 2026-11-24

Goal (from Notes.md): get a GENERAL market-sentiment metric in as few requests as
possible, store it in perpetuity. "General" = one number per ticker/market, not
per-article. Probed live; status codes are real, not guessed.

## The answer to your 3 questions
1. **Yes — Marketaux's real sentiment aggregates are PAID.** Free = per-article only.
2. **Docs:** I pulled the whole page text via the browser once, then parsed it locally
   (regex for endpoint URLs). No need to re-import — it's saved in FINDINGS.md.
3. **Alternatives exist.** You do NOT have to build sentiment from articles on every
   platform. Two free tiers give a ready-made general metric (StockTwits, AlphaVantage).

## VERIFIED live results
| Platform | HTTP | Key | Returns | General metric free? |
|---|---|---|---|---|
| **StockTwits** | 200 | none | crowd Bullish/Bearish per msg | ✅ YES — compute bullish% free |
| **AlphaVantage** | 200 | free key (25/day) | per-article + per-ticker sentiment | ⚠️ per-article, 25 calls/day |
| **Quotelinks** | 200 | none | per-article score+label (50 items) | ❌ per-article only |
| **Marketaux** | 200/403 | free token | per-article (limit 3); aggregates 403 | ❌ general = PAID |
| Danelfin | 403 | — | Cloudflare wall (browser-only) | ⚠️ needs browser |
| TipRanks | 404* | free acct | Smart Score (1-10) | ✅ but *endpoint needs auth |
| Sentimentick | 404* | free acct | 3 lookups/day | ⚠️ *needs real endpoint |
| Sent-i-meter | 404* | none | composite 0-100 | ✅ *needs real endpoint |
| StockTitan | 404* | none | AI sentiment + scanner | ✅ *needs real endpoint |
| TradingView | — | free acct | no open REST sentiment | ❌ |

\* 404 = my guessed URL was wrong, not that the platform lacks the feature. These need
 a browser session (like Marketaux) to find the real endpoint / confirm key gating.

## Strategy implication
- **Cheapest path to a daily general metric TODAY, zero keys:** StockTwits bullish% +
  Quotelinks avg score. Both 200, no signup.
- **Best general metric with a key:** AlphaVantage NEWS_SENTIMENT (25/day, per-ticker).
- **Marketaux** only wins if you pay, OR you accept per-article -> compute your own.
- Next recon pass: browser-drive Danelfin / TipRanks / Sent-i-meter / StockTitan to get
  their real endpoints (they're the "general metric, free tier" candidates).