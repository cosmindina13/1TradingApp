# Long-term architecture — charttools + all windows

> **STATUS: historical target + rationale doc.**
> This file explains *why* the six levels exist and the cost curve. The shipped state is
> described in `README.md` (and `OPERATIONS.md`); see the Status note below.

> **Status (2026-12-23):** the `chart/` module split landed (`chart/{core,features,panes}/`,
> 12 files, 810 lines); `tools/gen_registry.py` exists; `render.py` and
> `pages/all_sections.html` are retired per `README.md` §6. Measured registry: 27 feature
> entries, 24 distinct IDs, 22 appear exactly once.

**Question:** we will add every section eventually. We cannot ship 2k lines × 6 windows,
each with its own events and measurements. What is the correct restructure **at all levels**?

**Answer in one line:** *windows must add data, never code.* N windows = 1 renderer,
1 emitter, N configs. Everything below is how to get there, and the measured evidence that
the current layout is already drifting the other way.

---

## 0. The measured diagnosis

Three numbers, all from the tree as it stands:

| # | Measurement | Value | Meaning |
|---|---|---|---|
| 1 | Distinct feature IDs in `sections/registry.json` | **24, of which 22 appear exactly once** (27 entries total, measured 2026-12-23) | the registry is a *diary of ports*, not a vocabulary |
| 2 | Payload emitters across 5 windows | **1,894 lines**; 749 diff lines between two of them | the emitters are copies; their own docstring says "mirrors … key-for-key" |
| 3 | `buildPane()` | **1,105 of 1,770 JS lines (62%)** | one function absorbs every new per-section feature |

The consequence today — what one new section actually costs:

- a **~380-line emitter copy** (measured range 194–504)
- a **registry entry with newly invented feature names** (that is how we got 24/22)
- possibly **a new branch inside `buildPane`** if the feature is genuinely new
- possibly **a new hardcoded constant** — exactly how `BAND_BIN_START = 6*60+45` happened,
  in a file whose comment calls itself section-agnostic

That is the cost curve to break. Not line count — *coupling*.

---

## 1. The insight that makes this tractable

**24 feature names resolve to 7 renderer primitives.** Measured mapping:

| primitive layer | feature IDs that are secretly this | windows |
|---|---|---|
| `bands` | `named_window_bands`, `event_window_bands`, `bands_from_own_findings` | 07-09, 11-12, 10-11 |
| `markers` (point events, by family) | `spike_marker_triangle_down`, `five_event_families` | 07-09, 11-12 |
| `recurrence` pane | `recurrence_panel`, `shared_population_and_recurrence` | 07-09, 09-10 |
| `ratio` pane | `cross_session_volume_ratio_band` | 07-09 |
| `hover` | `published_rate_hover`, `section_hover_header`, `fractal_depth_keying` | 07-09, 11-12 |
| `guards` (annotations, not marks) | `settlement_ramp_and_round_hour_guards`, `trailing_30_tie_in_flags`, `two_budget_thresholds` | 1-230 |
| `context` (window, not a layer) | `widened_context_window`, `focus_session`, `session_index_keyed_bundles` | 09-10, 12-1 |

Three of the 24 (`spike_x_imported_not_restated`, `payload_budget_assert`,
`whole_day_detector`) are **policy**, not rendering — they belong in the contract/validator,
not in a layer list.

**So the layer library is bounded at ~7 and will stay bounded.** That is the whole
architectural bet: if the vocabulary is fixed, windows become configuration. If a new
section genuinely needs primitive #8, that is a reviewed, one-time addition to the library —
not a copy.

---

## 2. The six levels, and the correct shape of each

### L0 — Section config (the only thing that grows)

One file per section, **pure data**, no code:

```jsonc
// charttools/sections/07-09am_open.json
{
  "section": "07-09am_open",
  "window":   { "core": [420, 540], "buffer_min": 15 },   // 07:00-09:00 + ±15
  "grid_min": 6,                                          // band lookup bin
  "layers":   ["bands", "markers", "legEvents", "hover"],
  "focus":    "2026-09-15",
  "spike_x":  "inherit",                                  // never restated
  "phase_anchor": "07:00",
  "emitter":  "spike_payload"                             // which emitter primitive
}
```

This single file replaces: the registry entry, the hardcoded grid constants, the
`SECTION_PAYLOADS` line, and the per-section `PHASES` block.
**Adding section #7 = adding this file. Nothing else.**

`window.core + buffer_min` is the fix for the `buffer_min: None` drift and the
`BAND_BIN_START` hardcode in one move — the renderer reads `payload.band_grid`, which the
emitter derives from `window.buffer_min`, which comes from here.

### L1 — Emitters: 5 → 1 + N configs

`shared/` is **already well factored** — 20 primitives (`spike_builder`, `smc_events`,
`population`, `event_phase`, `anchors`, `measurements`, `coverage`, `structure`, `trend`,
`start_of_hour`, `spike_recurrence`, `event_zigzag`, …). The duplication is **not** in the
analysis; it is in the glue that assembles it. So:

```
~~shared/emitters/spike_payload.py~~     # ONE function: emit(section_cfg) -> payload dict
charttools/emitters/guards.py        # the 1-230pm-only annotation pass
```

- `emit(cfg)` computes X0/X1/N/BASE from `cfg.window`, calls the existing primitives,
  emits the keys named by `cfg.layers`, sets `payload.layers` (see L2), and asserts the
  budget threshold.
- Deletes ~1,600 of the 1,894 emitter lines and, more importantly, deletes the *reason*
  they drift: there is one place where the window is read.
- The per-section emitters stay as **thin** `build_XXXX_payload.py` shims (`emit(load_cfg("07-09am_open"))`)
  only if `registry.json`/`shell.py` still reference those paths — then they shrink to
  3 lines each and the path stays stable.

Gate: byte-identical payload for 07-09am and 1-230pm before/after (`sha256sum` on the
emitted JSON, field-order-normalised). That is the only acceptable proof for a refactor of
5 emitters.

### L2 — The payload contract: declare layers, don't sniff them

Today the page infers what to draw from key presence (`if (payload.bands)`), and
`render.py:12` already states the correct rule: *"a missing layer is a visible in-pane
NOTE ('bands: MISSING in payload'), never a silent zero."* Formalise it:

```jsonc
"layers": ["bands", "markers", "legEvents", "ratio", "hover"],   // declared, ordered
"band_grid": { "start_min": 405, "end_min": 555, "step_min": 6 },
"band_lookup": { "06:45": {...}, ... }                            // in payload, no fetch
```

- `payload.layers` is the **render loop**. The page iterates it; it holds no per-section
  knowledge whatsoever.
- **Declared-but-absent** = a visible NOTE (a bug in the emitter). **Not declared** = not
  drawn, silently and correctly (the section does not have that layer).
- Today these are indistinguishable — that is how a 09-10am hover box can be empty for
  73% of its window and still look "fine".
- `band_grid` + `band_lookup` in the payload is what retires the global side-file, the
  two hardcoded constants, and the `file://` fetch — all three problems, one schema change.

`payload_contract.py` gains `LAYERS` (the closed vocabulary), per-layer required keys, and
a rule that `band_grid` must cover every minute in `minutes`. Closed vocabulary in the
schema is what stops the 24-names-for-7-things drift from recurring at the payload level.

### L3 — The renderer: one page, a bounded layer library

```
charttools/chart/
  core/buildPane.js     ~250 lines  DOM, chart, price+volume, resize   ← the shell
  core/state.js                      payload resolve, X0/X1/N/BASE, AVG/RATIO pseudo-days
  core/init.js                       bootstrap, LWC import, log/fatal
  core/registry.js                   LAYERS = [bands, markers, legEvents, ratio, hover]
  layers/bands.js
  layers/markers.js
  layers/legEvents.js
  layers/ratio.js
  layers/recurrence.js
  layers/hover.js
  layers/guards.js
  palette.js
```

- `buildPane` builds **one** pane and calls `LAYERS` — it contains **zero** per-section
  conditionals. A section it has never seen renders correctly if its payload is legal.
- Each layer: `export function draw(ctx) -> {drawn: n}`. The return value is not decoration
  — it is the golden-count assertion (L5).
- **This library does not grow when windows are added.** It grows only when a genuinely
  new *primitive* appears, which the L2 closed vocabulary makes visible and reviewable.
- Layer order is data (`registry.js`), so 09-10am can put `legEvents` only on AVG without
  touching another layer's code — which is already the agreed 09-10am design
  (`PLAN_flatten_09-10am.md` Rev 3.5: "AVG is pane 0, leg lines live only there").

### L4 — `registry.json` becomes generated, not hand-written

The 24 IDs / 22 singletons are hand-maintenance drift. Once L0 configs exist:

```
python charttools/tools/gen_registry.py   # section configs -> registry.json + SECTION_PAYLOADS
python charttools/tools/gen_registry.py --check   # exits 1 on drift, in CI/run_section --check
```

`registry.json` keeps the *narrative* fields (`spike_rule_of_record`, per-section notes) in
a hand-written `registry.notes.json` that the generator merges — the machine fields
(`window_min`, `bars_per_date`, `buffer_min`, `chart.status`, `layers`) are derived.
This also fixes the two drifts already found: `buffer_min: None` ×6 and
`status: payload_emitter` for 5 windows while `SECTION_PAYLOADS` had 2.

### L5 — Tests: one golden file, per layer, per section

Not "browser-test every layer" by hand. The harness already half-exists
(`dev/check_band_hover.mjs` regex-scrapes the monolith) and `tools/cdp_eval.py` exists:

| test | proves |
|---|---|
| `pytest charttools/tests/` | contract: closed vocabulary, band_grid covers `minutes`, budget |
| `node charttools/tests/layers_golden.mjs --section X` | each layer's `drawn` count == `tests/golden/<section>.json` |
| `node … --regenerate` | re-baselines after an *intended* change (diff is reviewed) |
| `python tools/gen_registry.py --check` | registry cannot drift from configs |

The golden counts come from `draw()`'s return value, so **the test is the same code the
page runs** — no re-implementation, no regex, which is exactly what
`check_band_hover.mjs` cannot do today.

### L6 — Shells: one surviving entry point

| file | now | target |
|---|---|---|
| `pages/spike_chart.html` | 2007 lines, monolith | thin shell: importmap + module import + inlined/`?section=` payload |
| `render.py` | 765 lines, **own duplicate bootstrap** | **deleted** — every section via payload_emitter |
| `pages/all_sections.html` | 547 lines | **deleted** with `render.py`, or becomes the multi-pane gallery that imports the same layer modules |
| `shell.py` | 206 lines | keeps `DEFAULT_PAYLOADS`; reads generated config |

Two implementations of the same chart is the single largest long-term liability. Pick
**absorb-or-delete** explicitly, with the deletion gated on registry
`payload_emitter` count = number of windows.

---

## 3. The cost curve — what this buys

Per-section marginal cost:

| | today (copy-and-adapt) | after this restructure |
|---|---|---|
| Python emitter | ~380 lines copied | **0** — a config file, ~15 lines |
| JS renderer | new branch risk in a 1,105-line fn | **0** — declared in payload `layers` |
| Registry | hand-written, new invented names | **0** — generated |
| Hardcoded constants | +2 per window-specific feature | **0** — derived from `window` |
| Tests | manual 8-layer browser pass | **0** — golden regenerated, diff reviewed |

| windows | today | after |
|---|---|---|
| 6 (now) | 2,007 JS + 1,894 py | ~1,200 JS (bounded) + ~350 py (1 emitter) + 6 cfgs |
| 12 | ~2,007 JS (one page) but ~3,800 py | **~1,200 JS + ~350 py + 12 cfgs** |
| 20 | ~6,300 py, several `buildPane` branches, N× drift | **~1,200 JS + ~350 py + 20 cfgs** |

The JS is already one page, so it does not *multiply* today — but it *accretes branches*,
and that is what turned it into 2,007 lines with a 1,105-line function. The Python
demonstrably multiplies (1,894 lines for 5 windows of one thing). The config approach makes
both flat.

---

## 4. Migration order (each step independently revertible)

Checkpoint exists: `git reset --hard pre-charttools-restructure` (`968a19c`).

| # | step | gate | risk |
|---|---|---|---|
| 1 | `shared/phases.py::phases_for(anchor)`; 4 copies → 1 | `pytest shared/tests/`, both windows `--check` | low |
| 2 | L0 section configs for the 5 payload_emitter windows (derived from today's constants — **transcription, no logic**) | generated registry == hand-written registry, field by field | low |
| 3 | `band_grid` + `band_lookup` into payload; contract learns `LAYERS`/`band_grid` | 07-09am hover identical at pixel level; 09-10am hover non-empty across all 90 bars | **medium** |
| 4 | `window.__layers` counters → golden files from today's build | goldens non-zero, written to disk | low |
| 5 | split `buildPane` → `LAYERS` array | golden counts identical | **medium** |
| 6 | file split `chart/core` + `chart/layers` | goldens identical; served over `serve.py` | medium |
| 7 | ~~`shared/emitters/spike_payload.py`~~ (`emit(cfg)`), 5 emitters → 1 + shims | **sha256 of emitted payload unchanged** for 07-09am + 1-230pm | **high** |
| 8 | `gen_registry.py` + `--check` into CI/`run_section --check` | `--check` exit 0 | low |
| 9 | 09-10am: config file + registry regen (legacy_plotly → payload_emitter) | both windows load via `?section=`; hover non-empty | low |
| 10 | delete `render.py` + `all_sections.html` when payload_emitter = all | every section loads from the one page | medium |

Steps 1–4 are cheap and unblock everything. **Step 7 is the one that needs a hash gate** —
a 5-emitter consolidation that changes one number silently is worse than 1,894 duplicated
lines. Do not run step 7 without the sha256 equality proof.

---

## 5. What this restructure is NOT

- **Not a framework.** No plugin loader, no DI, no config DSL. Seven layer files and one
  `emit(cfg)` function. The vocabulary is closed because a closed vocabulary is the only
  thing that stops 24-names-for-7-things from coming back.
- **Not a bundler.** No rollup/webpack. `serve.py` already mounts `StaticFiles`; ES modules
  over http are enough. Note the `file://` cost people worry about **does not exist** — it
  was lost on 2026-11-16 when `vertical-line.js` became an external ESM import at
  `spike_chart.html:434`, and `serve.py`'s docstring records the measurement. No mitigation
  is needed; replace the stale `:268` comment and, if the double-click UX matters, add a
  ~15-line launcher (`webbrowser.open` on a `serve.py` port) which is better than `file://`
  ever was because `?section=` never worked there.

- **Not a rewrite of `shared/`.** It is already 20 well-factored primitives. The work is in
  the *glue*, and the glue is where every copy lives.
- **Not per-section pages.** Ever. A section contributes a payload + a config; it never
  contributes a page. That rule is already written in `registry.json`'s
  `inheritance_rule` — the restructure is what finally makes it enforceable.

---

## 6. One-sentence version for the plan of record

> Every section is a **config file**; the emitter is **one function**; the renderer is
> **one page with a closed library of seven layers**, driven by a declared `layers` list in
> the payload. Adding a section adds a config and a payload — never code — and the
> growth curve on JS and Python is flat from 6 windows to 20.

🦝 *Raccoon note: right now every new section gets its own little cardboard box, and we
label each box in a new language. Seven real objects, twenty-four labels, five copies of
the same 380 lines. Stop building boxes. Build seven shelves and hand out a recipe card.*

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `shared/emitters/spike_payload.py` | never existed in any commit |
