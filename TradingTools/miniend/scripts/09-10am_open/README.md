# 09–10am Open — Event Evidence Section

**Status: AS-BUILT | as-of 2026-10-26**

Detects and measures recurring market structure in the **09:00–10:00 UTC** window
on NQ, and publishes two rolled-up evidence reports. **All times UTC.** Prices in
POINTS / thresholds in TICKS unless noted.

**Evidence authority:** normalized per-session JSON under `event_data/normalized/`.
`findings/` holds cross-day aggregates. Every `report_*` file is a generated
projection — never hand-edited, overwritten on every run.

## Read in this order — two tiers

**Tier 1 — you can run it after these files:**

| # | File | What it gives you |
|---|---|---|
| 1 | **this file** | what exists, how to run it, which report to open |
| 2 | `docs/LIST_OF_TOOLS.md` | the quick list of every tool in this section (detectors / structure / utilities / reporting) |
| 3 | `plan.md` · `IMPLEMENTATION_PLAN.md` | the uniform-template plan and how far it's been built |

**Tier 2 — read before you write a detector or change a threshold:**

| # | File | What it gives you |
|---|---|---|
| 4 | `docs/INVENTORY.md` | every event id, window, threshold, owner, fixed defect, reuse boundary |
| 5 | `docs/DATA_CONTRACT.md` | the storage authority: normalized layout, rules, regenerators |
| 6 | `docs/FEATURE_MATRIX.md` | what to borrow from shared, and what not to rebuild |
| 7 | `docs/retired_2026-10-26/SECTION_HANDOFF.md` | section scope, secondary analyzers, normalization contract |

Tier 2 is not required to answer a question or run the section. It is required
before adding a scanner, a filter, or a new claim.

---

## The one command

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open
P="E:/1TradingApp/.venv/Scripts/python.exe"

"$P" run_section.py                        # full chain: build + render + check (same as --all)
"$P" run_section.py --all                  # explicit alias of the line above
"$P" run_section.py --check                # verify only, exit 2 on drift
"$P" run_section.py --reports-only         # re-render from existing JSON, no rescan
"$P" run_section.py --only context         # one stage: build | context | recurrence
"$P" run_section.py --date 2026-08-10      # READ-ONLY single session, writes nothing
```

`run_section.py` is the **only** entrypoint: the old `orchestrator/run_reports.py`
wrapper was retired 2026-10-26 (two entrypoints with two flag sets was the drift
this section is removing). `--skip-check` is a 09–10am extension that skips the
post-run consistency check.

That one command runs the **whole chain** — build the evidence, render both
reports, then verify the reports match the evidence. A non-zero exit means drift:
do not trust the outputs.

**Cross-section:** `E:/.../scripts/orchestrator/run_reports.py --all` runs every
section (09–10am is registered there). Do not use that to run one section alone.

## Reports

| File | Contents |
|---|---|
| `report_09am_30days_part1.md` | all primary detectors: pattern distributions, timing, direction, context |
| `report_09am_30days_part2.md` | the secondary analyzers in detail, with measurement averages |

`30days` in the names is a horizon label, not a guarantee — the section scans every
session the database holds. Rename both together if that horizon changes.

## Modules (quick map — full detail in `docs/LIST_OF_TOOLS.md`)

**Detectors** — answer "did this happen?": `tools/event_0900_0910_patterns`,
`tools/event_0915_1000_patterns`, `tools/event_0919_drop_scanner`, `tools/event_box_pattern_scanner`,
`tools/event_london_opening`.

**Structure analyzers** — segment a window that already happened:
`tools/event_leg_segmenter`, `tools/event_directional_run_counter`.

**Utilities** — not event detectors: `utility_price_normalizer`.

**Build / render** — `build_event_data` (writes the JSON authority),
`build_spike_recurrence` (cross-day spike recurrence),
`analyze_context_diagnostics` (global context), `compose_*_report` (renders).

## Storage contract

- **Authority:** normalized per-session JSON under `event_data/normalized/`
  (one file per module per session) + `event_data/context_diagnostics.json`.
- **Generated output:** Markdown reports. Never hand-edit; overwritten every run.
- **Do not run** `build_event_data.py` or the `compose_*_report.py` stages
  directly. That separation is what previously let the reports go stale.

## Current calibration (verified 2026-09-25)

17 complete sessions of 20 candidates (3 days have no data at any resolution).
`tools/event_london_opening` runs on 15-sec bars, the rest on 1-min.
- **Confirmed 09:00 surge-and-fade: 11/17 (64.7%)** — post-open peak followed by a terminating sell scan.
- A peak is not an event — every complete session has a highest point after 09:00.
- Sell re-target window: **09:35** (not 09:15). Sell gate: trailing 10-bar baseline, 1.5× range AND 2.0× volume.
- `2026-08-20` is an unfinished fade, not a rejection. n=17 < 30, so the gate is a working calibration, not a promoted rule.

## Verification

```bash
"$P" -m pytest tests/ -q
"$P" run_section.py --check
```

`--check` validates JSON integrity, `COMPLETE` bar counts, the 250% cap,
`end_reason` presence, recurrence gates + population stamp, and report freshness.