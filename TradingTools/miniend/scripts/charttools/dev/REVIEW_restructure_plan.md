# REVIEW — `spike_chart.html` restructure proposal (§3 of NEXT_SESSION_PLAN.md)

**Reviewed:** 2026-11-26, against the file as it stands on disk (not the plan's own
claims). **Reviewer verdict: direction right, TARGET wrong.** The plan proposes a
file split where the problem is a *function* split. Four changes before we start.

---

## 1. The proposal, restated

| | |
|---|---|
| Plan | one 2007-line module → `chart/core/` (buildPane, state, init) + `chart/layers/` (bands, markers, spikes, legEvents, hover) |
| Also | `PHASES` ×2 → `shared/phases.py::phases_for(window)` |
| Also | `KIND_COLOR` / `SIZE_COLOUR` inline → one `palette.js` |
| Keep | `window.__leg` debug handle |
| Effort | "2–3 hours" |
| Timing | own session, after the 09-10am restructure |

---

## 2. Measured state (what the file actually is)

| Measurement | Value | How |
|---|---|---|
| `pages/spike_chart.html` | 2007 lines | `wc -l` ✓ matches plan |
| JS module body | **1770 lines** (234→2005) | script tags |
| HTML/CSS + embedded payload | 237 lines | lines 1–236 |
| `buildPane()` | **1105 lines** (900→2004) | fn-boundary scan |
| `buildPane` share of JS | **62%** | 1105 / 1770 |
| Next largest fn | `buildRatioPane` 66, `drawLegEvents` 71, `fatal` 77 | fn-boundary scan |
| `render.py` | 765 lines, **own duplicate bootstrap** | `log`/`fatal`/`v`/`chartOptions`/`buildSection` re-implemented |
| `pages/all_sections.html` | 547 lines | third shell |
| `PHASES` copies | **4**, not 2 | 07-09 `event_phase.py:69` + `smc_events.py:48`; 09-10 `event_phase.py:69` + `smc_events.py:52` |
| `BAND_BIN_START` / `_END` | `6*60+45` / `9*60+9` hardcoded | `spike_chart.html:381–382` |
| `state/band_lookup.json` | exactly 25 keys, `06:45`→`09:09` | loaded keys |
| `SECTION_PAYLOADS` | 2 entries: `07-09am`, `1-230pm` | `:272–275` |
| registry `chart.status=payload_emitter` | **5** sections (07-09, 10-11, 11-12, 12-1, 1-230) | `registry.json` |
| registry `buffer_min` | **`None` for all 6** | `registry.json` |

Two of those rows are a problem the plan does not mention, and one is a problem the
09-10am addition *creates*.

---

## 3. Improvement 1 — split `buildPane`, not the file (the seam is wrong)

`core/ + layers/` as directories is a **file shuffle**. After it, you have eight files
and one of them still contains an 1105-line function — 62% of the JS, untouched, in the
place where every one of the ~10 patch-round bugs actually lived.

The seam has to cut through `buildPane`. It already has internal seams — it creates the
`<section>`, the header, the chart, then adds series and overlays in sequence:

- `buildPane` keeps: section/head/title/close-button DOM, `LWC.createChart`, price+volume
  series, the resize/fit wiring (~250 lines).
- each layer becomes `draw<Layer>(ctx)` where `ctx = {chart, session, series, paneIndex, X0, N}`,
  and registers itself into a `LAYERS` array so the order is data, not code:
  `bands`, `markers` (spikes + SMC family), `legEvents`, `hover` (crosshair + tooltip),
  plus pane-specific `ratio`.
- `bands`/`markers`/`legEvents`/`hover` are exactly the plan's four `layers/` files — the
  directory split survives, it just stops being the only thing that happens.

**Why it matters:** those layers are the ones that produced runtime bugs that
`node --check` could not catch. A per-layer function is the only shape that lets you
assert "this layer drew N marks" independently.

**Effort correction:** the plan says 2–3 h. Decomposing 1105 lines into ~6 registered
draw functions *plus* the file split *plus* the Python dedupe *plus* a browser pass is
**4–6 h**. Calling it 2–3 h is how a refactor gets abandoned halfway with the file
half-split and no green build.

---

## 4. Improvement 2 — section-agnostic is a lie; fix the band grid FIRST (09-10am forces it)

The page claims to be section-agnostic. It is not:

```js
const BAND_BIN_START = 6 * 60 + 45;   // 06:45  <- 07-09am's BUFFERED start
const BAND_BIN_END   = 9 * 60 + 9;    // 09:09  <- 06:45 + 6*24
const BAND_LOOKUP_URL = '/charttools/state/band_lookup.json';  // one global file
```

`band_lookup.json` is 25 keys spanning 06:45–09:09 — precisely 07-09am's buffered window.
`X0` already exists ten lines earlier, so both constants are derivable and the hardcode is
pure laziness.

**Now add 09-10am** (plan: window 08:45–10:15, X0=525, X1=615, 90 bars, buffer 15):

- hover rows exist for 08:45–09:09.
- hover rows are **empty for 09:10–10:15** — 66 of 90 bars, 73% of the window.
- and the global lookup file would have to be keyed/picked per section, or a second file
  becomes a third hardcode.

So the restructure, done as written, ships 09-10am with a dead hover box. **Fix the
contract before the split:**

1. `band_grid: {start_min, end_min, step_min}` goes **into the payload** (per section).
2. the lookup rows go **into the payload** too, keyed `"HH:MM"` — kills the fetch, kills
   the global file, works on `file://`, and stops `SECTION_PAYLOADS` from being a
   half-truth.
3. `BAND_BIN_START = payload.band_grid.start_min` (or just `X0`), `_END` from
   `start + step*(n-1)`.
4. `payload_contract.py` learns `band_grid` + `band_lookup`; the renderer keeps its
   existing "MISSING in payload" degrade path for payloads that predate the field.

This is small, it is a *contract* change (the emitters already exist for 5 sections), and
it is the one thing that MUST precede the 09-10am emitter or we re-open the same files
twice.

---

## 5. Improvement 3 — `PHASES` is 4 copies, and the 09-10am pair is already stale

The plan says "`PHASES` duplicated in 2 renderers". Measured: **4**.

```
07-09am_open/renderers/render_shared_event_phase.py:69   PHASES = ("FLOW","PRIMING","SPIKE","POST","RESIDUAL")
07-09am_open/renderers/render_shared_smc_events.py:48    PHASES = ((name, window, lo, hi), ...)
09-10am_open/renderers/render_shared_event_phase.py:69   (identical line, copied)
09-10am_open/renderers/render_shared_smc_events.py:52    PHASES = ((name, window, lo, hi), ...)
```

And per `PLAN_flatten_09-10am.md` §Phase 1, the 09-10am copies were re-anchored on **09:00**
while the shared module hardcodes the **11:00** offsets — that is the "poison pattern"
already identified. Those two files are exactly what the 09-10am work will touch anyway.

**So: do the Python side NOW, not "next session".** `shared/phases.py::phases_for(anchor)`
returning the 4-tuple form, `anchor` a parameter (07:00 / 09:00 / …), is a
low-risk move that the 09-10am restructure needs regardless. Rides along for free with
the chart work; leaving it for later guarantees four → six copies as sections are added.

Note the two forms are *not* the same shape (5-name tuple vs 4-tuple with windows), so
`phases_for` must return the 4-tuple and `event_phase.py` derives names from it — do not
lose the lo/hi bounds the SMC renderer needs.

---

## 6. Improvement 4 — the plan scopes out `render.py` (765 lines) and `all_sections.html` (547)

`render.py` re-emits its own bootstrap: `log`, `fatal`, `v`, `chartOptions`, `buildSection`,
its own `PANE_H`, its own `BAND_COLOR`, its own fit/range code. It is a **second
implementation** that the restructure plan never mentions. Same for `all_sections.html`.

If `spike_chart.html` becomes ES modules and `render.py` keeps emitting an inline
bootstrap, then after "the restructure" there are still 2.5 implementations and the
duplication got *easier* to miss. Two honest options — pick one and write it down:

- **(a) Absorb:** `render.py` emits a thin HTML shell that imports the same
  `chart/core` + `chart/layers` modules. One implementation, all sections.
- **(b) Quarantine:** declare `render.py` legacy, point every section at
  `payload_emitter` + `spike_chart.html?section=`, and delete `render.py` when the last
  section moves. Gate: registry `payload_emitter` count = 6.

(a) is the real fix; (b) is the cheap one. Silence is not an option — it is how a
"restructure" ends with three renderers.

---

## 7. Improvement 5 — turn "browser-test every layer" into one scripted assertion

The plan's own §5 rule: *"a browser-only artifact needs a browser check"* — and it measures
the cost as ~8 manual layer passes. That is the single largest risk in the effort estimate
and it does not have to be manual.

`tools/cdp_eval.py` already exists. Sequence:

1. before the split, load `spike_chart.html?section=07-09am_open` and read per-layer mark
   counts out of the page;
2. write them to `charttools/tests/golden_0700.json`;
3. after the split, re-run the same probe and **assert equality** per layer.

To make that possible, generalise `window.__leg` (which the plan correctly wants to keep)
into `window.__layers = { bands: n, markers: n, legEvents: n, panes: n }`. This is the
plan's own rule — *"log the count, not the intent"* — applied to the refactor itself, and
it collapses 8 manual passes into one command. Keep `window.__leg` as an alias so nothing
in the notes breaks.

---

## 8. Revised build order

| # | Step | Gate | Est |
|---|---|---|---|
| 0 | `shared/phases.py::phases_for(anchor)`; delete the 4 copies | `pytest shared/tests/` + both sections `--check` exit 0 | 30 m |
| 1 | `band_grid` + `band_lookup` into the payload + contract; renderer derives bins from it | contract test PASS; 07-09am hover unchanged at pixel level | 45 m |
| 2 | `window.__layers` counters + `golden_0700.json` from today's build | golden file written, counts non-zero | 20 m |
| 3 | split `buildPane` → registered `draw*` layer fns | golden counts identical | 2 h |
| 4 | file split `chart/core/` + `chart/layers/` + `palette.js` | golden identical, no `node --check` errors | 1 h |
| 5 | `render.py` decision (a) absorb or (b) quarantine | stated in the plan, not left silent | 30 m–2 h |
| 6 | **09-10am**: `build_0910_payload.py` (08:45–10:15, X0 525, buffer 15), registry → `payload_emitter` + `buffer_min: 15` + `bars_per_date: 90`, add to `SECTION_PAYLOADS` | both sections load via `?section=`; hover non-empty across all 90 bars | 1 h |

Steps 0–2 are contract/data and can land now. Steps 3–5 are the restructure. Step 6 is
the 09-10am addition and it *depends on* step 1 — which is why step 1 cannot wait.

---

## 9. Two registry drifts to fix while we are in there

1. **`buffer_min` is `None` for all six sections**, including 07-09am whose
   `bars_per_date: 150` against `window_min: [420, 540]` (120 core) proves a 15-minute
   buffer exists. The field was added to the contract and never populated. Set it
   (`15`) or drop the field and derive bars from the payload — but do not leave a
   contract field that lies.
2. **`chart.status: payload_emitter` is claimed by 5 sections; `SECTION_PAYLOADS` has 2.**
   10-11, 11-12 and 12-1 cannot be loaded by the page. Either their payloads exist and
   are unregistered, or `status` is optimistic. Measure before repeating the plan's
   "add 09-10am to SECTION_PAYLOADS — one line" claim; the claim has already failed
   three times.

---

## 10. Verdict

- **Agree:** keep the dots and the lines, restyle not rebuild (`PLAN_leg_integration.md`
  §1) · `tool` bands excluded from thickness (§3) · no second SMC dot layer · no span bars
  across panes · keep the 5-colour kind scheme · keep a debug handle · own session for the
  refactor.
- **Improve:** the split must cut `buildPane` (1105 lines / 62% of JS), not just the
  file · move the band grid + lookup into the payload **before** 09-10am · `PHASES` is 4
  copies and belongs in `shared/phases.py` *now* · decide `render.py` explicitly ·
  script the browser check with per-layer golden counts · effort is 4–6 h, not 2–3 h ·
  populate `buffer_min` and reconcile the `payload_emitter` count.

**Net:** I would not build the proposal as written. I would build steps 0–6 above. The
proposal is a good inventory of what is in the file; it is not yet a plan for the thing
that is actually broken, and it was written before 09-10am was on the table — which
changes one of its own assumptions (`band_lookup` as a single global file).

🦝 *Raccoon note: the plan found the right dumpster. It just wants to divide the trash
into eight bins without ever taking the lid off the one bin that is 62% full and smells.
Open that one first — and do it before the new tenant (09-10am) moves in, or you'll be
re-sorting the same garbage twice.*
