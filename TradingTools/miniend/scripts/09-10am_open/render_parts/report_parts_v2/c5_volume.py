"""Chapter 5 — Volume & Spikes.

Absorbs: p1 §Global volume-spike context, p1 §Exact 1-minute spike episodes,
p2 §Recurring volume windows. One owner for all three numbers:
`pipelines/volume_context.py` (30-min regime ratio, 1-min episodes, recurrence).
"""
from __future__ import annotations


def render(ctx) -> list[str]:
    context = ctx["context"] or {}
    rec = ctx["recurrence"] or {}
    lines = ["", "## 5. Volume & Spikes", ""]

    if context:
        boundary = context.get("spike_ratio_boundary", "n/a")
        lines += [f"### 5a. 30-minute regime ratio (global layer)", "",
                  f"Candidate boundary: `{boundary}x` the same-window historical mean. This is a visibility marker, not a tuned filter.", "",
                  "| UTC window | Mean baseline ratio | High-volume candidate sessions |",
                  "|---|---:|---:|"]
        for window, summary in context.get("volume_summary", {}).items():
            lines.append(f"| `{window}`–`{('10:00:00' if window == '09:00:00' else '10:00:00')}` | {summary.get('mean_ratio')} | {summary.get('high_volume_candidate_sessions')} |")

        lines += ["", "### 5b. Exact 1-minute spike episodes", "",
                  "Contiguous 1-minute bars at or above 1.3x the preceding 30-minute average.", "",
                  "| Session | Start UTC | End UTC | Duration | Peak volume | Mean volume |",
                  "|---|---|---|---:|---:|---:|"]
        for spike in context.get("one_minute_spikes", []):
            lines.append(f"| `{spike['session_date']}` | `{spike['start_utc']}` | `{spike['end_utc']}` | {spike['duration_minutes']} min | {spike['peak_volume']} | {spike['mean_episode_volume']} |")
    else:
        lines += ["### 5a–5b. Volume context", "", "No `context_diagnostics.json` was available, so the regime ratio and 1-minute episodes are absent."]

    lines += ["", "### 5c. Recurring volume windows (cross-day)", ""]
    if rec and rec.get("summary"):
        rs, rc = rec["summary"], rec["config"]
        lines += [f"Where volume expansion repeats across independent sessions. A single spike is",
                  f"indistinguishable from news or a glitch; a window that expands on many days is a",
                  f"candidate structural event. Spikes are marked at >= {rc['spike_ratio']}x the preceding",
                  f"{rc['baseline_minutes']} minutes, clustered within +/-{rc['tolerance_minutes']} min, and kept",
                  f"only when seen on >= {rc['min_sessions']} distinct sessions.", "",
                  f"- Spikes detected: **{rs['spikes_total']}** across **{rs['sessions_with_data']}** sessions",
                  f"- Recurring windows: **{rs['recurring_windows']}**",
                  f"- Spikes inside a recurring window: **{rs['spikes_in_recurring_windows']}**",
                  f"- Isolated spikes discarded as non-recurring: **{rs['spikes_dropped_as_non_recurring']}**", ""]
        if rec.get("recurring_windows"):
            lines += ["| Window UTC | Center | Width | Sessions | Rate | Mean peak | Dates |",
                      "|---|---|---:|---:|---:|---:|---|"]
            for w in rec["recurring_windows"]:
                lines.append(f"| `{w['window_start_utc']}-{w['window_end_utc']}` | `{w['center_utc']}` | "
                             f"{w['window_width_minutes']} min | {w['session_count']}/{rs['sessions_with_data']} | "
                             f"{w['rate_pct']}% | {w['peak_ratio_mean']}x | "
                             f"{', '.join(d[5:] for d in w['dates'])} |")
            lines += ["", "**These are candidates, not events.** The session counts are what justify chart",
                      "review; the rates are observed across this sample only and are not probabilities."]
        else:
            lines += ["No window met the recurrence gate in this sample. That is a result: this hour does",
                      "not show a reliably repeating volume window at these thresholds."]
    else:
        lines += ["No spike-recurrence evidence was available for this run."]
    return lines
