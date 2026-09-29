"""smoke_test_db_anchor.py — Synthetic test of db_anchor.py.

User-requested session: 2026-08-10 at 12:22 UTC.
DB on 2026-08-10 has full 1-min coverage 05:00-23:59 UTC.
12:22 UTC bar exists: close=29887.75.

Tests the 3-bar anchor logic WITHOUT needing the vision model or NT.
Run: /e/1TradingApp/.venv/Scripts/python.exe _smoke_test_db_anchor.py
"""
import sys, os
sys.path.insert(0, "E:/1TradingApp/TradingTools/vision")
from db_anchor import anchor
from datetime import datetime

SESSION_DATE = "2026-08-10"

# Find what we have at 12:22 UTC on 2026-08-10
import duckdb
con = duckdb.connect("E:/1TradingApp/TradingTools/data/replaydata.duckdb", read_only=True)
bucket_target = datetime(2026, 8, 10, 12, 22, 0)
row = con.sql(
    "SELECT bucket, open, high, low, close, volume FROM bars_1min "
    "WHERE instrument='NQ' AND bucket=?",
    params=[bucket_target]
).fetchone()
db_close = float(row[4])
print(f"DB row at {bucket_target}: close={db_close} (vol={row[5]})\n")
con.close()

# ---------- TEST 1: vision matches DB exactly ----------
parsed_match = {
    "timeframe_str": "1 Minute", "instrument": "NQ",
    "approx_bar_count": 50,
    "rightmost_bar": {
        "bucket_utc": "2026-08-10 12:22:00",
        "open": str(row[1]), "high": str(row[2]), "low": str(row[3]),
        "close": str(db_close), "volume": str(row[5]), "tf_seconds": 60,
    },
}
print("=== TEST 1: vision close == DB close (exact anchor) ===")
r = anchor(parsed_match, SESSION_DATE)
print(f"  db_anchored: {r['db_anchored']}")
print(f"  last 3 closes: {r['rightmost_bar']}")
print(f"  bars filled: {r['matched_bars_count']}")
print(f"  bars_table: {r['bars_table_used']}")
print()

# ---------- TEST 2: vision +0.5 (within 2.0 active tol) ----------
parsed_drift = dict(parsed_match)
parsed_drift["rightmost_bar"] = dict(parsed_match["rightmost_bar"])
parsed_drift["rightmost_bar"]["close"] = f"{db_close + 0.5:.2f}"
print("=== TEST 2: vision +0.5 (within 2.0 active tol — should anchor) ===")
r = anchor(parsed_drift, SESSION_DATE)
print(f"  db_anchored: {r['db_anchored']}")
print(f"  delta_active: {r['rightmost_bar']['delta_active']}")
print(f"  within_active_tolerance: {r['rightmost_bar']['within_active_tolerance']}")
print(f"  bars filled: {r['matched_bars_count']}")
print()

# ---------- TEST 3: vision wildly off (+10.0) ----------
parsed_wrong = dict(parsed_match)
parsed_wrong["rightmost_bar"] = dict(parsed_match["rightmost_bar"])
parsed_wrong["rightmost_bar"]["close"] = f"{db_close + 10.0:.2f}"
print("=== TEST 3: vision +10.0 (outside 2.0 active tol — MISMATCH, no fill) ===")
r = anchor(parsed_wrong, SESSION_DATE)
print(f"  db_anchored: {r['db_anchored']}")
print(f"  delta_active: {r['rightmost_bar']['delta_active']}")
print(f"  bars filled: {r['matched_bars_count']} (should be 0)")
print()

# ---------- TEST 4: bucket in a different empty hour ----------
parsed_missing = {
    "timeframe_str": "1 Minute", "instrument": "NQ",
    "approx_bar_count": 50,
    "rightmost_bar": {
        "bucket_utc": "2026-08-10 02:00:00",  # no data at 02:00 (data starts at 05:00)
        "open": "0", "high": "0", "low": "0", "close": "29800.00",
        "volume": "0", "tf_seconds": 60,
    },
}
print("=== TEST 4: 02:00 UTC — no DB data (no_data branch) ===")
r = anchor(parsed_missing, SESSION_DATE)
print(f"  db_anchored: {r['db_anchored']}")
print(f"  bars filled: {r['matched_bars_count']}")
print()

# ---------- TEST 5: no rightmost_bar ----------
parsed_no_rb = {"timeframe_str": "1 Minute", "instrument": "NQ"}
print("=== TEST 5: no rightmost_bar returned by vision ===")
r = anchor(parsed_no_rb, SESSION_DATE)
print(f"  db_anchored: {r['db_anchored']}")
print(f"  bars filled: {r['matched_bars_count']}")
print()

# ---------- Self-improvement log ----------
print("=== Self-improvement log entries ===")
log_path = "E:/1TradingApp/TradingTools/vision/self_improvement.jsonl"
if os.path.exists(log_path):
    with open(log_path) as f:
        lines = f.readlines()
    print(f"  Total events: {len(lines)}")
    for line in lines:
        print(" ", line.strip())
else:
    print("  (no log yet)")
