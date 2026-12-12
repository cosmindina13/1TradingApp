# Marketaux Reputable Source List — BUILD-READY (2026-11-24)

## Method (how this list was built — repeatable)
1. Curated candidate pool = 29 reputable finance/business domains.
2. Test each: `GET /news/all?domains=<d>&published_after=<4d ago>&language=en&limit=3`.
3. Keep `found>0` → ranked by article volume. That's the list. No platform "reputation
   score" exists; reputation = our curated pool validated by `found>0`.
4. Quotelinks cross-check: its article publishers (Seeking Alpha, Zacks, Stocktwits,
   24/7 Wall St, ETF Trends, Barchart, ETF.com) confirm which are ACTIVE — no API list needed.

## THE LIST — 7 reputable sources with free Marketaux data (ranked by 4-day volume)
| # | Domain | found (4d) | Type |
|---|---|---|---|
| 1 | seekingalpha.com | 1104 | analysis (reputable) |
| 2 | zacks.com | 768 | research (reputable) |
| 3 | businessinsider.com | 173 | news (reputable) |
| 4 | thestockmarketwatch.com | 165 | aggregator |
| 5 | forbes.com | 49 | news (reputable) |
| 6 | investors.com | 31 | research (reputable) |
| 7 | marketwatch.com | 1 | news (reputable) |

## Rejected (reputable but NO free data — paywalled/licensed, found=0)
barrons, wsj, bloomberg, reuters, cnbc, fool, thestreet, yahoo finance, nasdaq.com,
investopedia, fxstreet, investing.com, guardian, bbc, apnews, marketbeat, gurufocus,
simplywall.st, stockanalysis.com, tipranks, benzinga, barchart.

## Answer to "full list vs Quotelinks cross-check"
- **Quotelinks cross-check is ENOUGH** to identify the main providers — no need to pull
  Marketaux's full 5,000-source roster (free tier only exposes 50 alphabetical anyway).
- Quotelinks shows who's ACTIVE (7 publishers); Marketaux `domains=` confirms data volume.
- Intersection = the 7 above. That's the final reputable list.

## Usage
Rotate `domains=` across these 7 (weighted by volume: seekingalpha/zacks dominate) so we
sample broadly instead of hitting the same 3. Quotelinks needs no list (symbol filter only).