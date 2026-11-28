> **Path note (2026-11-28):** this document predates the folder swap. `charttools-prototype/`
> is now `charttools/` (the official tool), and the former `charttools/` is `charttools-old/`.
> Paths below are historical and were NOT rewritten, so the record stays honest.

# PLAN — charttools restructure + all sections  **PLAN OF RECORD**

**Written:** 2026-11-26 · **Status:** ready for phase A · **Supersedes for execution:**
`dev/REVIEW_restructure_plan.md` (assessment/audit trail) and
`dev/ARCHITECTURE_long_term.md` (rationale). Those two stay as references; this file is
the build order.

**Checkpoint behind this work:** commit `968a19c`, tag `pre-charttools-restructure`, tree
clean. Rollback: `git reset --hard pre-charttools-restructure`.

---

## STATUS — 2026-11-28 (execution moved to the prototype)

**Working tree is now `TradingTools/miniend/scripts/charttools-prototype/`** (a copy of
`charttools/` made 2026-11-28). The original `charttools/` is untouched and still serves.
Handoff at the end is a **folder rename**, not a merge:

```
charttools  ->  charttools-old
charttools-prototype  ->  charttools     (+ update section.meta.json chart.source,
                                          registry.json "source" fields, render.py DEFAULT_OUT)
```

| step | status | note |
|---|---|---|
| A1 phase renderers | ✅ | **DONE 2026-11-28.** All four renderers collapsed to one module per concern + shims, BYTE-IDENTICAL on both sections: event_phase 0700 `9d88f5ba` / 0910 `f5b39dba`; smc_events 0700 `7ece4e0f` / 0910 `f083a3a5`. 512+666 lines → 234+46+46 plus one shared module and two shims. Two real per-section differences found by measurement and moved to config: the parity-doc filename and the zone-caption sentence. Gate used: working-tree md5 (git show is invalid — CRLF normalisation) |
| A2 configs | ✅ | 07-09am + 09-10am only — other sections' data is not ready (scope cut 2026-11-28) |
| A3 typecheck | ❌ **DROPPED** | **Scope creep, not a blocker.** Verified 2026-11-28: no `tsc` on PATH, `npm ls -g typescript` empty, no `node_modules`, **no `tsconfig.json` and zero `.ts`/`.d.ts` files in the repo**. `npx tsc` does not even fetch TypeScript — the npm package named `tsc@2.0.4` is an abandoned squatter; the real one is `typescript`. Adding a compiler + a generated `.d.ts` + a new file type to a *restructure* is a new feature, not a refactor. A4's behavioural checks verify more (they run the real modules) and cost nothing at runtime |
| A4 goldens | ✅ | **DONE — 120 asserting checks over 8 modules, every suite proven to fail under mutation.** `check_core.mjs` (ids, sync-x — 13) · `check_features.mjs` (lines, create, save — 37) · `check_panes.mjs` (pane helpers, pane manage, menu — 70). Still uncovered: `toolbar.js`, `templates.js`, `panes/wire.js`. **`node --test` remains a false gate** (0 tests discovered) |
| **B1 payload lookup** | ✅ | **DONE** — `band_grid` + `band_lookup` now emitted by BOTH sections; page lost `SECTION_LOOKUPS`, `bandLookupUrl()`, the fetch and the hardcoded `BAND_BIN_START/_END`. 09-10am had **neither** key before (the two payloads did not share a contract) |
| **B2 split `buildPane`** | ✅ | `drawBands()` + `drawMarkers()`; counts identical |
| **B3 file split** | ✅ | **DONE** — `chart/core` + `chart/features` + `chart/panes`, 11 modules; page **2,046 → 1,449 lines**; relative specifiers verified |
| **B4 `check_band_hover`** | ✅ | **DONE by hand** — `bandTipRows` → `chart/features/bandtip.js`; the test now **imports** the module and asserts (12/12), instead of scraping the page and printing rows |
| C1 shared emitter | 🟡→ | **`emit(cfg)` PROVEN on 07-09am**: `shared/emitters/spike_section_payload.py` (SectionCfg + emit, reusing `_shared.payload_core`) reproduces `3058df8942482c219f38df67ff855971` EXACTLY, reading `global_processed.bars`. The DB is a config field (`cfg.db`/`cfg.bars_table`) on purpose — `payload_core.DB` feeds FIVE emitters, so a global switch would break 10-11/11-12/12-1. Remaining: 09-10am emitter, then C3 for the other sections |
| C2 `gen_registry.py` | ✅ | `tools/gen_registry.py`, `--dry-run`/`--check`, gate proven to fail on drift |
| C3 delete emitter bodies | ⏭️ | not started (follows C1) |
| D1 09-10am config | ✅ | `[525,615]`, `phase_anchor 09:00`, 5 layers — matches emitter `X0_MIN/X1_MIN` |
| D2 registry status | ✅ | 09-10am → `payload_emitter`, 1-line diff, `check_registry` exit 0 |
| D3 09-10am band lookup | ✅ | own grid, 15 bins, read from the payload |
| D4 legEvents AVG-only | ✅ | already live (Rev 3.5) |
| D5 delete legacy chart files | ⏭️ | after the global chart renders 09-10am |
| E1–E3 retire duplicates | ⏭️ | not started — **Phase E is what makes this real** |

**Phase B is COMPLETE** (tag `b3-b1-b4`, commit `880491c`). Next: **C1+C3** (the growth axis — biggest remaining piece), then A1 and D5, then Phase E + the folder swap. A3 is dropped, A4 is done.

## Delegation doctrine — batch, don't babysit

**Measured over 12 slices: review overhead was ~3 coordinator steps per 4–6 step worker job.**
That ratio is backwards. The worker is free; the coordinator is the bill. Fix the cadence, not
the worker.

- **One dispatch = 4–6 steps of work.** If a brief has fewer than 3 steps you should have done
  it yourself or folded it into the next one.
- **Review ONCE, at the slice boundary, against a machine gate** (`node dev/check_x.mjs`,
  `node --check`, a counts gate). Never review mid-run, never re-read the transcript.
- **The gate is what makes batching safe**, not supervision. A brief with a hard acceptance
  command can absorb a much larger scope than a brief without one — so *invest in the acceptance
  command*, then let the worker run.
- **Verify, don't re-run.** Re-run the gate and read the diff. Do not replay the worker's
  internal checks; it self-verifies and hands back a receipt.
- **Re-dispatch only on a failed gate**, with the failing output pasted into the new brief.

**Known transitional duplication:** the 09-10am emitter writes
`charttools/sections/09-10am_open/0910_chart_payload.json` while the page reads
`charttools-prototype/sections/…`. Both copies were synced; **the folder swap in the
handoff is what permanently removes the second tree.**

**New finding that changes A2:** `registry.json` is **stale** vs the emitters (07-09am
`[420,540]` vs `405,555`; 09-10am `[540,600]` vs `[525,615]`) and carries `buffer_min` for only
2/6 sections, `layers`/`phase_anchor` for 0/6. **A2's gate must compare against the emitter, not
the registry** — and `gen_registry.py` (C2) should generate the registry *from* the configs.

**Companion doc:** `dev/PLAN_BONSAI_LIMIT.md` — how the larger steps will be attempted with the
local 27B worker, and how its ceiling will be measured.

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
| 2 | `buildPane()` | ~~**1105 lines = 62% of JS**~~ → **102 lines (MEASURED 2026-11-28)** | **STALE MEASUREMENT.** Brace-depth scan: `buildPane` starts 988, closes 1089. The 1105 figure was wrong or predates a split. B2 is effectively complete — see B2 row |
| 3 | Payload emitters (5 sections) | **1,894 lines** → **1,910 measured 2026-11-28** (0.8% off — claim STANDS). 5 files; 1,019 distinct lines; **231 shared by 2+, = 686 duplicated line-instances = 46.5%** | copies confirmed. **Undetected 6th clone:** `charttools/sections/09-10am_open/build_0910_payload.py` (558 lines) lives outside `<section>/chart/` and was never in this count |
| 4 | Registry feature IDs | **24, of which 21 appear once** → **24 distinct, 22 once, 2 repeat** (measured 2026-11-28). 27 entries across 6 sections: 8/4/3/5/4/3 | claim STANDS (off by one). Only 2 shared ids: `spike_x_imported_not_restated` (3×), `payload_budget_assert` (2×) |
| 5 | `tools/build_band_lookup.py` | ~~**474 lines, 07-09am-hardcoded, parses 3 markdown reports**~~ → **PARAMETERISED 2026-11-28** — gained `--grid-start`, `--bins`, `--reports`, `--spike-report`; 09-10am now builds its own 15-bin grid at 525 | **FIXED.** Remaining defect: the `<section>/chart/` vs `charttools/sections/` split means 09-10am's emitter does not live where its 5 siblings do |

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
| A1 | **MEASURED 2026-11-28.** The "4 copies" are the **four RENDERERS**, not the logic: `shared/event_phase.py` and `shared/smc_events.py` are *already* shared and already imported by both sections — zero duplication there. `render_shared_event_phase.py` is 07-09am 256 / 09-10am 256 lines with **90% identical** non-blank lines (187/208); `render_shared_smc_events.py` is 338/328 with **93%** (254/273). The entire difference is **configuration + prose**: phase window minutes (`flow_lo 405→525`, `event_min 470→540`, `post_lo 471→541`, `post_hi 497→567`, `priming_lo 465→525`), `BAR_LO/HI` (`06:45/09:15` → `08:45/10:15`), the section label, and the explanatory strings. **No structural difference.** → one config-driven renderer per concern + 2 thin shims; 1,178 → ~600 lines | **`pytest shared/tests/` DOES NOT EXIST** (phantom gate, same disease as A3/`node --test`). Real gate: both sections `run_section.py --check` exit 0 **and** regenerated reports byte-identical | low |
| A2 | `sections/<name>.json` for the 5 payload_emitter sections — **transcription only**, derived from today's constants | generated fields match today's `registry.json` field-for-field | low |
| A3 | ~~`payload_contract.py` → `chart/types/payload.d.ts`; `tsc --noEmit --allowJs --checkJs`~~ **DROPPED 2026-11-28** — nothing to typecheck (no TS in the repo), new toolchain in a refactor, and the `.d.ts` would be *generated from the emitters*, so it checks the JS against its own generator: a tautology gate, the same disease as the old `check_band_hover`. Behavioural node checks are the gate instead | — | — |
| A4 | `_layers` counters exposed (`window.__layers = {bands:n, markers:n, …}`) + `node --test` golden files from **today's** build | goldens written, every count non-zero | low |

### Phase B — the seam (the actual restructure)

| # | step | G | risk |
|---|---|---|---|
| B1 | `band_grid` + `band_lookup` **into the payload**; page derives bins from it (kills `BAND_BIN_START/_END` + the global side-file + the fetch) | 07-09am hover pixel-identical; contract test PASS | **medium** |
| B2 | split `buildPane` (1105) → registered `draw(ctx) → {drawn}` layer fns | golden counts **identical** to A4 | ✅ **DONE** — `buildPane` measured at **102 lines** (988→1089); `drawBands()` + `drawMarkers()` extracted 2026-11-28, counts verified identical (18 panes, 209 events, 324 band lines) | **medium** |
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
| D3 | ✅ **DONE 2026-11-28** — 09-10am band lookup on the **08:45 grid**; page reads its own section's lookup | hover non-empty across **all 90 bars** (was empty for 09:10–10:15, 66/90 = 73%) | low |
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
| **Module specifiers become a runtime contract** (no bundler to catch a moved file) | real, new | mitigated: **`dev/check_*.mjs` imports every module** → build-time catch (NOT `node --test`, which discovers 0 tests and catches nothing); relative specifiers in B3 |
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

1. `pytest shared/tests/` green; `charttools/tests/` green; **every `dev/check_*.mjs` suite
   green** — and each one proven to fail under mutation. (`node --test` discovers **0** tests:
   it is a false gate, not a criterion.)
2. `python tools/gen_registry.py --check` exits 0 (no drift).
3. ~~`tsc --noEmit` exits 0 against the generated `payload.d.ts`.~~ **DROPPED** — no TypeScript
   in the repo and no compiler installed; the behavioural suites cover this and verify more.
   A generated `.d.ts` checked against the code that generated it proves nothing.
4. Every `payload_emitter` section loads via `?section=` from the **one** page.
5. 09-10am hover is non-empty across all 90 bars; 07-09am hover pixel-identical to `968a19c`.
6. Golden per-layer counts match `968a19c` for 07-09am and 1-230pm.
7. Exactly one chart implementation exists in the tree.
8. Emitted payload `sha256` unchanged across C1 for both reference sections.

🦝 *Raccoon note: the plan now has a correction log, three prerequisites with defaults,
four phases with gates, and one honest list of what it costs. Nothing in it is an opinion
wearing a number's coat.*

---

## MEASUREMENT PASS — 2026-11-28 (Bonsai `deleg_38593d5f`, re-verified by coordinator)

Every number below was produced by a command, never by a model. Four of the plan's five
headline measurements were re-tested.

| # | claim | measured | verdict |
|---|---|---|---|
| 2 | `buildPane` 1105 lines = 62% of JS | **102 lines** (starts 988, closes 1089, brace-depth scan) | ❌ **WRONG by 10x.** Likely measured the whole module IIFE, not the function |
| 3 | 5 emitters, 1,894 lines | **5 emitters, 1,910 lines** | ✅ **STANDS** (0.8% off) |
| 4 | 24 feature ids, 21 once | **24 distinct, 22 once, 2 repeat** | ✅ **STANDS** (off by one) |
| 5 | `build_band_lookup.py` 474 lines, 07-09am-hardcoded | **486 lines, parameterised** (`--grid-start`, `--bins`, `--reports`, `--spike-report`) | ✅ **FIXED today** |

### C1 is justified by the data
```
5 emitters      1,910 lines
distinct lines  1,019
shared by 2+      231 distinct lines  =  686 duplicated line-instances
                                        =  46.5% of all emitter lines
```
The shared surface is boilerplate + the **payload envelope**, not algorithms:
`import json/sys/pathlib` (5x), `sys.path.insert` (5x), `DB = "...replaydata.duckdb"` (4x),
`blob = json.dumps(payload, separators=(",",":"), allow_nan=False)` (4x),
`"baseline": "hour_slot"` (4x), `"half_open": True` (4x), `"dropped": DROPPED` (4x),
`DROPPED = [...]` (4x). Only 11 shared `def` lines.

**C1 slice 1 design:** a `sections/_shared/payload_core.py` holding the DB constant, the
read-only bar read, the bucket grouping, the envelope keys and the final `json.dumps`
+ budget assert. Migrate ONE emitter first; gate = payload **byte-identical**.

### C1 gate baseline (payload sha256, first 16 chars)
```
2255860f585d9080  07-09am_open/chart/0700_chart_payload.json
accbed1a6e5b802a  1-230pm_open/chart/1230_chart_payload.json
2e803abe22581764  10-11am_open/chart/1010_chart_payload.json
3bf0f1d311a014be  11-12am_open/chart/1110_chart_payload.json
85fab83311915bd4  12-1pm_open/chart/1200_chart_payload.json
```

### ~~BLOCKING RISK~~ RESOLVED 2026-11-28 - prototype committed as `c9332f7`
`git status` reports `?? TradingTools/miniend/scripts/charttools-prototype/` - **the entire
folder is untracked** (62 files; 49 committable, 7 gitignored, 5 generated payloads).
Consequences:

- **E1 (delete `m.mjs`) is UNBLOCKED** by `c9332f7`. `m.mjs` (1,780 lines) is now tracked, so a
  delete is recoverable with `git checkout`. Reference count stays **0** repo-wide (html/py/mjs/json/md/sh,
  excluding dev/). Still: a fresh folder being untracked before its first commit is normal - the risk
  was only that a *delete* would have been irreversible.
- Every change made today (`drawBands`, `drawMarkers`, `band_grid`, `SECTION_LOOKUPS`,
  `?section=` routing, `--grid-start/--bins/--reports/--spike-report`) is now committed.

**Order:** prototype committed `c9332f7` -> E1 delete (now safe) -> **C1 slice 1 in flight** (`deleg_be3321d1`).

---

## C1 PHASE 1 — shared payload envelope (DONE 2026-11-28)

Created `scripts/_shared/payload_core.py` (20 lines) owning `DB`, `PAYLOAD_WARN_KB`,
`PAYLOAD_FAIL_KB` and `dumps_payload()`. All **5** `<section>/chart/` emitters now import it.

| emitter | hash before | hash after | verdict |
|---|---|---|---|
| 07-09am | 2255860f585d9080 | 2255860f585d9080 | identical |
| 1-230pm | accbed1a6e5b802a | accbed1a6e5b802a | identical |
| 10-11am | 2e803abe22581764 | 2e803abe22581764 | identical |
| 11-12am | 3bf0f1d311a014be | 3bf0f1d311a014be | identical |
| 12-1pm  | 85fab83311915bd4 | 85fab83311915bd4 | identical |

All five re-run by the coordinator, rc=0, payloads byte-identical. Zero raw
`json.dumps(payload, ...)` calls remain in the five sibling emitters.

### Latent bug fixed on the way
Every emitter serialised the payload **twice**: once as `blob =` for the size check, then again
inline at the write. The bytes that were size-checked were never guaranteed to be the bytes
written. The write path now calls `dumps_payload(payload)`, so the checked object and the
written object are produced by the same function.

### Honest measurement — the envelope was the small half
```
duplicated line-instances:  686 (46.5%)  ->  680 (46.3%)      removed 6
```
C1's constant extraction is structurally right (one definition of the DB path, the budget and
the serialisation) but it **barely moves the duplication number**. The remaining 680 instances
are not the envelope: they are the **payload assembly** — bucket grouping, per-day series,
band and event shapes. That is the real C1, and it is still open.

### Remaining known duplicates
- `charttools/sections/09-10am_open/build_0910_payload.py` (558 lines) still has its own raw
  `json.dumps` at :432 and :538 — it is the 6th clone, outside `<section>/chart/`, and was
  never in the 5-emitter measurement.
- The five siblings still share ~680 duplicated lines of payload-assembly code (C1 phase 2).
