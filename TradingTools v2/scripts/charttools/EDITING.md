# EDITING.md — how to change it without breaking it

Read this before editing `pages/spike_chart.html`, adding a section emitter, or adding
a second tool.

---

## 1. The mental model

```
section payload (JSON)  ──►  spike_chart.html  ──►  lines[] + measure spec
   (read-only)                 (renders, drags)         │
                                                         ▼
                                          POST /api/state  or  Blob download
                                                         │
                                                         ▼
                                              miniend.state/1 JSON
                                                         │
                                          contract/measure.py (Python, authoritative)
                                                         ▼
                                                   measurements
```

**The page never computes a measurement. Python does.** The browser sends
`{lines, days}` and displays what comes back. One implementation, one number.

---

## 2. The four things that will bite you

### 2.1 Page-relative imports (what the page ships)

The page lives at `/charttools/pages/spike_chart.html`, so `../vendor/…` resolves to
`/charttools/vendor/…`; its own comment notes the specifiers are relative to the page, so the
folder name never matters.

```html
<!-- CORRECT — pages/spike_chart.html:30-37 -->
<script type="importmap">
{"imports": {
  "lightweight-charts": "../vendor/lightweight-charts.production.mjs",
  "fancy-canvas": "../vendor/fancy-canvas.mjs"
}}
</script>

<!-- WRONG — resolves inside pages/, where no vendor/ exists -->
"./vendor/lightweight-charts.production.mjs"
```

### 2.2 Never `JSON.stringify()` a plugin return value

`timeChanged()` returns a **Delegate**, not a timestamp:

```js
line.timeChanged().subscribe(t => { /* t is the new time */ });   // correct
JSON.stringify(line.timeChanged())   // TypeError: Converting circular structure to JSON
```

`setTime(t)` fires that delegate. That pair is the entire cross-pane sync channel.

### 2.3 No time-based suppression windows

The sync loop looks like this and should stay this simple:

```js
let lastPushed = null;
const sameRange = (a, b) =>
  !!a && !!b && Math.abs(a.from - b.from) < 1e-6 && Math.abs(a.to - b.to) < 1e-6;

function applyRange(range) {
  lastPushed = { from: range.from, to: range.to };
  for (const c of charts) c.timeScale().setVisibleLogicalRange(range);
}

for (const c of charts) {
  c.timeScale().subscribeVisibleLogicalRangeChange(r => {
    if (!r) return;
    if (sameRange(r, lastPushed)) return;   // our own echo, already applied
    applyRange(r);                          // a real user change -> follow it
  });
}
```

A `suppressUntil = Date.now() + 120` guard **silently swallows a real second drag**
that lands inside the window. A tool that ignores input is worse than one that echoes.
Guard on *equality*, not on *time*.

### 2.4 rAF — verify in a visible window

Covered at length in `SERVE.md` §3. Short form: **`--headless=new` and hidden tabs do
not fire `requestAnimationFrame`**, so LWC silently drops range and line updates. If
`window.__rafCount` is 0, the run is invalid — say so rather than reporting a pass.

---

## 3. How the page is put together

`pages/spike_chart.html` is 1,602 lines; its module JS lives in 12 files under
`chart/{core,features,panes}/` (imported by the page), and the page itself holds, in this order:

| region | what it does |
|---|---|
| `<style>` | dark/light via `prefers-color-scheme`; CSS vars with fallbacks |
| import map | page-relative specifiers (`../vendor/…`, `spike_chart.html:30-37`) |
| `<script type="module">` | everything below, inside one `try { … } catch` |
| payload | fetched by `?section=` via `SECTION_PAYLOADS` (`spike_chart.html:320-357`); default = first key `07-09am_open`; inline `<script type="application/json" id="payload">` (1-230pm) is the fallback |
| `charts[]` | **one LWC chart per session**, not one chart with N series |
| sync | `applyRange` + `sameRange` (see 2.3) |
| `lines[]` | `{id, t, role, label, minute, instances[]}` |
| `applyMinute()` | pushes one canonical minute to every pane's instance |
| `stateObject()` | builds `miniend.state/1` — the single source of truth for save |
| `save()` | POST then Blob fallback |
| `loadLines()` / templates | clear-then-add; loading **replaces**, never merges |
| `window.__*` hooks | test surface (see `SERVE.md` §6) |

**Why one LWC chart per session and not one chart with 17 series:** the y axis must be
independent per pane (each session has a different price range). Separate charts give
that for free, plus per-pane autoscale.

**Why the payload is still inlined:** `fetch()` of a local file is blocked on `file://`, and
the inline 1-230pm payload is the offline fallback. Since 2026-12-02 the page fetches by
`?section=` via `SECTION_PAYLOADS` (`spike_chart.html:320-357`), defaulting to the first key
(`07-09am_open`); any fetch failure logs a WARN and keeps the inline payload.

---

## 4. Adding a second section

A section needs an **emitter**, not a fork of the page. Copy the shape of
`12-1pm_open/chart/build_1200_payload.py`, change only the window:

```python
X0_MIN, X1_MIN = 720, 780          # 12:00-13:00 UTC, half-open
# window.utc = ['12:00','13:00']; expected_bars = 60; len(minutes) = 61
```

It must emit the **same 10 top-level keys** as 1-230pm:

```
schema, section, instrument, window, spike_rule, sessions, focus, minutes, dropped, series
```

with `series[i] = {date, bars, close, volume, spike_minutes}`.

Then gate it against the shared contract — do not write a new validator:

```bash
python -c "
import sys; sys.path.insert(0,'charttools/contract')
import payload_contract as pc
print(pc.validate_file('sections/12-1pm_open/chart/1200_chart_payload.json') or 'PASS')"
```

### The spike mask — do not copy the plotly one

`build_1230_chart.py` masks spikes with a **trailing** 30-bar mean at x=1.3. At a round
hour that baseline is starved and **manufactures false positives** (13:30 = 2.34×,
14:00 = 1.90× are known artifacts). New emitters must use the shared cross-day builder:

```python
from shared.spike_builder import build_spike_events
built = build_spike_events(sessions, lo=time(12,0), hi=time(13,0), pre_roll=time(11,30))
```

and record `spike_rule.baseline = "hour_slot"`. That keeps every section's spikes
comparable — the difference is visible in the payload instead of silently merged.

---

## 5. Adding a second tool

See `TOOLING.md`. Short version: a tool is **model + render + measure**, declared in
one place, with an explicit `state_keys` list so two tools cannot collide.

---

## 6. Changing the measurement

`contract/measure.py` is authoritative. If you change a definition, you must change the
test in the same commit — the tests encode the definitions:

| definition | value | test |
|---|---|---|
| tick size | `TICK = 0.25` | hand-counted 20-bar fixture |
| interval | half-open `[a, b)` | bar at `b` is excluded |
| tick move | `abs(close[i]-close[i-1]) / 0.25` | boundary proofs |
| `side_of_peak` | marker vs midpoint → before/after/at | exact expectations |
| `peak_ratio_vs_interval` | max move ÷ mean move in `[a,b)`, `None` if flat | zero-division case |
| determinism | same input → byte-identical JSON | `json.dumps(sort_keys=True)` |
| purity | inputs never mutated | deep-copy comparison |

Run them:

```bash
python -m pytest charttools/tests/ -q     # 58 passed
```

**A measurement change without a test change is a silent behaviour change.**

---

## 7. Editing checklist

- [ ] imports are page-relative as the page ships (`../vendor/…`, `spike_chart.html:30-37`)
- [ ] no `JSON.stringify` on a plugin return
- [ ] sync uses an equality guard, not a time window
- [ ] payload still fetched by `?section=` via `SECTION_PAYLOADS` (inline payload stays the fallback)
- [ ] `window.__chartState()` still works (or is extended)
- [ ] `python -m pytest charttools/tests/ -q` passes
- [ ] verified in a **visible** Chrome, `raf > 0`
- [ ] nothing outside `charttools/` and the owning section's `chart/` was touched
- [ ] no commit unless asked

## 8. Hard-won rules (each one cost a broken chart)

**Never use `light-dark()` for the nine chart tokens** (`--bg --fg --muted --card --border
--accent --spike --vol --grid`). The page reads them in JS at `pages/spike_chart.html:409-410`:

```js
const v = (name, fb) => (getComputedStyle(document.documentElement).getPropertyValue(name) || '').trim() || fb;
const SPIKE = v('--spike', '#d98200');   // → "light-dark(#a96500, #ffb020)"  ← unparseable
```

`getPropertyValue()` on a custom property returns the token **text**; it does not resolve
`light-dark()`. The canvas then paints black on black and every CSS-styled label still looks
perfect. Use concrete hex/rgba, with the dark set applied by `@media (prefers-color-scheme: dark)`.
Label-only tokens (`--fam-*`, `--spk-*`) may use `light-dark()` — no script reads them.
**Verify the string the canvas receives, never that the property exists.**

**`fitAll()` is block-scoped** (`:1227`; exposed as `window.__fitAll` at `:1241`) and invisible to `buildPane`. Use `window.__fitAll` — the
same idiom as `window.__leg` for module-scoped state.

**Do not defer interactive work to `requestAnimationFrame`.** rAF is paused in a background tab, so
a drag handler that waits for it does nothing there. Resize synchronously.

**Pane heights** live in `paneHeightOverrides` (a Map keyed by pane date) and flow through the single
chokepoint `paneHeight(date)`, so `buildPane`, `fitAll` and `chartOptions` all obey a drag without
edits. Panes are **block-flow**, so a taller pane pushes the rest down — overlap is impossible.
The AVG pane's `⇕` grip sets it: drag, `↑`/`↓` (±10, Shift ±50), `Home`/double-click resets to 188.
Bounds 120-600.

**Two z-index layers are paired:** `#tip` is `100000`, the leg-event fill band is `99999`
(`showLegBox`). Change one, change the other — the metrics tooltip must stay on top.

**The panes popover** is anchored with `position-area: block-end` + `justify-self: anchor-center`.
The `span-inline-start`/`span-inline-end` variants negotiate unpredictably at narrow widths (both
resolved to the same offset at 764px); `anchor-center` is predictable and stays on-screen.

**Deliberately rejected, do not re-propose without a new measurement:**
`content-visibility: auto` on `.pane` (fights `fitAll()`'s last-pane `clientWidth`), `interestfor`
tooltips for `#tip` (it is a pointer-following crosshair readout, not a control tooltip),
`@container scroll-state` header styling (Chromium 144+ only), `canvas-html` (single-engine, gated).