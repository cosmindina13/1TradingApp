"""Marketaux free-tier sentiment fetcher.

Free tier reality (measured 2026-11-24): only /news/all works, capped at 3
articles per call, 100 calls/day. Aggregate endpoints are 403. So a "general
metric" is COMPUTED here from a bounded per-symbol article sample and stored
as one tidy row per symbol -> usable in perpetuity without re-fetching.

Usage:
  python fetch_sentiment.py --symbols AAPL,TSLA,NQ --date 2026-11-24
  python fetch_sentiment.py --symbols AAPL,TSLA --dry-run
"""
import argparse, json, math, sys
from datetime import datetime, timezone
from pathlib import Path
import requests

CFG = json.loads((Path(__file__).parent / "marketaux_config.json").read_text())
BASE = CFG["base_url"]
TOKEN = CFG["api_token"]
OUT = Path(__file__).parent / "data" / "sentiment_daily.jsonl"


def fetch_symbol(sym, date, dry=False):
    """Return (metric_dict, calls_used)."""
    params = dict(api_token=TOKEN, symbols=sym, language="en",
                  published_on=date, limit=3, filter_entities="true",
                  must_have_entities="true", page=1)
    r = requests.get(f"{BASE}/news/all", params=params, timeout=30)
    if r.status_code != 200:
        return {"symbol": sym, "error": r.status_code, "body": r.text[:200]}, 1
    d = r.json()
    found = d.get("meta", {}).get("found", 0)
    calls = max(1, math.ceil(found / 3)) if not dry else 1
    if dry:
        return {"symbol": sym, "found": found, "calls_needed": calls}, 0
    # fetch remaining pages up to found (bounded by a safety cap)
    arts = list(d.get("data", []))
    pages = min(calls, 34)  # 34*3=102 -> never exceed daily budget alone
    for pg in range(2, pages + 1):
        params["page"] = pg
        rr = requests.get(f"{BASE}/news/all", params=params, timeout=30)
        if rr.status_code == 200:
            arts.extend(rr.json().get("data", []))
    scores = []
    for a in arts:
        for e in a.get("entities", []):
            if e.get("symbol") == sym and e.get("sentiment_score") is not None:
                scores.append(e["sentiment_score"])
    n = len(scores)
    avg = sum(scores) / n if n else None
    pos = sum(1 for s in scores if s > 0.05)
    neg = sum(1 for s in scores if s < -0.05)
    return {
        "symbol": sym, "date": date, "found": found, "fetched": len(arts),
        "scored": n, "sentiment_avg": round(avg, 4) if avg is not None else None,
        "pos": pos, "neg": neg, "neu": n - pos - neg,
        "calls_used": calls, "ts": datetime.now(timezone.utc).isoformat(),
    }, calls


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbols", required=True)
    ap.add_argument("--date", default=datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    syms = [s.strip() for s in a.symbols.split(",") if s.strip()]
    total = 0
    rows = []
    for s in syms:
        m, c = fetch_symbol(s, a.date, a.dry_run)
        total += c
        rows.append(m)
        print(json.dumps(m))
    print(f"\nDAILY BUDGET: used~{total}/100 (remaining ~{100-total})")
    if a.dry_run:
        print("DRY RUN: 0 requests spent beyond the 1 probe/symbol.")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("a", encoding="utf-8") as f:
        for m in rows:
            f.write(json.dumps(m) + "\n")
    print(f"Appended {len(rows)} rows -> {OUT}")


if __name__ == "__main__":
    main()