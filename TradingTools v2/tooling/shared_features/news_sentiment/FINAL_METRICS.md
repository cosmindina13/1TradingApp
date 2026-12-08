# FINAL METRIC LIST — NQ / US Market Sentiment Stack (2026-11-24)

Goal: one optimised set of DAILY general metrics for NQ (via QQQ proxy), free, stored
in perpetuity. Every platform below was probed live. This is the decision document.

## DESIGN PRINCIPLE
- NQ futures aren't tracked free anywhere → **QQQ is the shared proxy** (NDX/ES as backup).
- Prefer metrics that are ORTHOGONAL (different lenses) over more of the same.
- The edge is NOT any single average — it's **divergence between lenses** + **provenance**.

## TIER 1 — DAILY CORE (free, programmatic, the workhorses)
| # | Metric | Source | QQQ value (live) | Cost |
|---|---|---|---|---|
| 1 | AI Score (1-10) | Danelfin `aiscore` | 7 | 1 call |
| 2 | Technical Score | Danelfin `technical` | 5 | (same call) |
| 3 | Fundamental Score | Danelfin `fundamental` | 10 | (same call) |
| 4 | **Sentiment Score** | Danelfin `sentiment` | 9 | (same call) |
| 5 | Low-Risk Score | Danelfin `low_risk` | 6 | (same call) |
| 6 | Crowd Bullish% | StockTwits (÷tagged, ≥3) | 0.25 (8 tagged) | free |
| 7 | Attention | StockTwits `watchlist_count` | 284,095 | (same call) |
| 8 | Trending rank | StockTwits `/trending` | top-30 | free |
| 9 | Article score avg | Quotelinks (50 articles) | — | 1 call |
| 10 | News velocity | Quotelinks article count/day | — | (same call) |

Danelfin = 1 call/day gives 5 scores + history (500/mo budget). StockTwits+Quotelinks = free.

## TIER 2 — UNIQUE PROVENANCE (thin but no one else has it)
| # | Metric | Source | Why unique |
|---|---|---|---|
| 11 | **Highlight sentiment** (which words drove score) | Marketaux `highlights` | only source that shows the phrase |
| 12 | **Entity co-occurrence** (symbols per article) | Marketaux `entities[]` | correlation network |
| 13 | Source diversity (# distinct publishers) | Marketaux/Quotelinks `source` | media breadth |
| 14 | Sentiment dispersion (variance across articles) | Quotelinks/Marketaux | disagreement = risk |
| 15 | Publisher bias (avg score per outlet) | Quotelinks `publisher` | media slant |

## TIER 3 — CONTEXT (1/day or manual)
| # | Metric | Source | Cost |
|---|---|---|---|
| 16 | Analyst positioning | TipRanks `get_investor_sentiment` (QQQ) | 1/day (50/mo) |
| 17 | Composite 0-100 + 180d trend | Sent-i-meter (^IXIC) | manual glance |
| 18 | Market breadth | Danelfin `/ranking?date=` top100 | 1 call |

## THE REAL EDGE — DERIVED METRICS (compute from the above)
1. **Divergence score** = Danelfin sentiment vs StockTwits bullish% vs Quotelinks avg.
   When AI/analyst/crowd DISAGREE → highest-value signal. (one number, 0 extra calls)
2. **News velocity z-score** = today's article count vs 20-day baseline (Quotelinks).
3. **Provenance flag** = Marketaux highlight polarity ≠ aggregate (hidden driver).
4. **Attention shock** = watchlist_count Δ vs baseline (StockTwits).
5. **Dispersion risk** = article-level sentiment variance (Quotelinks).

## MARKETAUX / QUOTELINKS — KEEP OR DITCH?
**Do NOT fully ditch — DEMOTE.**
- **Marketaux**: give up on its *average* (redundant + 3-article cap makes it thin). KEEP only
  for **provenance** (#11 highlight, #12 co-occurrence) on a small watchlist. It's the ONLY
  source that shows WHICH words drove sentiment. ~5-10 calls/day.
- **Quotelinks**: **KEEP — it's the best article-volume source.** 50 articles per request,
  no key, ~2/s. That's 1 call = 50 articles vs Marketaux 1 call = 3. For dispersion/velocity/
  publisher-bias it's strictly better and free. This is the one to build on.

## VERDICT
- **Build on:** Danelfin (5 scores) + StockTwits (crowd) + Quotelinks (article volume).
- **Marketaux:** provenance only, demoted.
- **TipRanks:** 1/day contrarian. **Sent-i-meter:** manual context.
- **Drop entirely:** AlphaVantage, StockTitan (premium/no API).
- **The product is the DIVERGENCE + PROVENANCE**, not any single average.