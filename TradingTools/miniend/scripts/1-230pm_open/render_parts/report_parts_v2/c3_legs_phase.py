"""Chapter 3 — Legs & Phase decomposition.

Two layers, both already written by the pipeline:

* **Phase** — `shared/event_phase.py` with `PhaseWindows(flow_lo=720, flow_hi=780,
  event_min=780, post_lo=781, post_hi=827, priming_lo=775)`: the 12:00–13:00 flow,
  the 13:00 event bar, the 13:01–13:47 post reaction, and the 12:55 priming read.
* **Legs** — the three rated sub-windows of the section, each measured as its own
  module (13:00–13:30, 13:30–14:00, 14:00–14:25).

Every value is read from `findings/<date>_event_data.json` (`phase`,
`modules.<key>`) and `event_data/normalized/<module>/<date>.json` (`measurements`).
"""
from __future__ import annotations

from .common import MODULES, TITLES, WINDOWS, counter_text, dash_num, numeric_summary, pct, stats


def render(ctx) -> list[str]:
    phase = ctx["phase"]
    windows = phase["windows"]
    utc = windows.get("utc") or {}
    n = phase["n"]
    stats_by_module = ctx["module_stats"]
    #: rated legs only: the 14:25–14:30 close has 0 eligible minutes by design
    legs = [module for module in MODULES if stats_by_module[module]["eligible_minutes"]]

    def flow(key):
        value = windows.get(key)
        return f"[{value[0]}, {value[1]})" if isinstance(value, list) and len(value) == 2 else "n/a"

    lines = [
        "## 3. Legs & Phase Decomposition",
        "",
        "### Phase windows (fixed literal)",
        "",
        "| Phase | Minutes of day | UTC |",
        "|---|---|---|",
        f"| Flow | {flow('flow')} | {utc.get('flow', ['n/a', 'n/a'])[0]}–{utc.get('flow', ['n/a', 'n/a'])[1]} |",
        f"| Event bar | {flow('event_minute')} | 13:00 |",
        f"| Post reaction | {flow('post')} | {utc.get('post', ['n/a', 'n/a'])[0]}–{utc.get('post', ['n/a', 'n/a'])[1]} |",
        f"| Priming floor | {dash_num(windows.get('priming_lo'))} | {utc.get('priming_lo', 'n/a')} |",
        "",
        f"`PhaseWindows(flow_lo=720, flow_hi=780, event_min=780, post_lo=781, post_hi=827, priming_lo=775)` "
        f"— applied to **{n}** sessions, all with `phase.status = "
        f"{counter_text(phase['status'])}`.",
        "",
        "### Phase outcome",
        "",
        "| Phase field | Value |",
        "|---|---|",
        f"| Flow direction (12:00–13:00) | {counter_text(phase['flow_direction'])} |",
        f"| Flow fraction of range | {dash_num(numeric_summary(phase['flow_frac'])['mean'])} mean · "
        f"{dash_num(numeric_summary(phase['flow_frac'])['min'])}–{dash_num(numeric_summary(phase['flow_frac'])['max'])} |",
        f"| Flow range (pts) | {stats(phase['flow_range_pts'])} |",
        f"| Priming detected | {phase['priming_detected'].get(True, 0)}/{n} |",
        f"| Priming opposes flow | {phase['priming_opposes'].get(True, 0)}/{n} "
        f"(direction: {counter_text(phase['priming_direction'])}) |",
        f"| Event bar is a real spike | {phase['spike_real'].get(True, 0)}/{n} |",
        f"| Post reaction is real | {phase['post_real'].get(True, 0)}/{n} "
        f"(direction: {counter_text(phase['post_direction'])}) |",
        f"| Post fraction | {dash_num(numeric_summary(phase['post_frac'])['mean'])} mean · "
        f"{dash_num(numeric_summary(phase['post_frac'])['min'])}–{dash_num(numeric_summary(phase['post_frac'])['max'])} |",
        f"| Residual fraction (to 13:47) | {dash_num(numeric_summary(phase['residual_frac'])['mean'])} mean |",
        f"| Recovery holds | {counter_text(phase['post_recovery_holds'])} (attempts mean "
        f"{dash_num(numeric_summary(phase['post_recovery_attempts'])['mean'])}) |",
        f"| Normalizer (`pre_13_00_range_pts`) | {dash_num(phase['normalizer']['mean'])} mean · "
        f"{dash_num(phase['normalizer']['min'])}–{dash_num(phase['normalizer']['max'])} |",
        "",
        "Priming is detected on a minority of sessions but *opposes* the flow on every one of them "
        f"({phase['priming_opposes'].get(True, 0)}/{n}) — that is the field's definition doing its job, "
        "not an independent finding. `recovery_holds = "
        f"{counter_text(phase['post_recovery_holds'])}` across all {n} sessions, so the post reaction "
        "is a continuation read, never a recovery read, on this population.",
        "",
        "### Phase sequence",
        "",
        f"{len(phase['sequence'])} distinct 5-phase sequences over {n} sessions:",
        "",
        "| Sequence (5 phases) | Sessions |",
        "|---|---:|",
    ]
    for sequence, count in phase["sequence"].most_common(6):
        lines.append(f"| {' → '.join(sequence) if sequence else '—'} | {count} |")
    top_two = sum(count for _, count in phase["sequence"].most_common(2))
    lines += [
        "",
        f"The two most frequent sequences cover {top_two}/{n} = {pct(top_two, n)} of sessions. "
        "The sequence is descriptive of the phase classifier's own call order; it is not a forecast.",
        "",
        "### Legs (rated sub-windows)",
        "",
        "| Leg | Window (UTC) | Range (pts) | Net (pts) | Eligible minutes | Spikes |",
        "|---|---|---|---:|---:|---:|",
    ]
    for module in MODULES:
        stat = stats_by_module[module]
        skip = module not in legs
        lines.append(
            f"| {TITLES[module]} | {WINDOWS[module]} | {stats(stat['range_pts'])} | "
            f"{stats(stat['net_pts'])} | {stat['eligible_minutes']}"
            f"{' (excluded)' if skip else ''} | {stat['spikes']} |"
        )
    lines += [
        "",
        f"Rated legs: **{len(legs)} of {len(MODULES)}** windows — `1425_close` carries 0 eligible "
        "minutes (the `865–869` settlement ramp), so its range and net are measured and published "
        "but never enter a rate denominator (chapter 7 records this as parked).",
        "",
        "> Source: `findings/*_event_data.json` → `phase.windows`, `phase.result` (flow, priming, "
        "spike, post, residual, sequence, normalizer), `modules.<key>`; "
        "`event_data/normalized/<module>/*.json` → `measurements`.",
        "",
    ]
    return lines
