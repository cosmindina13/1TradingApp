# PLAN 7 — Analysis Tool Prototype: IMPLEMENTATION PLAN

**Status: READY TO BUILD.**
**Date: 2026-11-16**
**Scope: the spike-chart prototype only — `1-230pm` + `12-1pm`, two sections.**

**Supersedes for execution:** `PLAN4_AGREED_AND_GAPS.md` §7 (build order) — this
document is the worker-followable version. PLAN4 still wins on *decisions*;
this wins on *steps, files and gates*.

**Read first (in this order, nothing else):**
1. `architecture/ARCHITECTURE.md` — navigation doctrine
2. `plans/PLAN4_AGREED_AND_GAPS.md` — the agreed decisions (§1–§4) and the
   resolved file-write test (§6.1)
3. `chart_test/file_write_test.html` — the PROVEN write harness; copy its
   `save()` pattern verbatim

---

## 0. What is already proven (do not re-test)

| Question | Answer | Evidence |
|---|---|---|
| Can a page save a file from `file://`? | ✅ **YES** | `state_test.json` landed in Downloads |
| Does `POST /api/state` work? | ✅ **HTTP 200** | `chart_test/serve_state.py` |
| Does CORS work from a `file://` origin? | ✅ **200**, `allow-origin: *` | `OPTIONS` with `Origin: null` |
| Is npm required for LWC? | ❌ **No** | ESM bundle, 189,919 B, HTTP 200 from unpkg |
| Live LWC versions | **lightweight-charts 5.3.0**, **vertical-line plugin 1.0.1** | `npm view` |
| Is the Plotly CDN usable? | ❌ **HTTP 403** | `cdn.plot.ly` blocked on this rig |

**Do not re-derive any of these. They are settled.**

---

## 1. The one-paragraph spec

A single HTML page that renders **N stacked panes** (one per selected session),
all sharing one **time x-axis**. The user drags **vertical lines** across every
pane simultaneously. Lines carry a **role** (`delimiter` / `marker` /
`reference`). The page measures the interval between two delimiters and the
position of a marker relative to them, then **saves the whole thing as one JSON
file** the agent can read.

**The page is the artifact. The JSON is the interface.**

---

## 2. Locked decisions (do not re-open)

| # | Decision | Value |
|---|---|---|
| D1 | Canvas | **Lightweight Charts 5.3.0** |
| D2 | Line plugin | **`@tradingview/lwc-plugin-vertical-line` 1.0.1** |
| D3 | Line sync | `timeChanged()` → `setTime()` on every pane |
| D4 | Snap | **1 minute** — the store's grain; sub-minute implies precision that is not there |
| D5 | X axis | **clock** (UTC minutes-of-day), never pixel or index |
| D6 | Y axis | **independent per pane**, shared x |
| D7 | Measurement | **Python only** — one implementation, one number |
| D8 | Units | `ticks = points / 0.25`; dollars are annotation only |
| D9 | State schema | `miniend.state/1` — **one schema for state and templates** |
| D10 | Template | state **minus** `measurements` **plus** `name` |
| D11 | Save | try `POST /api/state`; on failure, download `state.json` |
| D12 | Sections | **1-230pm + 12-1pm only** |
| D13 | Data source | bars from `replaydata.duckdb` (read-only); spikes from each section's `findings/` JSON |
| D14 | Migration | **none before the prototype is judged** |

---

## 3. The state schema (the contract between page and agent)

```json
{
  "schema": "miniend.state/1",
  "generated_at_utc": "2026-11-16T04:30:00Z",
  "section": "1-230pm",
  "days": ["2026-07-30", "2026-08-03"],
  "lines": [
    {"id": "L1", "t": "13:20", "role": "delimiter", "label": "leg start"},
    {"id": "L2", "t": "13:40", "role": "delimiter", "label": "leg end"},
    {"id": "L3", "t": "13:30", "role": "marker",    "label": "peak"}
  ],
  "measure": {"between": ["L1", "L2"], "peak": "L3", "unit": "ticks"},
  "measurements": {
    "m1": {"duration_min": 20, "ticks_before_peak": 61, "ticks_after_peak": 44,
           "side_of_peak": "before", "peak_ratio_vs_interval": 1.42}
  }
}
```

**Template = this minus `measurements`, plus `name`.** One parser, no drift.

**Role is load-bearing:** without it, three lines are three decorations. With
it, the machine knows *"L1 and L2 delimit, L3 is the extremum inside them"* —
which is exactly the user's sentence.

---

## 4. The data contract

### 4.1 `1-230pm` — already emitted, verified

`1-230pm_open/chart/1230_chart_payload.json` (**28.8 KB** on disk; the builder
prints 24.5 KB as the pre-serialization payload size — both far under budget):

```
schema, section, instrument, window{minutes_of_day:[780,870], utc, half_open, expected_bars},
spike_rule{x:1.3, baseline, scope}, sessions, focus,
minutes[91], dropped[3], series[17]
series[i] = {date, bars[], close[], volume[], spike_minutes}
```

**This is the exact shape the prototype consumes.** Do not re-shape it.

### 4.2 `12-1pm` — needs an emitter

`12-1pm_open/reports/event_1200_events.json` is a **date-keyed dict**
(`{"2026-07-30": {...}, ...}`), not a series list. The prototype needs the same
payload shape as 1-230pm.

**Build `12-1pm_open/chart/build_1230_payload.py`** (name it for what it does:
emit the same payload shape for the 12:00–13:00 window). Bars come from
`replaydata.duckdb` exactly as 1-230pm does.

---

## 5. Stages — each is ONE worker brief

Ordered cheapest-first so a free-tier cutoff leaves a clean resume point.
**Every stage ends with a mechanical gate the supervisor re-runs.**

| # | Stage | Worker | Deliverable | Gate |
|---|---|---|---|---|
| **1** | **Vendor the libraries** | `dex` | `chart/vendor/lightweight-charts.production.mjs` + `lwc-plugin-vertical-line.js` | both files exist, non-zero; page loads with no console error |
| **2** | **12-1pm payload emitter** | `dex` | `12-1pm_open/chart/build_1200_payload.py` + `1200_chart_payload.json` | same top-level keys as 1-230pm; 17 series; 60 bars each; < 250 KB |
| **3** | **Static spike chart** | `traderwork` | `chart/spike_chart.html` — 17 panes, one per date, from the payload | 17 panes render; shared x; each pane's y independent; payload < 250 KB |
| **4** | **Draggable line + roles** | `traderwork` | `chart/spike_chart.html` — N lines, `role` field, cross-pane sync | drag in pane 1 → same time in all 17; `lines[]` serializes to `miniend.state/1` |
| **5** | **Measure + save** | `traderwork` | `chart/measure.py` + `save()` in the page | `[L1,L2)` → `duration_min`; marker side; **same input twice → byte-identical** JSON; file lands |
| **6** | **Template round-trip** | `dex` | template select + save | save → re-emit → the same lines return |
| **7** | **Prove green** | `traderwork` | — | both sections load; drag works; state file validates against the schema |

**Total: 7 stages.** Stages 1–2 are mechanical and cheap. Stage 3 is the
first real test of the canvas. Stage 4 is the interaction. Stage 5 is the
measurement. Stages 6–7 are polish and proof.

---

## 6. Stage briefs (self-contained — copy verbatim)

Every brief carries the standard header:

```
Task: <one line>
Read first: architecture/ARCHITECTURE.md + plans/PLAN4_AGREED_AND_GAPS.md
Do: <numbered steps>
Acceptance: <exact command + expected output>
Scope: may edit <paths>
```

### Stage 1 — Vendor the libraries (`dex`)

```
Task: Vendor lightweight-charts 5.3.0 and the vertical-line plugin 1.0.1 into the repo.
Read first: plans/PLAN4_AGREED_AND_GAPS.md §7 (library decision)
Do:
1. mkdir -p TradingTools/miniend/scripts/1-230pm_open/chart/vendor
2. Download https://unpkg.com/lightweight-charts@5.3.0/dist/lightweight-charts.production.mjs
   to chart/vendor/lightweight-charts.production.mjs
3. Download the vertical-line plugin ESM from unpkg
   (@tradingview/lwc-plugin-vertical-line@1.0.1) to chart/vendor/vertical-line.js
   plus its one dependency (fancy-canvas) if it is not bundled.
4. Write chart/vendor/README.md recording: exact versions, URLs, SHA256 of each file,
   and the date. This is the provenance record — a future reader must be able to
   re-fetch byte-identical files.
Acceptance:
  ls -la TradingTools/miniend/scripts/1-230pm_open/chart/vendor/   # 3 files, non-zero
  sha256sum the vendored files and confirm they match README.md
Scope: may edit 1-230pm_open/chart/vendor/**
```

### Stage 2 — 12-1pm payload emitter (`dex`)

```
Task: Emit the same payload shape as 1-230pm for the 12:00-13:00 window.
Read first: 1-230pm_open/chart/build_1230_chart.py (the shape to copy)
           1-230pm_open/chart/1230_chart_payload.json (the target shape)
Do:
1. Write 12-1pm_open/chart/build_1200_payload.py mirroring build_1230_chart.py but
   with X0_MIN=720, X1_MIN=780 (12:00-13:00), 60 bars/date, 17 dates.
2. Emit 12-1pm_open/chart/1200_chart_payload.json.
3. Keep the same top-level keys: schema, section, instrument, window, spike_rule,
   sessions, focus, minutes, dropped, series.
4. Read bars from TradingTools/data/replaydata.duckdb (bars_1min, NQ), read-only.
Acceptance:
  python 12-1pm_open/chart/build_1200_payload.py    # exit 0
  - 17 series, 60 bars each
  - window.minutes_of_day == [720, 780]
  - file < 250 KB
Scope: may edit 12-1pm_open/chart/**
```

### Stage 3 — Static spike chart (`traderwork`)

```
Task: Render 17 stacked panes of the 1-230pm spike data, no interaction yet.
Read first: 1-230pm_open/chart/1230_chart_payload.json
           chart_test/file_write_test.html (the proven save() pattern)
Do:
1. Write 1-230pm_open/chart/spike_chart.html — a single self-contained page.
2. Load the vendored ESM bundle from ./vendor/.
3. Create 17 panes (one per session date), stacked vertically, SHARING one time
   x-axis. Each pane: close-price line + volume histogram.
4. Embed the payload inline as a <script type="application/json"> block
   (fetch() of a local file is blocked on file:// — verified).
5. Mark spike minutes distinctly (e.g. a dot or a lighter bar) using each
   series' spike_minutes array.
Acceptance:
  open the page in a browser
  - 17 panes visible, one per date
  - all panes share the same x range (13:00-14:30)
  - each pane's y-axis is independent (different price ranges)
  - no console errors
  - total page < 400 KB
Scope: may edit 1-230pm_open/chart/spike_chart.html
```

### Stage 4 — Draggable lines with roles (`traderwork`)

```
Task: Add N draggable vertical lines that move across all panes together.
Read first: 1-230pm_open/chart/spike_chart.html (your Stage 3 output)
           plans/PLAN4_AGREED_AND_GAPS.md §1-§3 (the model)
Do:
1. Use the vendored vertical-line plugin. Create ONE line; subscribe to its
   timeChanged() event.
2. On timeChanged(), call setTime() on every other pane's line instance.
3. Extend to N lines. Each line carries: id, t (HH:MM), role, label.
4. roles: delimiter | marker | reference. Closed set, extensible.
5. Snap to 1 minute (the store's grain).
6. Add a "state" panel showing the live lines[] array as JSON.
Acceptance:
  - drag a line in pane 1 -> the same clock time in all 17 panes
  - drag in pane 9 -> same behaviour (no per-pane drift)
  - the state panel shows valid miniend.state/1 JSON with lines[] and roles
Scope: may edit 1-230pm_open/chart/spike_chart.html
```

### Stage 5 — Measure and save (`traderwork`)

```
Task: Compute the interval measurement in Python and save the state file.
Read first: plans/PLAN2_ANALYSIS_TOOL_LINES.md §4 (what to measure)
Do:
1. Write 1-230pm_open/chart/measure.py:
   measure_interval(bars_by_date, lines, measure_spec) -> dict
   Returns: duration_min, ticks_before_peak, ticks_after_peak,
            side_of_peak, peak_ratio_vs_interval, baseline
   ticks = points / 0.25. Pure function: same input -> byte-identical output.
2. In the page, implement save():
     try POST http://127.0.0.1:8765/api/state
        ok     -> "saved (server)"
        refused -> download state.json
   Use the exact pattern from chart_test/file_write_test.html.
3. Wire "measure" to POST the lines + days to a small local endpoint OR compute
   in-page for the prototype (Stage 5 may compute in JS if Python is not wired
   yet — record which one you chose in the page header).
Acceptance:
  - drag lines, click measure -> a measurements object appears
  - the same line positions twice -> byte-identical measurements
  - save produces state.json with schema miniend.state/1
  - state.json validates against the schema in PLAN7 §3
Scope: may edit 1-230pm_open/chart/**
```

### Stage 6 — Template round-trip (`dex`)

```
Task: Templates — the same schema minus measurements, plus a name.
Read first: plans/PLAN4_AGREED_AND_GAPS.md §3
Do:
1. Add a template <select> to the page, populated from chart/templates/*.json
   inlined at emit time (fetch is blocked on file://).
2. Add "Save as template" — downloads <name>.json with:
   schema, name, section, days, lines, measure   (NO measurements)
3. Loading a template REPLACES the line set (never merges).
Acceptance:
  - save a template -> file appears with the 6 keys above
  - reload the page, pick the template -> the same lines return at the same times
  - no duplicate lines after load
Scope: may edit 1-230pm_open/chart/**
```

### Stage 7 — Prove green (`traderwork`)

```
Task: Final acceptance for the prototype.
Do:
1. Run both payload emitters: 1-230pm (existing) and 12-1pm (Stage 2).
2. Load the page for each section.
3. Drag three lines, measure, save, reload, confirm the lines return.
4. Record in 1-230pm_open/docs/PROTOTYPE_ACCEPTANCE.md:
   - which stages passed, with the exact command and output
   - any stage that failed and why
Acceptance:
  - both sections render 17 panes
  - drag + measure + save + reload works end to end
  - the state file validates against miniend.state/1
Scope: may edit 1-230pm_open/docs/**
```

---

## 7. What is explicitly OUT of scope

| Deferred | Why |
|---|---|
| The other 4 sections (07-09, 09-10, 10-11, 11-12) | Prototype first; add variants only if the interaction is proven |
| Migrating `global_processed.duckdb` tables | They are empty; the prototype reads bars + findings JSON directly |
| Variant 1 (all 6 sections, one window) | Needs all sections; that is the *next* phase |
| Variant 2 (one section × many days, templates) | Stage 6 proves the template mechanism; full Variant 2 waits |
| Live reload / reverse channel | `serve_state.py` exists; the reverse channel is PLAN4 §6.5, not now |
| Deleting any JSON | Never on suspicion |
| `miniend serve` as a product | 60 lines exist for the prototype; productize later |

---

## 8. Open questions — resolved with defaults (workers do NOT decide these)

| Question | Default | Rationale |
|---|---|---|
| **What is "the peak"?** | **Largest 1-min tick move inside the interval**; volume as secondary annotation | PLAN4 §6.2 recommendation; matches "spike" and the store has both |
| **How do we test a canvas?** | **The payload/state JSON is the artifact** — assert schema, row counts (90/day), byte size, and that every line's `t` resolves to a real bar | PLAN4 §6.3: a canvas has no assertions, the payload does |
| **Snap 1-min or 15-sec?** | **1 minute** | The store's grain; 15s would imply precision the analysis does not have. 15s data stays a separate evidence stream |
| **Measure in JS or Python?** | **Python is authoritative** (`measure.py`); Stage 5 may compute in-page for the prototype but must record which it chose | One implementation, one number — no JS/Python drift |
| **Template scope** | **Section-scoped** (`"section": "1-230pm"`); may be `global` only when recorded in the file | PLAN4 §6.9 |
| **Marker lines draggable?** | **Yes, but they snap to the nearest local extremum** | A marker dragged off the real peak silently corrupts the measurement (PLAN2 §8.4) |

---

## 9. Risks and kill tests

| Risk | Kill test | If it fails |
|---|---|---|
| LWC bundle won't load from `file://` | Stage 1 + open the page | Fall back to Plotly (vendor its bundle — CDN is 403) |
| 17 panes × 91 bars exceeds the payload budget | Stage 3 gate (< 400 KB) | Paginate per section; keep only close + volume (already dropped: open/high/low) |
| `timeChanged()` fires too often while dragging | Stage 4 — drag and watch | Throttle with `requestAnimationFrame` (one redraw per frame) |
| Cross-pane drift after many drags | Stage 4 — drag in pane 1, check pane 17 | There are no per-pane copies; drift means a bug, not a design flaw |
| Round-hour artifact (13:30 / 14:00) read as a peak | Stage 5 — check `baseline` field | Report `hour_slot` vs `trailing`; never report a trailing-baseline round-hour spike as an event |
| Free-tier cutoff mid-stage | Cheapest-first ordering | `progress.md` in the run dir; resume with a fresh worker |

---

## 10. Definition of done (the prototype)

```
1. Both sections (1-230pm, 12-1pm) render 17 stacked panes on one page.
2. Dragging a line moves it across all 17 panes at the same clock time.
3. Lines have roles; a delimiter pair + a marker produce a measurement.
4. The measurement is deterministic (same input -> byte-identical).
5. Save produces state.json; a template reload restores the same lines.
6. The payload/state JSON validates against the schemas in this plan.
7. Nothing outside 1-230pm_open/chart/**, 12-1pm_open/chart/**, and
   chart/templates/** was modified.
```

**When all seven are true, the prototype is done and the data migration can
start — not before.**