"""phase_decompose.py -- read the 09:00 open with the 11:00 phase grammar.

ADDITIVE EVIDENCE TOOL. This is NOT a detector and it publishes no rate.

`shared/event_phase.py` reads the 11:00 event as a phase sequence
(FLOW -> PRIMING -> SPIKE -> POST -> RESIDUAL) normalized by the pre-11:00
range. Its clock now lives in a `PhaseWindows` dataclass, so the SAME reading
can be re-anchored without a second copy of the logic.

This tool shifts every offset by exactly two hours -- 11:00 -> 09:00 -- and
prints what the grammar says about the 09:00 open:

    11:00 anchor          09:00 anchor    meaning
    640 10:40             520 08:40       flow window opens
    660 11:00             540 09:00       event bar
    661 11:01             541 09:01       post window opens
    687 11:27             567 09:27       post window closes
    655 10:55             535 08:55       priming starts

Because the offsets are shifted rather than re-tuned, every published 11:00
rate, band and report stays exactly as it was. The 11:00 path still uses
`DEFAULT_WINDOWS`; nothing here is wired into `run_section.py`. Use the output
as evidence for questions like "does the 09:00 open prime and sell off the way
the 11:00 event does?" -- it alters no published number.

Output is stdout only. This tool writes NO files, by design: it must never
perturb `run_section.py --check`.

USAGE:
    python tools/phase_decompose.py --all-dates
    python tools/phase_decompose.py --date 2026-08-12
"""
from __future__ import annotations

import argparse
import json
import sys

import sys as _sys, pathlib as _pl  # noqa: E402
_sys.path.insert(0, str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "shared" / "population.py").exists())))
from shared.population import usable_sessions  # noqa: E402
import duckdb

from shared.event_phase import PhaseWindows, decompose  # noqa: E402
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB_PATH = str(_paths.REPLAY_DB)

#: The 11:00 clock shifted onto 09:00. Same offsets, different anchor.
NINE_AM_WINDOWS = PhaseWindows(
    flow_lo=520,      # 08:40
    flow_hi=540,      # 09:00
    event_min=540,    # 09:00
    post_lo=541,      # 09:01
    post_hi=567,      # 09:27
    priming_lo=535,   # 08:55
)

#: Bars needed to satisfy every window, plus the pre-flow context that
#: decompose() reads to fall back on when the event bar has no body.
BAR_LO = "08:30:00"
BAR_HI = "10:00:00"


def fetch_bars(conn, date_str):
    """1-min NQ bars 08:30-10:00 UTC for one session, OHLCV tuples."""
    return conn.execute(
        "SELECT bucket, open, high, low, close, volume FROM bars_1min "
        "WHERE instrument='NQ' AND bucket >= ? AND bucket <= ? ORDER BY bucket",
        [f"{date_str} {BAR_LO}", f"{date_str} {BAR_HI}"],
    ).fetchall()


def describe(date_str, result):
    """One printable line per session."""
    status = result.get("status")
    if status != "OK":
        return f"{date_str}  {status:<18} pre-range unusable; skipped"
    flow, post, resid = result["flow"], result["post"], result["residual"]
    seq = "->".join(result["sequence"])
    return (
        f"{date_str}  OK  {seq:<32} "
        f"flow {flow['direction']:<4} {flow['pts']:>+7.2f}pt "
        f"({flow['frac']:>+.2f})  "
        f"spike {result['spike']['utc']} {result['spike']['direction']:<4} "
        f"{result['spike']['range_pts']:>5.2f}pt  "
        f"post {post['direction']:<4} {post['pts']:>+7.2f}pt "
        f"({post['frac']:>+.2f})  "
        f"resid {resid['direction']:<4} {resid['net_pts']:>+7.2f}pt  "
        f"pre {result['normalizer']['value']:>5.2f}pt"
    )


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Read the 09:00 open with the 11:00 phase grammar "
                    "(additive evidence, not a detector).")
    grp = ap.add_mutually_exclusive_group(required=True)
    grp.add_argument("--date", help="single session, YYYY-MM-DD")
    grp.add_argument("--all-dates", action="store_true",
                     help="every usable session from shared.population")
    args = ap.parse_args(argv)

    conn = duckdb.connect(DB_PATH, read_only=True)
    try:
        if args.all_dates:
            dates, prov = usable_sessions(conn, table="bars_1min")
        else:
            dates = [args.date]
            _all, prov = usable_sessions(conn, table="bars_1min")

        print(f"09:00 phase decomposition (11:00 grammar, 2h re-anchor) -- "
              f"{len(dates)} session(s)")
        records = []
        for date_str in dates:
            bars = fetch_bars(conn, date_str)
            if not bars:
                print(f"{date_str}  SKIP               no 08:30-10:00 bars")
                records.append({"date": date_str, "status": "SKIP"})
                continue
            result = decompose(bars, windows=NINE_AM_WINDOWS)
            print(describe(date_str, result))
            records.append({"date": date_str, "result": result})
    finally:
        conn.close()

    summary = {
        "tool": "phase_decompose",
        "anchor_utc": "09:00",
        "grammar": "shared.event_phase.decompose (same offsets as the 11:00 event)",
        "publishes_no_rate": True,
        "windows": {
            "flow_lo": NINE_AM_WINDOWS.flow_lo,
            "flow_hi": NINE_AM_WINDOWS.flow_hi,
            "event_min": NINE_AM_WINDOWS.event_min,
            "post_lo": NINE_AM_WINDOWS.post_lo,
            "post_hi": NINE_AM_WINDOWS.post_hi,
            "priming_lo": NINE_AM_WINDOWS.priming_lo,
        },
        "bar_window_utc": [BAR_LO, BAR_HI],
        "population": prov,
        "sessions": records,
    }
    print(json.dumps(summary, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
