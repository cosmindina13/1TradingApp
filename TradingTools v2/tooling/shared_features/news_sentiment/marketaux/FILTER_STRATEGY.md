# Marketaux Filter Strategy — FULL DAILY SWEEP is the default (2026-11-24)

## Default = FULL sweep (all readable articles, paged)
`run_daily.py` now pages through ALL articles (3/call) for both pulls:
1. **index_pulse**: entity_types=index + min_match80 → all index news (~37 articles = ~13 calls)
2. **provenance**: symbols=QQQ + match80 → all QQQ articles (~3-9 = 1-3 calls)
Total ~14-17 calls/day. Fits 100/day with huge headroom. More articles = better metrics.

## Why full, not minimal
- Velocity, dispersion, publisher-bias ALL need volume — top-3 sample is too thin.
- 17 calls << 100/day. No reason to sample when we can have it all.
- The 100/day is the governor; full sweep uses ~17, leaving 83 spare.

## The quirk (still true)
`domains=` + `symbols=` together → 0. Use EITHER domains OR symbols.

## Cost table (measured)
| Pull | Articles | Calls |
|---|---|---|
| Full index sweep | ~37 | ~13 |
| Full QQQ provenance | ~3-9 | 1-3 |
| **Daily total** | ~40-46 | **~14-17** |
| Quotelinks (separate, free) | 50 | 1 |
| Other platforms | — | ~5 |

## History
Marketaux = days back (published_after). Full sweep per day = complete daily picture.