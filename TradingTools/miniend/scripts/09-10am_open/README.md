# 09–10am Open — Event Evidence Section

**Status: AS-BUILT | as-of 2026-11-07**

Detects and measures recurring market structure in the **09:00–10:00 UTC** window on
NQ. **All times UTC.** Prices in POINTS / thresholds in TICKS unless noted. Population:
**20 candidate dates, 17 usable sessions** — 2026-07-31 / 08-05 / 08-11 are
overnight-rollover days with **no intraday session** (excluded, never called missing).

**Evidence authority:** normalized per-session JSON under `event_data/normalized/`;
cross-day evidence lives in `findings/`. Every report is a generated projection —
never hand-edited.

## Read in this order — two tiers

**Tier 1 — you can run it after these:**

1. **this file** — what exists, how to run it, which report to open.
2. `docs/INVENTORY.md` — every identifier, window, threshold, writer, the NOT-TRACKED
   table, and the Rules.
3. `docs/LIST_OF_TOOLS.md` — every tool on disk.

**Tier 2 — read before writing a detector or changing a threshold:**

4. `docs/DATA_CONTRACT.md` — the storage authority: layout, rules, regenerators.
5. `docs/FEATURE_MATRIX.md` — what to borrow from shared, what not to rebuild.
6. `docs/FINAL_GAP_AUDIT.md` — historical, closed 2026-11-07.

---

## The one command

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open
P="E:/1TradingApp/.venv/Scripts/python.exe"

"$P" run_section.py                        # full chain: build + context + outcomes + render + check
"$P" run_section.py --all                  # explicit alias of the line above
"$P" run_section.py --check                # verify only, exit 2 on drift
"$P" run_section.py --reports-only         # re-render from existing JSON, no rescan
"$P" run_section.py --only volume_context  # one stage: build | volume_context | outcomes | buffer
"$P" run_section.py --date 2026-08-10      # READ-ONLY single session, writes nothing
```

`run_section.py` is the **only** chain entrypoint. `--date` is a **read**: every stage
is cross-session, so a one-date rebuild would replace the denominator with n=1.
`--skip-check` skips the post-run check.

## Reports

| File | Contents |
|---|---|
| `reports/09-10am.md` | 11 chapters, rendered by `renderers/compose_report.py`; mirrored to `event_data/reports/09-10am.md` |
| `reports/09-10am.html` | entry page (11 chapters + chart), rendered by `chart/render_report_html.py` |
| `reports/09-10am_spike_measurements.md` | separate spike-measurements report, rebuilt by `pipelines/spike_measurements.py` then `renderers/render_spike_measurements.py` (NOT part of `run_section.py`) |
| `reports/09-10am_chart.html` | chart-only page, `chart/build_0910_chart.py` (standalone) |

Never hand-edit any of them.

## Modules (quick map — detail in `docs/LIST_OF_TOOLS.md`)

**Detectors:** `tools/event_0915_1000_patterns.py`, `tools/event_0919_drop_scanner.py`,
`tools/event_box_pattern_scanner.py`, `tools/event_london_opening.py`.
The 09:00–09:10 shape + resistance/flow detector was **promoted** out of this
section: it now lives in `../shared/opening_shape.py` and is published for all
eight anchors in `../07-09am_open/reports/report_start_of_hour.md` §2b. The
section-local copy is retired at `tools/.retired_event_0900_0910_patterns.py`.

**Additive evidence adapters:** `tools/consumption_0910.py`, `tools/phase_decompose.py`.

**Structure analyzer:** `tools/legs.py` (two caller-owned threshold sets).

**Build / render:** `pipelines/build_event_data.py`, `pipelines/volume_context.py`,
`pipelines/outcomes.py`, `pipelines/build_context_buffer.py` (optional),
`pipelines/spike_measurements.py` (standalone), `renderers/compose_report.py`,
`renderers/render_spike_measurements.py`, `chart/render_report_html.py`.

## Storage contract

- **Authority:** `event_data/normalized/` + `event_data/context_diagnostics.json`
  (keys exactly `schema`, `prior_day_associations`, `association_table`,
  `association_spearman`, `limitations`).
- **Generated output:** the reports. `event_data/reports/` mirrors only `09-10am.md`.
- **Rollback:** delete `event_data/` and re-run `run_section.py`.

## Current calibration (verified)

- 17 usable sessions of 20 candidates.
- **Confirmed 09:00 surge-and-fade: 11/17 (64.7%)** — post-open peak followed by a
  terminating sell scan.
- A peak is not an event — every complete session has a highest point after 09:00.
- Sell re-target window **09:35**; sell gate = trailing 10-bar baseline, 1.5× range
  AND 2.0× volume.
- `2026-08-20` is an unfinished fade, not a rejection. n=17 descriptive only.

## Rules

- `shared/` modules must take every window as a **REQUIRED keyword argument** — a
  default clock is how one section measures another section's hour.
- A parse-vs-recompute check must return **n/a**, never `True`, on zero parsed rows.

(full Rules section: `docs/INVENTORY.md` §6)

## Verification

```bash
"$P" -m pytest tests/ -q
"$P" run_section.py --check
```

pytest = 30 tests in 5 files; `--check` validates JSON coverage, the 250% sell cap,
`end_reason`, report freshness and the 11-chapter report.
