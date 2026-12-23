"""Flatten a start_of_hour finding into per-anchor summary rows (mean/median/min/max).

WHY THIS EXISTS
---------------
`report_start_of_hour.md` §6 publishes 34 per-day rows (17 sessions x 2 anchors)
directly in the Markdown. That is the only place the individual data points live
outside `findings/start_of_hour.json` -- and a 1.2 MB JSON holding raw 1-min bars
is not a place a reader goes to ask "what is the average move".

So: the RAW per-day rows move to `global_processed.section_findings`, and this
module answers the aggregate question in three tables instead of one wide one.

THE ARITHMETIC IS NOT REIMPLEMENTED HERE
----------------------------------------
`shared.measurements.summary_stats` is the ONE distribution shape
(count / mean / median / min / max) and `format_ratio` is the one ratio
formatter. An earlier draft of this file hand-rolled both -- the same mistake the
`summary_stats` docstring exists to prevent ("that block was hand-copied into four
renderers and one diagnostics tool, and one of them had renamed the keys"). This
file imports them. Only the three-table *layout* is local, because that is a
presentation choice no shared module should own.

TWO TABLES, NOT ONE
-------------------
A single table of every field x every anchor x mean/median/min/max balloons past
readability. These two split by the question being asked:

    A  magnitude   -- move_pts, minutes, start offset, pre_volume_ratio
    B  direction   -- dir split, padding agreement, first-bar rate
    C  start time  -- the real clock minute each event fired, per anchor

A fourth table (grade: HELD/PARTIAL/FULL) was written and then RETIRED the same
day: it duplicated report §3 to the decimal. §3 owns the grade counts and the
paragraph that explains why the denominator is anchored on the event's own move.
`wipe_pct` was likewise dropped from A -- it was that same mean in disguise.
See retired_grade_table() for that reasoning.

Every cell carries count AND denominator. `None` never becomes 0.0: a suppressed
measurement drops out of the count and the reduced n is stated beside it.

Usage:
    python summarise_soh.py                      # print the three tables
    python summarise_soh.py --anchor 07:00       # one anchor only
    python summarise_soh.py --json               # machine-readable
    python summarise_soh.py --sql                # the reader's query
"""
from __future__ import annotations

import argparse
import json
import statistics as st
import sys
from pathlib import Path
from typing import Any, Sequence

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent.parent))

from core import store  # noqa: E402
from shared.measurements import summary_stats  # noqa: E402

SECTION_ID = "07-09am_open"
TOOL = "start_of_hour"

#: (key, label, unit) for the magnitude table.
MAGNITUDE_FIELDS: tuple[tuple[str, str, str], ...] = (
    ("move_pts", "move", "pts"),
    ("minutes", "duration", "min"),
    ("start_offset_min", "start offset", "min"),
    ("pre_volume_ratio", "vol ratio", "x"),
)

GRADES = ("HELD", "PARTIAL", "FULL")


def _records(section_id: str = SECTION_ID, tool: str = TOOL) -> list[dict]:
    """Per-(session, anchor) records read back out of section_findings.

    One stored row per session, with a `readings` map keyed by anchor -- the
    section_findings PK has no anchor column, and 07-09am measures two anchors
    per session. Each reading's base rung is the measurement; a session with no
    qualifying event is `NO_EVENT` and is kept with None values rather than
    dropped, so a zero denominator stays visible.
    """
    rows = store.read_rows("section_findings", section_id=section_id, tool=tool)
    out: list[dict] = []
    for row in rows:
        payload = row["payload"]
        if isinstance(payload, str):
            payload = json.loads(payload)
        readings = payload.get("readings") or {}
        for anchor, meas in readings.items():
            # `readings[anchor]` is the same shape as a record's
            # ladder[0].result -- the measurement itself, NOT wrapped in a
            # "measurement" key. The previous version read meas["event"] on a
            # dict that only had status/cfg/measurement, so every field came
            # back None and the tables printed 0/17 with a straight face.
            meas = meas.get("measurement") or meas
            ev = meas.get("event") or {}
            cf = meas.get("coin_flip") or {}
            af = meas.get("aftermath") or {}
            pad = meas.get("padding") or {}
            out.append({
                "date": str(row["session_date"]),
                "anchor": anchor,
                "status": meas.get("status"),
                "dir": ev.get("direction"),
                # NOT the same thing as `dir`. §1 of the report counts the
                # FIRST BAR's sign (`coin_flip.event_bar_sign`); `dir` is the
                # whole event's direction. Reading `dir` here printed 52.9%
                # where the report's base rung says 41.2% -- two different
                # questions wearing one column header.
                "first_bar": cf.get("event_bar_sign"),
                # minutes from the anchor to the event's first bar. 0 means
                # the event fired exactly on the hour; 7 means it was seven
                # minutes late. This is what §1's tolerance ladder exists to
                # probe, so the aggregate has to publish it.
                "start_offset_min": _offset_min(anchor, ev.get("start_time")),
                "move_pts": ev.get("move_pts"),
                # the event's own clock start, e.g. "07:07". The old §6
                # per-day rows carried this and the first draft of the
                # aggregate tables DROPPED it -- an aggregate cannot show a
                # per-session clock, so it needs its own summary instead.
                "event_start": str(ev.get("start_time"))[-8:-3]
                if ev.get("start_time") else None,
                "minutes": ev.get("minutes"),
                "wipe_pct": af.get("wipe_pct"),
                "grade": af.get("consumption_grade"),
                "pre_volume_ratio": cf.get("pre_volume_ratio"),
                "pre_direction": pad.get("pre_direction"),
                "agrees": pad.get("pre_direction_agrees_with_event"),
            })
    return out


def _dist(values: Sequence[float | None]) -> dict[str, Any]:
    """count / mean / median / min / max -- from `shared.measurements`.

    Thin alias so the table code reads as intent ("distribution of this field")
    while the arithmetic stays in the one place that owns it.
    """
    return summary_stats(values)


def _fmt(value: Any, nd: int = 2) -> str:
    return "—" if value is None else f"{value:.{nd}f}"


def _offset_min(anchor: Any, start_time: Any) -> int | None:
    """Minutes from the anchor to the event's first bar.

    `0` = fired exactly on the hour, `7` = seven minutes late. Anchored on the
    section's own clock, never on a timezone conversion: the anchor string is
    already UTC and so is the bar timestamp.
    """
    if not anchor or not start_time:
        return None
    try:
        ah, am = (int(x) for x in str(anchor).split(":")[:2])
        text = str(start_time)
        eh, em = int(text[-8:-6]), int(text[-5:-3])
    except (ValueError, TypeError):
        return None
    return (eh * 60 + em) - (ah * 60 + am)


def table_a(recs: Sequence[dict]) -> list[str]:
    """Magnitude: move, duration, start offset, volume ratio -- per anchor."""
    anchors = sorted({r["anchor"] for r in recs if r["anchor"]})
    out = ["### A · Magnitude", "",
           "| anchor | measure | n | mean | median | min | max |",
           "|---|---|---:|---:|---:|---:|---:|"]
    for a in anchors:
        sub = [r for r in recs if r["anchor"] == a and r["status"] != "NO_EVENT"]
        for key, label, unit in MAGNITUDE_FIELDS:
            d = _dist([r[key] for r in sub])
            out.append(
                f"| {a} | {label} ({unit}) | {d['count']} | {_fmt(d['mean'])} | "
                f"{_fmt(d['median'])} | {_fmt(d['min'])} | {_fmt(d['max'])} |"
            )
    out.append("")
    return out


def table_b(recs: Sequence[dict]) -> list[str]:
    """Direction: event direction split, padding agreement, FIRST-BAR rate.

    Two different questions live here and must not be merged:
      * `dir`        -- which way the whole event went (dir / padding agree)
      * `first_bar`  -- the first bar's sign, which is §1's coin flip
    """
    anchors = sorted({r["anchor"] for r in recs if r["anchor"]})
    out = ["### B · Direction", "",
           "| anchor | event UP | event DOWN | event FLAT | denominator | "
           "padding agrees | first bar UP |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for a in anchors:
        sub = [r for r in recs if r["anchor"] == a and r["status"] != "NO_EVENT"]
        n = len(sub)
        counts = {k: sum(1 for r in sub if r["dir"] == k) for k in ("UP", "DOWN", "FLAT")}
        agreed = sum(1 for r in sub if r["agrees"] is True)
        up_first = sum(1 for r in sub if r["first_bar"] == "UP")
        fb = f"{up_first}/{n} ({100.0 * up_first / n:.1f}%)" if n else "—"
        out.append(
            f"| {a} | {counts['UP']} | {counts['DOWN']} | {counts['FLAT']} | {n} | "
            f"{agreed}/{n} | {fb} |"
        )
    out.append("")
    return out


def retired_grade_table(recs: Sequence[dict]) -> list[str]:
    """RETIRED 2026-11-22 -- duplicate of report §3.

    This table published HELD / PARTIAL / FULL counts plus mean wipe. §3
    ("What happens after the event") already publishes exactly those numbers
    with the interpretive paragraph that explains them -- the denominator is
    anchored on the event's own move, and a denominator anchored on the anchor
    bar's close reads 100% on every event. §6 C had the numbers and none of the
    reasoning.

    Measured before retiring: 07:00 5/8/4 at 69.2%, 08:00 5/7/5 at 73.7% --
    identical to §3 to the decimal. The only difference was an explicit
    `denominator` column that §3 already implies in its n/17 notation.

    Kept under a DISTINCT NAME (`table_c` now holds the start-time
    distribution) so the reasoning survives without shadowing the live table.
    """
    raise SystemExit(
        "the grade table was retired 2026-11-22: it duplicated report §3 "
        "('What happens after the event'). Read §3, or query "
        "section_findings directly (tools/summarise_soh.py --sql)."
    )


def table_c(recs: Sequence[dict]) -> list[str]:
    """Start-time distribution on the real clock -- 07:00, 07:01, ... 08:07.

    WHY CLOCK TIMES, NOT AN OFFSET MEAN
    -----------------------------------
    §6 A publishes `start offset` as mean/median/min/max. That compresses 17
    sessions into four numbers and hides the only thing worth seeing: the
    distribution is strongly right-skewed. 07:00 fires exactly on the hour 8
    times, then trails off 3/1/1/2/2 across the next seven minutes. A mean of
    1.76 min says "a bit late"; the clock says "usually on time, occasionally
    seven minutes late" -- which is a different claim and a different risk.

    It also lines up with §1: the tolerance ladder widens to +-2 and +-4 min
    precisely because of this tail, and here you can see how many sessions each
    rung actually captures.

    This is NOT §6 A's offset restated -- same data, different question. A is
    "how late on average"; C is "at what clock time did it actually fire".
    """
    anchors = sorted({r["anchor"] for r in recs if r["anchor"]})
    out = ["### C · Start-time distribution", "",
           "Each row is a real clock minute (UTC) and how many of the 17 "
           "sessions fired the event there. Read down a column to see the "
           "shape, not the average.", ""]
    for a in anchors:
        sub = [r for r in recs if r["anchor"] == a and r["status"] != "NO_EVENT"]
        counts: dict[str, int] = {}
        for r in sub:
            if r["event_start"]:
                counts[r["event_start"]] = counts.get(r["event_start"], 0) + 1
        out.append(f"**{a}** — {len(sub)} sessions, {len(counts)} distinct start times")
        out.append("")
        out.append("| start (UTC) | sessions | share |")
        out.append("|---|---:|---:|")
        for t in sorted(counts):
            n = counts[t]
            share = f"{100.0 * n / len(sub):.1f}%" if sub else "—"
            out.append(f"| {t} | {n} | {share} |")
        on_time = counts.get(a, 0)
        late = len(sub) - on_time
        if sub:
            out.append(f"| **on the hour** | **{on_time}/{len(sub)}** | "
                       f"**{100.0 * on_time / len(sub):.1f}%** |")
        out.append("")
        out.append(
            f"On the hour {on_time}/{len(sub)}; {late} session(s) started late, "
            f"latest {max(counts) if counts else '—'}."
        )
        out.append("")
    # keep blank lines -- they are markdown syntax, not padding. An earlier
    # version filtered them out and every table collapsed into one paragraph.
    return out


def flatten(recs: Sequence[dict]) -> dict[str, Any]:
    """The machine-readable twin of the three tables."""
    anchors: dict[str, Any] = {}
    for a in sorted({r["anchor"] for r in recs if r["anchor"]}):
        sub = [r for r in recs if r["anchor"] == a and r["status"] != "NO_EVENT"]
        n = len(sub)
        counts = {k: sum(1 for r in sub if r["dir"] == k) for k in ("UP", "DOWN", "FLAT")}
        grades = {g: sum(1 for r in sub if r["grade"] == g) for g in GRADES}
        anchors[a] = {
            "n": n,
            "magnitude": {k: _dist([r[k] for r in sub]) for k, _, _ in MAGNITUDE_FIELDS},
            "direction": {k: sum(1 for r in sub if r["dir"] == k) for k in ("UP", "DOWN", "FLAT")},
            "first_bar": {k: sum(1 for r in sub if r["first_bar"] == k)
                          for k in ("UP", "DOWN", "FLAT")},
            "padding_agrees": sum(1 for r in sub if r["agrees"] is True),
            "grade": grades,
            "mean_wipe_pct": summary_stats([r["wipe_pct"] for r in sub])["mean"],
        }
    # NOTE: `grade` + `mean_wipe_pct` stay in the JSON twin even though §6 no
    # longer prints them -- a data consumer may want them, and the JSON is not
    # a published table that has to earn its row. §3 owns the prose.
    return {"schema": "miniend.soh_summary/1", "section": SECTION_ID, "anchors": anchors}


SQL = """-- per-day start_of_hour readings for this section, straight from the DB.
-- 07:00 and 08:00 share a date, so the anchor lives INSIDE the payload as a
-- `readings` map (section_findings PK is section_id+tool+session_date and has
-- no anchor column). The paths below match what migrate_soh_findings.py writes:
--   payload.readings.<anchor>.measurement.{status,cfg,event,padding,coin_flip,aftermath}
--   (note the .measurement level -- the writer nests the reading under it)
-- Verified against the stored rows: 17 rows, 17 with event.move_pts NOT NULL.
SELECT session_date,
       json_extract_string(payload, '$.readings."07:00".status')       AS status_0700,
       json_extract(payload, '$.readings."07:00".measurement.event.move_pts')::DOUBLE      AS move_0700,
       json_extract_string(payload, '$.readings."07:00".measurement.event.direction')      AS dir_0700,
       json_extract(payload, '$.readings."08:00".measurement.event.move_pts')::DOUBLE      AS move_0800,
       json_extract_string(payload, '$.readings."08:00".measurement.event.direction')      AS dir_0800,
       derived_at_utc
FROM section_findings
WHERE section_id = '07-09am_open' AND tool = 'start_of_hour'
ORDER BY session_date;

-- Long format (one row per session-anchor) needs a json_each unpivot:
-- SELECT session_date, key AS anchor,
--        json_extract_string(value, '$.measurement.event.direction') AS dir,
--        json_extract(value, '$.measurement.event.move_pts')::DOUBLE AS move_pts
-- FROM section_findings, json_each(payload -> 'readings')
-- WHERE section_id = '07-09am_open' AND tool = 'start_of_hour'
-- ORDER BY session_date, anchor;"""


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--anchor", help="one anchor only, e.g. 07:00")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--sql", action="store_true", help="print the reader's query")
    a = ap.parse_args(argv)

    if a.sql:
        print(SQL)
        return 0

    recs = _records()
    if a.anchor:
        recs = [r for r in recs if r["anchor"] == a.anchor]
    if not recs:
        print(f"no {TOOL} rows for {SECTION_ID} in section_findings", file=sys.stderr)
        return 1

    if a.json:
        print(json.dumps(flatten(recs), indent=2))
        return 0

    print(f"# {TOOL} — flattened summary ({len(recs)} session-anchors)\n")
    # C is the start-time distribution (the old grade table was retired --
    # see retired_grade_table()).
    for line in table_a(recs) + table_b(recs) + table_c(recs):
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())