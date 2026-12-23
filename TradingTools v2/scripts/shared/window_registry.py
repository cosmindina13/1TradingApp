"""The one place a session window is defined.

Phase 1a of `FINAL_PLAN_Phase0_Phase1` promised this module and it was never built:
windows existed as literals in six section scripts (`X0_MIN, X1_MIN = 600, 660` and
friends), a `window_min: [600, 660]` block in `charttools/sections/registry.json`, and
a `window_catalog` table in the DB. Three copies of the same six numbers.

This module does NOT restate them a fourth time. `registry.json` is the checked
artifact (`check_registry.py` already proves the six windows are contiguous and cover
07:00-14:30), so it is the source, and everything else derives from it:

    window_for("10-11am_open")   -> Window(start_min=600, end_min=660, ...)
    minutes(690)                 -> "11:30"
    catalog_rows()               -> rows for global_processed.duckdb.window_catalog
    view_sql()                   -> a DuckDB/Postgres view over those rows

Usage:
    python -m shared.window_registry --check     # registry agrees with reality
    python -m shared.window_registry --list
    python -m shared.window_registry --sql       # the catalog view
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent
REGISTRY = SCRIPTS / "charttools" / "sections" / "registry.json"
# v2 layout: the real charttools package sits at scripts/pipeline/charttools/
# (scripts/charttools/ is an empty .role placeholder) — fall back to it.
if not REGISTRY.exists():
    REGISTRY = SCRIPTS / "pipeline" / "charttools" / "sections" / "registry.json"

INSTRUMENT = "NQ"

#: The full NQ day the six windows must tile, from the plan's own contract.
DAY_START_MIN, DAY_END_MIN = 7 * 60, 14 * 60 + 30


@dataclass(frozen=True)
class Window:
    section_id: str          # "10-11am_open"
    start_min: int           # 600
    end_min: int             # 660
    bars_per_date: int | None
    chart_status: str | None
    #: minutes of context kept on EACH side of the nominal window. The chart
    #: shows the buffer; the registry's window_min stays nominal.
    buffer_min: int = 0

    @property
    def half_open(self) -> bool:
        """[start, end) is the repo convention — the end bar belongs to the next window."""
        return True

    @property
    def bar_count(self) -> int:
        return self.end_min - self.start_min

    @property
    def buffered_bar_count(self) -> int:
        """Bars actually rendered: the nominal window plus the buffer on BOTH sides.

        07-09am is the only section that declares one (buffer_min=15), so
        120 + 15 + 15 = 150 -- which is exactly what it renders.
        """
        return self.bar_count + 2 * self.buffer_min

    @property
    def label(self) -> str:
        return "%s-%s" % (minutes(self.start_min), minutes(self.end_min))

    @property
    def window_id(self) -> str:
        return self.section_id


def minutes(value: int) -> str:
    """Minute of day -> 'HH:MM'. Never rounds, never localises."""
    return "%02d:%02d" % (value // 60, value % 60)


def load() -> list[Window]:
    """Every window, read from the checked registry artifact (never hard-coded)."""
    if not REGISTRY.exists():
        raise FileNotFoundError(f"window registry source missing: {REGISTRY}")
    doc = json.loads(REGISTRY.read_text(encoding="utf-8"))
    out: list[Window] = []
    for section_id, spec in (doc.get("sections") or {}).items():
        span = spec.get("window_min") or []
        if len(span) != 2:
            raise ValueError(f"{section_id}: window_min must be [start, end], got {span!r}")
        out.append(Window(
            section_id=section_id,
            start_min=int(span[0]),
            end_min=int(span[1]),
            bars_per_date=spec.get("bars_per_date"),
            chart_status=(spec.get("chart") or {}).get("status"),
            buffer_min=int(spec.get("buffer_min") or 0),
        ))
    return sorted(out, key=lambda w: w.start_min)


def window_for(section_id: str) -> Window:
    for win in load():
        if win.section_id == section_id:
            return win
    raise KeyError(f"no window for {section_id!r}; known={[w.section_id for w in load()]}")


def window_at(minute: int) -> Window | None:
    """Which window contains this minute-of-day, half-open. None outside the day."""
    for win in load():
        if win.start_min <= minute < win.end_min:
            return win
    return None


def catalog_rows() -> list[dict]:
    """Rows shaped for `global_processed.duckdb.window_catalog` (store.py, PK window_id)."""
    return [{
        "window_id": w.window_id,
        "instrument": INSTRUMENT,
        "label": w.label,
        "start_hm": minutes(w.start_min),
        "end_hm": minutes(w.end_min),
        "start_min_utc": w.start_min,
        "end_min_utc": w.end_min,
        "half_open": w.half_open,
        "bar_count": w.bar_count,
        "description": "%s: %s expected bars, chart=%s"
                       % (w.section_id, w.bars_per_date, w.chart_status),
    } for w in load()]


def view_sql() -> str:
    """The promised 'one SQL view': the six windows as a queryable relation.

    It embeds the same numbers as VALUES rather than reading a file, because a view
    lives in the database and must not depend on a JSON on disk at query time.
    """
    values = ",\n    ".join(
        "('%s', %d, %d, %d, %s)" % (w.window_id, w.start_min, w.end_min,
                                    w.bar_count, "true" if w.half_open else "false")
        for w in load())
    return (
        "CREATE OR REPLACE VIEW window_registry AS\n"
        "SELECT * FROM (VALUES\n    %s\n) AS t(window_id, start_min_utc, end_min_utc, "
        "bar_count, half_open);" % values)


def check() -> int:
    windows = load()
    problems: list[str] = []
    if not windows:
        problems.append("no windows loaded")
    for prev, nxt in zip(windows, windows[1:]):
        if prev.end_min != nxt.start_min:
            problems.append("gap/overlap between %s and %s: %d -> %d"
                            % (prev.section_id, nxt.section_id,
                               prev.end_min, nxt.start_min))
    if windows:
        if windows[0].start_min != DAY_START_MIN:
            problems.append("day starts at %s, expected %s"
                            % (minutes(windows[0].start_min), minutes(DAY_START_MIN)))
        if windows[-1].end_min != DAY_END_MIN:
            problems.append("day ends at %s, expected %s"
                            % (minutes(windows[-1].end_min), minutes(DAY_END_MIN)))
    for win in windows:
        if win.bars_per_date is None:
            continue
        # bars_per_date is what the section RENDERS, so the buffer counts. An
        # earlier version compared it to the nominal window and called 07-09am
        # broken for declaring 150 over a 120-minute window -- the 150 was
        # right, the check was wrong.
        expected = win.buffered_bar_count
        if win.bars_per_date != expected:
            problems.append(
                "%s declares bars_per_date=%s but renders %d (%d nominal + %d buffer each side)"
                % (win.section_id, win.bars_per_date, expected,
                   win.bar_count, win.buffer_min))
    if problems:
        for problem in problems:
            print("FAIL " + problem)
        return 1
    print("WINDOW_REGISTRY OK — %d windows, %s-%s contiguous, %d minutes total"
          % (len(windows), minutes(windows[0].start_min),
             minutes(windows[-1].end_min),
             sum(w.bar_count for w in windows)))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true")
    g.add_argument("--list", action="store_true")
    g.add_argument("--sql", action="store_true")
    args = ap.parse_args(argv)
    if args.sql:
        print(view_sql())
        return 0
    if args.list:
        for w in load():
            print("%-14s %s  %3d min  bars=%-3s%s chart=%s"
                  % (w.window_id, w.label, w.bar_count, w.bars_per_date,
                     " (+%d each side)" % w.buffer_min if w.buffer_min else "",
                     w.chart_status))
        return 0
    return check()


if __name__ == "__main__":
    sys.exit(main())
