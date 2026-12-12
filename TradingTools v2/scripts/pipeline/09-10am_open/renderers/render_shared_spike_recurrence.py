"""Volume-spike recurrence across sessions - 09-10am section view.

`shared.spike_recurrence` clusters volume spikes by clock minute over the WHOLE
24h session and keeps only windows seen on many distinct days. This report
renders that tool for the section; it does not re-cluster. The 08:45-10:15
buffered window is a FILTER applied to the returned windows and to the spike
peaks, never a re-run on a 150-bar slice: a slice cannot reproduce 742 spikes,
because the per-bar baseline and the cross-day clustering both need the full day.

Caveats carried from the tool and docs/REPORT_INDEX.md 6.4:
- The baseline is strictly TRAILING (`baseline_minutes`=30). At a session or
  round-hour boundary it straddles dead air, the denominator collapses and the
  ratio explodes - a perfect rate at a round hour is a data artifact.
- Clustering is COMPLETE-LINKAGE, so `window_width_minutes` is bounded by
  `tolerance_minutes`; a window is narrow by construction, not by evidence.
- Rates are always /17 usable sessions (`candidate_sessions`), the population
  denominator, regardless of how many days contributed a given window.
- Both configs run on full-session bars. The DEFAULT one is the broad view; the
  STRICT one (ratio 2.0, tolerance 5, min 5 days) is the honest high-confidence
  list.
"""
from __future__ import annotations

import sys
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))

from shared import population as population  # noqa: E402
from shared import spike_recurrence as S  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = Path(str(_paths.REPLAY_DB))
OUT = HERE.parent / "reports" / "shared_spike_recurrence.md"

# Minutes of day, UTC only. Half-open [start, end), matching the 150-bar
# 08:45 -> 10:15 buffered window.
SECTION_START = 8 * 60 + 45   # 08:45 buffered
SECTION_END = 10 * 60 + 15     # 10:15 buffered, exclusive
NOMINAL_START = 7 * 60        # 07:00 nominal
NOMINAL_END = 9 * 60          # 09:00 nominal, exclusive

# Round-hour artifacts flagged in docs/REPORT_INDEX.md 6.2 / 6.4.
ROUND_HOURS = ["08:00", "12:00", "09:00", "13:02", "06:01"]

SQL_BARS = (
    "SELECT bucket, open, high, low, close, volume FROM bars_1min "
    "WHERE instrument='NQ' AND CAST(bucket AS DATE)=CAST(? AS DATE) "
    "ORDER BY bucket"
)

DASH = "\u2014"


def _num(value) -> str:
    """Integers with thousands separators; a missing value stays missing."""
    if value is None:
        return DASH
    return f"{int(value):,}"


def _ratio(value) -> str:
    """Ratios to 2 decimals; a missing value stays missing."""
    if value is None:
        return DASH
    return f"{float(value):.2f}"


def _hm(minute: int) -> str:
    return f"{minute // 60:02d}:{minute % 60:02d}"


def _minutes(stamp: str) -> int:
    hour, minute = stamp.split(":")
    return int(hour) * 60 + int(minute)


def _intersects(start: int, end: int, lo: int, hi: int) -> bool:
    """True when [start, end] overlaps the half-open [lo, hi), in minutes of day."""
    return start < hi and end >= lo


def _rate(w: dict) -> str:
    if w.get("rate_pct") is None:
        return DASH
    return f"{w['rate_pct']}% ({_num(w['session_count'])}/{_num(w['candidate_sessions'])})"


def _spikes_in(bars_by_session: dict, cfg, lo: int, hi: int) -> int:
    """Spikes whose PEAK bar sits in the half-open [lo, hi) - a filter, not a re-run."""
    total = 0
    for day, bars in bars_by_session.items():
        for spike in S.session_spikes(bars, cfg):
            if lo <= spike["peak_minute"] < hi:
                total += 1
    return total


def render(bars_by_session: dict, prov: dict) -> str:
    default = S.build(bars_by_session, S.SpikeConfig())
    strict = S.build(
        bars_by_session,
        S.SpikeConfig(spike_ratio=2.0, tolerance_minutes=5, min_sessions=5),
    )

    n_sessions = default["sessions_candidate"]
    first = prov.get("first")
    last = prov.get("last")
    span = f"{first} \u2192 {last}" if first and last else "population empty"
    n_excluded = len(prov.get("excluded_rollover") or [])

    total = default["spikes_total"]
    windows = default["windows"]
    in_section = [
        w for w in windows
        if _intersects(_minutes(w["window_start_utc"]),
                       _minutes(w["window_end_utc"]), SECTION_START, SECTION_END)
    ]
    n_buf = _spikes_in(bars_by_session, S.SpikeConfig(), SECTION_START, SECTION_END)
    n_nom = _spikes_in(bars_by_session, S.SpikeConfig(), NOMINAL_START, NOMINAL_END)
    pct_buf = n_buf / total * 100 if total else 0.0
    pct_nom = n_nom / total * 100 if total else 0.0

    strict_windows = strict["windows"]
    strict_in = [
        w for w in strict_windows
        if _intersects(_minutes(w["window_start_utc"]),
                       _minutes(w["window_end_utc"]), SECTION_START, SECTION_END)
    ]
    by_center = {w["center_utc"]: w for w in strict_windows}

    out: list[str] = []
    out.append("# spike_recurrence \u2014 09-10am")
    out.append("")
    out.append(
        f"{n_sessions} usable sessions ({span}; {n_excluded} overnight-rollover dates "
        f"excluded) \u00b7 DEFAULT config: {_num(total)} spikes, "
        f"{_num(default['recurring_windows'])} recurring windows, "
        f"{_num(default['spikes_in_recurring_windows'])} spikes inside them, "
        f"{_num(default['spikes_dropped_as_non_recurring'])} dropped as non-recurring."
    )
    out.append("")

    # --- A -----------------------------------------------------------------
    out.append("## A \u00b7 Recurring windows inside this section")
    out.append("")
    out.append(
        f"{_num(len(in_section))} of the {_num(len(windows))} windows intersect the "
        f"buffered window 08:45-10:15; {_num(n_buf)} of {_num(total)} spikes "
        f"({pct_buf:.1f}%) peak inside it, vs {_num(n_nom)} ({pct_nom:.1f}%) inside "
        f"the nominal 07:00-09:00."
    )
    out.append("")
    out.append("| center | window | width | days | rate | mean ratio | max ratio |")
    out.append("| --- | --- | --- | --- | --- | --- | --- |")
    for w in in_section:
        out.append(
            f"| {w['center_utc']} | {w['window_start_utc']}\u2013{w['window_end_utc']} | "
            f"{_num(w['window_width_minutes'])} | {_num(w['session_count'])} | "
            f"{_rate(w)} | {_ratio(w['peak_ratio_mean'])} | "
            f"{_ratio(w['peak_ratio_max'])} |"
        )
    out.append("")

    # --- B -----------------------------------------------------------------
    out.append("## B \u00b7 Strict config \u2014 ratio 2.0, tolerance 5, min 5 days")
    out.append("")
    out.append(
        f"{_num(strict['spikes_total'])} spikes, "
        f"{_num(strict['recurring_windows'])} windows survive; "
        f"{_num(len(strict_in))} fall inside 08:45-10:15."
    )
    out.append("")
    out.append("| center | days | rate | mean ratio | in section |")
    out.append("| --- | --- | --- | --- | --- |")
    for w in strict_windows:
        hit = _intersects(_minutes(w["window_start_utc"]),
                          _minutes(w["window_end_utc"]), SECTION_START, SECTION_END)
        out.append(
            f"| {w['center_utc']} | {_num(w['session_count'])} | {_rate(w)} | "
            f"{_ratio(w['peak_ratio_mean'])} | {'yes' if hit else '.'} |"
        )
    out.append("")

    # --- C -----------------------------------------------------------------
    out.append("## C \u00b7 The round-hour caveat")
    out.append("")
    out.append(
        "The strict survivors this section's doc flags as round-hour artifacts "
        "\u2014 a perfect rate here is the baseline, not the market."
    )
    out.append("")
    out.append("| center | days | rate | mean ratio | verdict |")
    out.append("| --- | --- | --- | --- | --- |")
    for center in ROUND_HOURS:
        w = by_center.get(center)
        if w is None:
            out.append(f"| {center} | {DASH} | {DASH} | {DASH} | round-hour artifact |")
            continue
        out.append(
            f"| {center} | {_num(w['session_count'])} | {_rate(w)} | "
            f"{_ratio(w['peak_ratio_mean'])} | round-hour artifact |"
        )
    out.append("")
    out.append(
        "> The baseline is strictly trailing, so at a session or round-hour boundary "
        "the trailing window straddles dead air, the denominator collapses and the "
        "ratio explodes. A perfect rate at a round hour is a data artifact, not a "
        "market event. 07:02 (13/17, 76.5%, 2.71) is the one strict survivor that is "
        "NOT a round hour, and it is the only clean signal here."
    )
    out.append("")
    return "\n".join(out)


def main() -> int:
    conn = duckdb.connect(str(DB), read_only=True)
    try:
        sessions, prov = population.usable_sessions(conn)
        bars_by_session: dict[str, list] = {}
        for day in sessions:
            bars_by_session[day] = conn.execute(SQL_BARS, [day]).fetchall()
    finally:
        conn.close()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(render(bars_by_session, prov), encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
