"""Chapter 9 — Post-window resolution past 09:35.

Algorithm B in prose: for every usable session, the leg picked inside the peak
window, then the first post-window bar that resolves it (or CHOPPED / NO_PEAK).

**No arithmetic lives here.** Every count and median is read from
`findings/outcomes_0910.json` (`ctx["outcomes"]`); this module only formats.
"""
from __future__ import annotations

from .common import dash_num, dash_text


def render(ctx) -> list[str]:
    evidence = ctx["outcomes"]
    resolution = evidence["summary"]["resolution"]
    usable = resolution["n_sessions"]
    counts = resolution["status_counts"]
    no_peak_pct = evidence["constants"]["no_peak_min_pct"]
    peak = evidence["windows_utc"]["peak"]
    post = evidence["windows_utc"]["post_window"]

    lines = [
        "",
        "## 9. Post-window resolution past 09:35",
        "",
        f"Origin is the open of the first bar at or after {peak[0]}. Across the peak window "
        f"{peak[0]}–{peak[1]} the larger of the up excursion (highest high minus origin) and "
        f"the down excursion (origin minus lowest low) picks the leg; if that larger "
        f"excursion is under {no_peak_pct:g} % of the origin the session is NO_PEAK, with no "
        "extreme and no timing. For an UP leg the first post-window bar that closes at or "
        "below the origin is RESOLVED_DOWN, and the first that trades above the leg extreme "
        "is RESOLVED_UP; whichever arrives first wins. A DOWN leg is mirrored. If neither "
        f"happens between {post[0]} and {post[1]} the session is CHOPPED.",
        "",
        "| Resolution label | Sessions (n = " + str(usable) + ") |",
        "|---|---:|",
    ]
    for label in ("RESOLVED_DOWN", "RESOLVED_UP", "CHOPPED", "NO_PEAK"):
        lines.append(f"| {label} | {dash_text(counts.get(label))} |")
    lines += [
        "",
        f"RESOLVED_DOWN: {dash_text(counts.get('RESOLVED_DOWN'))} of {usable} sessions. "
        f"RESOLVED_UP: {dash_text(counts.get('RESOLVED_UP'))} of {usable} sessions. "
        f"CHOPPED: {dash_text(counts.get('CHOPPED'))} of {usable} sessions. "
        f"NO_PEAK: {dash_text(counts.get('NO_PEAK'))} of {usable} sessions.",
        "",
        f"Timing exists only for sessions that actually resolved: "
        f"{dash_text(resolution.get('n_timed'))} of {usable} sessions carry a time, and the "
        f"median time to resolve for those {dash_text(resolution.get('n_timed'))} sessions is "
        f"{dash_num(resolution.get('median_time_to_resolve_min'))} minutes after {post[0]}. "
        "CHOPPED and NO_PEAK sessions are uncounted in that median by construction.",
        "",
    ]
    return lines
