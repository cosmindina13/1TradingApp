# Section organisation assessment — and the reusable blueprint

**What this file is.** The audit below (§ Section A / Section B / A-vs-B) rates the two
sibling sections as they stood on **2026-10-26**; it is a historical record, and the doc
names it cites may have moved since. Everything from **"Spike measurements — the uniform
section block"** onward is the *live* part: the reusable blueprint another section should
follow when it adopts these measurements.

# Section A — 07-09am_open (§1.2 ratings)
| Axis | Score | One-line justification |
|---|---|---|
| **Discoverability** | **3** | `README.md` is at the root and opens with a "read in this order" table, but item #4 of that table (`List_of_filters.md`) and almost every script path it names do not exist at the stated location. |
| **Doc clarity** | **3** | Docs are unusually rich (denominators, "do not claim" lists, round-hour-artifact warnings) yet contradict reality: `docs/FEATURE_MATRIX.md` row 19 declares `07-09am_open/run_section.py` **NOT BUILT** while it exists and works, and row 10 states *"there is no `../shared/query.py`"* while `shared/query.py` is present. |
| **Structure coherence** | **3** | The layered intent (`pipelines/` = stages, `renderers/` = output, `findings/` = evidence, `reports/` = output, `render_parts/` = renderer internals) is right, but two near-identical renderer packages (`report_parts/` and `report_parts_main/`) and executable `.py` + trade `.csv` files living inside `docs/Tutorials/` break the layering. |
| **Signal-to-noise** | **2** | `docs/prediction_protocol/` holds three dated near-copies (2026-09-17, 09-18, 10-01) of the same six-file set; `docs/INVENTORY.md` has **two separate `## 6.` sections** plus a `## 6. CORRECTION` that supersedes §3.3; `reports/` ships a hand-copied duplicate `List of info for trading -  safe Copy.md`. |
| **Data-to-feedback path** | **4** | Genuinely good: `reports/07-09am.html` is named as *"the main report — start here"*, and `findings/07-09am_scan.json` is the single machine authority every report is a projection of. Cost: a second "start here" (`reports/07_00am_opening_index.md`) competes for the opening window. |
| **AI onboarding cost** | **2** | README asks for 6 files before productivity, `INVENTORY.md` is 441 lines with an in-place correction history, and the AI must first *verify* that the paths it was given exist — the doc↔filesystem drift costs a round of `ls` before any work starts. |
# Section B — 09-10am_open (§2.2 ratings)
| Axis | Score | One-line justification |
|---|---|---|
| **Discoverability** | **4** | `README.md` line 6 is literally `## ▶ RUN THIS SECTION — one command`, immediately followed by the command and a five-row flag table; `docs/SECTION_HANDOFF.md` opens with a numbered "Start here" list that names the storage authority in 7 lines. |
| **Doc clarity** | **4** | Four small docs with one job each — inventory (identifiers/thresholds/owners), contract (storage layout), matrix (reuse boundaries), handoff (state) — 541 lines total. Minus: `SECTION_HANDOFF.md` says the London sell scan terminates on **2/17** sessions while `README.md` says **11/17 confirmed**, and `EVENT_DATA_CONTRACT.md` is still stamped `Status: Proposed repository layout`. |
| **Structure coherence** | **4** | `event_data/normalized/<module>/<date>.json` is an unambiguous per-module/per-session authority, mirrored by `manifest.json`; retired files are quarantined under `.retired/` with a timestamp prefix. Minus: nine `.py` files still sit flat at the root and `__pycache__/` is committed. |
| **Signal-to-noise** | **3** | `.retired/` and the `report_09am_30days` naming are clean, but a committed root `__pycache__/` (13 `.pyc`), a second `tests/__pycache__/`, and two reports duplicated byte-for-byte between the section root and `event_data/reports/` all compete for attention. |
| **Data-to-feedback path** | **3** | The path is unambiguous (`run_section.py` → `event_data/normalized/` → `event_data/reports/part1+part2`), but feedback is split across **two** part-reports by detector tier, so a trader must open both to answer one question, and there is no single rendered/HTML session card. |
| **AI onboarding cost** | **4** | ~540 doc lines in a stated order, one entrypoint, one storage authority; the AI can be productive after `README.md` + `docs/SECTION_HANDOFF.md` alone. |
# Comparison — A vs B (§3)
| Axis | A `07-09am_open` | B `09-10am_open` |
|---|---:|---:|
| Discoverability | 3 | **4** |
| Doc clarity | 3 | **4** |
| Structure coherence | 3 | **4** |
| Signal-to-noise | 2 | **3** |
| Data-to-feedback path | **4** | 3 |
| AI onboarding cost | 2 | **4** |
| **Overall (mean, rounded)** | **3** | **4** |
# New marks — A/B old → new (§9.2)
| Axis | A old → **new** | B old → **new** | What moved it |
|---|---|---|---|
| **Discoverability** | 3 → **4** | 4 → **3** | A's README now names real `pipelines/`/`renderers/`/`tools/` paths and a two-tier order that works. B's README points at `plan.md`, `IMPLEMENTATION_PLAN.md` and `docs/retired_2026-10-26/` — all three absent. B regressed on its own strongest axis. |
| **Doc clarity** | 3 → **4** | 4 → **3** | A: five docs stamped `AS-BUILT \| as-of 2026-10-26`, matrix row 19 fixed, `DATA_CONTRACT.md` states authority and the "JSON wins, report is wrong by definition" rule. B: stamps still non-final (`Phase 1 classification`, `Checkpoint inventory`) and one entire read-order document is gone with dangling references left behind. |
| **Structure coherence** | 3 → **4** | 4 → **4** | Both now share the same layering. A: `pipelines/` stages, `renderers/` output, `render_parts/` internals, plus an owner table for the two render packages. B: gained `pipelines/`/`renderers/`/`tools/`, so the flat-root penalty is gone — but `render_parts/report_parts/` is an **empty** stub. |
| **Signal-to-noise** | 2 → **3** | 3 → **3** | A: duplicate report copy removed, `INVENTORY.md`'s double `## 6.` collapsed — but three parallel `prediction_protocol/` copy-sets and code inside `docs/Tutorials/` remain. B: committed `__pycache__` at root (14 `.pyc`, now ignored but tracked), `event_data/reports/` still mirrors `reports/`, `TOMORROW_TODO.md` at root. |
| **Data-to-feedback path** | 4 → **5** | 3 → **3** | A: one named artifact (`reports/07-09am.html`), one authority sentence (README line 8), contract with rollback. B: authority stated (`event_data/normalized/`, verified 141 files / 8 modules) and rollback stated, but feedback still splits across two part-reports and there is still **no rendered/HTML session card**. |
| **AI onboarding cost** | 2 → **4** | 4 → **3** | A: Tier 1 is two files to productivity. B: Tier 1 is three entries and two of them do not exist, so the cheap path now fails first. |
| **Overall (mean)** | **3 → 4.00** | **4 → 3.17** | A rounds to **4**, B rounds to **3** |

## Spike measurements — the uniform section block

Every section that publishes spike measurements ships the same seven blocks, in the same order, from the same shared detectors. A section owns its window literals and its SQL slice; it does not own the arithmetic.

### (a) The 7 sections of a `spike_measurements` report

1. **Both happen** — a volume spike AND a structure break together. Detector: cross-day leave-one-out **2.0x** volume (`shared.spike_builder.build_spike_events`), spike↔structure break within **NEAR = 5** minutes, significant leg required. Call it with the window arguments as required keyword arguments: `lo`, `hi`, `pre_roll`, `section_range` (`lo`/`hi`/`pre_roll` have no defaults; `section_range` is the section's own significance denominator and must be passed, even though the signature defaults it to `None`).
2. **Volume spikes** — where volume spikes tend to happen. Same `build_spike_events` clusters, `BOTH ∪ VOL_ONLY`.
3. **Structure changes** — where bull/bear structure changes tend to happen. Same `build_spike_events` clusters, `BOTH ∪ PRICE_ONLY`; the breaks themselves come from `shared/smc_structure.py`.
4. **Trailing LIVE episodes** — trailing-baseline 1-minute episodes. Detector: `shared.spike_recurrence.episodes(..., contiguous=True)` with `SpikeConfig(baseline_minutes=30, spike_ratio=1.3)` and a warm pre-roll (08:00 for the 09:00–10:00 section; only episodes whose peak lands inside the section report). This is the LIVE view and is deliberately NOT the cross-day detector above.
5. **Half-volume** — volume spike, no significant price move. Same `build_spike_events`, class `VOL_ONLY`.
6. **Half-price** — price move, no notable volume spike. Same `build_spike_events`, class `PRICE_ONLY`.
7. **Consumption** — how much of a move survives. `shared/consumption.py` grades: **HELD** < 50 % given back, **PARTIAL** 50–99 %, **FULL** ≥ 100 %, anchored on each leg's own origin extreme.

Sections 1, 2, 3, 5 and 6 are therefore ONE detector (`build_spike_events`) split into classes — not five measurements. Section 4 is a different (trailing) detector, and section 7 is a post-hoc grade applied to the legs, not a detector of its own. A section that reports seven numbers is not running seven scans.

### (b) Adoption procedure for a new section

1. **Measure whether the section already has an equivalent before writing anything.** Grep the section's pipelines for an existing detector; do not build a second one beside it.
2. **Lift to `shared/` rather than copy.** If the measurement is genuinely new, move the arithmetic into `shared/` and leave the section owning only its window literals and SQL slice.
3. **Add a parity test asserting the section's published totals.** The test must pin the exact totals the report prints (event counts by class, trailing-episode count), so a silent detector drift fails CI.

### (b2) Known blocker before reuse

`shared/event_phase.py` hardcodes the 11:00 event: the default `PhaseWindows` set fixes `flow_hi = 660`, `event_min = 660` and the 10:40–11:00 / post-11:00 windows, and `PhaseConfig`'s thresholds are all normalized against that same pre-11:00 range. It must be parameterised before any other section reuses it; reusing it as-is measures 11:00 for every caller.

### (c) Shared measurements now available to every section

- `shared.spike_recurrence.episodes(...)` — trailing-baseline 1-minute episodes (`contiguous=True`).
- `shared.spike_builder.build_spike_events(...)` — cross-day LOO spike/break/leg/cluster/consumption builder.
- `shared.consumption` — HELD / PARTIAL / FULL grades and the calibrated thresholds.
- A numeric-summary helper (count / mean / median / min / max) currently lives in `09-10am_open/render_parts/report_parts_v2/common.py` (`numeric_summary` / `stats`). It is a **candidate for a shared home but is NOT moved in this task** — noted explicitly so the next section does not copy it a third time.

Two more things every section must share, because a report is only comparable if its inputs are: the SMC-calibrated instruments in `shared/smc_events.py` (`MIN_LEG_BARS`, `LEG_RANGE_FRAC`) and the population source `shared.population.usable_sessions` — every section must use the same population rule.

### (d) Two hard rules that came out of adopting this in 09-10am

1. **Every `shared/` module takes its window as a REQUIRED keyword argument — no defaults.**
   A default clock is how one section silently measures another section's hour. `lo`, `hi`
   and `pre_roll` in `build_spike_events` have no defaults on purpose; a missing window must
   raise `TypeError`, not fall back to 09:00. (`shared/event_phase.py` is the counter-example:
   it hardcodes 11:00 and every caller measures 11:00.)
2. **A parse-vs-recompute check returns `n/a`, never `True`, on zero parsed rows.** An empty
   comparison passes vacuously and reports a fake green. Assert `parsed > 0` before claiming
   a match. (Caught in `09-10am_open/chart/render_report_html.py` when a retired table left
   the parser with 0 rows and the gate still said "matches".)

Both live in `09-10am_open/docs/INVENTORY.md` under **Verification**, with the commands that
enforce them (`python tools/check_doc_claims.py --live` must print 0 failed).

