# 1-230pm Section — EVENT_INVENTORY

**Every identifier, window, definition, threshold, and owner.**

---

## Window

| Field | Value |
|---|---|
| Directory | `1-230pm_open` |
| Window (UTC) | `13:00–14:30` |
| Minutes-of-day | `[780, 870)` half-open |
| Bars per session | 90 (1-min) |
| 15-sec bars | 360 per session (available, not used) |
| Population | 17 sessions (07-31, 08-05, 08-11 excluded — rollover) |
| Baseline | Cross-day hour-slot, leave-one-out |
| Spike threshold | 3.0× the cross-day hour-slot median |
| Settlement exclusion | 14:25–14:29 (minutes 865–869) |

---

## Modules

| Module | Window (UTC) | Minutes | Eligible minutes | Purpose |
|---|---|---|---|---|
| `1300_open` | 13:00–13:30 | 30 | 30 | First 30 minutes after 12:00 |
| `1330_mid` | 13:30–14:00 | 30 | 30 | Mid-window, contains 13:30 round hour |
| `1400_hour` | 14:00–14:25 | 25 | 25 | Contains 14:00 round hour |
| `1425_close` | 14:25–14:30 | 5 | **0** (excluded) | Settlement ramp — measured, never a rate |

---

## Phase decomposition

**Tool:** `shared/event_phase.decompose` with `PhaseWindows`:

```python
PhaseWindows(
    flow_lo=720,      # 12:00 — flow window start
    flow_hi=780,      # 13:00 — flow window end / event bar
    event_min=780,    # 13:00 — the event bar
    post_lo=781,      # 13:01 — post reaction start
    post_hi=827,      # 13:47 — post reaction end
    priming_lo=775,   # 12:55 — priming window start
)
```

**Config:** `PhaseConfig` (inherited defaults):
- `noise_frac`: 0.15
- `priming_min_frac`: 0.20
- `post_min_frac`: 0.25
- `spike_min_frac`: 0.10
- `min_pre_range_pts`: 5.0

**Status:** `unvalidated` (thresholds calibrated for 11:00 event, not 13:00).

---

## Q1 — Continuation measurement

**Question:** Does the afternoon extend or retrace the 12:00 move?

**Anchors:**
- 12:00 = close of 11:59 bar (minute 719)
- 13:00 = close of 12:59 bar (minute 779)
- 14:29 = close of 14:29 bar (minute 869)

**Falsifier:** 71% continuation (12/17 dates) measured in the plan.

**Verdict field:** `CONTINUATION` / `REVERSAL` / `FLAT`

---

## Spike measurement

**Tool:** `shared/spike_builder.build_spike_events`

**Classes:**
- `BOTH` — volume spike + structure break within 5 minutes
- `VOL_ONLY` — spike with no significant price move
- `PRICE_ONLY` — break with no spike

**Cluster tolerance:** 5 minutes
**Min sessions:** 2

---

## Consumption

**Tool:** `shared/consumption.detect_event7`

**Grades:**
- `HELD` < 50% given back
- `PARTIAL` 50–99%
- `FULL` ≥ 100%

---

## Known defects

| Defect | Impact | Mitigation |
|---|---|---|
| Settlement ramp (14:25–14:29) | 1.65× body volume | Excluded from event rates |
| Round-hour artifacts (13:30, 14:00) | 2.34× / 1.90× median | Cross-day hour-slot baseline |
| Phase config `unvalidated` | Thresholds for 11:00, not 13:00 | Interpret with caution |

---

## Files

| Path | Purpose |
|---|---|
| `run_section.py` | The only entrypoint |
| `pipelines/build_event_data.py` | Evidence stage |
| `renderers/compose_report.py` | Report renderer |
| `render_parts/report_parts_v2/c1..c8` | Chapter modules |
| `findings/<date>_event_data.json` | Per-session evidence (17 files) |
| `event_data/normalized/<module>/<date>.json` | Per-module measurements |
| `event_data/manifest.json` | Index (schema, sessions, modules) |
| `reports/1-230pm.md` | The report |
| `schemas/1-230pm_findings.schema.json` | JSON Schema for AI validation |