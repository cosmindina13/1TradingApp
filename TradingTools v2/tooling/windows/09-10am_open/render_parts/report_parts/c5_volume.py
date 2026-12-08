"""Chapter 5 — Volume & Spikes: a pointer, not a measurement.

All volume detail lives in the companion report `09-10am_spike_measurements.md`
(cross-day structural census + trailing-baseline live episodes). Printing any of
it here would duplicate a number the report already publishes once.
"""
from __future__ import annotations


def render(ctx) -> list[str]:
    return [
        "",
        "## 5. Volume & Spikes",
        "",
        "Volume detail lives in `reports/09-10am_spike_measurements.md` — the cross-day structural census (2.0x same-minute) and the trailing-baseline LIVE episodes (1.3x, 08:00 warm-up).",
        "",
        "Nothing volume-related is printed twice: this chapter is a pointer, not a measurement.",
        "",
        "The retired 30-minute regime ratio and the trailing recurrence table are not re-printed here at any resolution.",
    ]
