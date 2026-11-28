> **RETIRED 2026-11-28.** This tree is history, not the tool. The live chart is
> `../charttools/` (see its README). Kept only for rollback reference; do not edit,
> do not serve it, do not import from it.

# charttools/ — shared infrastructure for miniend's browser tools

**Status:** Stage 4 prototype complete (2026-11-16); 07-09am section wired end-to-end (2026-11-25) — per-pane add/remove, drag reorder, legend, hover tooltips, AVG + RATIO panes, widened 06:45–09:15 window with buffer dots. Four sections still to wire.
**This is not a section.** It is the shared substrate every HTML tool in
`miniend/scripts/` runs on. Sections own *data*; this owns *rendering*.

Read ONE of the others depending on what you are doing:

| you want to… | read |
|---|---|
| **run** the chart, or debug why it will not open | `SERVE.md` |
| **edit** the chart, add a tool, or change a schema | `EDITING.md` |
| see the **contract** between page, state and Python | `CONTRACT.md` |

---

## 1. What it is

One HTML page (`pages/spike_chart.html`) that turns a section's chart payload into a
measuring instrument:

- **N stacked panes**, one per session date, on a **shared time x-axis**
- **independent y per pane** — each session autoscales to its own price range
- **draggable vertical lines** that land on the **same clock minute in every pane**
- **roles** on each line (`delimiter` / `marker` / `reference`) so a machine can tell
  "these two bound an interval" from "this is the extremum inside it"
- **templates** — save a line set, reload it exactly
- **save** — writes `miniend.state/1` JSON to disk, with or without the server
- **Python does the arithmetic** (`contract/measure.py`) so every number has exactly
  one implementation

The page is the artifact. **The JSON is the interface.** A canvas asserts nothing; the
payload and state files are what tests assert against.

## 2. Why it exists at all

Chrome refuses ES-module imports of `file://` URLs:

```
Access to script at 'file:///…mjs' from origin 'null' has been blocked by CORS policy:
Cross origin requests are only supported for protocol schemes: chrome, …, http, https
```

So a page built on vendored ESM needs an `http://` origin. That is `serve.py`'s whole
job — and the reason this directory exists rather than each section carrying its own
copy of the server.

## 3. File structure

```
charttools/
  serve.py                  the ONE server + state sink. Serves scripts/ as root.
  README.md                 this file — what it is, when to use which doc
  SERVE.md                  how to run it, and why the page is always http://
  EDITING.md                how to change the page, add a tool, add a section
  CONTRACT.md               schemas: payload, state, template, measurement
  TOOLING.md                adding a 2nd tool without rewriting the first

  pages/                    SHIPPED pages
    spike_chart.html          the tool (07-09am + 1-230pm payloads; ?section= loader)
    all_sections.html         generated multi-section view (render.py)
    vendor_smoke_http.html    import/plugin gate (real NQ candles)

  dev/                      NOT shipped — plan, rationale and diagnostic scaffolding
    PLAN_restructure.md       PLAN OF RECORD — the four phases A-E and their gates
    ARCHITECTURE_long_term.md the target + rationale PLAN_restructure.md cites
    REVIEW_restructure_plan.md the assessment that produced the plan's correction log
    POTENTIAL_CHANGES.md      measured 07-09am choices worth revisiting later
    check_band_hover.mjs      the band-hover check (B4 turns it into a real import)
    probe_range9_real.html    the rAF/x-sync probe that proved the canvas works

  vendor/                   third-party, vendored. Never edit by hand.
    lightweight-charts.production.mjs   5.3.0
    vertical-line.js                    1.0.1
    fancy-canvas.mjs + 6 sub-modules    2.1.0
    README.md                            versions, URLs, SHA256

  contract/                 the Python half — authoritative for every number
    payload_contract.py       validate(payload) -> [problems]
    measure.py                measure_interval(bars, lines, spec) -> dict

  templates/                miniend.state/1 files (positions, never data)
    open_drive_1320.json  midday_peak.json  settlement_ramp.json

  tests/                    58 tests
    test_payload_contract.py  13
    test_measure.py           45

  tools/                    the agent's own instruments
    cdp_eval.py               read a live page over CDP (stdlib only)
    cdp_probe.py              launch a visible Chrome with a debug port

  state/                    POST /api/state target. gitignored.
```

## 4b. The 07-09am payload (2026-11-25)

`07-09am_open/chart/build_0700_payload.py` emits `0700_chart_payload.json`
(window 06:45–09:15 UTC, 150 bars, half-open). Beyond the 10 required keys it
carries three optional blocks, all registered in `contract/payload_contract.py`:

| key | what | drawn as |
|---|---|---|
| `bands[]` | published clock windows (artifact kind excluded by decision) | vertical edge pairs |
| `events[]` | scan-cluster dots {date,minute,family,kind} | family-shaped, size-coloured dots |
| `ratio` | cross-day hour-slot spike ratio {max,median,min} | the RATIO pane (3 lines + band fill) |

The AVG pseudo-day carries recurrence dots (minutes where >=2 sessions spiked).
A single-session dot layer was tried and REVERTED — it covered 135/151 minutes
and read as a rendering bug, not information.

## 4. Where the data lives (the boundary)

**The tool reads payloads. It never owns them.**

```
miniend/scripts/
  charttools/                                  ← everything above
  1-230pm_open/chart/1230_chart_payload.json     ← section-owned data
  12-1pm_open/chart/1200_chart_payload.json      ← section-owned data
  12-1pm_open/chart/build_1200_payload.py        ← its emitter
```

A new section needs an **emitter**, not a fork of the page. A section owns its window,
its bars and its spike evidence; `charttools/` owns rendering and measurement.

## 5. The rules (short form — detail in the other docs)

1. **Canvas behaviour is verified in a VISIBLE window only.** `requestAnimationFrame`
   does not fire in a hidden or headless page, so LWC silently drops every deferred
   range/line change and the chart *looks* broken. See `SERVE.md`.
2. **Import specifiers are root-relative absolute** — `/charttools/vendor/…`, never
   `./vendor/…`. A relative path breaks the moment a page moves.
3. **Never `JSON.stringify()` a plugin return value.** `timeChanged()` returns a
   Delegate; `.subscribe(fn)` it. Serialising throws *Converting circular structure*.
4. **No time-based suppression windows in sync code.** A 120 ms window silently
   swallows a real second drag. Guard on "does this equal what we just pushed?"
5. **The JSON is the test.** Assert schema, row counts, byte size, and that every
   line's `t` resolves to a real bar.
6. **Nothing here is a section's property.** No section may import another section's
   files; both go through `shared/` or `contract/`.

## 6. Quick start

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts
python charttools/serve.py
# open http://127.0.0.1:8765/charttools/pages/spike_chart.html
```

```bash
# tests (no server needed)
python -m pytest charttools/tests/ -q
```

## 7. Provenance

Built 2026-11-16 against `plans/ROADMAP.md` Phase 4 and
`Restructure 2.0/plans/retired/PLAN7_PROTOTYPE_IMPLEMENTATION.md`. What actually shipped, and
where it diverges from that plan, is recorded in
`Restructure 2.0/runs/proto-stage4/PLAN_UPDATE.md` and
`.../PROTOTYPE_ACCEPTANCE.md`.

## Analysis tools (`tools/`)

| script | what it answers |
|---|---|
| `build_leg_events.py` | which 6-min bins are high-probability leg events (>=75% of sessions) |
| `build_band_lookup.py` | joins the three 07-09am reports into one per-bin lookup for the hover |
| `compare_smc_spike.py` | do spike dots and SMC structure land in the same minutes? |
| `recurring_spans.py` | how many spans would a threshold need? (killed the span proposal) |
| `cdp_eval.py` / `cdp_probe.py` | Chrome DevTools probes for the served page |

All read-only; each prints its own numbers. `state/` holds their JSON output.
