"""Fetch crowd bullish% from StockTwits (free, no key). Appends one row/symbol."""
import argparse, json
from datetime import datetime, timezone
from pathlib import Path
import requests

OUT = Path(__file__).parent / "data" / "stocktwits_daily.jsonl"
H = {"User-Agent": "sentiment-recon/1.0"}

def fetch(sym):
    r = requests.get(f"https://api.stocktwits.com/api/2/streams/symbol/{sym}.json",
                     headers=H, timeout=20)
    if r.status_code != 200:
        return {"symbol": sym, "error": r.status_code}
    msgs = r.json().get("messages", [])
    bull = bear = 0
    for m in msgs:
        b = (m.get("entities", {}).get("sentiment") or {}).get("basic")
        if b == "Bullish": bull += 1
        elif b == "Bearish": bear += 1
    tagged = bull + bear
    # honesty: <3 tagged = sample too thin, suppress the ratio
    reliable = tagged >= 3
    return {"symbol": sym, "messages": len(msgs), "tagged": tagged,
            "bullish": bull, "bearish": bear,
            "bullish_pct": round(bull / tagged, 4) if (tagged and reliable) else None,
            "low_sample": not reliable,
            "ts": datetime.now(timezone.utc).isoformat()}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbols", required=True)
    a = ap.parse_args()
    rows = []
    for s in [x.strip() for x in a.symbols.split(",") if x.strip()]:
        m = fetch(s); rows.append(m); print(json.dumps(m))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("a", encoding="utf-8") as f:
        for m in rows: f.write(json.dumps(m) + "\n")
    print(f"Appended {len(rows)} -> {OUT}")

if __name__ == "__main__":
    main()