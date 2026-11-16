# PLAN 2 of 3 — the analysis TOOL: vertical lines, measurement, templates

**Status: PLAN ONLY. Nothing built.**

**Scope:** the vertical-line instrument as a **tool in its own right** — not a chart feature. How it
is modelled, how it measures, how templates work, and **how it stays extensible** as more tools
arrive (the user expects more tools on top of these charts over time).

**Read with:** `PLAN1_CHART_RENDERING.md` (the canvas it sits on), `PLAN3_TECHNOLOGY_AND_STATE.md`
(where state lives, how the agent reads it back).

---

## 1. What the user actually asked for (verbatim intent)

> **SUPERSEDED IN PART — see `PLAN4_AGREED_AND_GAPS.md`.** The interval-difficulty rating in §4 of
> this document was wrong: the x axis is already a clock, so an interval is `b - a` and the line's
> position IS the time. `PLAN4` §2 is the corrected version. The `role` model, the template format
> and the market-plugin finding below still stand.

From `Restructure 2.0.md`:

> create a vertical line that crosses over all the selected graphs and to be able to create multiple
> lines in order to fragment the graph. Example: 3 vertical lines at 9:50, 10:00 and 10:10 — two
> delimit the event, the third sits where the peak happens. **Ask: measure the average tick spike at
> 10:00, knowing the other two lines delimitate it.**

> saving the vertical lines so we can make pre-made templates that we can open or load from disk.

> either through saving the file or live reload — any option is welcomed.

**Three distinct capabilities hide in that paragraph**, and conflating them is the main design risk:
1. **Lines exist and are shared across panes** (geometry).
2. **Lines have roles** (delimiter vs marker) — that is what makes "the peak is between the other two" computable.
3. **The measurement result must reach the agent** without screenshots (state export).

---

## 2. The model — the whole tool in one object

```js
model = {
  schema: "miniend.lines/1",
  domain: {t0, t1},                                  // shared x, ms UTC (one per chart)
  days:   ["2026-07-30", ...],                       // which dates are on screen (Plan 3)
  lines: [
    {id:"L1", t:"09:50", role:"delimiter", label:"leg start", color:"#888"},
    {id:"L2", t:"10:10", role:"delimiter", label:"leg end",   color:"#888"},
    {id:"L3", t:"10:00", role:"marker",    label:"peak",      color:"#d33"}
  ],
  measure: {between:["L1","L2"], peak:"L3", unit:"ticks"}
}
```

**Why `role` is the load-bearing field:** without it, three lines are three decorations. With it, the
machine knows *"L1 and L2 delimit, L3 is the extremum inside them"* — which is exactly the sentence
the user wrote. **Role is what turns a drawing into a measurement.**

**Roles (closed set, extensible):** `delimiter` (bounds an interval) · `marker` (extremum/point of
interest) · `reference` (a level or event, e.g. a round hour or a session open).

---

## 3. Geometry: one line, every pane

| requirement | mechanism |
|---|---|
| a line at 10:00 lands at 10:00 on **all** days despite different price ranges | **shared `xScale`, independent `yScale` per pane** |
| dragging any instance moves all | one `lines[]` array; drag mutates `lines[i].t`; one `requestAnimationFrame` redraws every pane |
| no drift between panes | there are no per-pane copies to drift |
| snap | 1 minute — the store's grain (`bars_1min`); sub-minute implies precision that is not there |
| which days? | `model.days` is the **only** input; it is the same list that produced the panes |

**Critical library finding (verified via docs search, not memory):** **no mainstream JS chart library
ships draggable vertical lines.** Evidence:
- Lightweight Charts: `createPriceLine` is a **horizontal** price line; dragging a custom line
  **requires a plugin** (their own issue #1086: *"We recently introduced the ability to write
  plugins… allowing users to extend the functionality without adding it to the core"*).
- ECharts: `markLine` is declarative; **draggable markLines require custom mouse-event code**
  (their issue #11059 and multiple "how do I drag this" threads are unresolved by config alone).
- Chart.js: needs `chartjs-plugin-crosshair` **plus** custom drag handling.
- uPlot: no annotation layer at all; everything is a plugin.

**So the line tool is custom code in every option.** That is the single most important fact for
Plan 3's technology choice: **we are not choosing a library that gives us lines; we are choosing the
best canvas to draw our own lines on.** Prefer the library that makes *custom drawing* cheapest.

---

## 4. Measurement: the interval between lines

**Units first (measured, not assumed):** NQ tick = **0.25 pt**. `ticks = points / 0.25`; `$ = ticks × $5`
($20/point). **0 of 19,161 closes off the 0.25 grid; 9,536 off a 0.50 grid.** Dollars are annotation
only, never the measurement.

**Worked example (the user's own): 09:50 → 10:10, peak at 10:00**

| quantity | value/derivation |
|---|---|
| `duration_min` | 20 |
| `ticks_before_peak` | Σ ticks over `[09:50, 10:00)` |
| `ticks_after_peak` | Σ ticks over `[10:00, 10:10]` |
| `side_of_peak` | `sign(peak − midpoint)` → "which side of the peak did the move happen" |
| `peak_ratio_vs_interval` | peak move ÷ mean interval move |
| `order_flow_at_peak` | `delta`, `cvd` slope, `book_imbalance_0_5` at the marker bar |
| `baseline` | which baseline produced the spike at the peak (`hour_slot` / `trailing`) |

**The last two rows are what no other proposal had.** `bars_1min` has **25 columns, 0 nulls** —
`delta`, `cvd`, `buy/sell volume`, `book_imbalance_0_5`, `spread`, `liquidity_score_0_10`. A tick
measurement without `delta`/`cvd` beside it is **a direction with no cause**. And `baseline` is what
stops a round-hour artifact (13:30 = 2.34×, 14:00 = 1.90×) from being read as a peak.

**Where computed: Python, only.** The browser sends `{lines, days}`; Python returns the measurement;
the browser displays it. **One implementation, one number** — no JS/Python drift to reconcile. (This
is the one place I depart from proposal A, which recomputes in JS and flags drift.)

---

## 5. Templates — the "don't drag the same lines every time" requirement

```json
// chart/templates/<name>.json   — plain files: git-trackable, agent-readable, user-editable
{
  "schema": "miniend.line_template/1",
  "name": "open_drive_10am",
  "section": "09-10am",
  "domain": {"t0": "09:30", "t1": "10:30"},
  "lines": [
    {"id":"L1","t":"09:50","role":"delimiter","label":"leg start"},
    {"id":"L2","t":"10:10","role":"delimiter","label":"leg end"},
    {"id":"L3","t":"10:00","role":"marker","label":"peak"}
  ],
  "measure": {"between":["L1","L2"], "peak":"L3", "unit":"ticks"}
}
```

**Why files and not `localStorage`:** the whole point is that **the agent reads the same thing the
user sees**. Browser storage is invisible to a file-based agent. A template must be a file or it
cannot be shared between the human and the assistant.

**Loading over `file://` — the measured constraint (Plan 3 has the proof):** `fetch()` of a local
file **is blocked** (verified in Chrome: `TypeError: Failed to fetch`, even with
`--allow-file-access-from-files`; the same request over `http://` succeeds). So:
- **Emit-time:** the template library is **inlined** into the page as a `<select>` → works on double-click.
- **Edit-time:** a change **downloads** a `.json` the user drops in `templates/` → next emit picks it up.
- **With a server:** templates load live and save directly (Plan 3, optional phase).

**Template rules:**
- A template is **positions + roles + measure spec**, never data.
- Templates are **section-scoped by default** (`"section": "09-10am"`) but may be `global` if the
  same shape recurs across sections — that is a *decision*, recorded in the file, not a guess.
- Loading a template **replaces** the line set, never merges (no duplicate-line ambiguity).

---

## 6. Extensibility — how more tools arrive without a rewrite

**The rule: a tool is a plugin over the same three primitives — model, render, measure.**

```
chart/tools/
  lines.py        # THIS tool: model + draw + measure
  <next>.py       # a future tool (e.g. "shade a regime", "compare two days")
```

Each tool declares the same four things:

```python
TOOL = {
  "id": "lines",
  "version": 1,
  "model_schema": "miniend.lines/1",
  "requires": ["bars", "baselines"],     # payload keys
  "state_keys": ["lines", "measure"],    # what it adds to state.json
  "measure": measure_lines,              # python, authoritative
}
```

**What this buys:**
- Adding a tool = **one file + one registry line**. No existing tool changes.
- Two tools can be on screen at once only if their `state_keys` don't collide (enforced at load).
- The agent reads **one** `state.json` containing every active tool's state — no per-tool protocol.

**What it does NOT buy (be honest):** two tools that both want to own "the x cursor" must agree on
one owner. Declare that in the registry: `"owns": ["x_cursor"]`. A collision is a load-time error,
not a mysterious interaction bug.

---

## 7. Build order (this plan's part)

| # | step | gate |
|---|---|---|
| 1 | `model` + `lines[]` + shared `xScale`, independent `yScale` | a line at 10:00 lands at 10:00 on 17 panes |
| 2 | drag → mutate `lines[i].t` → all panes follow in one frame | drag in pane 7 moves the line in pane 1 |
| 3 | `role` field + closed role set | three lines with roles serialize to `miniend.lines/1` |
| 4 | measure endpoint: Python only, ticks, `side_of_peak`, order flow, `baseline` | same input twice → **byte-identical** output |
| 5 | template inline-select + download-on-edit | save → re-emit → the same lines reappear |

---

## 8. Open questions for this plan

1. **Who owns measurement — Python or JS?** Plan says Python only (one number). Proposal A said JS with
   drift flagging. **This is the main contested point.**
2. **Does a template belong to a section or is it global?** Default section-scoped, `global` on purpose.
3. **What is the second tool?** The user expects more. Naming it now would shape the registry; not
   naming it risks designing for an imaginary one. **Recommendation: build `lines` first, keep the
   registry, add tool #2 when there is a real second question.**
4. **Should `marker` lines be draggable, or click-to-place only?** A peak that the user drags off the
   actual peak silently corrupts the measurement — consider **snap-to-extremum** for markers.