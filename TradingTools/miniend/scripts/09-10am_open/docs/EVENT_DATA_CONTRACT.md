# 09–10am Event Data Repository Contract

**Status:** Proposed repository layout  
**Authority:** normalized JSON per event/session  
**Human companion:** Markdown generated from JSON, not a second data authority

## Purpose

`event_data/` is the section's evidence repository. It stores what each existing scanner observed so the AI and report composer can investigate disagreements, missing coverage, legacy units, and event classifications without rerunning or modifying detectors.

## Layout

```text
09-10am_open/event_data/
  raw/                         # optional preserved source payloads
  normalized/
    0900_0910/YYYY-MM-DD.json
    0915_1000/YYYY-MM-DD.json
    0919_drop/YYYY-MM-DD.json
    box_flag/YYYY-MM-DD.json
    phase/YYYY-MM-DD.json
  reports/
    YYYY-MM-DD.md              # optional generated human companion
  manifest.json
```

The current repository writer may store source payloads under `raw/` only when needed for lossless audit. It must not put a giant aggregate JSON in `event_data/`.

## Normalized event record

Each JSON file should satisfy `miniend.result/1.0` as far as the source schema permits:

```json
{
  "contract": "miniend.result/1.0",
  "result_type": "event_measurement",
  "module": "event_0900_0910_patterns",
  "module_version": "legacy-source/1",
  "generated_at_utc": "2026-09-25T00:00:00Z",
  "instrument": "NQ",
  "time_basis": "UTC",
  "session_date": "2026-08-10",
  "resolution": "1min",
  "aggregation_period": "1d",
  "coverage": {
    "status": "COMPLETE",
    "expected_bars": 10,
    "observed_bars": 10,
    "missing_bars": 0,
    "duplicate_bars": 0
  },
  "windows": {},
  "events": [],
  "measurements": {},
  "features": {},
  "labels": {},
  "comparisons": {},
  "warnings": [],
  "source": {
    "module": "event_0900_0910_patterns.py",
    "database": "replaydata.duckdb",
    "source_schema": "legacy"
  },
  "legacy": {}
}
```

## Repository rules

- JSON is the machine-readable authority for each event/session.
- Markdown is generated from JSON and may be regenerated; it is not a separate calculation.
- Each scanner remains event-owned; the repository does not merge labels across scanners.
- Source-specific points/ticks and fields are preserved under `legacy` when conversion is uncertain.
- Global 30-minute volume features are linked in `comparisons.global_features` when available.
- Coverage and warnings must remain visible for missing, partial, or ambiguous sessions.
- A report builder reads `normalized/` and `manifest.json`; it must not call detector internals during report generation.
- One report period is generated at a time: 1 day, 3 days, 7 days, or 30 calendar days. Each report states the actual available session denominator.

## Report inputs

A report builder should read:

- all normalized event records in the requested period;
- `manifest.json` for module versions and source paths;
- `market_features_30m` through the shared query layer for global context;
- `market_regime_baselines_30m` for same-window historical context;
- coverage and warning fields to build eligible denominators.

The report must distinguish:

```text
observed count
eligible denominator
excluded count
exclusion reason
```

## First repository scope

Start with the four orchestrator detectors:

1. `event_0900_0910_patterns.py`
2. `event_0915_1000_patterns.py`
3. `event_0919_drop_scanner.py`
4. `event_box_pattern_scanner.py`

Add phase/London output only after their separate scope and normalization tests are explicit. Do not silently call all six scanners the same 09–10am event set.

## Rollback

The repository is generated evidence. Removing `event_data/` and regenerating from the unchanged scanners is the rollback. No repository writer may overwrite `bars_1min`, `bars_15sec`, or frozen scanner source files.
