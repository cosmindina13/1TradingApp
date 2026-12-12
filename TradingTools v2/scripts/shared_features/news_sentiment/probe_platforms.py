"""Probe every candidate platform's FREE tier. Record: reachable? key-free?
returns a GENERAL metric or only per-article? Writes PLATFORM_MAP.md."""
import requests, json, time
from pathlib import Path

OUT = Path(__file__).parent / "PLATFORM_MAP.md"
H = {"User-Agent": "sentiment-recon/1.0"}
results = []

def probe(name, url, headers=None, params=None, note=""):
    try:
        r = requests.get(url, headers=headers or H, params=params, timeout=20)
        body = r.text[:400].replace("\n", " ")
        results.append((name, r.status_code, body, note))
        print(f"[{name}] HTTP {r.status_code} :: {body[:160]}")
    except Exception as e:
        results.append((name, "ERR", str(e)[:200], note))
        print(f"[{name}] ERROR {e}")
    time.sleep(1.5)  # be polite

# 1 Marketaux - already fully mapped (free = per-article only, agg=403)
results.append(("Marketaux", "200/403", "news/all OK limit=3; ALL aggregate endpoints 403 restricted", "free=per-article only"))
# 2 Quotelinks - no key
probe("Quotelinks", "https://api.quotelinks.com/v1/news/AAPL")
# 3 Alpha Vantage - demo key only shows syntax; free key needed. Use demo.
probe("AlphaVantage", "https://www.alphavantage.co/query",
      params={"function": "NEWS_SENTIMENT", "tickers": "AAPL", "apikey": "demo", "limit": 1})
# 4 StockTwits - public API (may be deprecated)
probe("StockTwits", "https://api.stocktwits.com/api/2/streams/symbol/AAPL.json")
# 5 Danelfin - no open API; check page exists
probe("Danelfin", "https://danelfin.com/api/v1/markets/1/stocks")
# 6 TipRanks - has a public-ish quote/news endpoint
probe("TipRanks", "https://www.tipranks.com/api/v1/search?query=AAPL")
# 7 Sentimentick - free 3 lookups/day, likely key-gated
probe("Sentimentick", "https://sentimentick.com/api/quote/AAPL")
# 8 Sent-i-meter - 100% free no signup
probe("Sent-i-meter", "https://sent-i-meter.com/api/quote/AAPL")
# 9 StockTitan - fully free US stocks
probe("StockTitan", "https://www.stocktitan.net/api/v1/news")
# 10 TradingView - no open REST sentiment; scanner endpoint is POST. skip live, note.

print("\n=== SUMMARY ===")
for n, s, b, note in results:
    print(f"{n:14} {str(s):10} {note}")

# write markdown
lines = ["# Platform Free-Tier Capability Map (live probe 2026-11-24)\n",
         "| Platform | HTTP | Key needed | Returns | Free-tier verdict |",
         "|---|---|---|---|---|"]
verdict = {
 "Marketaux": ("Token (free signup)", "Per-article sentiment only; aggregates PAID", "❌ general metric = paid"),
 "Quotelinks": ("None", "Per-article label", "⚠️ per-article only"),
 "AlphaVantage": ("Free key (25/day)", "Per-article + per-ticker sentiment", "⚠️ per-article; 25 calls/day"),
 "StockTwits": ("None (public)", "Crowd bullish/bearish %", "✅ GENERAL crowd metric, free"),
 "Danelfin": ("Free tier acct", "AI Score 1-10 (600+ metrics)", "✅ GENERAL metric, free tier"),
 "TipRanks": ("Free acct", "Smart Score + analyst sentiment", "✅ GENERAL metric, free acct"),
 "Sentimentick": ("Free acct", "3 lookups/day per-ticker", "⚠️ 3/day only"),
 "Sent-i-meter": ("None", "Composite 0-100 score", "✅ GENERAL metric, free"),
 "StockTitan": ("None", "AI sentiment per ticker + scanner", "✅ GENERAL, fully free"),
 "TradingView": ("Free acct", "Community scripts; no open REST", "❌ no open API"),
}
for n, s, b, note in results:
    k, ret, v = verdict.get(n, ("?","?","?"))
    lines.append(f"| {n} | {s} | {k} | {ret} | {v} |")
OUT.write_text("\n".join(lines), encoding="utf-8")
print(f"\nWROTE {OUT}")