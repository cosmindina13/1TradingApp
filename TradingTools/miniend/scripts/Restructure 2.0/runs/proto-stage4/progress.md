# proto-stage4 — progress

Plan: `DISPATCH_PLAN_STAGE4.md`. Rule: 2 subagents max, every gate re-run by me.

## W1 — vendor the libraries — ✅ PASS (2026-11-16)

Command (headless Chrome, real module graph over http):
```
chrome --headless=new --dump-dom http://127.0.0.1:8765/1-230pm_open/chart/vendor_smoke_http.html
```
Output:
```
import lightweight-charts  : OK  version=5.3.0
import vertical-line.js    : OK  exports=[VertLine, VerticalLine, defaultBadgeOptions, defaultOptions]
createChart()              : OK
series.setData()           : OK  bars=20
new VerticalLine(series)   : OK
timeChanged() returns      : Delegate
setTime(+3m) -> event time : MOVED  (1789477680 vs 1789477680)
event is 1-minute aligned  : YES
options().draggable        : YES

ERRORS: NONE
```

Vendored (`1-230pm_open/chart/vendor/`, 231,154 B, SHA256 in vendor/README.md):
`lightweight-charts.production.mjs` 189,919 · `vertical-line.js` 23,133 ·
`fancy-canvas.mjs` 279 + size/canvas-element-bitmap-size/canvas-rendering-target/
device-pixel-ratio/disposable/rx `.mjs`. Dependency graph is closed and acyclic.

## Deviation from PLAN7 — the server moved to day one, and up to charttools/

Two findings forced this, both measured, neither assumed:

1. **`file://` blocks ES module imports.** Not just `fetch()` of JSON (already
   known) — Chrome rejects the module scheme itself:
   `Access to script at 'file:///...mjs' from origin 'null' has been blocked by
   CORS policy: Cross origin requests are only supported for protocol schemes:
   chrome, ..., http, https`. An import map does not help; the scheme is checked
   before resolution. So "double-click the chart" cannot load vendored ESM.
2. **One tree-level server beats per-section.** `scripts/charttools/serve.py`
   serves `scripts/` as root, so any page in any section can import from
   `shared/` and from `vendor/` with no second port. Verified 200 from one origin:
   `/`, `/1-230pm_open/chart/vendor_smoke_http.html`, both vendor modules,
   `1230_chart_payload.json`, `12-1pm_open/reports/event_1200_events.json`,
   `/shared/spike_builder.py`, and the file-write regression page.

It is **shared infrastructure, not 1-230pm's** — `charttools/` (not
`1-230pm_open/chart/serve.py`), with a README stating the rules for the next
HTML tool: root-relative absolute imports, two save paths, payload-as-test.

Run: `cd E:/1TradingApp/TradingTools/miniend/scripts && python charttools/serve.py`
URLs mirror disk: `/1-230pm_open/chart/spike_chart.html`, `/12-1pm_open/chart/...`
State sink: `POST /api/state` -> `scripts/charttools/state/state.json`.

**Rule for W4+:** import-map paths are **root-relative absolute**
(`/1-230pm_open/chart/vendor/...`), never relative to the page.

## Plugin API finding (write this into every brief that touches lines)

`timeChanged()` returns a **Delegate**, not a timestamp. Subscribe:
```js
line.timeChanged().subscribe(t => { /* t is the new time */ });
```
`JSON.stringify` on that return throws `Converting circular structure to JSON`
(a Delegate wraps the plugin graph). `setTime(t)` fires the delegate.
**Drag → `timeChanged()` → `setTime()` on every other pane** is the whole sync
mechanism — no polling, no pointer plumbing.

## Task board

| task | status | gate |
|---|---|---|
| W1 vendor libs | ✅ PASS | `ERRORS: NONE`, `MOVED`, 1-min aligned |
| W3 payload contract + tests | ✅ PASS | `13 passed in 0.07s`; 24.5 KB and 16.1 KB both `problems == []` |
| W2 12-1pm emitter | ✅ PASS | 16.1 KB, 17×60, 82 spikes, `baseline: hour_slot` |
| W4 17-pane chart + shared x | ✅ PASS | `SYNC ALIGNED 4/4` in a HEADED window (user-verified 2026-11-16) |
| W5 lines + roles + schema | ✅ PASS | `LINES_OK 17`, raf 5370, 17/17 ranges equal, `miniend.state/1` parses |
| W6 measure.py + save() | ✅ PASS (measure half) | `45 passed`; save() is W6b, still pending |
| W6b save() in page | ✅ PASS | POST → `charttools/state/state.json`, 1351 B on disk |
| W7 templates | ✅ PASS | round-trip `same:true`, 0 cleared, 3/3 measure clean |
| W8 acceptance | ✅ DONE | `PROTOTYPE_ACCEPTANCE.md`, 8 sections of pasted output |

## STAGE 4 COMPLETE (2026-11-16)

Read these two first:
- `runs/proto-stage4/PLAN_UPDATE.md` — what shipped vs PLAN7, real file layout, deviations
- `runs/proto-stage4/PROTOTYPE_ACCEPTANCE.md` — 8 conditions with real output

**Answer to "when can migration start": now.** All 7 PLAN7 conditions hold.

**Known open items:** `settlement_ramp` template fixed (bound widened to 14:26 so the
14:25 marker is interior); 9 `probe_range*.html` moved to `charttools/dev/` (index +
`cdp_probe.py` updated, all pages 200); `global_processed.duckdb` still untouched by
design (D14).

**For Variant 1:** needs one emitter per additional section + payload pagination
(450×17 ≈ 448 KB > 250 KB budget). Do NOT widen the file.

## THE HEADLESS / HIDDEN TRAP — measured, 2026-11-16 (do not rediscover)

**LWC applies range and line changes inside a `requestAnimationFrame` chain. If the
page gets no frames, every deferred call is silently dropped and the chart looks
broken. It is not.**

Measured on the SAME page, SAME code, SAME machine:

| environment | rAF frames / 500ms | verdict |
|---|---|---|
| Hermes preview pane (`visibilityState: hidden`) | **0** | `SYNC DRIFT` |
| `--headless=new` | 0–1 | `SYNC DRIFT` |
| **real Chrome window** | **122** | **`SYNC ALIGNED 4/4`** |

A page in a hidden or headless context is animation-dead, so motion tests are
meaningless there. This produced a false "x-sync is broken" reading across probes
1–8 and a wasted fix attempt. W4 was always correct.

**Rules that follow:**
1. Canvas behaviour (rAF, drag, animation, range changes) is verified in a **visible
   browser window** only. A DOM reading taken in a mode that cannot animate is not
   evidence about motion.
2. Prefer `?selftest=1` pages that print an explicit verdict to the DOM/console, so
   the check is a reading rather than a judgement call. Make the selftest state its
   own rAF count first — a run showing 0 frames is invalid and must say so.
3. `setVisibleLogicalRange` DOES work; the first programmatic set can land late, so a
   sync arms after layout rather than fighting it.
4. `timeChanged()` returns a **Delegate**: `line.timeChanged().subscribe(fn)`.
   `JSON.stringify` on it throws `Converting circular structure to JSON`.
5. Suppression windows are forbidden in sync code: a 120 ms window silently swallows
   a real second drag. Guard on "does this range equal what we just pushed?"

## Deviations from PLAN7 (approved by user 2026-11-16)

- `chart/serve.py` (per-section) → `scripts/chart_server.py` (whole tree), day one.
- Task order: **W3 before W2**. W3 is pure Python with no browser, so it cannot be
  blocked by another CORS surprise, and its gate ("existing payload passes
  unmodified") is the cheapest early warning if the contract is wrong.
- Local bugs get fixed **after** the framework works (user's call). The existing
  plotly chart keeps its trailing 1.3× mask; D15 applies only to the new chart.