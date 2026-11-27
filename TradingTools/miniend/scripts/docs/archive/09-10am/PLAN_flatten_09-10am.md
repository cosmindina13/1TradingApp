# PLAN — flatten 09-10am_open the way 07-09am was flattened

> **SUPERSEDED FOR EXECUTION by `docs/PLAN_restructure_0910am.md`** (2026-11-26).
> Kept because it is the *why*: the measured starting state, Phase 1's result (the 5
> shared reports), and the four standing rules. The build order, the file disposition
> tables and the acceptance ticks live in the new plan, which follows
> `scripts/docs/SECTION_RESTRUCTURE_PLAYBOOK.md`. Do not execute from this file.

Date: 2026-11-25 (UTC). Mode: **PLANNING** — no edits until reports are compared.
Status: Phase 1 DONE (5 shared reports generated). Phases 2-5 pending a user decision.

## Goal

09-10am ends up with the same shape as 07-09am: **two docs**, shared tools
called with the section's own bars, data in **DuckDB** (not JSON), and a chart
on the global `charttools` substrate — so the six sections stop carrying
divergent documentation and divergent charts.

## Standing rules (user-set)

- **The chart is GLOBAL.** `charttools/pages/spike_chart.html` is the only chart.
  No section keeps its own version. 07-09am keeps its legacy plotly page ONLY as
  a feature donor — features are ported into the global tool slowly, then the
  legacy page is retired.
- **Data goes to DuckDB, not JSON**, unless there is a stated reason. Evidence
  JSON (`event_data/*.json`, `findings/*.json`) is legacy.
- **Documentation unifies**: two docs per section (README + docs/REPORT_INDEX.md).
  A fact about a shared tool belongs where the tool lives, not in the section.
- **Nothing is deleted on suspicion** — measure load-bearing content first.

## Measured starting state

| | 07-09am (target shape) | 09-10am (now) |
|---|---|---|
| docs/ | 2 (+1 leftover) | 13 → (Report summery deleted 2026-11-25) |
| section_index | `docs/REPORT_INDEX.md` | `docs/INVENTORY.md` (`layout: legacy`) |
| stages | 11 | 3 (+1 optional `buffer`) |
| shared reports | 5 | **5 — DONE 2026-11-25** |
| evidence store | DuckDB + JSON | **JSON** (`event_data/`, `findings/`) |
| chart | payload_emitter (global) | legacy_plotly (to be deleted) |

## Phase 1 — export the shared reports for 09-10am — **DONE**

Copied the 5 `render_shared_*.py` from 07-09am, changed ONLY the window
(08:45-10:15, 90 bars) and the section name. All 5 ran and wrote real reports:

| report | 09-10am result |
|---|---|
| shared_window_registry.md | 09-10am = 09:00-10:00, 60 bars (buffer would make 90) |
| shared_spike_recurrence.md | 742 spikes / 79 windows; 9 windows hit 08:45-10:15, 65 spikes (8.8%) |
| shared_smc_events.md | 17 sessions, 90 bars, fractal=2, box 50% |
| shared_legs.md | 77 legs (27 up / 50 down) |
| shared_event_phase.md | 17/17 scalable; FLOW 08:45-09:00, event 09:00, POST 09:01-09:27, POST mean +43.56 pts |

**Adjustment found (the predicted one):** `shared/event_phase.py` hardcodes the
11:00 phase offsets. 07-09am re-anchors them in its renderer; 09-10am needed the
same, anchored on **09:00** (its opening window) not 09:50. That per-section
constant block is the poison pattern — it should become a `PhaseWindows` kwarg
in the shared module. **Do this when another section needs it, not now.**

Not yet registered in `run_section.py` RENDERERS — do that in Phase 3 so the
reports are reproducible from the section runner.

## Phase 2 — compare reports, decide keep/retire (needs the user)

Compare 07-09am's 5 + 09-10am's 5 + 09-10am's own `09-10am.md` /
`09-10am_spike_measurements.md`. Output: keep / retire / merge table.
**Nothing is deleted in this phase.**

## Phase 3 — flatten docs + move evidence to DuckDB

1. Docs 13 → 2 (README + REPORT_INDEX), same retirement test as 07-09am.
2. `section.meta.json`: `section_index` → `docs/REPORT_INDEX.md`,
   `layout: legacy` → current.
3. **Evidence → DuckDB.** `event_data/normalized/*.json`,
   `context_buffer.json`, `findings/*.json` → `section_findings` /
   `event_data` tables in `replaydata.duckdb` (the store `shared_features`
   already writes: 414 rows). Keep JSON only where a stated reason exists.
4. Register the 5 shared renderers in `run_section.py`.

## Phase 4 — chart: delete the section chart, wire 09-10am into charttools

No section chart survives. Recipe (proven on 07-09am, ~1 session):

1. `09-10am_open/chart/build_0910_payload.py` — copy `build_0700_payload.py`,
   change the window to **08:45-10:15** (X0=525, X1=615, expected_bars 90) and
   `section` to `09-10am_open`. Reuse `shared.spike_builder` (never the legacy
   trailing mask), `scan_events()` from findings, `average_series()` for AVG,
   and the inline ratio block.
2. `charttools/sections/registry.json`: 09-10am → `chart.status: payload_emitter`,
   `source: 09-10am_open/chart/build_0910_payload.py`, `buffer_min: 15`,
   `bars_per_date: 90` (60 core + 2x15).
3. `charttools/pages/spike_chart.html`: add `'09-10am_open'` to
   `SECTION_PAYLOADS` — one line, the page is section-agnostic.
4. Delete `09-10am_open/chart/build_0910_chart.py`,
   `build_section_chart.py`, `render_report_html.py` and
   `reports/09-10am_chart.html` **only after** the global chart renders 09-10am.
5. Verify: payload contract PASS, visible Chrome raf>0, both sections load via
   `?section=`.

## Phase 5 — close

Manual 8-layer pass (protocol of 2026-11-25), fix, then add
`close_audit.py --section` — automation is earned only after the manual pass is
green.

## Order of work

Phase 1 ✅ → (user compares) → Phase 2 → Phase 3 → Phase 4 → Phase 5.
Phases 3-5 depend on which reports survive Phase 2.

## Out of scope

Deleting the 2 legacy HTML in 07-09am (still referenced). Any shared-tool change
beyond a window kwarg. Committing until the user says so.