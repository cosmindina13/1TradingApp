# STAGE 4 DISPATCH PLAN — the analysis tool (spike chart prototype)

**Date:** 2026-11-16
**Owner:** Hermes (coordinator) — opencode is exhausted, Hermes subagents used instead.
**Governing docs:** `plans/ROADMAP.md` §5, `plans/plans/retired/PLAN7_PROTOTYPE_IMPLEMENTATION.md`,
`plans/retired/PLAN4_AGREED_AND_GAPS.md` (decisions only; PLAN7 wins on steps/files/gates).
**This file is the only new plan. It changes nothing already written.**

---

## 1. Measured state — what is actually true on disk (2026-11-16)

| item | measured | consequence |
|---|---|---|
| `1-230pm_open/chart/1230_chart_payload.json` | **25,084 B**, 17 sessions, `window.minutes_of_day=[780,870]`, `minutes` 91 entries, `series[i]={date,bars,close,volume,spike_minutes}` | Stage 3 has its input already. Do not re-derive. |
| `chart/vendor/` | **ABSENT** | Stage 1 (vendor LWC) is real work, not a formality |
| `12-1pm_open/chart/` | **ABSENT** | Stage 2 is a new directory |
| `12-1pm_open/reports/event_1200_events.json` | date-keyed dict, **18 keys**, subkeys `opening/reversal/close/census` | not a series list → Stage 2 must emit, not convert |
| `shared/spike_builder.py` | `build_spike_events(sessions, *, lo, hi, pre_roll, section_range=None)`; `SPIKE_X=2.0`, cross-day leave-one-out baseline, `FLOOR=0.20`, `NEAR=5`, `LEG_BARS=10`, `TOL=5`, `MIN_DAYS=2` | **the honest spike source**; used by 07-09, 09-10, 10-11 |
| `1-230pm_open/chart/build_1230_chart.py::_spike_mask` | trailing-30-bar mean, `SPIKE_X=1.3`, `SPIKE_BARS=30` | **NOT the cross-day baseline.** A trailing baseline at round hours manufactures spikes (13:30 = 2.34×, 14:00 = 1.90× are the known artifacts) |
| 1-230pm report chapter 5 | `SPIKE_RATIO = 3.0` (`pipelines/build_event_data.py:99`), cross-day | three spike numbers in one section: 1.3 trailing, 2.0 cross-day, 3.0 report |
| `12-1pm_open/run_section.py` | `STAGES = {events, moves}`, `REPORT_EVIDENCE` explicit pairs, `--date/--check/--only` | a chart emitter must NOT become a stage; it is a `chart/` builder called by hand, as in 1-230pm |
| `chart_test/file_write_test.html` + `serve_state.py` | proven: Blob download ✅, `showSaveFilePicker` ✅, `POST /api/state` 200 ✅ | save path is settled; copy the `save()` pattern verbatim |
| unpkg `lightweight-charts@5.3.0` | HTTP **200** reachable from this rig | Stage 1 can download |

**Three-way spike disagreement is the one thing this plan adds.** PLAN7 says
"spike evidence comes from each section's `findings/` JSON" — true, but 1-230pm's
*chart* payload spike_minutes come from a **trailing** baseline at 1.3×, while the
report and the shared builder use **cross-day** at 2.0/3.0×. Shipping the chart on
1.3× would draw the round-hour artifacts as events — the exact failure PLAN1 §5
forbids. **Resolution (decision D15 below): the prototype chart reads the
cross-day mask, never the trailing one.**

---

## 2. Decisions this plan locks (workers do not decide these)

| # | decision | value |
|---|---|---|
| D1–D14 | as PLAN7 §2 | unchanged |
| **D15** | **spike mask source** | `shared/spike_builder.build_spike_events` (cross-day, leave-one-out, `SPIKE_X=2.0`). The payload carries `baseline:"hour_slot"` and a `baseline_note`. The trailing 1.3× mask stays in the existing plotly chart, untouched. |
| **D16** | **each line carries its resolved bar + value** | `{id, t, role, label, bar:{ts, close, volume, delta, cvd}}`. Without the value the agent re-queries; with it the state file is self-contained. Re-query stays possible because `days[]` is in the same file. |
| **D17** | **two independent selections** | `measure.between = [id,id]` (the interval) and `measure.peak = id` (the marker). The peak is NOT required to sit inside the interval — PLAN4's own worked example puts the 10:00 marker between 09:50 and 10:10, but nothing forces it. |
| **D18** | **no peak snapping in v1** | the marker snaps to 1 minute like every other line. A "snap to local extremum" is a *reading* the page can offer later, never a silent correction of where the user dropped the line. A tool that moves your line is lying about where you put it. |
| **D19** | **the JSON, not the canvas, is the test** | PLAN4 §6.3. Gates assert schema, row counts, byte size, and that every `t` resolves to a real bar. |

---

## 3. Work breakdown — 8 tasks, medium-sized, run 2 at a time

Ordered cheapest-first so a free-tier cutoff leaves a clean resume point.
Every task has a mechanical gate. **No task may start before its predecessor's gate is green.**

### W1 — vendor the libraries
**Creates:** `1-230pm_open/chart/vendor/{lightweight-charts.production.mjs, vertical-line.js, README.md}`
**Do:** download LWC 5.3.0 + `@tradingview/lwc-plugin-vertical-line` 1.0.1 from unpkg (both HTTP 200, reachable), plus `fancy-canvas` if the plugin imports it externally. README records version, URL, SHA256, date.
**Gate:** 2 non-zero files; `sha256sum` matches README; page with `<script type="module">` importing both renders an empty chart with **zero console errors**.
**Risk:** low. Mechanical.

### W2 — 12-1pm payload emitter
**Creates:** `12-1pm_open/chart/build_1200_payload.py`, `12-1pm_open/chart/1200_chart_payload.json`
**Do:** mirror `build_1230_chart.py` structure exactly (same top-level keys, same `minutes`-once trick, same budget assert). `X0_MIN, X1_MIN = 720, 780`; 60 bars/date; 17 dates via `shared.population.usable_sessions`; bars from `replaydata.duckdb` **read-only**. Spike mask from `shared.spike_builder` with `lo=time(12,0), hi=time(13,0), pre_roll=time(11,30)` — **not** the trailing mask.
**Gate:** `python 12-1pm_open/chart/build_1200_payload.py` exit 0; `len(series)==17`; every series `bars==60`; `window.minutes_of_day==[720,780]`; file < 250 KB; `baseline` field present.
**Risk:** medium — 12-1pm has no chart dir and no emitter precedent; the spike_builder call signature has no defaults on purpose.

### W3 — the payload contract + validator (the test harness)
**Creates:** `1-230pm_open/chart/payload_contract.py` (pure stdlib) + `1-230pm_open/tests/test_payload_contract.py`
**Do:** one `validate(payload) -> list[str]` used by BOTH sections' emitters and by pytest. Checks: top-level keys; `len(minutes)==expected_bars+1`; per-series `bars==expected_bars`; every `spike_minutes` entry is in `minutes`; every non-null `close` sits on the 0.25 grid (measured: 0/19,161 off-grid); `payload_kb < 250`; `baseline` is `hour_slot` or `trailing` and, if `hour_slot`, names the population.
**Gate:** `pytest 1-230pm_open/tests/test_payload_contract.py -q` all pass against the **existing** 25 KB 1-230pm payload (it must pass today, unmodified).
**Risk:** low. This is the artifact that makes a canvas testable.
**Depends on:** nothing (can run parallel with W1).

### W4 — static spike chart
**Creates:** `1-230pm_open/chart/spike_chart.html`
**Do:** single self-contained page; import vendored ESM via `<script type="module">`; 17 panes stacked, shared time x-axis (LWC `createChart` with `timeScale` synced manually over a common domain — 17 separate charts sharing a domain array, NOT one chart with 17 series, because y must be independent per pane); close line + volume histogram per pane; payload inlined as `<script type="application/json" id="payload">` (fetch on `file://` is blocked — proven); spike minutes drawn distinctly.
**Gate:** page loads from `file://`; 17 panes; all share the 13:00–14:30 domain; y differs per pane; zero console errors; page < 400 KB.
**Risk:** medium. First real canvas test.
**Depends on:** W1, W3.

### W5 — draggable lines with roles + state panel
**Creates:** same file (edit), plus `1-230pm_open/chart/state_schema.json` (`miniend.state/1` JSON Schema draft-07)
**Do:** N lines via the vendored plugin, each `{id,t,role,label}`; roles closed set `delimiter|marker|reference`; snap 1 minute; `timeChanged()` → `setTime()` on every other pane (throttle with `requestAnimationFrame`); a "state" panel showing live `miniend.state/1` JSON with `lines[]` and resolved `bar` per D16.
**Gate:** drag pane 1 → identical clock time on all 17; drag pane 9 → same (no per-pane drift); state panel validates against `state_schema.json`; a delimiter pair + a marker serialize with `measure.between`/`measure.peak`.
**Risk:** medium-high. `timeChanged()` volume while dragging is the known hazard.
**Depends on:** W4.

### W6 — measure.py (Python, authoritative) + save()
**Creates:** `1-230pm_open/chart/measure.py`, `save()` block in the page
**Do:** `measure_interval(bars_by_date, lines, measure_spec) -> dict` returning exactly `{duration_min, ticks_before_peak, ticks_after_peak, side_of_peak, peak_ratio_vs_interval, baseline, n_dates}`; `ticks = points / 0.25`; pure function; half-open `[a,b)` per D4/PLAN4 §2. Page `save()`: try `POST http://127.0.0.1:8765/api/state`, on refusal download `state.json` — copy `chart_test/file_write_test.html` verbatim. v1 computes in Python **offline** (page posts lines; agent runs measure) — record the choice in the page header.
**Gate:** `[13:20,13:40)` on the 1-230pm payload → `duration_min == 20`; same input twice → **byte-identical** JSON; `pytest` case asserting the 0.25 grid and the half-open boundary; save produces a file whose `schema == "miniend.state/1"`.
**Risk:** low-medium. Pure Python, easily tested.
**Depends on:** W3, W5.

### W7 — template round-trip
**Creates:** `1-230pm_open/chart/templates/` + load/save-template in the page
**Do:** template `<select>` populated from `templates/*.json` inlined at emit time; "save as template" downloads `<name>.json` = schema + name + section + days + lines + measure (**no** measurements); loading **replaces** the line set (never merges).
**Gate:** save → file has exactly those 6 keys; reload page, pick template → same lines at same times; no duplicate lines.
**Risk:** low. Polish.
**Depends on:** W6.

### W8 — prove green (acceptance)
**Creates:** `1-230pm_open/docs/PROTOTYPE_ACCEPTANCE.md`
**Do:** run both emitters; load both sections; drag 3 lines; measure; save; reload; confirm; record exact commands + output per stage, and any stage that failed with the reason.
**Gate:** the seven PLAN7 §10 conditions, each with a pasted command + output.
**Risk:** low.
**Depends on:** all.

---

## 4. Dispatch rules for this run (Hermes subagents, not opencode)

1. **Two subagents at a time, max.** Order: (W1 ‖ W3) → (W2) → (W4) → (W5) → (W6) → (W7) → (W8).
2. **Medium briefs.** Each brief carries: the task, the exact files it may touch, the gate command, and "do not re-derive what §1 measured".
3. **Self-report is not proof.** Every returned `VERIFIED:` is re-run by me at the gate command before the next task is dispatched. A subagent claiming a gate passed is a claim, not a receipt.
4. **Scope fence:** `1-230pm_open/chart/**`, `12-1pm_open/chart/**`, `1-230pm_open/tests/**`, `1-230pm_open/docs/PROTOTYPE_ACCEPTANCE.md`. Nothing else may be modified — no report, no findings, no `shared/`, no `run_section.py`.
5. **Resume point:** `runs/proto-stage4/progress.md` records each task's status so a free-tier cutoff costs one task, not the run.
6. **Data boundary:** all `*-free`-class subagents may log/train upstream. The prototype reads **no real positions, no account info** — only public NQ OHLCV from `replaydata.duckdb`. Nothing proprietary leaves the box. That is why this prototype is safe to hand to free models.

---

## 5. What this plan deliberately does NOT do

| deferred | why |
|---|---|
| the other 4 sections | prototype first; a variant only if the interaction is proven |
| migrating `global_processed.duckdb` (11 tables, empty but `section_findings`) | PLAN7 D14 — migrate after the interaction is judged |
| Variant 1 (6 panes, one window) | needs all sections |
| the reverse channel (agent → page `commands/*.json`) | PLAN4 §6.5; one-way is enough to judge the tool |
| schema `/2` migration | no `/1` file exists in the wild yet |
| undo | "reload template" is the undo |
| changing the existing 1.3× trailing plotly chart | it is a different question (intra-session shape), not wrong — just not this tool's baseline |

---

## 6. Definition of done for Stage 4

```
1. Both sections render 17 stacked panes on one page.                       (W4)
2. Dragging a line moves it across all 17 panes at the same clock time.     (W5)
3. Lines carry roles; a delimiter pair + a marker produce a measurement.    (W5,W6)
4. The measurement is deterministic — same input, byte-identical JSON.      (W6)
5. Save produces state.json; a template reload restores the same lines.     (W6,W7)
6. The payload/state JSON validates against the schemas.                    (W3,W5)
7. Nothing outside the scope fence was modified.                           (all)
8. Both payloads carry baseline:"hour_slot" and no round-hour artifact.     (W2,W3)
```

**Only when all eight hold does the data migration start — not before.**