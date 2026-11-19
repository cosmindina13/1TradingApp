"""Render reports/shared_market_features.md - read-only view of the 30m windows owned here.

`shared.market_features` measures 30m/1h blocks over 06:00-13:30 UTC, tiling that span
with 15 half-hour windows in 8 named regimes; 07-09am owns 4 windows (`07:00_07:30`,
`07:30_08:00` = `europe_open`; `08:00_08:30`, `08:30_09:00` = `london_open`), 2 of 8
regimes. The section's buffered window is 06:45-09:15 UTC but the grid is 06:00-anchored:
06:45-07:00 sits in `pre_european` `06:30_07:00` and 09:00-09:15 in `europe_active`
`09:00_09:30`, both other sections' windows and so absent below. `direction`/`strength`
are TrendConfig magnitude labels, not forecasts; `efficiency` is |net|/range in 0..1.
"""
from __future__ import annotations

import sys
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))

import shared.market_features as mf  # noqa: E402
from shared.measurements import summary_stats  # noqa: E402

DB = mf.REPLAY_DB_PATH
OUT = HERE.parent / "reports" / "shared_market_features.md"

#: The four windows whose parent regime belongs to this section, in grid order.
OWNED_WINDOWS: tuple[tuple[str, str], ...] = (
    ("07:00", "07:30"),
    ("07:30", "08:00"),
    ("08:00", "08:30"),
    ("08:30", "09:00"),
)
REGIME_GROUPS: dict[str, tuple[str, ...]] = {
    "europe_open": ("07:00_07:30", "07:30_08:00"),
    "london_open": ("08:00_08:30", "08:30_09:00"),
}
STRENGTH_SHORT = {"FLAT": "FLAT", "LOW": "LOW", "MEDIUM": "MED", "STRONG": "STRONG",
                  "UNKNOWN": "?"}
DASH = "\u2014"


def _key(row: dict) -> str:
    return (row["window_start_utc"].strftime("%H:%M") + "_"
            + row["window_end_utc"].strftime("%H:%M"))


def _legend(start: str, end: str) -> str:
    return f"{start}-{end}"


def _fmt(value, digits: int = 2) -> str:
    """A number with thousands separators, or the dash placeholder when None."""
    if value is None:
        return DASH
    return f"{value:,.{digits}f}"


def _mean(rows: list[dict], field: str) -> float | None:
    """Group mean via `summary_stats`; None values drop out instead of becoming 0."""
    return summary_stats([r[field] for r in rows])["mean"]


def _direction_mix(rows: list[dict]) -> str:
    counts = {"UP": 0, "DOWN": 0, "FLAT": 0}
    for row in rows:
        if row["direction"] in counts:
            counts[row["direction"]] += 1
    parts = [f"{counts['UP']} up", f"{counts['DOWN']} down"]
    if counts["FLAT"]:
        parts.append(f"{counts['FLAT']} flat")
    return " / ".join(parts)


def _strength_mix(rows: list[dict]) -> str:
    counts: dict[str, int] = {}
    for row in rows:
        counts[row["strength"]] = counts.get(row["strength"], 0) + 1
    parts = [f"{counts[k]} {STRENGTH_SHORT[k]}" for k in STRENGTH_SHORT if counts.get(k)]
    return " \u00b7 ".join(parts) if parts else DASH


def _status_summary(rows: list[dict]) -> str:
    counts: dict[str, int] = {}
    for row in rows:
        counts[row["coverage_status"]] = counts.get(row["coverage_status"], 0) + 1
    if set(counts) == {"COMPLETE"}:
        return "all COMPLETE"
    return ", ".join(f"{v} {k}" for k, v in sorted(counts.items()))


def _regime_read(groups: dict[str, list[dict]]) -> str:
    """The single descriptive read the numbers support - no forecast, no hedge."""
    a, b = groups["europe_open"], groups["london_open"]
    a_range, b_range = _mean(a, "range_points"), _mean(b, "range_points")
    a_vol, b_vol = _mean(a, "volume_total"), _mean(b, "volume_total")
    if None in (a_range, b_range, a_vol, b_vol):
        return "No comparison available: one regime kept no values."
    travel = "london_open" if b_range > a_range else "europe_open"
    flow = "london_open" if b_vol > a_vol else "europe_open"
    hi_range, lo_range = max(a_range, b_range), min(a_range, b_range)
    hi_vol, lo_vol = max(a_vol, b_vol), min(a_vol, b_vol)
    if travel == flow:
        return (f"{flow} carries both more travel and more volume: range mean "
                f"{_fmt(hi_range)} vs {_fmt(lo_range)} pts, volume mean "
                f"{_fmt(hi_vol, 0)} vs {_fmt(lo_vol, 0)} contracts.")
    return (f"Travel and volume disagree: {travel} has the wider range "
            f"({_fmt(hi_range)} vs {_fmt(lo_range)} pts) while {flow} carries more "
            f"volume ({_fmt(hi_vol, 0)} vs {_fmt(lo_vol, 0)}).")


def render(rows: list[dict], sessions: list[str]) -> str:
    by_window: dict[str, list[dict]] = {f"{s}_{e}": [] for s, e in OWNED_WINDOWS}
    for row in rows:
        if _key(row) in by_window:
            by_window[_key(row)].append(row)

    groups = {name: [r for k in keys for r in by_window[k]]
              for name, keys in REGIME_GROUPS.items()}
    total = sum(len(v) for v in by_window.values())

    out: list[str] = []
    out.append("# market_features \u2014 07-09am")
    out.append("")
    out.append(
        f"{len(sessions)} usable sessions ({sessions[0]} -> {sessions[-1]}), "
        f"{len(OWNED_WINDOWS)} owned 30m windows, {total} window-rows, "
        f"{_status_summary(rows)}."
    )
    out.append("")

    # --- A -----------------------------------------------------------------
    out.append("## A \u00b7 The 4 owned 30m windows")
    out.append("")
    out.append(
        f"{len(sessions)} sessions x {len(OWNED_WINDOWS)} windows = {total} rows; each "
        f"cell is a mean over that window's own sessions ({_status_summary(rows)})."
    )
    out.append("")
    out.append("| window (UTC) | regime | n | net pts mean | range pts mean | "
               "path pts mean | efficiency mean | vol mean | direction mix | strength mix |")
    out.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for start, end in OWNED_WINDOWS:
        group = by_window[f"{start}_{end}"]
        regime = group[0]["parent_regime"] if group else DASH
        out.append(
            f"| {_legend(start, end)} | {regime} | {len(group)} | "
            f"{_fmt(_mean(group, 'net_points'))} | {_fmt(_mean(group, 'range_points'))} | "
            f"{_fmt(_mean(group, 'path_points'))} | "
            f"{_fmt(_mean(group, 'efficiency'), 3)} | "
            f"{_fmt(_mean(group, 'volume_total'), 0)} | "
            f"{_direction_mix(group) if group else DASH} | "
            f"{_strength_mix(group) if group else DASH} |"
        )
    out.append("")
    out.append(
        "> Per-day rows are not printed; `shared/market_features.build_features` "
        "recomputes them from `replaydata.duckdb` and `build_all` persists them to "
        "`global_processed.market_features` as `market_features_30m/1` with the "
        "`config_hash` recorded."
    )
    out.append("")

    # --- B -----------------------------------------------------------------
    out.append("## B \u00b7 Regime comparison \u2014 europe_open vs london_open")
    out.append("")
    out.append(_regime_read(groups))
    out.append("")
    out.append("| regime | windows | n | net pts mean | net pts median | range pts mean | "
               "path pts mean | efficiency mean | vol mean | up / down |")
    out.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for name in REGIME_GROUPS:
        group = groups[name]
        stats = summary_stats([r["net_points"] for r in group])
        ups = sum(1 for r in group if r["direction"] == "UP")
        downs = sum(1 for r in group if r["direction"] == "DOWN")
        out.append(
            f"| {name} | {', '.join(REGIME_GROUPS[name])} | {len(group)} | "
            f"{_fmt(stats['mean'])} | {_fmt(stats['median'])} | "
            f"{_fmt(_mean(group, 'range_points'))} | {_fmt(_mean(group, 'path_points'))} | "
            f"{_fmt(_mean(group, 'efficiency'), 3)} | "
            f"{_fmt(_mean(group, 'volume_total'), 0)} | {ups} / {downs} |"
        )
    out.append("")

    # --- C -----------------------------------------------------------------
    out.append("## C \u00b7 Coverage \u2014 expected vs observed bars")
    out.append("")
    slots = sum(len(g) * (g[0]["expected_bars"] if g else 0)
                for g in by_window.values())
    expected = sum(r["expected_bars"] for r in rows)
    observed = sum(r["bar_count"] for r in rows)
    missing = sum(r["missing_bars"] for r in rows)
    duplicate = sum(r["duplicate_bars"] for r in rows)
    complete = sum(1 for g in by_window.values()
                   if g and all(r["coverage_status"] == "COMPLETE" for r in g))
    out.append(
        f"{len(OWNED_WINDOWS)} windows x {len(sessions)} sessions = {slots:,} "
        f"bar-windows: {expected:,} expected bars, {observed:,} observed, "
        f"{missing:,} missing, {duplicate:,} duplicate, {complete}/{len(OWNED_WINDOWS)} "
        f"windows COMPLETE."
    )
    out.append("")
    out.append("| window | expected bar-windows | expected bars | observed bars | "
               "missing | duplicate | status |")
    out.append("| --- | --- | --- | --- | --- | --- | --- |")
    for start, end in OWNED_WINDOWS:
        group = by_window[f"{start}_{end}"]
        per = group[0]["expected_bars"] if group else None
        out.append(
            f"| {_legend(start, end)} | "
            f"{f'{len(group) * per:,}' if per else DASH} | "
            f"{sum(r['expected_bars'] for r in group):,} | "
            f"{sum(r['bar_count'] for r in group):,} | "
            f"{sum(r['missing_bars'] for r in group):,} | "
            f"{sum(r['duplicate_bars'] for r in group):,} | "
            f"{_status_summary(group) if group else DASH} |"
        )
    out.append("")
    out.append(
        "> These windows cover only the nominal 07:00-09:00 UTC span; 06:45-07:00 is "
        "`pre_european` 06:30_07:00 and 09:00-09:15 is `europe_active` 09:00_09:30."
    )
    out.append("")
    return "\n".join(out)


def main() -> int:
    conn = duckdb.connect(str(DB), read_only=True)
    try:
        rows = mf.build_features(
            conn, mf.INSTRUMENT, mf.DEFAULT_WINDOWS_30M, "30m",
            mf.FEATURE_VERSIONS["30m"],
        )
    finally:
        conn.close()

    owned = [r for r in rows if _key(r) in {f"{s}_{e}" for s, e in OWNED_WINDOWS}]
    sessions = sorted({r["session_date"].isoformat() for r in owned})

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(render(owned, sessions), encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
