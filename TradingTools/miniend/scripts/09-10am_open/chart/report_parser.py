"""The 09-10am chart's ONLY reader of the published report.

`reports/report_09am_30days_part2.md` is the published artifact a human reads.
This module turns two things out of it into data:

  * the table under "## Recurring volume windows (cross-day)"
    columns: Window UTC | Center | Width | Sessions | Rate | Mean peak | Dates
  * the spike totals bullets directly above that table
    (spikes detected / sessions / recurring windows / inside / discarded)

NOTHING IS RECOMPUTED HERE. Every number the chart shades or prints on a
window band is a cell of this table, so the chart can never drift from what
the report publishes. The one thing this parser DOES check is internal
consistency (dates listed vs the n/of cell, rate vs n/of, window count vs the
"Recurring windows" bullet); a mismatch is reported in `flags["warnings"]`
and never repaired.

A missing table or a missing bullet is NOT an exception. It is a flag
(`table_found` / `totals_found` False) and an empty row list, so a chart run
against a half-written report cannot die and cannot invent a row to fill the
gap.
"""
from __future__ import annotations

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent          # .../09-10am_open/chart
SECTION = HERE.parent                           # .../09-10am_open
REPORT = SECTION / "reports" / "09-10am.md"

#: heading text (level-2) that owns the recurrence table
WINDOW_HEADING = "Recurring volume windows"

#: published bullets -> capture regex. Bold markers are optional.
TOTAL_PATTERNS = {
    "spikes_detected": r"Spikes detected:\s*\**\s*(\d+)",
    "sessions": r"across\s*\**\s*(\d+)\s*\**\s*sessions",
    "recurring_windows": r"Recurring windows:\s*\**\s*(\d+)",
    "spikes_inside": r"Spikes inside a recurring window:\s*\**\s*(\d+)",
    "spikes_discarded": r"Isolated spikes discarded as non-recurring:\s*\**\s*(\d+)",
}


def hm(text: str) -> int:
    """'09:03' -> 543."""
    h, m = text.split(":")
    return int(h) * 60 + int(m)


def _cell(raw: str) -> str:
    """One markdown cell without its padding or backticks."""
    return raw.strip().strip("`").strip()


def _sep_row(cells: list[str]) -> bool:
    return set("".join(cells)) <= set("-: ")


def parse_recurring_windows(md: str) -> list[dict]:
    """Rows of the recurrence table only; [] when the table is absent.

    Each row keeps the cells as published plus the derived minute-of-day
    bounds used for banding. `dates` is the literal cell split on commas --
    it is a cross-check, not a source of extra numbers.
    """
    out: list[dict] = []
    inside = False
    for line in md.splitlines():
        heading = re.match(r"^(#{1,6})\s+(.*)$", line)
        if heading:
            title = heading.group(2).strip()
            # v1 published `## Recurring volume windows (cross-day)`; v2 publishes
            # `### 5c. Recurring volume windows (cross-day)`. Match on the PHRASE at any
            # level and strip the chapter number, so renumbering the report can never
            # silently empty the chart (it did: parsed_rows 0, 9 windows in the bullets).
            bare = re.sub(r"^[0-9]+[a-z]?\.\s*", "", title, flags=re.I)
            inside = WINDOW_HEADING.lower() in bare.lower()
            continue
        if not inside or not line.lstrip().startswith("|"):
            continue
        cells = [_cell(c) for c in line.strip().strip("|").split("|")]
        if len(cells) < 7 or _sep_row(cells):
            continue
        if cells[0].lower().startswith("window"):
            continue

        span = re.match(r"^(\d\d:\d\d)\s*[-\u2013\u2014]\s*(\d\d:\d\d)$",
                        cells[0])
        nd = re.match(r"^(\d+)\s*/\s*(\d+)$", cells[3])
        width = re.match(r"^(\d+)\s*min$", cells[2])
        rate = re.match(r"^([\d.]+)\s*%$", cells[4])
        peak = re.match(r"^([\d.]+)\s*x$", cells[5])
        if not (span and nd):
            continue

        dates = [d.strip() for d in cells[6].split(",") if d.strip()]
        out.append({
            "start": span.group(1), "end": span.group(2),
            "x0": hm(span.group(1)), "x1": hm(span.group(2)),
            "span": cells[0],
            "center": cells[1],
            "width_min": int(width.group(1)) if width else None,
            "nd": cells[3],
            "n": int(nd.group(1)), "of": int(nd.group(2)),
            "rate": cells[4],
            "rate_pct": float(rate.group(1)) if rate else None,
            "mean_peak": cells[5],
            "peak_x": float(peak.group(1)) if peak else None,
            "dates": dates,
            "n_dates": len(dates),
            "row": cells,
        })
    return out


def parse_spike_totals(md: str) -> dict:
    """The published spike summary bullets; {} when none are found."""
    totals: dict[str, int] = {}
    for key, pattern in TOTAL_PATTERNS.items():
        m = re.search(pattern, md, re.I)
        if m:
            totals[key] = int(m.group(1))
    return totals


def parse_report(md: str, report_path: str | None = None) -> tuple[list[dict], dict]:
    """(rows, flags). Never raises on a missing/partial table."""
    rows = parse_recurring_windows(md)
    totals = parse_spike_totals(md)

    flags: dict = {
        "report": report_path or "<string>",
        "table_found": bool(rows),
        "totals_found": bool(totals),
        "rows": len(rows),
        "totals": totals,
        "missing": [],
        "warnings": [],
    }
    if not rows:
        flags["missing"].append("recurring volume windows table")
    for key in TOTAL_PATTERNS:
        if key not in totals:
            flags["missing"].append(f"bullet: {key}")

    # internal consistency only -- a warning, never a repair
    for r in rows:
        if r["n_dates"] != r["n"]:
            flags["warnings"].append(
                f"{r['span']}: {r['n_dates']} date(s) listed but cell says {r['nd']}")
        if (r["rate_pct"] is not None and r["of"]
                and abs(r["rate_pct"] - 100.0 * r["n"] / r["of"]) > 0.06):
            flags["warnings"].append(
                f"{r['span']}: rate {r['rate']} disagrees with {r['nd']}")
        if r["center"] and not (r["x0"] <= hm(r["center"]) <= r["x1"]):
            flags["warnings"].append(
                f"{r['span']}: center {r['center']} outside the window")
        if (r["width_min"] is not None
                and r["width_min"] != r["x1"] - r["x0"]):
            flags["warnings"].append(
                f"{r['span']}: width {r['width_min']} != {r['x1'] - r['x0']} min span")

    if totals:
        if ("recurring_windows" in totals
                and totals["recurring_windows"] != len(rows)):
            flags["warnings"].append(
                f"bullets say {totals['recurring_windows']} recurring windows, "
                f"table has {len(rows)} row(s)")
        if ("spikes_inside" in totals and "spikes_detected" in totals
                and totals["spikes_inside"] > totals["spikes_detected"]):
            flags["warnings"].append(
                "spikes inside windows exceed spikes detected")
        if ("spikes_detected" in totals and "spikes_inside" in totals
                and "spikes_discarded" in totals
                and totals["spikes_inside"] + totals["spikes_discarded"]
                != totals["spikes_detected"]):
            flags["warnings"].append(
                "inside + discarded != detected in the published bullets")
    return rows, flags


def load(path: Path | str | None = None) -> tuple[list[dict], dict]:
    """Read the section report and parse it. Missing file -> ([], flags)."""
    p = Path(path) if path is not None else REPORT
    if not p.exists():
        return [], {
            "report": str(p), "table_found": False, "totals_found": False,
            "rows": 0, "totals": {},
            "missing": ["report file", "recurring volume windows table"],
            "warnings": [],
        }
    return parse_report(p.read_text(encoding="utf-8"), str(p))


if __name__ == "__main__":   # a read-only sanity dump; writes nothing
    _rows, _flags = load()
    print(f"report   : {_flags['report']}")
    print(f"rows     : {_flags['rows']}")
    print(f"totals   : {_flags['totals']}")
    print(f"missing  : {_flags['missing']}")
    print(f"warnings : {_flags['warnings']}")
    for _r in _rows:
        print(f"  {_r['span']:<13} center {_r['center']:<6} "
              f"{_r['nd']:<6} {_r['rate']:<7} mean peak {_r['mean_peak']:<7}")
