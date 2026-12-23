"""10-11am event-phase report - thin shim over `shared/render_event_phase.py`.

Modelled on `09-10am_open/renderers/render_shared_event_phase.py` (A1, 2026-11-28).
All of the logic lives in `shared/`; only the configuration below - phase windows,
bar bounds, event clock, prose labels - is section-specific.

This section's event is the 10:00 start-of-hour bar, so the 11:00 phase offsets are
re-anchored onto 10:00: FLOW 09:45-10:00, SPIKE the 10:00 bar, POST 10:01-10:27.

Renderer-only: writes `reports/shared_event_phase.md`, is NOT a `run_section.py`
stage or RENDERERS key, and is therefore not freshness-gated by `--check`.

Run: python 10-11am_open/renderers/render_shared_event_phase.py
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
    section_label="10-11am",
    event_hhmm="10:00",
    flow_range="09:45-10:00",
    flow_bars=15,
    post_range="10:01-10:27",
    post_bars=26,
)

#: The 11:00 phase offsets re-anchored onto the 10:00 event.
WINDOWS = PhaseWindows(
    flow_lo=585,     # 09:45
    flow_hi=600,     # 10:00  <- the event bar
    event_min=600,   # 10:00
    post_lo=601,     # 10:01
    post_hi=627,     # 10:27
    priming_lo=585,  # 09:45
)

#: Buffered to cover every phase window with room either side.
BAR_LO = "09:45:00"
BAR_HI = "11:15:00"


def main(argv=None) -> int:
    """Render this section's event-phase report. Kept so close_audit layer 4 sees a
    conventional entry point (the shared module owns the real logic)."""
    return run(CFG, WINDOWS, BAR_LO, BAR_HI, OUT)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
