"""Render reports/shared_legs.md - two leg grammars over the same 09:45-11:15 UTC bars.

Modelled on `09-10am_open/renderers/render_shared_legs.py`. Two engines read the
SAME 90 buffered bars per session and they disagree by design.
`shared.structure.detect_legs` is PRIMARY: clock-free and threshold-driven, it splits
one continuous sequence wherever `end_opp_bars` opposite bars prove a reversal, and a
leg qualifies on `start_min_bars` / `start_ticks`. `shared.event_zigzag.detect_zigzag`
is SECONDARY: it confirms a pivot first (`confirm_bars` held, `wick_max_frac` close),
so a zigzag leg exists only once the turn is CONFIRMED and the grammar lags the
reversal it describes.

One page for both is a user decision (2026-11-19), not an accident: neither grammar is
more correct, they answer different questions, and picking one would hide the split.
Because both measure the same buffered window the leg counts are directly comparable.
Size bands are the shared `shared.measurements.leg_size_counts` definition - never a
local threshold.

BUCKET TILING. `LegConfig.buckets` is `(name, lo_min, hi_min)` in minutes of day, and
`structure.bucket_by_start` tests `lo <= m <= hi` first-match-wins, so the four zones
must tile 585..675 (09:45..11:15) with no gap and no overlap:

    pre      585-599   09:45-09:59
    event_1  600-624   10:00-10:24   <- this section's EVENT_1 window
    event_2  625-659   10:25-10:59   <- this section's EVENT_2 window
    post     660-675   11:00-11:15

585+..599, 600..624, 625..659, 660..675 are contiguous and disjoint in integer
minutes, and the interior boundary is the section's own EVENT_1/EVENT_2 split
(`findings/aggregate_phase.json` rules), not an invented one.

Renderer-only: writes `reports/shared_legs.md`, is NOT a `run_section.py` stage or
RENDERERS key, and is therefore not freshness-gated by `--check`.
"""
from __future__ import annotations

import sys
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))

import shared.event_zigzag as event_zigzag  # noqa: E402
import shared.population as population  # noqa: E402
import shared.structure as structure  # noqa: E402
from shared.measurements import (  # noqa: E402
    LARGE_MIN,
    LEG_SIZE_BANDS,
    MED_MIN,
    leg_size_counts,
    summary_stats,
)
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = Path(str(_paths.REPLAY_DB))
OUT = HERE.parent / "reports" / "shared_legs.md"

WINDOW_LO, WINDOW_HI = "09:45", "11:15"
LEG_CFG = structure.LegConfig(buckets=(
    ("pre", 585, 599),
    ("event_1", 600, 624),
    ("event_2", 625, 659),
    ("post", 660, 675),
))
DASH = "\u2014"

BAR_SQL = (
    "SELECT bucket, open, high, low, close, volume FROM bars_1min "
    "WHERE instrument = 'NQ' AND CAST(bucket AS DATE) = CAST(? AS DATE) "
    "AND CAST(bucket AS TIME) >= ? AND CAST(bucket AS TIME) < ? ORDER BY bucket"
)


def _num(value, digits: int = 2) -> str:
    """A number with thousands separators, or the dash placeholder when None."""
    if value is None:
        return DASH
    return f"{value:,.{digits}f}"


def _share(count: int, total: int) -> str:
    if not total:
        return DASH
    return f"{count / total * 100:.1f}%"


def _hm(minute: int) -> str:
    return f"{minute // 60:02d}:{minute % 60:02d}"


def _spread(stats: dict) -> str:
    """count / mean / median / min / max from `summary_stats`."""
    if not stats["count"]:
        return DASH
    return (f"count {stats['count']:,} / mean {_num(stats['mean'])} / "
            f"median {_num(stats['median'])} / min {_num(stats['min'])} / "
            f"max {_num(stats['max'])}")


def _pair(stats: dict) -> str:
    """mean / median only; None values were dropped, never zeroed."""
    if not stats["count"]:
        return DASH
    return f"mean {_num(stats['mean'])} / median {_num(stats['median'])}"


def _band_threshold(lo: float, hi: float) -> str:
    """Render one `LEG_SIZE_BANDS` edge pair as a half-open threshold."""
    if hi == float("inf"):
        return f">= {lo:g}"
    if lo == 0.0:
        return f"< {hi:g}"
    return f"{lo:g} - <{hi:g}"


def _status(statuses: list[str]) -> str:
    counts: dict[str, int] = {}
    for status in statuses:
        counts[status] = counts.get(status, 0) + 1
    if len(counts) == 1:
        return f"all {next(iter(counts))}"
    return ", ".join(f"{v} {k}" for k, v in sorted(counts.items()))


def render(sessions: list[str],
           legs_by_session: list[list[dict]],
           zz_by_session: list[dict]) -> str:
    all_legs = [leg for legs in legs_by_session for leg in legs]
    total = len(all_legs)
    n_sessions = len(sessions)
    ups = sum(1 for leg in all_legs if leg["direction"] == "UP")
    downs = total - ups
    per_session = summary_stats([len(legs) for legs in legs_by_session])
    net = summary_stats([leg["net_pts"] for leg in all_legs])
    rng = summary_stats([leg["range_pts"] for leg in all_legs])
    bands = leg_size_counts(all_legs)
    zones = structure.bucket_by_start(all_legs, LEG_CFG.buckets)

    zz_legs = sum(len(z["legs"]) for z in zz_by_session)
    zz_up = sum(z["summary"].get("up_legs", 0) for z in zz_by_session)
    zz_down = sum(z["summary"].get("down_legs", 0) for z in zz_by_session)
    zz_pivots = sum(z["summary"].get("pivot_count", 0) for z in zz_by_session)
    zz_status = _status([z["summary"].get("status", "?") for z in zz_by_session])
    st_status = "all OK" if legs_by_session and all(legs_by_session) else "NO_LEGS"

    out: list[str] = []
    out.append("# legs \u2014 10-11am")
    out.append("")
    out.append(
        f"{n_sessions} usable sessions, window {WINDOW_LO}-{WINDOW_HI} UTC (90 bars "
        f"each); two grammars on the same bars \u2014 `structure.detect_legs` (primary) "
        f"and `event_zigzag.detect_zigzag` (secondary)."
    )
    out.append("")

    # --- A -----------------------------------------------------------------
    out.append("## A \u00b7 Structure legs (primary)")
    out.append("")
    out.append(
        f"A leg qualifies when it moves one direction across more than "
        f"{LEG_CFG.start_min_bars} bars and more than {LEG_CFG.start_ticks:g} pts, and "
        f"ends on {LEG_CFG.end_opp_bars} consecutive opposite bars "
        f"(`LegConfig` defaults): {total:,} legs across {n_sessions} sessions, "
        f"{ups} up / {downs} down."
    )
    out.append("")
    out.append("| measure | value |")
    out.append("| --- | --- |")
    out.append(f"| legs | {total:,} |")
    out.append(f"| legs per session | {_spread(per_session)} |")
    out.append(f"| UP legs | {ups:,} |")
    out.append(f"| DOWN legs | {downs:,} |")
    out.append(f"| net pts per leg | {_pair(net)} |")
    out.append(f"| range pts per leg | {_pair(rng)} |")
    out.append("")

    # --- B -----------------------------------------------------------------
    out.append("## B \u00b7 Leg size bands")
    out.append("")
    out.append(
        f"Bands are `small` < {MED_MIN:g} pt, `medium` {MED_MIN:g}-<{LARGE_MIN:g} pt, "
        f"`large` >= {LARGE_MIN:g} pt, straight from "
        f"`shared.measurements.leg_size_counts` (medium is inclusive, large is "
        f"exclusive, so the bands are disjoint and small = legs - medium - large)."
    )
    out.append("")
    out.append("| band | threshold | legs | share | per session mean |")
    out.append("| --- | --- | --- | --- | --- |")
    for name, lo, hi in LEG_SIZE_BANDS:
        count = bands.get(name, 0)
        out.append(
            f"| {name} | {_band_threshold(lo, hi)} | {count:,} | "
            f"{_share(count, total)} | {_num(count / n_sessions if n_sessions else None)} |"
        )
    out.append(
        f"| total | {DASH} | {total:,} | {_share(total, total)} | "
        f"{_num(total / n_sessions if n_sessions else None)} |"
    )
    out.append("")

    # --- C -----------------------------------------------------------------
    out.append("## C \u00b7 Bucket by start")
    out.append("")
    out.append(
        "Where in the buffered window the legs BEGIN, 4 clock zones that tile "
        "09:45-11:15 with no gap and no overlap; the counts come "
        "from `structure.bucket_by_start` on the same `LegConfig` buckets."
    )
    out.append("")
    out.append("| zone | window | legs | share |")
    out.append("| --- | --- | --- | --- |")
    for name, lo, hi in LEG_CFG.buckets:
        count = zones.get(name, 0)
        out.append(f"| {name} | {_hm(lo)}-{_hm(hi)} | {count:,} | {_share(count, total)} |")
    other = zones.get("OTHER", 0)
    out.append(f"| OTHER | outside the 4 zones | {other:,} | {_share(other, total)} |")
    out.append(f"| total | {WINDOW_LO}-{WINDOW_HI} | {total:,} | {_share(total, total)} |")
    out.append("")

    # --- D -----------------------------------------------------------------
    out.append("## D \u00b7 Zigzag comparison (secondary, small)")
    out.append("")
    out.append(
        f"The zigzag grammar confirms pivots first, so it is coarser \u2014 {zz_legs} "
        f"legs vs {total}."
    )
    out.append("")
    out.append("| engine | legs | up | down | pivots | status |")
    out.append("| --- | --- | --- | --- | --- | --- |")
    out.append(f"| structure.detect_legs | {total:,} | {ups:,} | {downs:,} | "
               f"{DASH} | {st_status} |")
    out.append(f"| event_zigzag.detect_zigzag | {zz_legs:,} | {zz_up:,} | "
               f"{zz_down:,} | {zz_pivots:,} | {zz_status} |")
    out.append("")
    out.append(
        "> The two engines answer different questions: the structure leg is a sustained "
        "same-direction run ended by a real reversal, the zigzag leg is a pivot-to-pivot "
        "span that only exists once the turn is CONFIRMED; neither is more correct, and "
        "the report shows both rather than hiding the split."
    )
    out.append("")
    return "\n".join(out)


def main() -> int:
    conn = duckdb.connect(str(DB), read_only=True)
    try:
        sessions, _prov = population.usable_sessions(conn)
        legs_by_session: list[list[dict]] = []
        zz_by_session: list[dict] = []
        for session in sessions:
            bars = conn.execute(BAR_SQL, [session, WINDOW_LO, WINDOW_HI]).fetchall()
            legs_by_session.append(structure.detect_legs(bars, LEG_CFG))
            zz_by_session.append(
                event_zigzag.detect_zigzag(bars, event_zigzag.ZigzagConfig())
            )
    finally:
        conn.close()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(render(sessions, legs_by_session, zz_by_session), encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
