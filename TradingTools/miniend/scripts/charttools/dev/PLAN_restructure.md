# PLAN — charttools restructure + all sections  **PLAN OF RECORD**

**Written:** 2026-11-26 · **Status:** ready for phase A · **Supersedes for execution:**
`dev/REVIEW_restructure_plan.md` (assessment/audit trail) and
`dev/ARCHITECTURE_long_term.md` (rationale). Those two stay as references; this file is
the build order.

**Checkpoint behind this work:** commit `968a19c`, tag `pre-charttools-restructure`, tree
clean. Rollback: `git reset --hard pre-charttools-restructure`.

---

## 0. Correction log (read this first — it stops a repeat)

| wrong claim | truth | measurement that killed it |
|---|---|---|
| "The one real cost: ES modules kill `file://`" | `file://` has been dead since **2026-11-16**; the restructure costs **zero** capability | `serve.py:5` docstring (Chrome CORS block, origin `null`); `spike_chart.html:434` root-absolute `await import('/charttools/vendor/vertical-line.js')`; `:283` "needs http (file:// cannot fetch)" |

**Root cause:** a comment was read as a measurement. The stale comment at
`spike_chart.html:268` claimed the page was a single file:// artifact; it never was, since
vendored ESM was externalised ten days earlier.
**Fixed 2026-11-26:** the comment now states http is required and names the measurement.
**Rule for this plan:** *no claim about runtime capability enters this document unless it
cites a `path:line` or a command output.* Prose is not evidence.

---

## 1. Measured diagnosis (the five numbers that drive everything)

| # | Measurement | Value | Meaning |
|---|---|---|---|
| 1 | `spike_chart.html` | 2007 lines; JS body 1770 | the file |
| 2 | `buildPane()` | **1105 lines = 62% of JS** | every new section's feature lands here |
| 3 | Payload emitters (5 sections) | **1894 lines**; 749 diff lines between two of them | copies; docstring says "mirrors … key-for-key" |
| 4 | Registry feature IDs | **24, of which 21 appear once** | 24 names for 7 primitives |
| 5 | `tools/build_band_lookup.py` | **474 lines, 07-09am-hardcoded, parses 3 markdown reports** | a 4th copy of the band windows + a doc-parsing dependency |

Consequence — what one new section costs **today**: a ~380-line emitter copy, a registry
entry with newly invented names, a possible new branch inside `buildPane`, and possibly a
new hardcoded constant (that is exactly how `BAND_BIN_START = 6*60+45` happened, in a file
whose header calls itself section-agnostic).

---

## 2. Invariants (do not trade these away)

1. **One page.** A section contributes a payload + a config. Never a page. (Already written
   in `registry.json`'s `inheritance_rule`; this plan is what makes it enforceable.)
2. **Closed vocabulary.** The renderer layer set is fixed at 7. A genuinely new primitive
   is a reviewed, one-time library addition — never a copy.
3. **Data over prose.** Numbers come from DuckDB or the payload. No layer may depend on
   regex-parsing a markdown report.
4. **Log the count, not the intent.** Every layer returns `{drawn: n}`; that number is both
   the runtime log line and the golden-count assertion.
5. **Nothing deleted on suspicion.** Retirement requires measured proof the target is dead,
   not merely unused-looking.
6. **A browser-only artifact needs a browser check** — scripted (`cdp_eval.py` +
   `node --test`), not eight manual passes.

---

## 3. Target (rationale in `dev/ARCHITECTURE_long_term.md`)

```
charttools/
  sections/<section>.json      ← L0  the ONLY thing that grows with sections (data)
  chart/core/{buildPane,state,init,registry}.js   ← L3  shell, no per-section branches
  chart/layers/{bands,markers,legEvents,ratio,recurrence,hover,guards}.js   ← L3  closed set
  chart/palette.js
  chart/types/payload.d.ts     ← L2  generated from payload_contract.py
  shared/emitters/spike_payload.py   ← L1  emit(cfg) — ONE emitter
  tools/gen_registry.py        ← L4  registry.json + SECTION_PAYLOADS generated
```

Per-section marginal cost after this: **0 lines of JS, 0 lines of new Python** — a config
file and a payload. Flat from 6 sections to 20.

---

## 4. The vocabulary (measured: 24 feature IDs → 7 primitives)

| primitive | previously named | sections |
|---|---|---|
| `bands` | `named_window_bands`, `event_window_bands`, `bands_from_own_findings` | 07-09, 11-12, 10-11 |
| `markers` | `spike_marker_triangle_down`, `five_event_families` | 07-09, 11-12 |
| `recurrence` | `recurrence_panel`, `shared_population_and_recurrence` | 07-09, 09-10 |
| `ratio` | `cross_session_volume_ratio_band` | 07-09 |
| `hover` | `published_rate_hover`, `section_hover_header`, `fractal_depth_keying` | 07-09, 11-12 |
| `guards` | `settlement_ramp_and_round_hour_guards`, `trailing_30_tie_in_flags`, `two_budget_thresholds` | 1-230 |
| `context` (window, not a layer) | `widened_context_window`, `focus_session`, `session_index_keyed_bundles` | 09-10, 12-1 |

Policy, **not** layers: `spike_x_imported_not_restated`, `payload_budget_assert`,
`whole_day_detector` → belong in the contract/validator.

---

## 5. PREREQUISITES — what must be settled before the rebuild

> **Short answer to "must we address other parts of the plan first?": one decision, and
> two mechanical items that this plan absorbs into step 3. Everything else is
> non-blocking.** Detail below; owners and defaults are set so nothing stalls.

### P1 — Decision (yours): does `report_start_of_hour.md` §7b survive?

`up_pct` in `band_lookup.json` (populated 22/25 bins) has **one source**:
`07-09am_open/reports/report_start_of_hour.md` §7b *Direction* (per
`build_band_lookup.py:22`). But `NEXT_SESSION_PLAN.md` §2 lists **"§7 parked → move to an
on-demand tool"** as an open question.

If §7 leaves the report, `up_pct` can never be regenerated and step 3 would bake a value
with no source. Two resolutions:

| | resolution | cost | verdict |
|---|---|---|---|
| **P1-a** | Keep §7b in the report as the `up_pct` authority | 0 — it already works | unblocks now, keeps a markdown dependency |
| **P1-b** | Re-source `up_pct`/`shapes`/`median_pts` from **DuckDB** inside `emit(cfg)` | ~1 h | ✅ **correct** — satisfies invariant 3, deletes the 474-line markdown scraper |

**Recommendation: P1-b, scheduled as part of step 3.** Until it lands, P1-a is the
unblocking default — the existing `band_lookup.json` is valid and already on disk, so phase
A/B need no decision at all.
**Default if you say nothing: P1-a now, P1-b rolled into step 3.**

### P2 — Mechanical (absorbed into step 3): `build_band_lookup.py` is single-section

474 lines, `GRID_START_MIN = 6*60+45`, three hardcoded `07-09am_open/reports/*.md` paths,
11 occurrences of `07-09`. It has **no section argument**, so 09-10am cannot get a lookup
at all. Must become `build_band_lookup.py --section <cfg>` reading `sections/<name>.json`.

### P3 — Mechanical (absorbed into step 3): a 3rd hand-maintained copy of the band windows

`build_band_lookup.py:91-95` holds a literal `BANDS = (("06:45","07:50","tool"), ...)` tuple
— a **third** copy of the windows, alongside `build_0700_payload.py`'s `bands[]` and the
report. One source only: `sections/<name>.json`. This is the same 24-names-for-7-things
disease at the band level, and P2's refactor is the cheapest moment to kill it.

### NOT blocking — explicitly deferred, no action needed before phase A

| item | why it can wait |
|---|---|
| `PLAN_flatten_09-10am.md` Phase 2 (report keep/retire comparison) | decides which **reports** survive, not which **layers** the chart draws. Dormant until the 09-10am *report* work. |
| `PLAN_flatten_09-10am.md` Phase 3 (docs flatten, evidence → DuckDB) | independent of the renderer |
| 113 dead doc paths (`docs/FEATURE_MATRIX.md`, `INVENTORY.md`, `SECTION_BLUEPRINT.md`) | its own plan says "do this **during** the 09-10am restructure, not before" |
| quarantine folder 146 MB, `perf.db` mixed `entry_time`, 5 sessions with 0 trades, `trending.json` 404 | housekeeping, no coupling |
| 30m merge handoff (`market_view.md` §7 = 0 rows, `shared_features/NEXT_SESSION.md`) | **separate thread**, different subsystem |

Nothing in the renderer or the emitter depends on any of the above.

---

## 6. Build order — four phases, each independently revertible

Gate style: **G** = must pass; each phase ends green before the next starts.

### Phase A — contract & data (cheap, unblocks everything, no UI risk)

| # | step | G | risk |
|---|---|---|---|
| A1 | `shared/phases.py::phases_for(anchor)`; collapse **4** copies (07-09 & 09-10 × `event_phase.py` + `smc_events.py`) | `pytest shared/tests/`; both sections `--check` exit 0 | low |
| A2 | `sections/<name>.json` for the 5 payload_emitter sections — **transcription only**, derived from today's constants | generated fields match today's `registry.json` field-for-field | low |
| A3 | `payload_contract.py` → `chart/types/payload.d.ts`; `tsc --noEmit --allowJs --checkJs` gate (**step 0 of the tooling decision**) | `tsc` exits 0 on today's JS | low |
| A4 | `_layers` counters exposed (`window.__layers = {bands:n, markers:n, …}`) + `node --test` golden files from **today's** build | goldens written, every count non-zero | low |

### Phase B — the seam (the actual restructure)

| # | step | G | risk |
|---|---|---|---|
| B1 | `band_grid` + `band_lookup` **into the payload**; page derives bins from it (kills `BAND_BIN_START/_END` + the global side-file + the fetch) | 07-09am hover pixel-identical; contract test PASS | **medium** |
| B2 | split `buildPane` (1105) → registered `draw(ctx) → {drawn}` layer fns | golden counts **identical** to A4 | **medium** |
| B3 | file split `chart/core/` + `chart/layers/` + `palette.js`; relative specifiers | goldens identical; `node --test` imports every module (catches specifier drift) | medium |
| B4 | `check_band_hover.mjs`: regex-scrape → real `import` | test passes without touching the HTML | low |

### Phase C — the growth axis (what makes sections cheap)

| # | step | G | risk |
|---|---|---|---|
| C1 | `shared/emitters/spike_payload.py::emit(cfg)`; 5 emitters → 1 + 3-line shims; absorb **P1/P2/P3** (config-driven band windows; DuckDB-sourced `up_pct` if P1-b) | **`sha256` of emitted payload unchanged** for 07-09am + 1-230pm (field-order-normalised) | **high** |
| C2 | `tools/gen_registry.py` + `--check` wired into `run_section --check` | `--check` exit 0; `buffer_min` populated; `payload_emitter` count == `SECTION_PAYLOADS` count | low |
| C3 | delete the 5 per-section emitter bodies (keep shims) | all 5 sections regenerate identical payloads | medium |

### Phase D — 09-10am (the reason we are doing this)

| # | step | G | risk |
|---|---|---|---|
| D1 | `sections/09-10am_open.json`: window **08:45–10:15** (X0 525, X1 615), `buffer_min: 15`, `bars_per_date: 90`, `layers: [bands, markers, legEvents, hover, recurrence]`, `phase_anchor: "09:00"` | config validates; `gen_registry --check` exit 0 | low |
| D2 | `build_0910_payload.py` = `emit(cfg)` shim; registry `legacy_plotly` → `payload_emitter` | both sections load via `?section=` | low |
| D3 | 09-10am band lookup on the **08:45 grid** via the P2 refactor | hover non-empty across **all 90 bars** (today it would be empty for 09:10–10:15, 66/90 = 73%) | low |
| D4 | `legEvents` on **AVG pane only** (`PLAN_flatten` Rev 3.5) | AVG shows legs, day panes clean | low |
| D5 | delete 09-10am legacy chart files **after** the global chart renders it | 09-10am renders from the one page | medium |

### Phase E — retire the duplicates

| # | step | G |
|---|---|---|
| E1 | `render.py` (765, own bootstrap) + `pages/all_sections.html` (547) — **absorb or delete, decided in writing** | one implementation remains |
| E2 | `open_chart.py` launcher (~15 lines: free port + `webbrowser.open(...?section=)`) | double-click UX restored, better than `file://` |
| E3 | close pass: scripted golden counts + manual pixel check + `close_audit.py --section` | green |

---

## 7. Real costs and accepted tradeoffs

| item | cost | status |
|---|---|---|
| **Module specifiers become a runtime contract** (no bundler to catch a moved file) | real, new | mitigated: `node --test` imports every module → build-time catch; relative specifiers in B3 |
| **`check_band_hover.mjs` breaks** (regex-scrapes the monolith) | real, known | fixed in B4 — becomes a plain `import` |
| **`file://` double-click** | **0 — already dead since 2026-11-16** | not a cost; comment fixed, launcher in E2 |
| 11 HTTP requests vs 1 inline script | ~0 on localhost | ignored |
| 11 files in the Sources panel | ~0, arguably better | ignored |
| **C1 emitter consolidation** | the only genuinely dangerous step | **`sha256` equality gate — do not merge without it** |

**Rejected, with reasons:** Node framework / Vite / Next (`vendor/` is already 252 KB
byte-identical + documented; importmap resolves modules; `serve.py` is already Starlette
`StaticFiles`; a bundler bundles a 1105-line function without finding the seam; a build step
sits between edit and pixels, against invariant 6). **Different server** (protocol problem,
not server problem). **"AI-friendly" framework** (no such thing solves a seam; the real
AI-friendly lever is the generated `payload.d.ts` + typechecker in A3). **Single-file inline
build** (rejected unless a portable artifact becomes a requirement — breaks edit→reload).

---

## 8. Out of scope

- Any rewrite of `shared/` — already 20 well-factored primitives. The work is the **glue**.
- Retiring the 2 legacy HTML in 07-09am (still referenced).
- Committing per-step without your say-so (each phase ends green, then you decide).
- `PLAN_flatten` Phases 2, 3 and 5.

---

## 9. Open decisions (owner: you)

| id | decision | default if silent |
|---|---|---|
| **P1** | `report_start_of_hour.md` §7b: P1-a (keep as source) or P1-b (re-source from DuckDB in the emitter) | **P1-a now; P1-b inside C1** |
| **D-1** | Phase A now, or go straight to B1 (band_grid into payload)? | **Phase A** — A4's goldens are what make B2 provable |
| **D-2** | `render.py`: absorb into the module set, or quarantine then delete? | **quarantine → delete at E1**, gated on payload_emitter == all sections |
| **D-3** | Typecheck gate (A3) in or out? | **in** — it is the one tooling add with real payoff |

---

## 10. Acceptance — the whole thing is done when

1. `pytest shared/tests/` green; `charttools/tests/` green; `node --test` green.
2. `python tools/gen_registry.py --check` exits 0 (no drift).
3. `tsc --noEmit` exits 0 against the generated `payload.d.ts`.
4. Every `payload_emitter` section loads via `?section=` from the **one** page.
5. 09-10am hover is non-empty across all 90 bars; 07-09am hover pixel-identical to `968a19c`.
6. Golden per-layer counts match `968a19c` for 07-09am and 1-230pm.
7. Exactly one chart implementation exists in the tree.
8. Emitted payload `sha256` unchanged across C1 for both reference sections.

🦝 *Raccoon note: the plan now has a correction log, three prerequisites with defaults,
four phases with gates, and one honest list of what it costs. Nothing in it is an opinion
wearing a number's coat.*
