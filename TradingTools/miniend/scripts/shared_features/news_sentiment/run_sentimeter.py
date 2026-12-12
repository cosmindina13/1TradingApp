"""STANDALONE Sent-i-meter trigger — one platform, no AI needed.

    python run_sentimeter.py                    # today (UTC)
    python run_sentimeter.py --date 2026-09-15  # explicit day
    python run_sentimeter.py --check            # is the direct API reachable?

Primary path needs NO Chrome/Playwriter: prototype.sentimeter() calls the
direct API (https://sent-i-meter.com/api/sentiment/asset/QQQ) first; the
Playwriter scrape is fallback only (needs Chrome open with the extension).
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

import prototype as P          # noqa: E402
import store                   # noqa: E402


def check() -> int:
    r = P.sentimeter(datetime.now(timezone.utc).strftime("%Y-%m-%d"))[0]
    if r.get("source") == "api_direct" and r.get("composite") is not None:
        print(f"API:        OK ({r['composite']} {r['label']})")
        return 0
    print(f"API:        FAIL - {r.get('error', 'no composite')}")
    try:
        sid = P.pw_session()
    except Exception as e:
        print(f"PLAYWRITER: FAIL - {e}")
        print("Fix: open Chrome, then:  npx playwriter session new")
        return 2
    print(f"PLAYWRITER: OK (session {sid})")
    if r.get("composite") is None:
        print(f"CHROME:   FAIL - {r.get('error', 'no composite')}")
        return 2
    print(f"CHROME:   OK ({r['composite']} {r['label']})")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Scrape Sent-i-meter for one day")
    ap.add_argument("--date", default=None, help="YYYY-MM-DD (default: today UTC)")
    ap.add_argument("--check", action="store_true", help="preflight only, no fetch")
    a = ap.parse_args()
    if a.check:
        return check()
    date = a.date or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    r = P.sentimeter(date)[0]
    P.save("sentimeter.jsonl", [r])
    store.upsert_rows(date, [r])
    if r.get("composite") is None:
        print(f"SENTIMETER: FAIL - {r.get('error', 'no composite')}")
        return 1
    print(f"SENTIMETER: {r['composite']} {r['label']} (trend {r['trend']})  {date}")
    print("stored -> news_sentiment.duckdb + data/sentimeter.jsonl")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
