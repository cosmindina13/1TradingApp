# 07:00-09am — Pre-London scanner (06:45-07:50 UTC)

Source: `event_french_market_v4.py` · session **2026-09-15** · exit code 0 · generated 2026-10-01T17:29:40.559801+00:00

_Raw tool output, verbatim. No summarising, no interpretation - this file is the tool's own report so it can be checked against the source._

```json
{
  "date": "2026-09-15",
  "coverage": {
    "window_utc": "06:45:00/07:50:00",
    "lock_utc": null,
    "bars_1min": {
      "expected": 65,
      "observed": 65,
      "duplicates": 0,
      "missing": 0
    },
    "bars_15sec": {
      "expected": 260,
      "observed": 260,
      "duplicates": 0,
      "missing": 0
    },
    "status": "COMPLETE"
  },
  "bar_count_1m": 65,
  "bar_count_15s": 260,
  "peak_utc": "06:54",
  "buildup_ticks": 112.0,
  "buildup_duration_min": 9,
  "buildup_avgvol": 7961.0,
  "buildup_avgrange": 44.3,
  "peak_body_pct": 19.0,
  "peak_vol_ratio": 0.59,
  "sell": {
    "bar_utc": "2026-09-15 07:07:00",
    "sell_range_ticks": 67.0,
    "sell_vol_ratio": 1.54,
    "sell_low": 29367.5,
    "sell_pct_of_buildup": 133.0,
    "total_scan_min": 7,
    "event_ended": true,
    "scan_windows": [
      {
        "window_start_utc": "07:08",
        "window_end_utc": "07:13",
        "low": 29369.0,
        "drop_ticks": -6.0,
        "continued": false
      }
    ],
    "final_low": 29367.5,
    "total_drop_ticks": 0.0,
    "final_pct_of_buildup": 133.0
  },
  "resistance_07_17_18": {
    "window_bars_count": 12,
    "trailing_avgvol": 2239.0,
    "candidates": [
      {
        "ts": "2026-09-15 07:16:00",
        "high": 29386.25,
        "low": 29381.75,
        "close": 29383.5,
        "open": 29384.25,
        "body_pct": 0.17,
        "vol_ratio": 0.54,
        "wick_up_ticks": 8.0,
        "range_ticks": 18.0,
        "is_resistance": false
      },
      {
        "ts": "2026-09-15 07:16:15",
        "high": 29385.5,
        "low": 29380.0,
        "close": 29381.5,
        "open": 29382.75,
        "body_pct": 0.23,
        "vol_ratio": 0.55,
        "wick_up_ticks": 11.0,
        "range_ticks": 22.0,
        "is_resistance": false
      },
      {
        "ts": "2026-09-15 07:16:30",
        "high": 29385.0,
        "low": 29379.0,
        "close": 29380.25,
        "open": 29381.5,
        "body_pct": 0.21,
        "vol_ratio": 1.11,
        "wick_up_ticks": 14.0,
        "range_ticks": 24.0,
        "is_resistance": false
      },
      {
        "ts": "2026-09-15 07:16:45",
        "high": 29387.5,
        "low": 29379.25,
        "close": 29383.0,
        "open": 29380.0,
        "body_pct": 0.36,
        "vol_ratio": 1.14,
        "wick_up_ticks": 18.0,
        "range_ticks": 33.0,
        "is_resistance": false
      },
      {
        "ts": "2026-09-15 07:17:00",
        "high": 29387.75,
        "low": 29381.5,
        "close": 29385.75,
        "open": 29381.5,
        "body_pct": 0.68,
        "vol_ratio": 0.94,
        "wick_up_ticks": 8.0,
        "range_ticks": 25.0,
        "is_resistance": false
      },
      {
        "ts": "2026-09-15 07:17:15",
        "high": 29387.75,
        "low": 29382.75,
        "close": 29386.25,
        "open": 29386.0,
        "body_pct": 0.05,
        "vol_ratio": 1.03,
        "wick_up_ticks": 6.0,
        "range_ticks": 20.0,
        "is_resistance": false
      },
      {
        "ts": "2026-09-15 07:17:30",
        "high": 29388.75,
        "low": 29384.5,
        "close": 29385.75,
        "open": 29386.5,
        "body_pct": 0.18,
        "vol_ratio": 0.58,
        "wick_up_ticks": 9.0,
        "range_ticks": 17.0,
        "is_resistance": false
      },
      {
        "ts": "2026-09-15 07:17:45",
        "high": 29393.0,
        "low": 29385.0,
        "close": 29391.25,
        "open": 29385.0,
        "body_pct": 0.78,
        "vol_ratio": 0.87,
        "wick_up_ticks": 7.0,
        "range_ticks": 32.0,
        "is_resistance": false
      },
      {
        "ts": "2026-09-15 07:18:00",
        "high": 29393.75,
        "low": 29386.75,
        "close": 29388.75,
        "open": 29391.25,
        "body_pct": 0.36,
        "vol_ratio": 0.99,
        "wick_up_ticks": 10.0,
        "range_ticks": 28.0,
        "is_resistance": false
      },
      {
        "ts": "2026-09-15 07:18:15",
        "high": 29391.0,
        "low": 29386.0,
        "close": 29388.5,
        "open": 29388.5,
        "body_pct": 0.0,
        "vol_ratio": 0.66,
        "wick_up_ticks": 10.0,
        "range_ticks": 20.0,
        "is_resistance": false
      },
      {
        "ts": "2026-09-15 07:18:30",
        "high": 29389.75,
        "low": 29386.75,
        "close": 29388.25,
        "open": 29389.25,
        "body_pct": 0.33,
        "vol_ratio": 0.45,
        "wick_up_ticks": 2.0,
        "range_ticks": 12.0,
        "is_resistance": false
      },
      {
        "ts": "2026-09-15 07:18:45",
        "high": 29392.25,
        "low": 29386.75,
        "close": 29390.75,
        "open": 29389.0,
        "body_pct": 0.32,
        "vol_ratio": 0.68,
        "wick_up_ticks": 6.0,
        "range_ticks": 22.0,
        "is_resistance": false
      }
    ],
    "hits": [],
    "resistance_detected": false,
    "best_ts": "07:16",
    "best_vol_ratio": 1.14,
    "momentum_bars": [],
    "zone": {
      "detected": false,
      "start_utc": null,
      "end_utc": null,
      "bar_count": 0,
      "high": null,
      "low": null,
      "range_ticks": 0,
      "best_vol_ratio": 0,
      "best_body_pct": 100,
      "rejection_hits": 0,
      "momentum_bars_count": 0
    }
  },
  "phase": "COORDINATED_SELL",
  "confidence": "PARTIAL"
}
```
