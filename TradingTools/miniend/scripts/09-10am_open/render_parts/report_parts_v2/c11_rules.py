"""Chapter 11 — Reading Rules & Limits.

Absorbs: p2 §Interpretation limits + the four inline part1 "Interpretation:" notes.
One appendix so a reader does not have to collect caveats from every section.
"""
from __future__ import annotations


def render(ctx) -> list[str]:
    counts = ctx["counts"]
    return [
        "", "## 11. Reading Rules & Limits", "",
        "**How to read every rate in this report**",
        "",
        "- Rates are observed frequencies on complete records only, over a fixed window, with a "
        f"denominator of at most {counts['complete']} complete records across all modules "
        "(n=17 per detector in this sample). They are not probabilities and carry no forward claim.",
        "- Times are UTC and are taken literally. Nothing here is converted to another timezone.",
        "- A detector window is fixed. `1.3x`, `15 ticks` and `20 ticks` are event-owned boundaries "
        "chosen for visibility, not tuned filters; changing any of them changes every published rate.",
        "- The 15-tick set (sustained legs) and the 20-tick set (phase legs) are different measurements. "
        "Their counts must never be added, averaged, or read as one rate.",
        "- `EARLY_LEG` and `LATE_LEG` are start-time buckets specific to this section's leg window.",
        "",
        "**Per-feature caveats**",
        "",
        "- 09:00 opening: the stored FH/SH split is descriptive; resistance/flow identity is not promoted "
        "to a universal signal. A post-open peak is NOT an event — the confirmed fade is.",
        "- 09:15–10:00 structure: final-drop timing is variable and is not a fixed event rule.",
        "- 09:19 drop: the legacy `prediction` field is evidence only, never an outcome claim.",
        "- London-open: thresholds are event-owned. The sell gate uses a trailing baseline "
        "(1.5x range AND 2.0x volume) calibrated on 17 complete sessions — a working calibration, not a "
        "promoted rule. `sell_pct_of_buildup` is null when the buildup is under 14 ticks and clamped to "
        "+/-250% above that. `event_ended=False` alone is ambiguous; read `end_reason` "
        "(`stopped` / `window_exhausted` / `no_sell_bar`).",
        "- Volume: a single spike is indistinguishable from news or a glitch, so only cross-day recurring "
        "windows are candidates. Recurrence rates are sample-wide, not probabilities.",
        "- BOX/FLAG is low-confidence: the band-tracking defect was fixed by adopting the shared detector, "
        "but its counts stay descriptive, not trusted.",
        "- Prior-session association is low-confidence and demoted to chapter 7.",
        "",
        "**Provenance**",
        "",
        "- Reports are generated from `event_data/normalized/**` and `event_data/context_diagnostics.json`; "
        "they are never hand-edited. Fix the generator and re-run it.",
        "- Nothing in this report is a predictive claim or a trading instruction.",
    ]
    return lines
