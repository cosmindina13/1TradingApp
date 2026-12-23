"""09-10am event-phase report - thin shim over `shared/render_event_phase.py`.

A1 (2026-11-28): this file used to be 256 lines of logic that duplicated the other
section's renderer at 90% identical. All of that is now shared; only the configuration
below - phase windows, bar bounds, event clock, prose labels - is section-specific.

Run: python 09-10am_open/renderers/render_shared_event_phase.py
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent.parent))

from shared.event_phase import PhaseWindows  # noqa: E402
from shared.render_event_phase import PhaseReportCfg, run  # noqa: E402

OUT = HERE.parent / "reports" / "shared_event_phase.md"

CFG = PhaseReportCfg(
    section_label="09-10am",
    event_hhmm="09:00",
    flow_range="08:45-09:00",
    flow_bars=15,
    post_range="09:01-09:27",
    post_bars=26,
)

#: The 11:00 phase offsets re-anchored onto the 09:00 event.
WINDOWS = PhaseWindows(
    flow_lo=525,     # 08:45
    flow_hi=540,     # 09:00  <- the event bar
    event_min=540,   # 09:00
    post_lo=541,     # 09:01
    post_hi=567,     # 09:27
    priming_lo=525,  # 08:45
)

#: Buffered to cover every phase window with room either side.
BAR_LO = "08:45:00"
BAR_HI = "10:15:00"


def main(argv=None) -> int:
    """Render this section's event-phase report. Kept so close_audit layer 4 sees a
    conventional entry point (the shared module owns the real logic)."""
    return run(CFG, WINDOWS, BAR_LO, BAR_HI, OUT)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
