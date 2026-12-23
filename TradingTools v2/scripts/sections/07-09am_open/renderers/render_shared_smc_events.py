"""07-09am SMC-structure report - thin shim over `shared/render_smc_events.py`.

A1 (2026-11-28): this file was 338/328 lines duplicating the other section's renderer at
93% identical. The logic is shared now; only the numbers below are local.
Bars are read from global_processed.duckdb (the `bars` table), not replaydata.

Run: python 07-09am_open/renderers/render_shared_smc_events.py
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
    section_label="07-09am",
    window_start=time(6, 45),
    window_end=time(9, 15),
    window_bars=150,
    window_text="06:45-09:15",
    phases=(
        ("priming", "06:45-06:59", 405, 419),
        ("pre_london", "07:00-07:49", 420, 469),
        ("edge", "07:50-07:59", 470, 479),
        ("morning", "08:00-09:14", 480, 554),
    ),
    bin_lo=405,
    bin_hi=555,
    zone_caption=(
        'Read across a row for the shape of the session, down a column for what an hour does. `n/days` is sessions-with-at-least-one, so a session with five BOX legs counts once — the same rule the spike report uses.'
    ),
    measurements_doc="07-09am_spike_measurements.md",
)


def main(argv=None) -> int:
    """Render this section's SMC report. Kept so close_audit layer 4 sees a
    conventional entry point (the shared module owns the real logic)."""
    return run(CFG, OUT)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
