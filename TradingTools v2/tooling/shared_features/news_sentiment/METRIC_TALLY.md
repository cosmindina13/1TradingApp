# Metric Tally — what we collect if all platforms run daily (2026-11-24)

## Per-platform daily metrics (all live-probed)
### Danelfin (1 call/day, QQQ) — 6
1. AI Score (1-10) 2. Technical 3. Fundamental 4. Sentiment 5. Low-Risk 6. + full history (bonus)

### StockTwits (free, QQQ/NDX/SPY) — 4 per symbol
7. bullish% 8. watchlist_count 9. trending rank 10. message volume (tagged)

### Quotelinks (1 call, QQQ) — 4
11. avg article score 12. article count (velocity) 13. publisher mix 14. score dispersion

### Marketaux (filtered, ~5-10 calls) — 5
15. index-pulse avg sentiment 16. per-entity QQQ score 17. highlight provenance (which words)
18. source diversity 19. entity co-occurrence

### TipRanks (1 call/day, QQQ) — 3
20. analyst sentiment label 21. investorScore 22. portfolios holding

### Sent-i-meter (Playwriter scrape, ^IXIC) — 4
23. composite 0-100 24. 4-part breakdown (tech/mom/news/vol) 25. 180d trend 26. sent→next-day corr

## TOTAL: ~26 raw metrics/day across 6 platforms

## Plus DERIVED (computed, 0 extra calls) — 5
27. Divergence (AI vs crowd vs news, normalized) 28. News velocity z-score
29. Attention shock (watchlist Δ) 30. Dispersion risk 31. Provenance flag

## GRAND TOTAL: ~31 metrics/day

## Daily request cost
- Danelfin 1 · TipRanks 1 · Quotelinks 1 · StockTwits ~3 · Marketaux ~5-10 · Sent-i-meter (browser)
- ≈ 11-16 API calls/day + 1 browser scrape. Well within every free quota.

## History
- Danelfin years · Marketaux days · Sent-i-meter ~8mo (scrape) · others today-only (log forward).