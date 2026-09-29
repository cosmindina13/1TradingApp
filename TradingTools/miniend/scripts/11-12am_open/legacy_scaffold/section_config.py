"""11-12am section configuration.

The detection algorithms live in `shared/structure.py`; this module owns the
11-12am PARAMETERS only. Nothing here reimplements a detector.

Window: 11:00-12:00 UTC. Scan context reaches back to 10:50 so a leg or run that
starts just before the hour is not truncated, and forward to 12:05 so a
recovery completing at the boundary is not cut off.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shared.structure import BoxConfig, LegConfig, RunConfig  # noqa: E402

INSTRUMENT = "NQ"
DB_PATH = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"

# Half-open UTC windows. SCAN_* carries context; HOUR_* is the measured hour.
SCAN_START = "10:50:00"
SCAN_END = "12:05:00"
HOUR_START = "11:00:00"
HOUR_END = "12:00:00"
EXPECTED_BARS = 60  # 1-min bars in 11:00-12:00

# Start-time buckets, in minutes-of-day (UTC). The hour splits in half at
# 11:30, mirroring the 09-10am early/late split so the two sections are
# comparable.
EARLY_LO, EARLY_HI = 660, 689   # 11:00 - 11:29
LATE_LO, LATE_HI = 690, 719     # 11:30 - 11:59

# The exclusive zones are contiguous, so an OVERLAP_ZONE spanning 11:05-11:35
# would be entirely inside EARLY_LEG/LATE_LEG. Counted unconditionally it
# double-counts; counted as a fallback it can never fire. It was removed on
# 2026-09-25 for that reason. If a future window genuinely needs a
# "start-time crosses the mid-hour" attribute, expose it as a boolean field on
# each leg instead of a bucket, so it never inflates the leg totals.
# See KNOWN_ISSUES.md #1 and #8.
LEG_BUCKETS = (
    ("EARLY_LEG", EARLY_LO, EARLY_HI),
    ("LATE_LEG", LATE_LO, LATE_HI),
)
LEG_OVERLAP = ()

# Thresholds are FIRST ESTIMATES carried from the 09-10am calibration, not
# validated for this window. They are deliberately explicit so Phase 2 can
# revise them against 11-12am evidence rather than inheriting them silently.
LEG_CONFIG = LegConfig(
    start_ticks=20.0,
    start_min_bars=3,
    end_opp_bars=3,
    min_report_pts=15.0,
    buckets=LEG_BUCKETS,
)
RUN_CONFIG = RunConfig(
    baseline="first_close",
    tick_threshold=60.0,   # == 15 points, matching the 09-10am analyzer
    settle_ticks=40.0,     # == 10 points
    min_surge=3,
)

BOX_CONFIG = BoxConfig(
    drop_ticks=-20.0,
    box_band_pt=15.0,
    chop_min_bars=3,
    recover_ticks=20.0,
    recover_window=5,
    max_body_bars=15,
)
