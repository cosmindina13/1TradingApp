## 3. Analysis tool technology + architecture

### Stack

**Decision: single-file HTML + inline JSON payload, vanilla JS + Canvas, no framework, no build step beyond a Python emitter that inlines the slice.**

- The Python side already computes everything (`bars_1min`, 19,161 NQ rows, max bucket 2026-09-15 23:59) — the browser is a *viewer*, not a compute layer. A framework buys nothing and costs a toolchain.
- Canvas over SVG/DOM: N stacked panes × 90–390 bars each is thousands of nodes in SVG; one canvas per pane, one shared draw loop, 60fps dragging, zero dependency.
- Vanilla JS keeps the file openable in five years with no `npm install` and no supply-chain surface.
- One stack, one path: `python emits HTML -> human opens file:// -> AI reads the JSON sidecar`. No second runtime to keep alive.

**The `file://` constraint is the load-bearing decision, so it is resolved explicitly.** Over `file://` a browser blocks `fetch()` of local JSON (opaque origin, CORS) and blocks ES module imports (`type="module"` needs a real origin). Two honest routes exist: a tiny local server, or inline-the-payload. **We choose inline.**

- A local server means a second process the human must start and keep alive; it dies with the terminal and the tool becomes "broken" at the worst moment. Rejected.
- So the emitter writes one HTML file with a single `<script id="payload" type="application/json">` block. `JSON.parse(document.getElementById('payload').textContent)` — no fetch, no modules, works on double-click.
- **This does not recreate the rejected 4.9 MB blob.** `07-09am_open/reports/section_overlay_2026-09-15_avgvol.html` was 4.9 MB because it inlined *every bar of every day at full fidelity*; the human called it unreadable and it was. The 50 KB `07-09am.html` is the shape we keep.
- **Payload budget: ≤ 250 KB inline JSON per page, hard fail at 400 KB.** Concretely: only the selected window (default 13:00–14:30 UTC — the window that has 90/90 bars on ALL 17 usable dates, zero gaps) for only the checked days, at 1-minute resolution, fields trimmed to `{t, o, h, l, c, v, tick_delta}`. 17 days × 90 bars × ~70 bytes ≈ 107 KB. Anything larger is a request to narrow the window, never a reason to inline more.
- If a future view genuinely needs full-fidelity ticks, that view gets a server; it does not get a bigger inline blob.

### (a) Shared vertical lines across per-day stacked charts

One line model, N panes, one transform.

```js
const model = {
  domain: { t0, t1 },        // shared x domain, ms UTC, identical for all panes
  panes: [ {day, yMin, yMax, canvas, yScale} ],   // y differs per day
  lines: [ {id, t, label, color, scope} ]         // ONE array, shared
};
```

- **Shared x, independent y.** Every pane maps time through the *same* `xScale(domain)`; price maps through its own `yScale`. That is what makes a vertical line at 10:00 land at 10:00 on all 17 days even though each day traded a different range. One transform, one source of truth.
- **Draw once, appears everywhere.** Interaction mutates `model.lines[i].t` only; the render loop walks every pane and strokes the same array. No per-pane line copies, therefore no drift.
- **Interaction semantics:**
  - Click on empty canvas = create line at `xScale.invert(mouseX)`, snapped to the minute grid.
  - Drag any instance = update `model.lines[i].t` = same object; all panes follow on the same frame (single `requestAnimationFrame` redraw). Dragging in *any* pane is equivalent — there is no "owner" pane.
  - Hover shows a shared readout: the time label plus, per pane, the tick delta at that instant, so one drag reads all days at once.
  - Delete affects the model index, all panes at once. No selection ambiguity.
- **Snap grid = 1 minute**, because the store is `bars_1min`; sub-minute lines would imply precision the data does not carry.

### (b) Measuring an interval between lines

Worked example the human actually asked for: the **avg tick spike 09:50–10:10 with the peak marked at 10:00**. Two lines: `A=09:50`, `B=10:10`, plus a peak marker at `10:00`.

**Units first, because this is the whole point:** the human measured market **direction in ticks, not dollars**. NQ moves in **0.25 points per tick**, so `ticks = |price_delta| / 0.25` and `dollars = ticks × $5`. Every delta in this tool is reported in **ticks**; dollars appear only as a secondary annotation, never as the measurement.

```js
const measurement = {
  id: "m1",
  lineA: {t: "09:50"}, lineB: {t: "10:10"},
  peak:  {t: "10:00"},                    // user-marked, optional
  stats: {
    duration_min: 20,
    tick_delta_A: -14, tick_delta_B: 6,   // ticks vs prior close at each line
    max_ticks: 31, min_ticks: -9,
    mean_ticks_per_min: 3.4,              // over the interval, all bars
    side_of_peak: "before",               // peak at 10:00, so 10 min either side
    ticks_before_peak: 61, ticks_after_peak: 8
  }
};
```

- `side_of_peak` is computed as `sign(peak - midpoint)` plus the two leg sums — that is the "which side of the peak did the move happen" answer, and it is the reason the peak marker exists at all.

| quantity | unit | conversion |
|---|---|---|
| price delta | points | NQ = 0.25 points/tick |
| reported delta | **ticks** | `ticks = points / 0.25` |
| optional $ annotation | dollars | `ticks × $5` |
- **Where computed: both, deliberately split.** Python computes `stats` once at emit time and inlines it (authoritative, reproducible, identical on every open). The client recomputes the *same* formulas live while the human drags, so feedback is instant. On save, the client writes its live values and Python re-derives on read; a mismatch > 1 tick is flagged as drift rather than silently trusted.
- The shared formula lives in one place — `tick_stats(bars, tA, tB)` — mirrored in Python and JS. It is the only logic that is allowed to be duplicated, and it is covered by a golden-file test.

### (c) The front end knowing which days are ACTUALLY on screen

Requested ≠ rendered, and the difference is a real bug class (a day toggled off silently stays in the template).

- Each pane registers itself in `model.panes` **only after** its canvas has a non-zero `clientHeight` and has completed one draw. `IntersectionObserver` flips `pane.onScreen` true/false as the human scrolls the stack.
- The truth set is therefore `renderedDays = model.panes.filter(p => p.onScreen && p.drawn).map(p => p.day)` — derived from the DOM, never from the checkbox state or the URL.
- Written out on every save as `manifest.rendered_days` **alongside** `manifest.requested_days`, so a mismatch is visible in the file rather than inferred later. If they differ, `manifest.drift: true`.
- This is how the agent learns what the human was actually looking at — a day scrolled out of view is not evidence.

### (d) Persisting and reloading line templates from disk

- **Format: JSON, one file per template set**, at `TradingTools/miniend/scripts/Restructure 2.0/templates/<name>.json`. JSON over YAML because it round-trips through `json.load`/`JSON.parse` with zero ambiguity and no indentation traps under `file://`.
- Schema — every line must carry a **price/time anchor** and a **scope**, or it is unreproducible:

```json
{ "version": 2, "name": "avg_tick_spike",
  "lines": [ {"id":"A","t":"09:50","price":null,"color":"#e5484d","scope":"shared"},
             {"id":"B","t":"10:10","price":null,"color":"#e5484d","scope":"shared"},
             {"id":"P","t":"10:00","price":20145.25,"color":"#f5a524","scope":"day:2026-09-15"} ],
  "peak": "P", "units": "ticks" }
```

- `t` is **UTC, taken literally** — never converted to ET, matching the store. `price` is null for a pure time line and set when the line is anchored to a level. `scope` is `shared` (all days) or `day:<YYYY-MM-DD>` (that day only).
- **Versioning:** integer `version`; loader accepts `<= 2` and migrates v1 by defaulting `scope:"shared"`, `units:"ticks"`. Unknown higher version = refuse and say so; never guess.
- **Reload path:** template file -> Python emitter reads it -> injects into the same inline payload as `templates[]` -> client renders it on load. Drop a `.json` into `templates/` and re-emit; no UI import step, no fetch.

### (e) Front end -> file -> agent read-back, no screenshots

The AI agent **has no screen**. It must read the human's chart state from a saved file, never a screenshot. So the UI's primary output is a machine-readable session file, and screenshots are explicitly out of the contract.

- **Save target:** `TradingTools/miniend/scripts/Restructure 2.0/state/chart_state.json` — written on every meaningful interaction (debounced 400ms) **and** on an explicit "Save" click. One file, always current, no timestamped pile to reconcile.
- **Format** (single document, the human's whole view):

```json
{ "version": 2, "saved_utc": "2026-11-12T10:22:31Z",
  "window": {"t0":"13:00","t1":"14:30"},
  "manifest": {"requested_days":["2026-09-15"],"rendered_days":["2026-09-15"],"drift":false},
  "lines": [...], "measurements": [...], "selected_template": "avg_tick_spike" }
```

- **How the UI writes it without a server:** `Blob` + `URL.createObjectURL` + a synthetic `<a download>` click, landing in Downloads; a nudge to move it to `state/`. That is the only file-write a `file://` page is allowed, and it is one click. If the human prefers zero friction, the alternate sink is the clipboard (same JSON, paste-saved by the agent) — both paths exist because `file://` gives us no `fs`.
- **Exact agent read command/path:** `read TradingTools/miniend/scripts/Restructure 2.0/state/chart_state.json` — that is the whole protocol. The agent parses `window`, `rendered_days`, `lines`, `measurements` and answers in ticks.

| file | written by | read by | role |
|---|---|---|---|
| `state/chart_state.json` | human UI / agent | agent / emitter | the only live view state |
| `templates/<name>.json` | agent / human | emitter | reusable line sets |
| `reports/<name>.html` | emitter | human browser | rendered view, output-only |

- **Never**: the agent asks for a screenshot, or infers state from `reports/*.html` (output-only). If `chart_state.json` is missing, the agent says so and asks for a save — it does not guess the window.
- **Edit round-trip:** the agent writes the *same* file (bump `version` only on schema change; new `saved_utc`), adding or moving entries in `lines`/`measurements`. The human re-opens the HTML pointing at that state — the emitter inlines `chart_state.json` as the initial payload — and the edit appears. One file both directions, no merge, last-writer-wins with `saved_utc` as the tiebreak. If `saved_utc` on disk is newer than the payload's, the page shows a "stale view" banner instead of silently overwriting the human's work.

### (f) Scaling to many future tools without one giant file

The failure mode is a single `tool.html` that grows every feature until nobody can read it — the same disease as the 4.9 MB blob, expressed in code. The cure is a registry boundary.

- **Core stays tiny and frozen:** `core/` owns the pane transform, line model, save/load, and the registry. It knows nothing about any specific tool. It does not import tools; tools register themselves into it.
- **A new tool implements exactly this contract** (five members, no exceptions, no core edits):

```js
export const tool = {
  id: "avg_tick_interval",
  init(ctx) {},                 // ctx = {model, payload, save, onSave}
  render(ctx, pane) {},         // draw into a pane canvas
  onPointer(ctx, ev) {},        // interaction; mutates ctx.model only
  serialize() { return {}; },   // -> measurement schema from (b)
  describe() { return "..."; }  // one line shown in the tool list
};
```

- **Adding a tool = one file + one registry line.** The emitter scans `tools/*/tool.js` and inlines each as a name-keyed object (not a module — `file://` blocks ES modules, so "export" is a build-time transform to a registry map). Nothing in `core/` is touched, so the blast radius of a new tool is one file and its own tests.
- **The registry is a manifest, not a convention:** `tools/registry.json` lists `{id, file, order, enabled}`. The emitter fails loudly if a listed file is missing or a discovered file is unlisted — a tool cannot half-exist.
- **Budget carries over per tool:** each tool's inline payload is budgeted individually against the same ≤ 250 KB page cap, so tool N+1 cannot quietly starve tool 1. A tool that needs more data than the cap is told to request a narrower window — the cap is the enforcement, not a suggestion.
- **Shared primitives, not shared state:** a tool may use `core` helpers (`xScale`, `ticksFromPoints`, `tick_stats`) but may never write another tool's state. Bug in one tool cannot corrupt another's measurements.
