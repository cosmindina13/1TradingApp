# 07–09am Open — Section Summary and Starting Point

**Created:** 2026-09-24 UTC  
**Section root:** `E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open/`  
**Purpose:** use the quieter 7–9am period as a practical test bed for shared measurements, normalization, and modular event development.

## Current status

This folder is the working home for the 7–9am research section. It contains a working 7–8am pre-London baseline and the general tools needed to begin 8–9am work. It does not yet contain a completed 8–9am detector.

```text
06:45–07:50  active pre-London scanner and general event spec
07:50–09:00  planned early-London section; not yet implemented
09:00–10:00  separate 09-10am section
```

The 07–09am section is useful as a test subject because the period is relatively quiet and lets us compare a known 7–8am behavior with a new 8–9am feature before adding the complexity of 10–11am late-hour research.

## Files and roles

### `event_french_market_v4.py`

**Role:** calibrated pre-London reference scanner.

**Current behavior:**

- Uses 1-minute bars for buildup, peak, and sell analysis.
- Uses 15-second bars for the resistance tag.
- Active measurement window: 06:45–07:50 UTC.
- Resistance sub-window: 07:16–07:19 UTC.
- Reports buildup, peak, volume, range, resistance, sell behavior, phase, and confidence.
- Supports single-date, aggregate, lock-time, and instrument CLI options.

**Important limitation:** this is a pre-London event definition, not a generic 7–9am detector. Its 07:50 end leaves a boundary gap before the planned 8–9am work.

**Development role:** preserve as the 7–8am baseline while the 8–9am contract is designed. Do not tune its thresholds merely to make the new section appear complete.

### `event_measurer.py`

**Role:** general spec-driven event measurement engine.

**Current behavior:**

- Registers the active `pre_london` event.
- Loads bars at multiple resolutions.
- Provides stages for buildup, peak, resistance, sell, and aggregate reporting.
- Accepts event-specific windows and thresholds through `EVENT_SPECS`.
- Can run one registered event or all registered events.

**Important limitation:** the `early_london` 07:50–09:00 entry is commented-out template code. It is not registered, tested, calibrated, or callable as a real event.

**Development role:** use this as the main candidate for the 8–9am implementation, but first define what the new event measures. Do not simply uncomment the template.

### `volume_filter_scanner.py`

**Role:** general 1-minute volume baseline and recurrence scanner.

**Current behavior:**

- Compares a target UTC window with a preceding baseline window.
- Calculates local and baseline-relative volume ratios.
- Reports coverage, incomplete dates, session statistics, minute statistics, and recurring spike areas.
- Separates observed recurrence from predictive meaning.
- Uses half-open UTC windows and a versioned result payload.

**Development role:** use as a global/reference volume measurement tool for the 7–9am section. It is not itself an 8–9am event detector. Its output contract can inform the later shared volume contract.

## What is reusable now

Candidates for the shared measurement layer include:

- UTC half-open time windows.
- Coverage validation and missing-bar reporting.
- Bar loading from DuckDB.
- Net movement, range, path, and efficiency.
- Volume ratios against local and session baselines.
- Direction and strength.
- Excursion and recovery.
- Counts with explicit denominators.
- Compact JSON plus human-readable Markdown.
- Separation of observed recurrence from future likelihood.

These remain event-specific until validated:

- Pre-London buildup threshold.
- 07:16–07:19 resistance definition.
- Coordinated-sell definition.
- Any future 8–9am event labels beyond the implemented descriptive module.
- Any claim that a pattern predicts a later move.

## Known gaps and risks

1. The 7–8am and 8–9am sections now have a common result contract, but the pre-London source output still requires a formal adapter.
2. The 8–9am descriptive module is implemented and studied; future event-specific labels remain uncalibrated.
3. Existing scripts use hardcoded DuckDB paths and should eventually use the project path/data resolver.
4. Legacy output field names and units are not normalized in every source module.
5. The pre-London scanner has historical filename/docstring ambiguity: `event_french_market_v4.py` calls itself `pre_london_scanner_v4.py`.
6. Focused 07–09am tests now exist for the new 8–9am module; the pre-London baseline still lacks dedicated unit tests.
7. `volume_filter_scanner.py` is general-purpose and should not be permanently treated as 7–9am-specific.


## Recommended development order

### Step 1 — Freeze the current 7–8am baseline

Run the existing pre-London tool on a representative date and record the input date, instrument, 1-minute and 15-second bar counts, active event window, resistance window, output fields, and results for buildup, peak, sell, phase, and confidence.

**Exit gate:** the 7–8am baseline is reproducible and is not changed while 8–9am work begins.

### Step 2 — Define the 8–9am question

Choose the event definition before writing code. Decide whether the primary object is continuation, early-London expansion, reversal/failed continuation, a fixed 08:00–09:00 movement, or a session-level 7–9am structure.

A practical starting envelope is:

```text
context: 07:30–09:15 UTC
core:    08:00–09:00 UTC
```

The context should be justified by data coverage and observed event timing, not only by the clock.

### Step 3 — Write the 8–9am measurement contract

For every candidate, retain start/end timestamps, bar count, coverage, net points, range, path, efficiency, direction, strength, excursion, volume, local volume ratio, prior 7–8am context, recovery/follow-through, and raw inputs before labels.

### Step 4 — Add focused tests first

Test half-open windows, missing/duplicate bars, the 08:00 boundary, prior 7–8am context, up/down/flat/incomplete/ambiguous sessions, volume baselines, and no-label cases.

### Step 5 — Register the 8–9am event in the general engine

After its definition is stable, add an explicit event specification such as `early_london`. It should own its window, thresholds, and labels while reusing the existing engine functions. The 7–8am `pre_london` spec must remain unchanged.

### Step 6 — Run a single-session pilot

Inspect raw 1-minute bars and, if justified, 15-second bars for one known-good date. Verify that labels describe observed structure and do not depend on an arbitrary future outcome.

### Step 7 — Run all valid sessions

Process every complete session, report incomplete dates explicitly, and retain denominators. Review strong continuation, failed continuation, reversal, flat/no-clear-move, high-volume, and low-volume sessions.

### Step 8 — Normalize the section output

Map 7–8am and 8–9am results to the shared result contract. Preserve original fields during comparison, then document renamed or retired fields.

### Step 9 — Freeze the 7–9am measurement layer

Do not add prediction, trading recommendations, or many new filters yet. First establish a stable descriptive baseline for the complete two-hour section.

## Suggested section structure

```text
07-09am_open/
├── README.md
├── PLAN.md
├── STATUS.md
├── SUMMARY.md
├── event_french_market_v4.py
├── event_measurer.py
├── volume_filter_scanner.py
├── tests/
└── findings/
```

The first missing documents are `README.md`, `PLAN.md`, and `STATUS.md`. Create them from this summary after recording the 7–8am baseline command and current test status.

## Completion criteria for the first 7–9am milestone

- The 7–8am baseline is reproducible.
- The 8–9am event definition is documented.
- The 8–9am detector is implemented and tested.
- Both parts emit compatible metadata and coverage fields.
- Units are explicit and consistent.
- No prediction claim is made from the initial sample.
- A rollback point exists in Git before later refactoring.

## Git note

The repository is now under Git, but the current status shows the old root files as staged additions with working-tree deletions and the new `07-09am_open/` folder as untracked. Before editing or further moving these files, review the staged/unstaged state and create a clean checkpoint. This summary does not alter Git state.
