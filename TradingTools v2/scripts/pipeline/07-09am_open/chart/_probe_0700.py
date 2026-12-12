"""Reproducible gate for the 07-09am chart payload.

Builds a `SectionCfg` for the 07-09am section with TODAY's values and calls
the generic emitter `emit`, writing to a PROBE path (a new file, never the
real `0700_chart_payload.json`). The probe output must be byte-for-byte
identical to the real payload (md5 3058df8942482c219f38df67ff855971).

Run from the scripts root:
    cd "E:/1TradingApp/TradingTools/miniend/scripts" \
    && E:/1TradingApp/.venv/Scripts/python.exe 07-09am_open/chart/_probe_0700.py
"""
from __future__ import annotations

import sys
from datetime import time
from pathlib import Path

HERE = Path(__file__).resolve().parent          # .../07-09am_open/chart
SECTION = HERE.parent                            # .../07-09am_open
# scripts/ is two levels up from chart/: .../scripts
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(HERE))

from shared.emitters.spike_section_payload import SectionCfg, emit  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

NAMED_WINDOWS = [
    ("06:55", "07:15", "OPENING SHAPE LADDER", "tool", 15, 17),
    ("06:45", "07:50", "pre-London event window", "tool", 17, 17),
    ("07:00", "07:03", "round hour", "artifact", 17, 17),
    ("07:24", "07:30", "strongest early cluster", "both", 14, 17),
    ("07:29", "07:31", "volume ramp", "signal", 16, 17),
    ("07:55", "08:01", "08:00 setup", "both", 13, 17),
    ("07:58", "07:59", "pre-08:00 ramp", "signal", 14, 17),
    ("08:00", "08:03", "round hour", "artifact", 17, 17),
    ("08:20", "08:26", "late cluster", "both", 13, 17),
    ("08:32", "08:37", "late cluster", "both", 10, 17),
    ("08:56", "08:59", "section decay", "decay", 5, 17),
]

CFG = SectionCfg(
    db=str(_paths.GLOBAL_DB),
    bars_table="bars",
    section="07-09am_open",
    scan_path=SECTION / "findings" / "07-09am_scan.json",
    band_lookup_path=SECTION.parent / "charttools-prototype" / "state" / "band_lookup.json",
    out_path=HERE / "0700_chart_payload_probe.json",
    # the window, one pair for this section: [06:45, 09:15) UTC, minutes of day.
    # 2026-11-25: widened +15 min each side (was 07:00-09:00). Half-open, 150 bars.
    x0_min=405,
    x1_min=555,
    lo=time(6, 45),
    hi=time(9, 15),
    pre_roll=time(6, 30),
    utc_start="06:45",
    utc_end="09:15",
    expected_bars=150,
    min_bars=115,
    named_windows=tuple(NAMED_WINDOWS),
    focus="2026-09-15",
)

if __name__ == "__main__":
    emit(CFG, CFG.out_path)
