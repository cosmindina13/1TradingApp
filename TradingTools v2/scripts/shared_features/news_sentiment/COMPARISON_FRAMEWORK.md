# Cross-Platform Comparison Framework

Goal: compare platforms on the SAME measurements so a decision is data-driven, and
extend to every platform as access is gained. One row per platform; the metric
columns are the "general metrics" each platform can produce FREE.

## The standard measurement set (fill per platform)
| Field | Meaning |
|---|---|
| general_metric_free | Can we get ONE number/ticker free? (Y/N) |
| metric_type | crowd% / AI-score / article-avg / composite |
| free_daily_cap | requests or lookups per day free |
| key_required | none / free-signup / paid |
| calls_per_symbol_day | budget cost for 1 daily snapshot |
| history | does free tier give time-series? |
| coverage | US only / global / crypto |
| reliability | official API / unofficial / browser-only |
| min_sample_note | denominator honesty (e.g. StockTwits needs ≥3 tagged posts) |

## Shared comparison target = QQQ (NQ proxy)
Neither platform tracks NQ futures robustly free. Use **QQQ** as the common target so
every platform is compared on the SAME symbol. See marketaux/VS_STOCKTWITS.md.

## Live reading (2026-11-24)
StockTwits real run: AAPL 6/5 bull/bear (55.5%, 11 tagged), TSLA 7/3 (70%, 10 tagged),
NQ 1/0 → **low_sample, ratio suppressed**. Lesson baked in: always report tagged count
beside the ratio; a 1.0 on 1 post is noise.

## Platforms — current state (live 2026-11-24)
| Platform | general_free | type | cap | key | calls/sym/day | history | coverage | reliability |
|---|---|---|---|---|---|---|---|---|
| Marketaux | N (paid) | article-avg | 100 | free token | 1-10 | N | global | official |
| StockTwits | Y | crowd% | soft | none | ~1 | N | US | unofficial |
| AlphaVantage | partial | article+ticker | 25 | free key | 1 | N | global | official |
| Quotelinks | N | article | ~2/s | none | 1 | N | US | unofficial |
| Danelfin | ? | AI-score | ? | ? | ? | ? | ? | browser |
| TipRanks | ? | SmartScore | ? | ? | ? | ? | ? | browser |
| Sent-i-meter | ? | composite | ? | ? | ? | ? | ? | browser |
| StockTitan | ? | AI-sentiment | ? | ? | ? | ? | ? | browser |

## How to extend
For each new platform: run its fetch script, fill one row above, and drop its raw
daily JSONL beside the others. The comparison stays valid because every platform is
reduced to the SAME columns. Decision = pick the platform(s) whose row best matches
the need (free general metric, low calls, history, coverage).