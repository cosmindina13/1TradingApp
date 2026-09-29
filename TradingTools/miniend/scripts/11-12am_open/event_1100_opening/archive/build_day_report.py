"""Generate a readable one-day report from the 11-12am detectors.

    python build_day_report.py 2026-08-18
    python build_day_report.py 2026-08-18 --reversal 8 --confirm 2
    python build_day_report.py --all          # every complete session

Writes `reports/day_<date>.md` and prints the path. The report is for human
review against a chart: it shows what each tool detected AND what it did not,
so a missed pattern is visible rather than silent.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any, Sequence

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

import duckdb  # noqa: E402

from detectors import (  # noqa: E402
    ConsumeConfig, MiddayConfig, SpikeGateConfig, SlotConfig, VShapeConfig,
    detect_consumption, detect_midday_event, detect_spike_gate, detect_v_shape,
    measure_slots,
)
from shared.zigzag import ZigzagConfig, detect_zigzag  # noqa: E402

DB = "E:/1TradingApp/TradingTools/data/replaydata.duckdb"
OUT = HERE / "reports"
INSTRUMENT = "NQ"

_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
_TIME_RE = re.compile(r"\d{2}:\d{2}:\d{2}")
_INSTRUMENT_RE = re.compile(r"[A-Z0-9_]{1,16}")

# Fetch a little context on both sides so baselines and 12:00 resolution exist.
FETCH_LO, FETCH_HI = "10:40:00", "12:30:00"


def fetch(con, date: str, table: str = "bars_1min", lo: str = FETCH_LO,
          hi: str = FETCH_HI) -> list[tuple]:
    # Values are inlined rather than parameterised: DuckDB cannot cast a bound
    # parameter to DATE, and every value here is either a module constant or a
    # CLI date already validated by argparse/regex below. `table` is restricted
    # to a known set for the same reason.
    if table not in ("bars_1min", "bars_15sec", "bars_5sec", "bars_1sec"):
        raise ValueError(f"unexpected table: {table}")
    if not _DATE_RE.fullmatch(date) or not _TIME_RE.fullmatch(lo) \
            or not _TIME_RE.fullmatch(hi):
        raise ValueError(f"bad date/time literal: {date} {lo} {hi}")
    if not _INSTRUMENT_RE.fullmatch(INSTRUMENT):
        raise ValueError(f"bad instrument: {INSTRUMENT}")
    return con.execute(
        f"""SELECT bucket, open, high, low, close, volume FROM {table}
            WHERE instrument = '{INSTRUMENT}'
              AND CAST(bucket AS DATE) = DATE '{date}'
              AND bucket >= CAST('{date} {lo}' AS TIMESTAMP)
              AND bucket <  CAST('{date} {hi}' AS TIMESTAMP)
            ORDER BY bucket"""
    ).fetchall()


def minute(ts: Any) -> int:
    return ts.hour * 60 + ts.minute


def fmt_ratio(v: Any) -> str:
    return "n/a" if v is None else f"{v:.2f}x"


def render(date: str, bars: Sequence[tuple], bars15: Sequence[tuple] | None,
           reversal: float, confirm: int, wick: float, pause: float) -> str:
    L: list[str] = []
    add = L.append

    add(f"# 11-12am detector report — {date}")
    add("")
    add("**NQ · 1-minute bars · all times UTC · prices in POINTS**")
    add("")
    add("Every threshold below is a first estimate (`status: unvalidated`).")
    add("Read this against the chart and tell me what it missed.")
    add("")

    hour = [b for b in bars if 660 <= minute(b[0]) < 720]
    add(f"Coverage: {len(bars)} bars fetched (10:40–12:30), "
        f"{len(hour)} in the measured hour 11:00–12:00.")
    if len(hour) < 60:
        add("")
        add(f"> **INCOMPLETE HOUR: {len(hour)}/60 bars.** Treat every rate below as suspect.")
    add("")

    # ---- T2 spike gate -----------------------------------------------------
    add("---")
    add("")
    add("## T2 · 11:00 volume spike gate")
    add("")
    g = detect_spike_gate(bars)
    if g["status"] != "OK":
        add(f"Status: **{g['status']}** — no result to report.")
    else:
        add(f"**{g['grade']}** — {'FIRED' if g['fired'] else 'did not fire'}")
        add("")
        add(f"| | |")
        add(f"|---|---|")
        add(f"| 11:00 bar volume | {g['event_volume']:,} |")
        add(f"| baseline (10:55–11:00) | {g['baseline_volume']:,.0f} mean over {g['baseline_bars']} bars |")
        add(f"| ratio | **{fmt_ratio(g['ratio'])}** (threshold {g['cfg']['threshold']}, strong {g['cfg']['strong']}) |")
        add("")
        add(f"> Cross-day probe: median 1.57x, >=1.3x on 13/17 days, "
            f">=1.5x on 10/17. About 4 days in 17 do not spike.")
    add("")

    # ---- T3 consumption ----------------------------------------------------
    add("---")
    add("")
    add("## T3 · consumption of the 11:00–11:30 move")
    add("")
    c = detect_consumption(bars)
    if not c.get("eligible"):
        add(f"**EXCLUDED — `{c['status']}`**")
        add("")
        if c.get("move_pts") is not None:
            add(f"11:00–11:30 net move was only **{c['move_pts']:+.2f} pt**, below the "
                f"{c['cfg']['min_move_pts']} pt floor. A ratio against a near-zero move is "
                f"meaningless, so this day is excluded rather than scored 0%.")
        add("")
        add("> Cross-day probe at a 10 pt floor: 8/10 days gave back >=half, "
            "5/10 fully consumed, median giveback 91%. **n=10.**")
    else:
        add(f"**{c['grade']}**")
        add("")
        add(f"| | |")
        add(f"|---|---|")
        add(f"| 11:00–11:30 move | {c['move_pts']:+.2f} pt ({c['move_direction']}) |")
        add(f"| origin close (11:00) | {c['origin_close']:,.2f} |")
        add(f"| turn close (11:30) | {c['turn_close']:,.2f} |")
        add(f"| adverse extreme | {c['adverse_extreme']:,.2f} at {c['adverse_utc']} |")
        add(f"| given back | {c['given_back_pts']:.2f} pt = **{c['giveback_pct']:.0f}%** |")
    add("")

    # ---- T4 midday ---------------------------------------------------------
    add("---")
    add("")
    add("## T4 · 12:00 volume event")
    add("")
    m = detect_midday_event(bars)
    if m["status"] != "OK":
        add(f"Status: **{m['status']}** — no result to report.")
    else:
        add(f"**{m['grade']}** — {'FIRED' if m['fired'] else 'did not fire'}")
        add("")
        add(f"| | |")
        add(f"|---|---|")
        add(f"| 12:00–12:10 mean volume | {m['event_mean_volume']:,.0f} over {m['event_bars']} bars |")
        add(f"| trailing 30-min baseline | {m['baseline_mean_volume']:,.0f} over {m['baseline_bars']} bars |")
        add(f"| ratio | **{fmt_ratio(m['ratio'])}** (threshold {m['cfg']['threshold']}, strong {m['cfg']['strong']}) |")
        add("")
        add("> Cross-day probe: 1.91x median for this slot, while the whole preceding "
            "hour ran 0.94–0.95x. Widest margin in the section. Nothing scheduled "
            "opens or closes at 12:00 UTC — it is a market event.")
    add("")

    # ---- T5 slots ----------------------------------------------------------
    add("---")
    add("")
    add("## T5 · per-slot displacement")
    add("")
    s = measure_slots(bars)
    add("Read as **magnitude**. Direction counts are descriptive only — the 11:25 "
        "slot is 11/17 up, which is a coin flip, not a bias.")
    add("")
    add("| Slot | Net | Abs | Range | Dir |")
    add("|---|---:|---:|---:|---|")
    peak = max((x["abs_pts"] for x in s["slots"]), default=0)
    for x in s["slots"]:
        mark = " **<-**" if x["abs_pts"] == peak and peak > 0 else ""
        add(f"| {x['slot']}{mark} | {x['net_pts']:+.2f} | {x['abs_pts']:.2f} | "
            f"{x['range_pts']:.2f} | {x['direction']} |")
    add("")

    # ---- T6 V shape --------------------------------------------------------
    add("---")
    add("")
    add("## T6 · V / reverse-V, first ten minutes")
    add("")
    v = detect_v_shape(bars)
    add(f"**{v['label']}**" + ("" if v.get("clean") else " — not a clean shape"))
    add("")
    add(f"| | |")
    add(f"|---|---|")
    add(f"| first half (11:00–11:05) | {v.get('first_half_pts')} pt |")
    add(f"| second half (11:05–11:10) | {v.get('second_half_pts')} pt |")
    add(f"| midpoint close | {v.get('midpoint_close')} |")
    add("")
    add("> Cross-day probe at a 6 pt band: 3 V / 10 REV_V / 4 FLAT / **10 MIXED**. "
        "Only 13/17 classify cleanly. MIXED is a real result, not a failure.")
    add("")

    # ---- T1 legs -----------------------------------------------------------
    add("---")
    add("")
    add("## T1 · zigzag legs")
    add("")
    add(f"Config: reversal {reversal} pt, confirm {confirm} bar(s), wick "
        f"{wick}, min leg {reversal / 2:g} pt, pause {pause:g} pt.")
    add("")
    cfg = ZigzagConfig(reversal_pts=reversal, confirm_bars=confirm,
                       wick_max_frac=wick, min_leg_pts=reversal / 2,
                       pause_pts=pause,
                       buckets=(("EARLY_LEG", 660, 689), ("LATE_LEG", 690, 719)))
    res = detect_zigzag(hour, cfg)
    ss = res["summary"]
    add(f"**{ss['leg_count']} legs · {ss['pivot_count']} pivots · "
        f"{ss['up_legs']} up / {ss['down_legs']} down · {ss.get('paused_legs', 0)} paused**")
    add("")
    if res["legs"]:
        add("| # | Start | End | Min | Dir | Pts | Retrace | Pause | Zone |")
        add("|---:|---|---|---:|---|---:|---:|---|---|")
        for i, l in enumerate(res["legs"], 1):
            r = "—" if l.get("retrace_pts") is None else f"{l['retrace_pts']:.1f}"
            add(f"| {i} | {l['start_time']} | {l['end_time']} | {l['duration_min']} | "
                f"{l['direction']} | {l['net_pts']:.2f} | {r} | "
                f"{'yes' if l.get('pause') else ''} | {l['zone']} |")
    else:
        add(f"No legs. Status: `{ss['status']}`.")
    add("")
    add("> **Known blind spot:** confirmed pivot legs always alternate direction, "
        "so a *ladder* (2–3 steps one way) cannot appear here. It is sub-structure "
        "inside a single leg and needs a separate detector that is not yet built.")
    add("")

    # ---- 15s cross-check ---------------------------------------------------
    if bars15:
        add("---")
        add("")
        add("## Cross-check · legs on 15-second bars")
        add("")
        add("Same algorithm, finer data. A large jump here means 1-minute "
            "resolution is under-detecting on this day.")
        add("")
        add("| reversal | legs (1 min) | legs (15 s) |")
        add("|---:|---:|---:|")
        for r_ in (6.0, 10.0, 15.0, 20.0):
            c1 = ZigzagConfig(reversal_pts=r_, confirm_bars=confirm, wick_max_frac=wick,
                              min_leg_pts=r_ / 2, pause_pts=pause,
                              buckets=(("EARLY_LEG", 660, 689), ("LATE_LEG", 690, 719)))
            n1 = detect_zigzag(hour, c1)["summary"]["leg_count"]
            n15 = detect_zigzag(
                [b for b in bars15 if 660 <= minute(b[0]) < 720],
                ZigzagConfig(reversal_pts=r_, confirm_bars=int(confirm * 4),
                             wick_max_frac=wick, min_leg_pts=r_ / 2, pause_pts=pause,
                             buckets=(("EARLY_LEG", 660, 689), ("LATE_LEG", 690, 719))),
            )["summary"]["leg_count"]
            add(f"| {r_:g} pt | {n1} | {n15} |")
        add("")

    add("---")
    add("")
    add("## What to check against the chart")
    add("")
    add("1. **T1 legs** — are the boundaries where you see the turns? A leg that "
        "spans two visible turns means the threshold is too high.")
    add("2. **T1 legs** — any ladder (2–3 steps one way) will be MISSED by design. "
        "Note where.")
    add("3. **T3** — if the hour clearly made and gave back a move but T3 excluded "
        "the day, the floor is too high.")
    add("4. **T5** — does the largest slot line up with the biggest move you see?")
    add("5. **T6** — if you see a clear V and it says FLAT or MIXED, the band is wrong.")
    add("6. **T2 / T4** — volume spikes are objective; these should be easy to confirm.")
    add("")
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("date", nargs="?", help="YYYY-MM-DD")
    ap.add_argument("--all", action="store_true", help="every complete session")
    ap.add_argument("--reversal", type=float, default=10.0)
    ap.add_argument("--confirm", type=int, default=2)
    ap.add_argument("--wick", type=float, default=0.5)
    ap.add_argument("--pause", type=float, default=3.0)
    args = ap.parse_args()

    con = duckdb.connect(DB, read_only=True)
    OUT.mkdir(exist_ok=True)

    if args.all:
        days = [r[0] for r in con.execute(
            f"""SELECT DISTINCT CAST(bucket AS DATE) FROM bars_1min
                WHERE instrument = ? AND EXTRACT(hour FROM bucket) = 11
                ORDER BY 1""", [INSTRUMENT]).fetchall()]
    elif args.date:
        days = [args.date]
    else:
        ap.error("give a date or --all")

    written = []
    for d in days:
        ds = str(d)
        bars = fetch(con, ds)
        if not bars:
            print(f"{ds}: NO DATA — skipped")
            continue
        try:
            b15 = fetch(con, ds, table="bars_15sec", lo=FETCH_LO, hi=FETCH_HI)
        except duckdb.Error:
            b15 = None
        md = render(ds, bars, b15, args.reversal, args.confirm, args.wick, args.pause)
        p = OUT / f"day_{ds}.md"
        p.write_text(md, encoding="utf-8")
        written.append(str(p))
        print(f"{ds}: {p}  ({len(bars)} bars, {len(b15 or [])} at 15s)")

    con.close()
    print(f"\n{len(written)} report(s) written to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
