# StockTwits — Free-Tier Options (live 2026-11-24)

Endpoint probed: `GET https://api.stocktwits.com/api/2/streams/symbol/AAPL.json` → HTTP 200, NO key.
Returns 30 messages; 14 carried `entities.sentiment.basic` = Bullish/Bearish.

## What it gives FREE
- **Crowd sentiment** — the only platform here with a ready GENERAL metric, no signup.
- Per-symbol stream of recent posts with Bullish/Bearish tags.
- No documented hard daily cap on the public stream endpoint (rate ~soft; be polite, cache).

## The general metric we compute
`bullish% = bullish / (bullish+bearish)`, plus message volume. One number per ticker/day.

## Restrictions / risks
- Only ~half of posts are tagged (14/30) → bullish% is on tagged subset.
- 30-message window = small sample; volume is the honesty denominator.
- Unofficial endpoint — shape can change; wrap defensively.

## Budget
Effectively "free" — no 100/day wall. Can poll a watchlist daily at near-zero cost.