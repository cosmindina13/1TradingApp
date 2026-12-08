# Marketaux vs StockTwits — Metric Comparison (NQ / US market focus)

Measured live 2026-11-24 on the SAME symbols. Goal: pick the free general metric
for NQ / US market (not single stocks).

## The metrics each platform CAN produce
### StockTwits (free, no key) — crowd sentiment
Per symbol: messages, tagged, bullish, bearish, **bullish%**.
Market-level symbols that WORK (live):

| Symbol | Meaning | tagged | bullish% | note |
|---|---|---|---|---|
| VIX | volatility | 7 | 0.86 | usable |
| QQQ | Nasdaq-100 ETF | 8 | 0.25 | usable (NQ proxy) |
| SPY | S&P 500 ETF | 7 | 0.43 | usable |
| IWM | Russell 2000 | 10 | 0.60 | usable |
| NDX | Nasdaq-100 index | 5 | 0.60 | usable |
| DIA | Dow ETF | 8 | 0.12 | usable |
| ES | S&P futures | 3 | 0.67 | thin |
| NQ | Nasdaq futures | 1 | LOW_SAMPLE | too thin |
| YM, US10Y | — | — | 404 | not found |

### Marketaux (free = per-article only) — AI news sentiment
Per symbol: **sentiment_score (-1..+1)** per entity, plus match_score, industry,
highlights. Aggregates are PAID (403). Entity fields available:
`symbol, name, exchange, country, type, industry, match_score, sentiment_score, highlights`.
Live on 2026-11-24: QQQ avg +0.172 (n=3), SPY avg +0.639 (n=3), **NQ = no data**
(Marketaux tracks equities/ETFs, not futures). Free cap = 3 articles/call.

## Head-to-head (same measurement: one general number per symbol, free)
| Dimension | StockTwits | Marketaux |
|---|---|---|
| General metric free | ✅ bullish% | ❌ (compute avg from ≤3 articles) |
| NQ direct | ⚠️ 1 tag (thin) | ❌ not tracked |
| NQ proxy | ✅ QQQ/NDX | ✅ QQQ/SPY |
| Coverage | US equities+ETFs+futures | global equities/ETFs/FX/crypto |
| Free cap | soft (~30 msgs/req) | 100 req/day, 3 articles each |
| History | ❌ | ❌ |
| Key | none | free token |
| Reliability | unofficial | official |
| Metric nature | crowd (human) | AI (article) |

## Verdict for NQ
Neither gives NQ futures directly with a robust free number. Best free proxy:
**QQQ (or NDX) bullish% from StockTwits** as the crowd leg, **QQQ/SPY avg from
Marketaux** as the AI-news leg. Two independent lenses on the same Nasdaq proxy.
NQ thinness is itself a signal (retail doesn't tag futures much).

## How this extends to all platforms
Same columns as COMPARISON_FRAMEWORK.md. Each new platform adds one row; the
"general metric" column is filled with whatever single number it yields for QQQ
(the shared NQ proxy), so every platform is compared on the SAME target.