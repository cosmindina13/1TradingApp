# PLAN 4 — AGREED DECISIONS + what is still uncovered

**Status: PLAN ONLY. Nothing installed, nothing built.**

**This document supersedes the contested parts of:**
- `PLAN2_ANALYSIS_TOOL_LINES.md` (its difficulty ratings for interval measurement were wrong — see §2)
- `PLAN3_TECHNOLOGY_AND_STATE.md` §2 (technology recommendation changed — see §1)
- `PLAN3_REVISION_MARKET_FIRST.md` (folded in here; its open questions are resolved or listed in §4)

**Everything below marked AGREED was settled in discussion. Everything marked OPEN is still a
decision. Nothing here is a build.**

---

## 1. AGREED — market tools first, build only what the market cannot do

**Policy:** adopt as many market tools as possible. They are easy to add and remove. Build our own
only after exhausting what exists.

### The stack (verified by reading the actual package dist, not the README)

| component | package | version | licence | gives us |
|---|---|---|---|---|
| canvas + panes | `lightweight-charts` | 5.2.1 | Apache-2.0 | panes, crosshair, `setData`, **`takeScreenshot()`** |
| plugin base | `@tradingview/lwc-toolkit` | 1.0.0 | Apache-2.0 | plugin scaffolding, time conversion |
| **the line** | **`@tradingview/lwc-plugin-vertical-line`** | **1.0.0** | **Apache-2.0** | **draggable v-line + axis label + snap** |
| range select | `@tradingview/lwc-plugin-brushable-area-series` | 1.0.0 | Apache-2.0 | drag an interval, no custom brush |
| volume profile | `@tradingview/lwc-plugin-pretty-histogram-series` | 1.0.0 | Apache-2.0 | histogram series |
| server (optional) | `starlette` + `uvicorn` | 1.6.0 / 0.52.4 | BSD-3 | **already installed** |

**The official vertical-line plugin's real options** (read from `dist/vertical-line.js`, 23,373 B):

```js
{ color, width, lineStyle, lineVisible, showLabel, tickVisible, labelText,
  labelBackgroundColor, labelTextColor, zOrder, snap:"exact",
  draggable:false, hitTestTolerance:4, id }
```

**It is genuinely draggable** — the source contains `_subscribeDragHandlers`, `_endDrag`,
`pointerdown`, and 28 occurrences of "drag". And critically:

```js
setTime(time)    // "Moves the line to another time."
timeChanged()    // "Fired whenever the line's time changes, including while it is dragged."
```

**`timeChanged()` is the whole state channel.** Drag → event → every other pane's `setTime()`.
No polling, no custom pointer handling.

**What the market does NOT give us** (this is our code, and it is small):

| gap | why | size |
|---|---|---|
| `role` (delimiter / marker / reference) | no library has line roles | one enum |
| interval length | **trivial — see §2** | `b - a` |
| peak-between-lines | ours | ~10 lines Python |
| templates | nothing exists | one JSON shape |
| state file / read-back | nothing exists | one JSON shape |
| spike baseline (`hour_slot` vs `trailing`) | a data question | a field, not code |

**Fallback if the CDN is blocked:** plotly **6.9.0 is already in the project venv**. Cost of falling
back: subplots instead of panes, and one hour.

---

## 2. AGREED — interval measurement is TRIVIAL, not difficult

**I was wrong to rate this MEDIUM.** The user's reasoning was correct and I verified it:

```
the x axis IS a clock.
  10:00 present on 17/17 dates
  10:20 present on 17/17 dates
  bars in [10:00, 10:20) on every date: 20
```

**So:**
- the line's position **is** the time — store `"t":"10:20"`, not a pixel, not an index
- the interval **is** `b - a` = 20 minutes
- the interval's **data** is the row count = 20 bars, on all 17 dates

**No measurement engine is needed for the interval itself.** The only conversion is minute-of-day:

| clock | minute-of-day |
|---|---|
| 09:50 | 590 |
| 10:00 | 600 |
| 10:20 | 620 |
| 13:00 | 780 |
| 14:30 | 870 |

---

## 3. AGREED — one JSON schema for both state and templates

**A template is a state file with a name.** Not a second format.

```json
// state.json — exported after dragging
{
  "schema": "miniend.state/1",
  "generated_at_utc": "2026-11-12T04:10:00Z",
  "section": "09-10am",
  "days": ["2026-07-30", "2026-08-03"],
  "lines": [
    {"id":"L1","t":"10:00","role":"delimiter"},
    {"id":"L2","t":"10:20","role":"delimiter"},
    {"id":"L3","t":"10:10","role":"marker"}
  ],
  "measure": {"between":["L1","L2"], "peak":"L3", "unit":"ticks"},
  "measurements": { "m1": { "duration_min": 20, "ticks_before_peak": 61 } }
}
```

```json
// templates/open_drive_1020.json — SAME schema, minus results, plus a name
{ "schema":"miniend.state/1", "name":"open_drive_1020", "section":"09-10am",
  "days":[...], "lines":[...], "measure":{...} }
```

**Difference between the two: `name` present (template), `measurements` present (after a run).
Two optional fields, one schema, one parser.**

**Why this is right:**
- one parser for both, one place to fix a bug
- a template cannot drift from what the tool actually produces
- both are readable/editable in a text editor

### The `days` field — the user's tag idea, adopted

`state.days` **is** the answer to "which days do I query from the DB." No DOM inspection, no
"what's visible" inference, no heuristic. The user picks the days, they are written to the file,
the agent queries exactly those.

**This deleted the hardest-sounding item on the earlier difficulty list, and it was never hard.**

---

## 4. AGREED — export JSON now, live reload later, and they are the SAME FILE

**They are not competing designs. The JSON is the artifact; live reload is a faster pipe for it.**

| | export JSON | live reload |
|---|---|---|
| build cost | ~zero (browser download) | server, ~40 lines (deps already installed) |
| user habit | **double-click ✅** | start a process, use a URL ⚠️ |
| friction per reading | one click | none |
| if it breaks | nothing breaks | "broken" until restart |

**Decision: export first. Server only if the click friction is real.**

**Best version — one page that does both:**

```
save():
  try POST http://127.0.0.1:8765/api/state
     └─ ok      → written silently, no click
     └─ refused → download state.json
```

Same page, same schema, same parser. Today you double-click and get a download; the day you want
live reload you run one command and the downloads stop. **Nothing is rewritten.**

---

## 5. CORRECTED DIFFICULTY TABLE

| feature | was | now | note |
|---|---|---|---|
| line across N graphs | LOW | **LOW** | plugin + `timeChanged()` |
| line position as time | — | **TRIVIAL** | it is already a clock |
| which days to query | MEDIUM | **TRIVIAL** | `state.days` |
| interval length | MEDIUM | **TRIVIAL** | `b - a` = row count |
| save / load template | LOW | **LOW** | one JSON schema |
| N days stacked | LOW | **LOW** | panes API |
| export state file | — | **LOW** | browser download |
| **can the page write a file at all?** | — | **UNKNOWN** | ⚠️ **test first** |
| `role` semantics | LOW-MED | **LOW** | one enum |
| peak side / before-after | MEDIUM | **LOW-MED** | ~10 lines Python |
| spike baseline | — | **MEDIUM** | the only conceptual piece |
| live reload server | MEDIUM | **LOW** | deps installed, ~40 lines |
| **what "peak" means** | — | **MEDIUM** | ⚠️ undefined — see §6.2 |
| **how do you test a chart** | — | **MEDIUM** | ⚠️ no answer yet — see §6.3 |

---

## 6. STILL UNCOVERED — areas nobody has addressed

These are not in any plan yet. Some are blockers, some are traps.

### 6.1 ✅ RESOLVED 2026-11-16 — can a page write a file from inside the Hermes desktop preview?

**ANSWER: YES. All three mechanisms work.** Measured, not assumed:

| Mechanism | Result | Evidence |
|---|---|---|
| `Blob` + `a[download]` | ✅ **PASSES** | `state_test.json` landed in the user's Downloads folder |
| `showSaveFilePicker()` | ✅ available and functional | test page button 2 |
| `POST` to a local server | ✅ **HTTP 200** | `{"ok":true,"path":...,"bytes":113}` |

Test artifacts (keep them — they are the regression harness for this question):
- `Restructure 2.0/chart_test/file_write_test.html` — the page with all three buttons
- `Restructure 2.0/chart_test/serve_state.py` — the 60-line starlette sink

**Consequence:** the server is **optional**, not day one. The page can be
double-clicked from `file://` and still save state. `serve_state.py` stays as a
fast path (no click) and is what live reload will use later.

**Also verified while testing:** CORS from a `file://` origin works —
`OPTIONS` with `Origin: null` returns 200 with `access-control-allow-origin: *`,
so the POST path is not blocked by the browser's origin rules.

**Correction to the old assumption:** `cdn.plot.ly` returns **HTTP 403** on this
rig, so the Plotly fallback must vendor or inline its bundle. This does not
matter for the prototype (LWC is the chosen canvas) but it kills "just CDN-link
plotly" as a fallback plan.

### 6.2 ⚠️ UNDEFINED — what is "the peak"?

The user's spec says *"the 3rd vertical line positioned where the peak of the event happens."*
**Peak of what?** Candidates, each giving a different answer:

| definition | would need |
|---|---|
| largest 1-min tick move inside the interval | `close` deltas |
| highest volume bar | `volume` |
| largest cumulative delta (`cvd` slope) | `delta`, `cvd` |
| the extreme price (high/low) | `high`, `low` |

**This must be pinned before `side_of_peak` is computed**, or the tool answers a question the user
did not ask. **My recommendation: largest tick move, with volume as a secondary annotation** — it
matches "spike", and the store has both.

### 6.3 ⚠️ UNTESTABLE TODAY — how do you test a chart?

The project's discipline is `pytest` + a `--check` gate. **A canvas has no assertions.** Nothing in
the three plans says how a chart is verified:

| candidate | verdict |
|---|---|
| snapshot the payload, diff it | ✅ **best** — the payload is data, not pixels; `payload.json` diff is a real test |
| screenshot diff | ❌ flaky, font-dependent |
| `takeScreenshot()` hash | ⚠️ brittle |
| manual eyeball | ❌ not a gate |

**Recommendation: the payload is the testable artifact.** Assert its schema, its row counts
(90/day), its byte size (<250 KB), and that every line's `t` resolves to a real bar. That is a real
`--check` and it costs nothing.

### 6.4 Resolution: 1-minute or 15-second snap?

`bars_15sec` covers the window **completely (360 bars/date × 17)**. The plugin has `snap:"exact"`.
If the section is measured in ticks at 15s resolution, **snapping to 1 minute silently discards half
the data** — and a line placed at "10:00:30" becomes 10:00.

**Undecided and it changes the data model.** If 15s is in scope, snap must be 15s and the minute-of-day
integer becomes a second-resolution integer.

### 6.5 The reverse channel — agent → user

Everything designed so far is **user → agent** (export state, agent reads it). The user's spec asks
for *"back and forth."* The other direction is undesigned:

```
agent writes chart/commands/<id>.json
   {"action":"load_template","name":"open_drive_1020"}
        → page picks it up on next emit (or live, with the server)
```

**Small, but nobody has written it down.** Without it, "back and forth" is one-way.

### 6.6 Schema versioning / migration

`miniend.state/1` is a promise. When it becomes `/2`, every saved template must still load. **No
migration path is specified.** Cheapest fix: the loader accepts `/1` and `/2` and upgrades in memory;
never rewrite a user's template file.

### 6.7 Undo / accidental drag

A drag is one pixel and it silently changes a measurement. **No undo is specified.** Cheapest fix:
the template is the undo — "reload template" restores the last saved positions. Worth stating, not
building.

### 6.8 Partial days / ragged domains

All 17 dates give 90/90 bars for 13:00–14:30 **today**. The moment a day is partial (a holiday
session, a data gap), a shared x domain must handle a missing span — and "snap to minute" becomes
ambiguous where no bar exists. **The store already has rollover days with 300 bars**, so ragged data
is not hypothetical.

### 6.9 Section reuse

The schema has `"section": "09-10am"`. The moment a second section uses the tool, **a template
belongs to a section or is global** — and `days` for one section may not be valid for another. Small,
but it is a decision to make before the second section, not after.

### 6.10 The 50-date cliff

Measured: 17 days ≈ 107 KB, **50 days ≈ 315 KB > the 250 KB budget.** So the emitter must paginate
by window from day one. This is the one thing that breaks later if deferred.

### 6.11 Precision honesty

Snapping to the minute means a 30-second spike is invisible. **The report must not imply
sub-minute precision it cannot see** — same class of error as reporting a round-hour artifact as an
event.

---

## 7. Build order, corrected

| # | step | uses | gate |
|---|---|---|---|
| **0** | ~~the file-write test~~ ✅ **DONE 2026-11-16** | 60-line page + sink | all three mechanisms work; `state_test.json` landed in Downloads |
| 1 | spike: LWC + v-line plugin, 17 panes, one draggable line | market | renders from `file://`; drag works; **< 150 KB** |
| 2 | `lines[]` model with `role` → N plugin instances | ours (~80 lines) | drag one, all panes follow |
| 3 | interval: `b - a`, `duration_min`, peak side | ours (trivial) | `[10:00,10:20)` → 20, on all 17 dates |
| 4 | spike baseline field (`hour_slot`/`trailing`) | ours | 13:30 / 14:00 flagged as artifacts |
| 5 | export `state.json` (download) | ours | schema validates; agent reads it |
| 6 | template = state minus results, plus `name` | ours | save → re-emit → same lines return |
| 7 | *optional* server (`miniend serve`) | starlette | `POST /api/state` writes with no click |
| 8 | *optional* reverse channel (§6.5) | ours | agent → `commands/*.json` → page applies |

**Step 0 is done and PASSED.** Steps 1-8 are now unblocked and in execution order.
See `plans/PLAN7_PROTOTYPE_IMPLEMENTATION.md` for the worker-followable version.

### Library decision (settled 2026-11-16)

**Use Lightweight Charts, not Plotly.** The deciding fact: both libraries need
the *same* infrastructure (a page that can save state — now proven), so the
choice reduces to capability, and LWC wins on the one thing that matters:

| | Plotly 6.9.0 | LWC 5.3.0 |
|---|---|---|
| Draggable vertical line | `add_shape(editable=True)` + manual wiring; **no change event** | **official plugin** — `setTime()` / `timeChanged()` |
| Cross-pane sync (17 panes) | manual `relayout` loop per pane | **one line**: `timeChanged()` → `setTime()` |
| Docs for our exact case | general only | **purpose-built plugin API** |
| Install | already in venv | **one 190 KB ESM file, no npm** |

`timeChanged()` is the whole state channel — drag → event → every pane follows.
In Plotly that plumbing is ours to write and maintain across every pane.

Plotly stays the **fallback** if the LWC bundle fails to load at runtime.

### Prototype scope — 1-230pm + 12-1pm

Build against two sections only; the other four get a variant later if the
interaction is proven. Bars come from `replaydata.duckdb` (read-only); spike
evidence from each section's `findings/` JSON — **no data migration first**.

---

## 8. Feature coverage check — did we cover everything?

| feature the user named | covered? | where |
|---|---|---|
| line across multiple graphs | ✅ | §1, §5 |
| record line position (as time) | ✅ | §2 |
| save as template | ✅ | §3 |
| know which days are open | ✅ | §3 (`days`) |
| which days to query | ✅ | §3 (`days`) |
| add multiple charts | ✅ | panes API; §6.10 budget |
| interval measurement | ✅ | §2 |
| save: file vs bank vs live reload | ✅ | §4 |
| back-and-forth communication | ⚠️ **half** | §6.5 — user→agent only |
| peak definition | ⚠️ **undefined** | §6.2 |
| how to test a chart | ⚠️ **open** | §6.3 |

**So: every feature the user named is covered. Three things are open — the peak definition, the
test strategy, and the reverse channel — and one is a blocker (the file-write test).**