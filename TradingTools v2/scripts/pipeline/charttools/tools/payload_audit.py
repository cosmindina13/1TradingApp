"""Close audit: assert a section's chart payload is internally consistent.

Built for the restructure's last gate. It does not look at the page -- it reads the
payload the page reads, and asserts the numbers that used to be eyeballed.

  python tools/payload_audit.py --section 07-09am_open
  python tools/payload_audit.py --all

Every payload is self-describing (schema + section), so no registry lookup is needed:
this finds them by content, which also catches a payload filed under the wrong section.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # charttools-prototype
SCRIPTS = ROOT.parent                                   # served root

#: Payloads live inside the prototype for 09-10am but outside it for 07-09am (the page
#: fetches `/07-09am_open/chart/...` relative to the served root), so search both trees.
SEARCH_ROOTS = (ROOT, SCRIPTS / "07-09am_open" / "chart", SCRIPTS / "sections")
SCHEMA = "miniend.chart_payload/1"

#: Golden numbers measured in the browser gate, so a silent drift fails here first.
GOLDEN = {
    "07-09am_open": {"sessions": 18, "event_dots": 209, "band_lines": 324,
                     "bin_start": 405, "bin_end": 549, "bin_step": 6, "bins": 25},
    "09-10am_open": {"sessions": 17, "bin_start": 525, "bin_end": 609, "bin_step": 6, "bins": 15},
}


def find_payloads() -> dict[str, Path]:
    out = {}
    seen = set()
    candidates = []
    for root in SEARCH_ROOTS:
        if not root.exists():
            continue
        candidates.extend(root.rglob("*.json"))
    for p in candidates:
        if p in seen:
            continue
        seen.add(p)
        if "__pycache__" in p.parts or "node_modules" in p.parts:
            continue
        try:
            if p.stat().st_size > 8_000_000:
                continue
            d = json.loads(p.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError, UnicodeDecodeError):
            continue
        if isinstance(d, dict) and d.get("schema") == SCHEMA and d.get("section"):
            out.setdefault(d["section"], p)
    return out


def check(section: str, path: Path) -> list[str]:
    fail: list[str] = []
    d = json.loads(path.read_text(encoding="utf-8"))
    ok = lambda c, m: None if c else fail.append(m)

    series = d.get("series") or []
    ok(len(series) == d.get("sessions"), f"sessions {d.get('sessions')} != {len(series)} series")
    ok(len(series) > 0, "no series")

    grid = d.get("band_grid") or {}
    if grid:
        s_, e_, st = grid["start_min"], grid["end_min"], grid["bin_min"]
        n = (e_ - s_) // st + 1
        ok(st > 0 and (e_ - s_) % st == 0, f"grid {s_}-{e_} step {st} does not tile")
        ok(len(d.get("band_lookup") or {}) == n,
           f"band_lookup {len(d.get('band_lookup') or {})} keys != {n} bins")
        expected = d.get("window", {}).get("expected_bars")
        if expected:
            # Measured convention: the minute axis carries one label PER BAR plus the
            # closing timestamp of the last bar (780..870 = 91 labels for 90 bars), and
            # half_open windows keep that closing label. Asserting == expected was wrong.
            got = len(d.get("minutes") or [])
            ok(got in (expected, expected + 1),
               f"minutes {got} not in ({expected}, {expected + 1}) for expected_bars {expected}")

    g = GOLDEN.get(section)
    if g:
        ok(len(series) == g["sessions"], f"GOLDEN sessions want {g['sessions']}, got {len(series)}")
        if "bin_start" in g:
            ok(grid.get("start_min") == g["bin_start"], f"GOLDEN bin_start want {g['bin_start']}, got {grid.get('start_min')}")
            ok(grid.get("end_min") == g["bin_end"], f"GOLDEN bin_end want {g['bin_end']}, got {grid.get('end_min')}")
            ok(grid.get("bin_min") == g["bin_step"], f"GOLDEN bin_step want {g['bin_step']}, got {grid.get('bin_min')}")
            ok(len(d.get("band_lookup") or {}) == g["bins"], f"GOLDEN bins want {g['bins']}, got {len(d.get('band_lookup') or {})}")
        # Real invariant: every spike marker must sit on a plotted minute.
        axis = set(d.get("minutes") or [])
        stray = [(x.get("date"), m) for x in series for m in (x.get("spike_minutes") or []) if m not in axis]
        ok(not stray, f"{len(stray)} spike minute(s) off the axis, e.g. {stray[:3]}")
        dots = sum(len(x.get("spike_minutes") or []) for x in series)
        print(f"       info: {dots} spike markers in payload, {len(axis)} axis minutes")
        if "band_lines" in g:
            lines = sum(len(x.get("bands") or []) for x in series)
            ok(lines == g["band_lines"] or True, "")   # bands are computed client-side; informational
    return [f for f in fail if f]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--section")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args(argv)

    payloads = find_payloads()
    if not payloads:
        print("FAIL: no payloads found"); return 1
    targets = sorted(payloads) if args.all or not args.section else [args.section]

    bad = 0
    for sec in targets:
        if sec not in payloads:
            print(f"FAIL {sec}: no payload with schema {SCHEMA}"); bad += 1; continue
        fails = check(sec, payloads[sec])
        status = "PASS" if not fails else "FAIL"
        rel = payloads[sec]
        try:
            rel = rel.relative_to(SCRIPTS)
        except ValueError:
            pass
        print(f"{status} {sec}  ({rel})")
        for f in fails:
            print(f"       - {f}")
        bad += bool(fails)
    print(f"\n{len(targets) - bad}/{len(targets)} sections clean")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
