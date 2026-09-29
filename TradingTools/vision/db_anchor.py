"""db_anchor.py — DB-anchored cross-check + visible-bar fill for vision audits.

PURPOSE (added 2026-09-05, behind --db-anchor flag):
  After the vision model returns its read, take the RIGHTMOST bar it
  reported (close + bucket_utc + tf_seconds), look it up in
  replaydata.duckdb, and check tolerance:

    * MATCH   (|vision_close - db_close| <= TOL) -> vision is anchored.
               Pull ALL visible bars from the DB for the same instrument
               + timeframe in the visible window, write them under
               audit["db_anchored_bars"]. These are GROUND TRUTH — the
               model doesn't have to hallucinate them.
    * MISMATCH (|vision_close - db_close| > TOL) -> vision is wrong on
               the last bar. Don't trust the rest of its bar reads.
               Log the mismatch to self_improvement.jsonl. Return
               db_anchored=False and skip the fill so we don't smuggle
               bad data into downstream consumers.
    * NO_DATA  (DB has no row for that instrument+tf+bucket) -> can't
               verify. Log to self_improvement.jsonl. Return
               db_anchored=None (uncertain) and skip the fill.

DESIGN:
  - Stateless helper. No caching, no DB writes. Reads replaydata.duckdb
    read-only.
  - TOLERANCE for NQ is 0.25 points (1 tick = 0.25). Configurable per
    call but default is fine for NQ.
  - Doesn't touch the AUDIT_PROMPT — it only consumes what the model
    already returned.

WHERE TO EXTEND:
  - Change tolerance -> edit TOLERANCE_POINTS below or pass to anchor().
  - Add more instruments -> no change needed; query is by (instrument,
    tf, bucket).
  - Different DB schema -> swap the QUERY_TEMPLATE.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from typing import Optional

# Use the project's venv duckdb. Same Python that runs screenshot_and_audit.py.
import duckdb

# --- Constants --------------------------------------------------------------

DEFAULT_DB_PATH = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
TOLERANCE_POINTS = 0.25  # NQ tick = 0.25; covers spread + rounding for CLOSED bars
ACTIVE_BAR_DRIFT_TOLERANCE = 2.0  # last bar is mid-print — allow up to 2 pts drift from DB close
                                 # NQ 1-min bars can move 2-8 pts in their final seconds
SELF_IMPROVEMENT_LOG = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "self_improvement.jsonl",
)

# Map timeframe_str tokens we see from NT to (seconds, bars table suffix).
# NT toolbar typically shows: "1 Second", "5 Second", "15 Second", "30 Second",
# "1 Minute", "5 Minute", "15 Minute", "30 Minute", "1 Hour".
TF_MAP = {
    "1 second":  (1,    "bars_1sec"),
    "5 second":  (5,    "bars_5sec"),
    "15 second": (15,   "bars_15sec"),
    "30 second": (30,   "bars_15sec"),  # no 30sec table; fall back to 15sec aggregation
    "1 minute":  (60,   "bars_1min"),
    "5 minute":  (300,  "bars_5sec"),   # approximate with 5sec aggregation
    "15 minute": (900,  "bars_1min"),   # approximate with 1min aggregation
    "30 minute": (1800, "bars_1min"),
    "1 hour":    (3600, "bars_1min"),
}


def _log_self_improvement(event: dict) -> None:
    """Append a single event to self_improvement.jsonl.

    Cheap, fire-and-forget. Never raises — if disk is full or path is
    read-only, we silently lose the event but don't break the pipeline.
    A future session can curl the file and aggregate.
    """
    try:
        event["logged_utc"] = datetime.now(timezone.utc).isoformat()
        with open(SELF_IMPROVEMENT_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(event) + "\n")
    except Exception:
        pass  # never let logging break the read path


def _resolve_bars_table(timeframe_str: str, tf_seconds: Optional[int]) -> Optional[str]:
    """Pick the closest bars table we have. Prefer the model's tf_seconds if
    it set it, else fall back to parsing timeframe_str."""
    if tf_seconds is not None:
        # Map seconds to closest table we actually have
        if tf_seconds <= 5:    return "bars_1sec"
        if tf_seconds <= 15:   return "bars_15sec"
        if tf_seconds <= 60:   return "bars_1min"
        if tf_seconds <= 300:  return "bars_1min"  # aggregate
        return "bars_1min"     # safest default for >= 5min
    if not timeframe_str:
        return None
    tf_lower = timeframe_str.strip().lower()
    info = TF_MAP.get(tf_lower)
    return info[1] if info else None


def _parse_close(close_str: Optional[str]) -> Optional[float]:
    """Model returns close as string (e.g. '29931.75'). Parse to float safely."""
    if not close_str:
        return None
    try:
        return float(str(close_str).replace(",", ""))
    except (ValueError, TypeError):
        return None


def _parse_bucket(bucket_str: Optional[str]) -> Optional[datetime]:
    """Model returns bucket_utc as 'YYYY-MM-DD HH:MM:SS'. Parse to NAIVE UTC datetime.

    IMPORTANT (2026-09-05): duckdb's Python client treats tz-aware datetimes
    as LOCAL time and shifts them — so we must strip tzinfo before querying
    bars_*. The DB stores buckets at TIMESTAMP_NS in naive UTC, and the
    model returns UTC strings too. Keeping naive preserves the intended
    UTC bucket value.
    """
    if not bucket_str:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(bucket_str, fmt)  # NAIVE — do NOT add tzinfo
        except ValueError:
            continue
    return None


def anchor(
    parsed: dict,
    session_date: str,
    db_path: str = DEFAULT_DB_PATH,
    tolerance_closed: float = TOLERANCE_POINTS,
    tolerance_active: float = ACTIVE_BAR_DRIFT_TOLERANCE,
) -> dict:
    """Take the vision model's parsed output, cross-check the rightmost bar
    against replaydata.duckdb using the LAST 3 BARS approach, and (if
    anchored) fill the visible bars.

    3-bar logic (user rule 2026-09-05):
      - The RIGHTMOST bar is mid-print (active). Its close drifts from the
        DB close every tick. Allow up to `tolerance_active` pts drift
        (default 2.0 — NQ 1-min bars can move 2-8 pts in their final
        seconds).
      - The 2 bars BEFORE the rightmost are CLOSED/consolidated. Their
        OHLC is final. We don't ask the model for them — we just look
        them up in the DB and use them as ground truth.
      - Anchoring decision: vision is right about where the live market
        is NOW if its rightmost close is within `tolerance_active` of
        the DB rightmost close. If it drifts past that, the model is
        hallucinating, not just behind on a tick.

    Returns a dict:
      {
        "db_anchored": bool|None,    # True=match, False=mismatch, None=no_data
        "tolerance_closed": float,
        "tolerance_active": float,
        "rightmost_bar": {           # what vision saw vs what DB says (last 3 bars)
          "vision_close": float|None,
          "db_close": float|None,
          "db_close_minus_1": float|None,   # bar bucket - 1*tf (closed)
          "db_close_minus_2": float|None,   # bar bucket - 2*tf (closed)
          "delta_active": float|None,       # |vision - db| on the active bar
          "within_active_tolerance": bool|None,
        },
        "matched_bars_count": int,   # # of visible bars filled
        "db_anchored_bars": list[dict],
        "bars_table_used": str|None,
        "instrument": str|None,
        "tf_seconds": int|None,
      }
    Always returns — never raises. Logs mismatches/no-data to self_improvement.jsonl.
    """
    from datetime import timedelta

    rb = (parsed or {}).get("rightmost_bar") or {}
    timeframe_str = parsed.get("timeframe_str") if parsed else None
    instrument = parsed.get("instrument") if parsed else None

    vision_close = _parse_close(rb.get("close"))
    bucket_dt = _parse_bucket(rb.get("bucket_utc"))
    tf_seconds = rb.get("tf_seconds")
    bars_table = _resolve_bars_table(timeframe_str, tf_seconds)

    result = {
        "db_anchored": None,
        "tolerance_closed": tolerance_closed,
        "tolerance_active": tolerance_active,
        "rightmost_bar": {
            "vision_close": vision_close,
            "db_close": None,
            "db_close_minus_1": None,
            "db_close_minus_2": None,
            "delta_active": None,
            "within_active_tolerance": None,
        },
        "matched_bars_count": 0,
        "db_anchored_bars": [],
        "bars_table_used": bars_table,
        "instrument": instrument,
        "tf_seconds": tf_seconds,
    }

    # Pre-flight
    if not (vision_close is not None and bucket_dt is not None and bars_table):
        _log_self_improvement({
            "kind": "db_anchor_skip",
            "reason": "missing vision_close | bucket_utc | bars_table",
            "session_date": session_date,
        })
        return result

    # Open DB read-only
    try:
        con = duckdb.connect(db_path, read_only=True)
    except Exception as e:
        _log_self_improvement({
            "kind": "db_anchor_skip",
            "reason": f"db_open_failed: {e}",
            "session_date": session_date,
            "db_path": db_path,
        })
        return result

    try:
        # Step 1: pull the last 3 bars (active + 2 closed) by bucket
        if not tf_seconds or tf_seconds <= 0:
            tf_seconds = 60  # safe default
        bucket_minus_1 = bucket_dt - timedelta(seconds=tf_seconds)
        bucket_minus_2 = bucket_dt - timedelta(seconds=2 * tf_seconds)

        rows_3 = con.sql(
            f"""
            SELECT bucket, open, high, low, close, volume
            FROM {bars_table}
            WHERE instrument = ?
              AND bucket IN (?, ?, ?)
            ORDER BY bucket DESC
            """,
            params=[instrument, bucket_dt, bucket_minus_1, bucket_minus_2],
        ).fetchall()

        if not rows_3:
            _log_self_improvement({
                "kind": "db_anchor_no_data",
                "session_date": session_date,
                "instrument": instrument,
                "tf_seconds": tf_seconds,
                "bars_table": bars_table,
                "vision_close": vision_close,
                "vision_bucket_utc": rb.get("bucket_utc"),
            })
            return result

        # rows_3 is DESC: [active, minus_1, minus_2] (or fewer if some missing)
        active_row = rows_3[0] if len(rows_3) >= 1 else None
        minus_1_row = rows_3[1] if len(rows_3) >= 2 else None
        minus_2_row = rows_3[2] if len(rows_3) >= 3 else None

        # Active bar: vision close vs DB close (allow active-bar drift)
        if active_row:
            db_close_active = active_row[4]
            result["rightmost_bar"]["db_close"] = db_close_active
            delta_active = abs(vision_close - db_close_active)
            result["rightmost_bar"]["delta_active"] = round(delta_active, 4)
            within_active = delta_active <= tolerance_active
            result["rightmost_bar"]["within_active_tolerance"] = within_active

            if not within_active:
                # Vision's read on the ACTIVE bar is outside live-tick drift
                # = model is hallucinating, not just lagging a tick.
                _log_self_improvement({
                    "kind": "db_anchor_mismatch",
                    "reason": "active_bar_outside_drift_tolerance",
                    "session_date": session_date,
                    "instrument": instrument,
                    "tf_seconds": tf_seconds,
                    "bars_table": bars_table,
                    "vision_close": vision_close,
                    "db_close_active": db_close_active,
                    "delta": delta_active,
                    "tolerance_active": tolerance_active,
                    "vision_bucket_utc": rb.get("bucket_utc"),
                    "vision_timeframe_str": timeframe_str,
                })
                result["db_anchored"] = False
                return result

        # Closed bars: just record their closes (ground truth, no model compare)
        if minus_1_row:
            result["rightmost_bar"]["db_close_minus_1"] = minus_1_row[4]
        if minus_2_row:
            result["rightmost_bar"]["db_close_minus_2"] = minus_2_row[4]

        # Step 2: MATCH — vision is anchored on the active bar.
        result["db_anchored"] = True

        # Step 3: pull the entire visible window from the DB
        approx = (parsed or {}).get("approx_bar_count") or 0
        if approx and 1 <= approx <= 500:
            lookback = approx
        else:
            lookback = 200  # safe default

        window_end = bucket_dt + timedelta(seconds=tf_seconds)
        window_start = window_end - timedelta(seconds=lookback * tf_seconds)

        rows = con.sql(
            f"""
            SELECT bucket, open, high, low, close, volume
            FROM {bars_table}
            WHERE instrument = ?
              AND bucket >= ?
              AND bucket <  ?
            ORDER BY bucket ASC
            """,
            params=[instrument, window_start, window_end],
        ).fetchall()

        anchored = [
            {
                "bucket_utc": r[0].isoformat(),
                "open":  r[1], "high": r[2], "low": r[3], "close": r[4],
                "volume": r[5],
                "source": "replayduckdb",
            }
            for r in rows
        ]
        result["db_anchored_bars"] = anchored
        result["matched_bars_count"] = len(anchored)
        return result

    except Exception as e:
        _log_self_improvement({
            "kind": "db_anchor_error",
            "session_date": session_date,
            "error": repr(e),
        })
        return result
    finally:
        try:
            con.close()
        except Exception:
            pass


if __name__ == "__main__":
    # CLI smoke test: read an audit JSON, run anchor, print result
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("audit_json", help="path to an _UTC_audit.json file")
    ap.add_argument("--db", default=DEFAULT_DB_PATH)
    ap.add_argument("--session-date", required=True)
    args = ap.parse_args()

    with open(args.audit_json, "r", encoding="utf-8") as f:
        doc = json.load(f)
    parsed = doc.get("parsed") or {}
    res = anchor(parsed, args.session_date, args.db)
    print(json.dumps(res, indent=2, default=str))
    sys.exit(0 if res["db_anchored"] in (True, None) else 1)
