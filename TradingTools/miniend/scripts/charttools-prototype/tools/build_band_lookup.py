#!/usr/bin/env python
"""build_band_lookup.py -- join the three 07-09am reports into one 6-minute-bin lookup.

WHY THIS FILE EXISTS
--------------------
The spike chart draws vertical bands (windows) over the 07-09am panes. A band
knows only its own name and clock extent, so hovering it could say nothing about
what actually tends to happen at that minute of the session. The three 07-09am
reports already measure that -- but as three separate markdown tables with three
different row grids. This script joins them ONCE, offline, into a single small
JSON keyed by the 06:45 6-minute grid, so the renderer only has to do a map
lookup at hover time (`charttools/state/band_lookup.json`). It is a data build,
not a UI step: it touches no report, no chart and no database.

FIELD SOURCES (one number, one home -- never recomputed here)
-------------------------------------------------------------
  shapes  / pct      07-09am_open/reports/shared_smc_events.md  section E1 (ANY),
                     E2 (BOX), E3 (V). Header row = the 25 bin labels.
  median_pts         07-09am_open/reports/07-09am_spike_measurements.md sections
                     "## 1.", "## 2.", "## 3.", column `mean pts` (the report's
                     median-of-move-size column). Section priority 1 > 2 > 3.
  up_pct             07-09am_open/reports/report_start_of_hour.md section "7b -
                     Direction" (`event UP` / `denominator`); section 1
                     `first bar UP` is the fallback and the printed cross-check.
  length_min         the band's own `end - start`, for the non-`tool` band that
                     shares the most minutes with the bin [bin_start, +6); a tie
                     goes to the SHORTER band. The value is that band's full
                     length, never the overlap -- the overlap only selects the
                     band, because the chart labels the band's whole extent and
                     a band straddling a bin still describes that bin. Band list
                     transcribed below from
                     07-09am_open/chart/build_0700_payload.py NAMED_WINDOWS with
                     the `artifact` (round-hour) rows dropped -- the same rows
                     clock_bands() drops, per plan section 3.

THE THREE MAPPING RULES (the non-obvious part)
----------------------------------------------
1. `pct` is n/17*100 rounded to 1 dp, while `shapes` keeps the report's literal
   "n/17" string. A dash cell in the E tables is a MEASURED ZERO (the report says
   so explicitly: "it is a zero, not missing data"), so it becomes "0/17" / 0.0
   -- not null.
2. A spike row `HH:MM-HH:MM` is laid onto the 06:45 grid by MAXIMUM MINUTE
   OVERLAP with the 6-minute bin [bin_start, bin_start+6); a tie goes to the
   EARLIER bin. Spike rows are offset 3 minutes from the grid, so most rows tie
   and land on the bin that starts 3 minutes before them (row 07:00-07:06 ->
   bin 06:57). That is the rule, not a bug: it is the only mapping under which
   every row lands somewhere. First section with a row for the bin wins.
3. `up_pct` belongs to the anchor HOUR that owns the bin: 07:00-07:59 -> 07:00,
   08:00-08:59 -> 08:00, 09:00+ -> 09:00. Bins before 07:00 are owned by no
   anchor and are null. Section 7b is used when it has a row; section 1
   `first bar UP` is only the fallback, and both are printed side by side so the
   difference (event direction vs the session's first bar) stays visible.

GRID NOTE: the only keys are 06:45 + 6*k, k=0..24. A bin label that is not on
that grid (e.g. "07:24", which the plan's sample block uses) is illustrative
shape only -- no E table has a 07:24 column, so it is not a key here.

NULL != ZERO
------------
Every field is either a measured value or an explicit `null`. A null means "this
report has no measurement for this bin" (or "no non-tool band overlaps it"), which
is a different claim from "the measurement was 0". Nothing here ever writes 0 to
stand in for missing data, and the JSON carries no metadata keys -- exactly 25
top-level keys, one per bin on the grid.

stdlib only, so it runs under both `python` (3.14) and the project venv.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent              # .../scripts/charttools/tools
SCRIPTS = HERE.parents[1]                           # .../scripts
REPORTS = SCRIPTS / "07-09am_open" / "reports"
DEFAULT_OUT = HERE.parent / "state" / "band_lookup.json"

SMC_REPORT = REPORTS / "shared_smc_events.md"
SPIKE_REPORT = REPORTS / "07-09am_spike_measurements.md"
HOUR_REPORT = REPORTS / "report_start_of_hour.md"

GRID_START_MIN = 6 * 60 + 45                        # 06:45
BIN_MIN = 6
N_BINS = 25
DENOM = 17                                          # sessions in the population

#: NAMED_WINDOWS transcribed from 07-09am_open/chart/build_0700_payload.py with
#: the `artifact` rows dropped (clock_bands() drops them too -- plan section 3).
#: (start, end, kind); `tool` windows are window definitions, not events, so they
#: are never allowed to supply length_min.
BANDS = [
    ("06:55", "07:15", "tool"),
    ("06:45", "07:50", "tool"),
    ("07:24", "07:30", "both"),
    ("07:29", "07:31", "signal"),
    ("07:55", "08:01", "both"),
    ("07:58", "07:59", "signal"),
    ("08:20", "08:26", "both"),
    ("08:32", "08:37", "both"),
    ("08:56", "08:59", "decay"),
]

HOUR_ANCHORS = ("07:00", "08:00", "09:00")


# --------------------------------------------------------------------------- #
# small helpers
# --------------------------------------------------------------------------- #
def hm_to_min(hm: str) -> int:
    h, m = hm.split(":")
    return int(h) * 60 + int(m)


def min_to_hm(minute: int) -> str:
    return "%02d:%02d" % (minute // 60, minute % 60)


def grid() -> list:
    return [GRID_START_MIN + BIN_MIN * k for k in range(N_BINS)]


def cells(line: str) -> list:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def table_blocks(text: str) -> list:
    """Split a markdown fragment into contiguous pipe-table blocks of cell rows."""
    blocks, current = [], []
    for line in text.splitlines():
        if line.lstrip().startswith("|"):
            current.append(cells(line))
        elif current:
            blocks.append(current)
            current = []
    if current:
        blocks.append(current)
    return blocks


def is_separator(row: list) -> bool:
    return bool(row) and set(row[0]) <= set("-: ")


def section_after(lines: list, predicate, stop=None) -> str:
    """Text from the first line matching predicate up to the next heading.

    `stop(line)` overrides the default "any ##/### heading ends the section",
    needed where a report nests a duplicate heading inside the section.
    """
    if stop is None:
        stop = lambda l: l.startswith("## ") or l.startswith("### ")
    for i, line in enumerate(lines):
        if predicate(line):
            out = []
            for nxt in lines[i + 1:]:
                if stop(nxt):
                    break
                out.append(nxt)
            return "\n".join(out)
    raise SystemExit("section not found: %r" % (predicate,))


def column(row: list, name: str) -> int:
    for i, cell in enumerate(row):
        if cell.replace("*", "").strip().lower() == name.lower():
            return i
    raise SystemExit("column %r not in %r" % (name, row))


# --------------------------------------------------------------------------- #
# report readers
# --------------------------------------------------------------------------- #
def read_shapes() -> dict:
    """section E1/E2/E3 -> {label: {bin: cell}} (literal strings, dash kept)."""
    lines = SMC_REPORT.read_text(encoding="utf-8").splitlines()
    body = section_after(lines, lambda l: l.startswith("## E "))
    found, header = {}, None
    for block in table_blocks(body):
        head = block[0]
        rows = block
        if head and head[0].lower() == "structure":
            header = head[1:]
            rows = block[1:]                    # data rows live in the SAME block
        for row in rows:
            if is_separator(row) or not row:
                continue
            label = row[0]
            if label not in ("ANY", "BOX", "V"):
                continue
            if header is None:
                raise SystemExit("E table row before its header: %r" % (row,))
            if len(row) - 1 != len(header):
                raise SystemExit("E table %s has %d cells, header %d"
                                 % (label, len(row) - 1, len(header)))
            found[label] = dict(zip(header, row[1:]))
    missing = {"ANY", "BOX", "V"} - set(found)
    if missing:
        raise SystemExit("E tables missing rows: %s" % sorted(missing))
    expected = [min_to_hm(m) for m in grid()]
    for label, mapping in found.items():
        if list(mapping) != expected:
            raise SystemExit("E%s header is not the 06:45 grid: %s"
                             % (label, list(mapping)))
    return found


def read_spike_rows() -> list:
    """sections 1/2/3 -> [(section, start_min, end_min, mean_pts)], section order kept."""
    lines = SPIKE_REPORT.read_text(encoding="utf-8").splitlines()
    rows = []
    for num in ("1", "2", "3"):
        body = section_after(lines, lambda l, n=num: l.startswith("## %s." % n))
        for block in table_blocks(body):
            head = block[0]
            if not head or head[0].lower() != "utc range":
                continue
            col = column(head, "mean pts")
            for row in block[1:]:
                if is_separator(row) or len(row) <= col:
                    continue
                m = re.match(r"^(\d{2}:\d{2})\s*[-\u2013\u2014]\s*(\d{2}:\d{2})$",
                             row[0])
                if not m:
                    continue
                try:
                    pts = float(row[col])
                except ValueError:
                    continue
                rows.append((int(num), hm_to_min(m.group(1)),
                             hm_to_min(m.group(2)), pts))
    if not rows:
        raise SystemExit("no spike rows parsed from %s" % SPIKE_REPORT)
    return rows


def read_hour_tables() -> tuple:
    """(section 1 first-bar UP, section 7b event UP/denominator) -> {anchor: ...}."""
    lines = HOUR_REPORT.read_text(encoding="utf-8").splitlines()
    first_bar, event_up = {}, {}

    body = section_after(lines, lambda l: l.startswith("## 1. Coverage"))
    for block in table_blocks(body):
        head = block[0]
        if not head or head[0].lower() != "anchor":
            continue
        col = column(head, "first bar UP")
        for row in block[1:]:
            if is_separator(row) or len(row) <= col:
                continue
            anchor = row[0].replace("*", "").strip()
            m = re.match(r"^(\d+)\s*/\s*(\d+)\s*(?:\(([\d.]+)%\))?", row[col])
            if not m:
                continue
            n, d = int(m.group(1)), int(m.group(2))
            pct = float(m.group(3)) if m.group(3) else round(n / d * 100, 1)
            first_bar[anchor] = (n, d, pct)

    body = section_after(
        lines,
        lambda l: re.match(r"^###\s*7b\b", l) is not None,
        # the report repeats the heading as "### B - Direction" right above the
        # table, so only the next real subsection ("7c") ends this one
        stop=lambda l: l.startswith("## ") or re.match(r"^###\s*7c\b", l) is not None,
    )
    for block in table_blocks(body):
        head = block[0]
        if not head or head[0].lower() != "anchor":
            continue
        up_col = column(head, "event UP")
        den_col = column(head, "denominator")
        for row in block[1:]:
            if is_separator(row) or len(row) <= max(up_col, den_col):
                continue
            anchor = row[0].replace("*", "").strip()
            try:
                event_up[anchor] = (int(row[up_col]), int(row[den_col]))
            except ValueError:
                continue

    if not first_bar or not event_up:
        raise SystemExit("start-of-hour tables not parsed (%d/%d)"
                         % (len(first_bar), len(event_up)))
    return first_bar, event_up


# --------------------------------------------------------------------------- #
# joins
# --------------------------------------------------------------------------- #
def shape_values(cell: str) -> tuple:
    """'10/17' -> ('10/17', 58.8); a dash is a measured zero -> ('0/17', 0.0)."""
    cell = cell.replace("*", "").strip()
    m = re.match(r"^(\d+)\s*/\s*(\d+)$", cell)
    if m:
        n, d = int(m.group(1)), int(m.group(2))
        return "%d/%d" % (n, d), round(n / d * 100, 1)
    if cell in ("-", "\u2013", "\u2014", ""):
        return "0/%d" % DENOM, 0.0
    raise SystemExit("unreadable shape cell: %r" % cell)


def map_median(spike_rows: list) -> dict:
    """{bin_start: pts} by max minute overlap with the 6-min bin, tie -> earlier bin."""
    by_section = {}
    for section, start, end, pts in spike_rows:
        best_bin, best_overlap = None, 0
        for bstart in grid():
            overlap = min(end, bstart + BIN_MIN) - max(start, bstart)
            if overlap > best_overlap:              # strict '>' keeps the earlier bin on ties
                best_bin, best_overlap = bstart, overlap
        if best_bin is None:
            continue
        by_section.setdefault(section, {})
        by_section[section].setdefault(best_bin, pts)   # first row wins inside a section
    out = {}
    for bstart in grid():                            # section priority 1 > 2 > 3
        for section in (1, 2, 3):
            if bstart in by_section.get(section, {}):
                out[bstart] = by_section[section][bstart]
                break
    return out


def map_length() -> dict:
    """{bin_start: end-start} of the band with the LARGEST overlap with the bin.

    Candidacy is by minute OVERLAP with [bin_start, bin_start+6), not by
    containing the bin start: a band that straddles the bin still describes it
    while it is open. Winner = largest overlap; a tie goes to the SHORTER band
    (the tighter definition), so a narrow `signal` band is never displaced by the
    wider `both` band it sits inside. The value written is the winner's own
    `end - start`, not the overlap -- the overlap only selects.
    """
    out = {}
    for bstart in grid():
        best_overlap, best_length = 0, None
        for start, end, kind in BANDS:
            if kind == "tool":
                continue                             # window definitions, not events
            s, e = hm_to_min(start), hm_to_min(end)
            overlap = min(e, bstart + BIN_MIN) - max(s, bstart)
            if overlap <= 0:
                continue                             # no shared minute -> not a candidate
            length = e - s
            if overlap > best_overlap or (overlap == best_overlap
                                          and length < best_length):
                best_overlap, best_length = overlap, length
        out[bstart] = best_length                    # None, never 0, when nothing overlaps
    return out


def owner_anchor(bstart: int):
    """The anchor hour that owns a bin, or None before 07:00."""
    if bstart < hm_to_min("07:00"):
        return None
    if bstart < hm_to_min("08:00"):
        return "07:00"
    if bstart < hm_to_min("09:00"):
        return "08:00"
    return "09:00"


def build() -> tuple:
    shapes = read_shapes()
    spike_rows = read_spike_rows()
    first_bar, event_up = read_hour_tables()

    medians = map_median(spike_rows)
    lengths = map_length()

    lookup, crosscheck = {}, []
    for bstart in grid():
        key = min_to_hm(bstart)
        shape_out, pct_out = {}, {}
        for label in ("ANY", "BOX", "V"):
            shape_out[label], pct_out[label] = shape_values(shapes[label][key])

        anchor = owner_anchor(bstart)
        if anchor is None:
            up_pct = None
        elif anchor in event_up:
            n, d = event_up[anchor]
            up_pct = round(n / d * 100, 1)
        elif anchor in first_bar:                    # fallback only
            up_pct = first_bar[anchor][2]
        else:
            up_pct = None

        lookup[key] = {
            "shapes": shape_out,
            "pct": pct_out,
            "median_pts": medians.get(bstart),
            "up_pct": up_pct,
            "length_min": lengths.get(bstart),
        }

    for anchor in HOUR_ANCHORS:
        n, d = event_up.get(anchor, (None, None))
        ev = round(n / d * 100, 1) if n is not None else None
        fn, fd, fp = first_bar.get(anchor, (None, None, None))
        crosscheck.append((anchor, n, d, ev, fn, fd, fp))
    return lookup, crosscheck


# --------------------------------------------------------------------------- #
# output
# --------------------------------------------------------------------------- #
def summarise(lookup: dict, crosscheck: list) -> None:
    print("band_lookup: %d bins on the 06:45 grid (06:45 + 6*k, k=0..24)" % len(lookup))
    print()
    print("%-5s  %-7s %-7s %-7s  %-10s  %-6s  %-6s" %
          ("bin", "ANY", "BOX", "V", "median_pts", "len", "up%"))
    print("%-5s  %-7s %-7s %-7s  %-10s  %-6s  %-6s" %
          ("-" * 5, "-" * 7, "-" * 7, "-" * 7, "-" * 10, "-" * 6, "-" * 6))
    for key, row in lookup.items():
        med = "null" if row["median_pts"] is None else "%g" % row["median_pts"]
        ln = "null" if row["length_min"] is None else str(row["length_min"])
        up = "null" if row["up_pct"] is None else "%.1f" % row["up_pct"]
        print("%-5s  %-7s %-7s %-7s  %-10s  %-6s  %-6s"
              % (key, row["shapes"]["ANY"], row["shapes"]["BOX"], row["shapes"]["V"],
                 med, ln, up))
    print()
    print("cross-check -- section 7b event UP vs section 1 first bar UP (same 17 sessions):")
    for anchor, n, d, ev, fn, fd, fp in crosscheck:
        diff = "" if (ev is None or fp is None) else "  diff %+.1f pp" % (ev - fp)
        print("  %s  event UP %s/%s = %s%%   first bar UP %s/%s = %s%%%s"
              % (anchor, n, d, "null" if ev is None else "%.1f" % ev,
                 fn, fd, "null" if fp is None else "%.1f" % fp, diff))


def main() -> int:
    global GRID_START_MIN, N_BINS, REPORTS, SMC_REPORT, SPIKE_REPORT, HOUR_REPORT
    ap = argparse.ArgumentParser(
        description="Join the 07-09am reports into charttools/state/band_lookup.json")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="output JSON path")
    ap.add_argument("--quiet", action="store_true", help="write the file, print nothing")
    ap.add_argument("--grid-start", type=int, default=GRID_START_MIN, dest="grid_start", help="first bin minute (default 06:45)")
    ap.add_argument("--bins", type=int, default=N_BINS, dest="bins", help="number of 6-minute bins (default 25)")
    ap.add_argument("--reports", default=str(REPORTS), help="reports directory (default 07-09am_open/reports)")
    ap.add_argument("--spike-report", default=SPIKE_REPORT.name, dest="spike_report", help="spike measurements filename inside --reports")
    args = ap.parse_args()

    GRID_START_MIN = args.grid_start
    N_BINS = args.bins
    REPORTS = Path(args.reports)
    SMC_REPORT = REPORTS / "shared_smc_events.md"
    SPIKE_REPORT = REPORTS / args.spike_report
    HOUR_REPORT = REPORTS / "report_start_of_hour.md"

    lookup, crosscheck = build()

    # Option B (2026-11-26): band_lookup only knows a length where a BAND starts
    # (10 of 25 bins). The leg events carry avg/max length for all 13 hotspots,
    # so backfill the gaps -- otherwise the tooltip shows "length" at some
    # minutes and not at others for no reason the reader can see.
    legs_path = Path(__file__).resolve().parent.parent / "state" / "leg_events.json"
    if legs_path.exists():
        legs = json.loads(legs_path.read_text(encoding="utf-8")).get("events", [])
        by_min = {int(e["minute"]): e for e in legs}
        filled = 0
        for key, row in lookup.items():
            if row.get("length_min") is not None:
                continue
            ev = by_min.get(int(key.split(":")[0]) * 60 + int(key.split(":")[1]))
            if not ev:
                continue
            row["length_min"] = ev.get("avg_len_min")
            row["length_max_min"] = ev.get("max_len_min")
            row["length_source"] = "leg_events"
            filled += 1
        print(f"backfilled length_min from leg_events: {filled} bins")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(lookup, indent=1, ensure_ascii=False) + "\n"
    out.write_text(text, encoding="utf-8", newline="\n")   # LF on every platform

    if not args.quiet:
        summarise(lookup, crosscheck)
        print()
        print("wrote %s (%d keys, %d bytes)" % (out, len(lookup), len(text.encode("utf-8"))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
