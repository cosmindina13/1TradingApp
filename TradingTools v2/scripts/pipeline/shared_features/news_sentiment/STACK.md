# CANONICAL STACK — ~31 metrics/day, 6 platforms (LOCKED 2026-11-24)

Quotas sustain this (~11-16 API calls + 1 browser scrape/day). Keep all.

## Platforms & metrics (daily, QQQ proxy for NQ)
| Platform | Metrics | Calls/day | History |
|---|---|---|---|
| Danelfin | AI, Technical, Fundamental, Sentiment, Low-Risk (+history) | 1 | years |
| StockTwits | bullish%, watchlist, trending, msg volume | ~3 | today |
| Quotelinks | avg score, velocity, publisher mix, dispersion | 1 | today |
| Marketaux | index-pulse, entity score, highlights, source diversity, co-occurrence | 5-10 | days |
| TipRanks | analyst label, investorScore, portfolios | 1 | today |
| Sent-i-meter | composite, 4-part breakdown, 180d trend, corr | 1 scrape | ~8mo |

## Derived (0 extra calls)
Divergence · news-velocity z-score · attention shock · dispersion risk · provenance flag

## Rules
- NQ = QQQ proxy (no free futures).
- Normalize scales (Danelfin /10) before divergence.
- Sent-i-meter via Playwriter scraper (fragile — secondary/context).
- Log daily; backtest history with Danelfin+Marketaux (+Sent-i-meter scrape).