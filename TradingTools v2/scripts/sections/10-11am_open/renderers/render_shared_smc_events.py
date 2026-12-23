"""10-11am SMC-structure report - thin shim over `shared/render_smc_events.py`.

Modelled on `09-10am_open/renderers/render_shared_smc_events.py` (A1, 2026-11-28).
The logic is shared; only the numbers below are local. Bars are read from
global_processed.duckdb (the `bars` table), not replaydata.

The four `phases` TILE the buffered 09:45-11:15 window contiguously - 585-599,
600-624, 625-659, 660-675 - so every named leg lands in exactly one zone. The
interior boundary is this section's own EVENT_1 / EVENT_2 split (10:00-10:24 and
10:25-10:59, see `findings/aggregate_phase.json` rules), not an invented one.

Renderer-only: writes `reports/shared_smc_events.md`, is NOT a `run_section.py`
stage or RENDERERS key, and is therefore not freshness-gated by `--check`.

Run: python 10-11am_open/renderers/render_shared_smc_events.py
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
    section_label="10-11am",
    window_start=time(9, 45),
    window_end=time(11, 15),
    window_bars=90,
    window_text="09:45-11:15",
    phases=(
        ("pre", "09:45-09:59", 585, 599),
        ("event_1", "10:00-10:24", 600, 624),
        ("event_2", "10:25-10:59", 625, 659),
        ("post", "11:00-11:15", 660, 675),
    ),
    bin_lo=585,
    bin_hi=675,
    zone_caption=(
        'Read across a row for the shape of the session, down a column for what a phase does. `n/days` is sessions-with-at-least-one, so a session with five BOX legs counts once.'
    ),
    measurements_doc="10-11am_spike_measurements.md",
)


def main(argv=None) -> int:
    """Render this section's SMC report. Kept so close_audit layer 4 sees a
    conventional entry point (the shared module owns the real logic)."""
    return run(CFG, OUT)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
