# PLAN UPDATE — Stage 4 shipped

**Date:** 2026-11-16
**Supersedes:** `plans/retired/PLAN7_PROTOTYPE_IMPLEMENTATION.md` on file layout and build
order. PLAN7 still wins on *intent*; this wins on *what exists*.
**Status: Stage 4 PROTOTYPE COMPLETE. Nothing pending except the acceptance doc.**

---

## 1. One-paragraph summary

The analysis tool works end to end. A single page renders **17 stacked panes** (one per
session, 13:00–14:30 UTC) on a **shared x axis** with **independent y per pane**. N
vertical lines with **roles** (`delimiter` / `marker` / `reference`) can be dragged and
land on the same clock minute in all 17 panes. Templates restore a saved line set. A
live `miniend.state/1` panel shows the model, and **save writes real JSON to disk**.
Measurement is **Python only** (`charttools/contract/measure.py`) so there is one
implementation of every number. Two sections are wired: `1-230pm` (90 bars × 17) and
`12-1pm` (60 bars × 17, emitted by its own builder).

---

## 2. Where things actually live (the biggest deviation from PLAN7)

PLAN7 put the tool inside `1-230pm_open/chart/`. **That was a scope error** — the tool
is not the 1-230pm section's property. It is shared infrastructure. Corrected layout:

```
miniend/scripts/
  charttools/                     ← SHARED: the tool, not a section's chart
    serve.py                      server + state sink (whole scripts/ tree as root)
    README.md                     rules for the next HTML tool
    vendor/                       9 files, 231,154 B, SHA256-recorded
      lightweight-charts.production.mjs   5.3.0
      vertical-line.js                    1.0.1
      fancy-canvas.mjs + 6 sub-modules    2.1.0
    pages/                       THE TOOL: spike_chart.html, vendor_smoke_http.html
    dev/                         diagnostic probes (moved out of pages/; not product)
    contract/
      payload_contract.py         validate(payload) -> [problems]
      measure.py                  measure_interval() — Python is authoritative
    templates/                    miniend.state/1 files
      open_drive_1320.json  midday_peak.json  settlement_ramp.json
    tests/
      test_payload_contract.py    13 tests
      test_measure.py             45 tests
    tools/
      cdp_eval.py                 read a live page over CDP (stdlib only)
      cdp_probe.py / cdp_read.py  headed-Chrome harness

  ← DATA STAYS IN THE SECTION (it is section-owned):
  1-230pm_open/chart/1230_chart_payload.json      25,084 B
  12-1pm_open/chart/1200_chart_payload.json       16,497 B
  12-1pm_open/chart/build_1200_payload.py         its emitter

  runs/proto-stage4/              this session's plan + progress + briefs
```

**Rule that follows:** the tool reads payloads; it does not own them. A section owns
its own window, bars and spike evidence. A second section needs an emitter, not a fork
of the page.

---

## 3. Build order vs PLAN7

| PLAN7 stage | shipped as | state |
|---|---|---|
| 1. Vendor the libraries | `charttools/vendor/` | ✅ 9 files, sha256 in README |
| 2. 12-1pm payload emitter | `12-1pm_open/chart/build_1200_payload.py` | ✅ 16.1 KB, 17×60, 82 spikes |
| 3. Static spike chart | `charttools/pages/spike_chart.html` | ✅ 17 panes, shared x |
| 4. Draggable line + roles | same file | ✅ `LINES_OK 17`, 51 primitives |
| 5. Measure + save | `measure.py` + `save()` | ✅ 45 tests + file on disk |
| 6. Template round-trip | `templates/` + picker | ✅ load→clear→load identical |
| 7. Prove green | `PROTOTYPE_ACCEPTANCE.md` | ⏳ next |

**Added, not in PLAN7:** the payload contract (W3), the CDP harness, the
`charttools/` layout itself.

**Dropped, deliberately:** `miniend serve` as a product (60 lines is enough), the
reverse channel (agent→page `commands/*.json`), schema `/2` migration, undo.

---

## 4. Decisions locked during the build

| # | decision | why |
|---|---|---|
| **D15** | the chart's spike mask is **cross-day `hour_slot`** (`shared/spike_builder`, x=2.0), never the trailing 1.3× mask | a trailing baseline at a round hour manufactures spikes (13:30 = 2.34×, 14:00 = 1.90× are known artifacts). Both prototype sections now measure spikes identically. |
| **D16** | every line carries its resolved `bar {ts, close, volume}` | the state file is self-contained; the agent need not re-query. `days[]` is in the same file so it still can. |
| **D17** | interval and peak are independent selections | the marker is not forced inside the interval; nothing requires it to be |
| **D18** | **no snap-to-extremum** | a tool that silently moves a line the user placed is lying about where they put it |
| **D19** | **the JSON, not the canvas, is the test** | a canvas asserts nothing; assert schema, row counts, byte size, and that every line's `t` resolves to a real bar |
| **D20** | **no time-based suppression window in sync code** | a 120 ms window silently swallows a real second drag. Guard on "does this range equal what we just pushed?" |
| **D21** | one schema for state **and** templates (`miniend.state/1`) | one parser, no drift; a template can never diverge from what the tool produces |

---

## 5. The three traps (measured — do not rediscover)

### 5.1 rAF only runs in a VISIBLE window
**LWC applies range and line changes inside a `requestAnimationFrame` chain.** A page
with no frames silently drops every deferred call and *looks* broken.

| environment | rAF / 500ms | verdict |
|---|---|---|
| Hermes preview pane (`visibilityState: hidden`) | **0** | false DRIFT |
| `--headless=new` | 0–1 | false DRIFT |
| **real visible Chrome** | **~120** | **correct** |

Measured on the same page, same code, same machine. This cost nine probe files and a
wasted fix attempt. **Canvas behaviour is verified in a visible window only.** Headless
is for imports, DOM, console errors and layout metrics.

### 5.2 `timeChanged()` returns a Delegate
```js
line.timeChanged().subscribe(t => { /* t is the new time */ });   // correct
JSON.stringify(line.timeChanged())   // throws: Converting circular structure to JSON
```
`setTime(t)` fires it. That pair is the entire cross-pane sync channel.

### 5.3 Multiple tabs poison CDP reads
`cdp_eval.py` originally read `pages[0]`. With several tabs open that is a **stale**
tab, so a freshly patched page looks unpatched (`NO HOOK` on a page that had the hook).
Fixed: the tool takes an explicit tab index and prints which one it used.

---

## 6. What Variant 1 / Variant 2 inherit

**Variant 1** (all 6 sections, one window) needs:
- one emitter per section (the 1-230pm / 12-1pm pattern, ~250 lines each)
- the page to take a **section list**, not one section — `stateObject()` already
  emits `section` + `days`, so this is additive
- **payload pagination**: 450×17 ≈ 448 KB > the 250 KB budget. The emitter must
  paginate per section, not widen the file

**Variant 2** (one section × many days, lines, measurement) is **already 90% here** —
`spike_chart.html` is exactly that. What is missing is the *other four* sections'
emitters.

**Unchanged and still true:** the 6 windows abut gaplessly 07:00→14:30 on the same
clock, same 17 dates, complete bars. Stacked panes with shared x — not one continuous
chart, which would flatten the morning.

---

## 7. Known open items

| item | severity | note |
|---|---|---|
| ~~9 `probe_range*.html` files in `pages/~~` | **done** | moved to `charttools/dev/`; `serve.py` + `cdp_probe.py` updated |
| `save()` POST has a 2.5 s timeout | low | falls back to Blob download; correct behaviour |
| no `charttools/dev/` yet | cosmetic | if the probes are kept, they belong there |
| `measure.peak` in `settlement_ramp` | **fixed** | end bound widened to 14:26 so 14:25 is interior |

---

## 8. Definition of done — where we are

```
1. Both sections render 17 stacked panes on one page.                 ✅
2. Dragging a line moves it across all 17 panes at the same clock time. ✅
3. Lines carry roles; a delimiter pair + a marker produce a measurement. ✅
4. The measurement is deterministic (same input -> byte-identical).     ✅
5. Save produces state.json; a template reload restores the same lines. ✅
6. The payload/state JSON validates against the schemas.                ✅
7. Nothing outside the scope fence was modified.                       ✅
```

**All seven hold.** The prototype is done; the data migration may now start.