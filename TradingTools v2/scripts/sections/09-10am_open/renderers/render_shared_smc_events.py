"""09-10am SMC-structure report - thin shim over `shared/render_smc_events.py`.

A1 (2026-11-28): this file was 338/328 lines duplicating the other section's renderer at
93% identical. The logic is shared now; only the numbers below are local.
Bars are read from global_processed.duckdb (the `bars` table), not replaydata.

Run: python 09-10am_open/renderers/render_shared_smc_events.py
"""
from __future__ import annotations

import sys
from datetime import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent.parent))

from shared.render_smc_events import SmcReportCfg, run  # noqa: E402

OUT = HERE.parent / "reports" / "shared_smc_events.md"

CFG = SmcReportCfg(
    section_label="09-10am",
    window_start=time(8, 45),
    window_end=time(10, 15),
    window_bars=90,
    window_text="08:45-10:15",
    phases=(
        ("priming", "08:45-08:59", 525, 539),
        ("pre_london", "09:00-09:14", 540, 554),
        ("edge", "09:15-09:29", 555, 569),
        ("morning", "09:30-10:14", 570, 614),
    ),
    bin_lo=525,
    bin_hi=615,
    zone_caption=(
        'Read across a row for the shape of the session, down a column for what a phase does. `n/days` is sessions-with-at-least-one, so a session with five BOX legs counts once.'
    ),
    measurements_doc="09-10am_spike_measurements.md",
)


def main(argv=None) -> int:
    """Render this section's SMC report. Kept so close_audit layer 4 sees a
    conventional entry point (the shared module owns the real logic)."""
    return run(CFG, OUT)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
