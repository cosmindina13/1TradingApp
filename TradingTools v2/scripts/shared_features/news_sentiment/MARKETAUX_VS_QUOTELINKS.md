# Marketaux vs Quotelinks — Do they give the same data? (live QQQ, 2026-11-24)

## NO — completely different data. Zero title overlap. Keep BOTH (different jobs).

## Side-by-side (same symbol QQQ, same day)
| | Quotelinks | Marketaux |
|---|---|---|
| Articles returned | **50** (1 call) | 3 (1 call, cap) |
| Publishers | Stocktwits 16, Seeking Alpha 20, 24/7 Wall St 10, ETF Trends, Barchart, ETF.com, Zacks | thestockmarketwatch.com (3) |
| Title overlap | **0 of 3** — different articles entirely | |
| Fields | id, published, title, url, publisher, symbols, tags, **sentiment{score,label}** | uuid, title, description, **snippet**, source, **entities[]** (per-symbol score + **highlights**), relevance_score, similar |
| Sentiment | per-article score+label | per-ENTITY score + match_score + **highlight words** |
| Volume | high (50/call) | low (3/call) |
| Key | none | free token |

## Why they're complementary, not redundant
- **Quotelinks = BREADTH.** 50 articles/call, 7 publishers, article-level score. Best for
  volume, dispersion, velocity, publisher-bias. The workhorse.
- **Marketaux = DEPTH/provenance.** 3 articles but each has ENTITY-level scores + HIGHLIGHTS
  (which words drove the score) + co-occurrence. The only source that shows WHY.
- Different publishers → different articles → **independent samples**. Combining them
  doubles coverage and lets you measure cross-source agreement (a real signal).

## Do we need a "best providers" list? — YES, but only for Marketaux.
- Quotelinks: no need — it returns 50/call across 7 publishers already; just filter by symbol.
- Marketaux: 3/call is too few to sample broadly. To automate, maintain a small
  **priority source list** (e.g. thestockmarketwatch.com, then add Reuters/Bloomberg/Barron's
  if available) and rotate `domains=`/`source_ids=` so we don't keep hitting the same 3.
- The list should be NQ/macro-focused: market-wrap, tech/semis, macro (tariffs, Fed), indices.

## VERDICT
- **KEEP BOTH.** They are NOT the same data (0 overlap). Quotelinks = volume, Marketaux = provenance.
- Build a small **priority news-source list for Marketaux** (to beat the 3-article cap).
- Quotelinks needs no source list — symbol filter is enough.
- Combined: Quotelinks gives the sample, Marketaux gives the "why" on the same day's top stories.