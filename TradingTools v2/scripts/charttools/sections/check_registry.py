#!/usr/bin/env python3
"""Validate ``charttools/sections/registry.json`` against the sections on disk.

The registry is the contract that lets ONE global chart tool inherit each
section's own behaviour instead of forking a page per section. A registry that
drifts from the filesystem is worse than no registry — it silently claims a
feature exists (or a window is gapless) when it does not. So this gate checks
the claims that are checkable:

  1. every ``<section>_open`` directory on disk has an entry, and vice versa
  2. ``window_min`` is half-open and contiguous 07:00 -> 14:30 (the Variant 1
     premise: the six CORE windows abut gaplessly on one clock). A section may
     declare ``buffer_min`` — minutes of CHART-ONLY context drawn beyond its core
     window (07-09am: 15 each side, 06:45-09:15). Contiguity and the 420..870
     clock are judged on the CORE window; the buffer is additive and may overlap
     a neighbour, because it is context, not section ownership.
  3. ``bars_per_date`` equals ``window_min[1] - window_min[0]``
  4. every feature declares ``id``, ``what`` and ``port`` — a feature with no
     stated port route is an opinion, not an inheritance plan
  5. a section whose ``chart.status`` is not ``none`` names a ``source`` file
     that actually exists
  6. the legacy trailing-mask constants are recorded rather than inherited
     (``legacy_default_spike_x`` must be accompanied by a D15 note)

Run (from ``TradingTools/miniend/scripts``)::

    python charttools/sections/check_registry.py          # exit 0 iff all pass
    python charttools/sections/check_registry.py --json   # machine-readable
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent
SECTIONS = SCRIPTS / "sections"
REGISTRY = HERE / "registry.json"

SPIKE_RULE_KEY = "spike_rule_of_record"


def load_registry(path: Path = REGISTRY) -> dict:
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def section_dirs() -> list[str]:
    return sorted(p.name for p in SECTIONS.glob("*_open") if p.is_dir())


def check(path: Path = REGISTRY) -> list[str]:
    problems: list[str] = []
    reg = load_registry(path)
    sections = reg.get("sections") or {}
    if not sections:
        return ["registry has no `sections`"]
    if SPIKE_RULE_KEY not in reg:
        problems.append("missing `%s` — the D15 spike rule must be stated once" % SPIKE_RULE_KEY)

    on_disk = set(section_dirs())
    declared = set(sections)
    for name in sorted(on_disk - declared):
        problems.append("section on disk not in registry: %s" % name)
    for name in sorted(declared - on_disk):
        problems.append("registry names a section that is not on disk: %s" % name)

    # 2 + 3 — contiguous half-open CORE windows, bars match the span.
    # `buffer_min` is CHART-ONLY context beyond the core window: it is excluded
    # from contiguity and from the 420..870 clock, so a section can widen what
    # it DRAWS without claiming a neighbour's minutes.
    spans: list[tuple[int, int, str]] = []
    for name, sec in sections.items():
        window = sec.get("window_min")
        if not (isinstance(window, list) and len(window) == 2):
            problems.append("%s: window_min must be [lo, hi]" % name)
            continue
        lo, hi = window
        if not (isinstance(lo, int) and isinstance(hi, int) and lo < hi):
            problems.append("%s: window_min must be two increasing ints (got %r)" % (name, window))
            continue
        buf = sec.get("buffer_min") or 0
        if not isinstance(buf, int) or buf < 0:
            problems.append("%s: buffer_min must be a non-negative int (got %r)" % (name, buf))
            buf = 0
        bars = sec.get("bars_per_date")
        if bars != (hi - lo) + 2 * buf:
            problems.append(
                "%s: bars_per_date %r != core span %d + 2*buffer %d = %d"
                % (name, bars, hi - lo, buf, (hi - lo) + 2 * buf)
            )
        spans.append((lo, hi, name))

    spans.sort()
    for (lo_a, hi_a, name_a), (lo_b, _hi_b, name_b) in zip(spans, spans[1:]):
        if hi_a != lo_b:
            problems.append(
                "windows are not contiguous: %s ends %d, %s starts %d (%s)"
                % (name_a, hi_a, name_b, lo_b, "gap" if lo_b > hi_a else "overlap")
            )
    if spans:
        first_lo = spans[0][0]
        last_hi = max(hi for _lo, hi, _n in spans)
        if (first_lo, last_hi) != (420, 870):
            problems.append(
                "expected one clock 07:00-14:30 (420..870), got %d..%d" % (first_lo, last_hi)
            )

    # 4 + 5 + 6 — features and sources
    for name, sec in sections.items():
        chart = sec.get("chart") or {}
        status = chart.get("status")
        if status not in {"none", "legacy_plotly", "payload_emitter"}:
            problems.append("%s: unknown chart.status %r" % (name, status))
        source = chart.get("source")
        if status != "none":
            if not source:
                problems.append("%s: chart.status=%s but no source named" % (name, status))
            else:
                first = source.split("(")[0].strip().split(",")[0].strip()
                target = SECTIONS / first
                if not target.exists() and not (SCRIPTS / first).exists():
                    problems.append("%s: declared chart source does not exist: %s" % (name, first))

        features = sec.get("features")
        if features is None:
            problems.append("%s: no `features` list (use [] explicitly)" % name)
            features = []
        for i, feat in enumerate(features):
            for key in ("id", "what", "port"):
                if not feat.get(key):
                    problems.append("%s: feature[%d] missing `%s`" % (name, i, key))

        legacy = sec.get("legacy_default_spike_x")
        if legacy is not None:
            rule = reg.get(SPIKE_RULE_KEY) or {}
            if not rule.get("conflict"):
                problems.append(
                    "%s: records legacy_default_spike_x=%r with no conflict note in %s"
                    % (name, legacy, SPIKE_RULE_KEY)
                )

    return problems


def summary(path: Path = REGISTRY) -> list[list[str]]:
    reg = load_registry(path)
    rows = [["section", "window UTC", "bars", "chart", "features"]]
    for name, sec in sorted(reg.get("sections", {}).items()):
        lo, hi = sec.get("window_min", [0, 0])
        rows.append(
            [
                name,
                "%02d:%02d-%02d:%02d" % (lo // 60, lo % 60, hi // 60, hi % 60),
                str(sec.get("bars_per_date", "?")),
                str((sec.get("chart") or {}).get("status", "?")),
                str(len(sec.get("features") or [])),
            ]
        )
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validate the per-section chart feature registry.")
    ap.add_argument("--json", action="store_true", help="emit problems as JSON")
    args = ap.parse_args(argv)

    problems = check()
    if args.json:
        print(json.dumps({"ok": not problems, "problems": problems}, indent=2))
    else:
        rows = summary()
        widths = [max(len(r[i]) for r in rows) for i in range(len(rows[0]))]
        for row in rows:
            print("  ".join(cell.ljust(widths[i]) for i, cell in enumerate(row)).rstrip())
        if problems:
            print("\nREGISTRY DRIFT (%d)" % len(problems))
            for p in problems:
                print("  - " + p)
        else:
            print("\nREGISTRY OK — %d sections, windows contiguous 07:00-14:30" % (len(rows) - 1))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
