# miniend Result Contract

**Contract version:** `miniend.result/1.0`  
**Status:** Contract implemented; early-London session/aggregate adapters verified; other event adapters remain regime-owned follow-up work  
**Scope:** normalized per-session and aggregate research results under `miniend/scripts`.

## Purpose

The contract is a common envelope for future adapters and orchestrator output. It does not rewrite frozen scanner files. Existing late-hour, movement, and 09–10am JSON remains in its source format until a later adapter explicitly maps it.

## Design rules

- Separate measurements (numbers/evidence) from features (derived indicators) and labels (interpretations).
- Store distance in points. Use an explicit `_ticks` field only when tick evidence is intentionally retained.
- Store ratios and percentages as numbers, never strings such as `"50%"`.
- Keep count and denominator beside every observed rate.
- Use half-open UTC windows: `[start, end)`.
- Use ISO-8601 UTC timestamps ending in `Z` for normalized results.
- Keep generated output separate from source code and do not edit raw bars into result files.
- Preserve source-specific fields under `source` or `legacy` when adapting an existing result.

## Common envelope

```json
{
  "contract": "miniend.result/1.0",
  "result_type": "event_measurement",
  "module": "late_hour_movement",
  "module_version": "unknown",
  "generated_at_utc": "2026-09-24T00:00:00Z",
  "instrument": "NQ",
  "time_basis": "UTC",
  "session_date": "2026-08-04",
  "resolution": "1min",
  "aggregation_period": "1d",
  "coverage": {
    "status": "COMPLETE",
    "expected_bars": 60,
    "observed_bars": 60,
    "missing_bars": 0,
    "duplicate_bars": 0,
    "missing_timestamps": []
  },
  "windows": {},
  "events": [],
  "measurements": {},
  "features": {},
  "labels": {},
  "comparisons": {},
  "warnings": [],
  "source": {},
  "legacy": {}
}
```

## Field rules

### Required envelope fields

`contract`, `result_type`, `module`, `instrument`, `time_basis`, `session_date`, `resolution`, `aggregation_period`, and `coverage` are required for a normalized session result.

`coverage.status` is one of:

- `COMPLETE`: expected bars are present exactly once.
- `PARTIAL`: some expected bars are absent.
- `MISSING`: no usable rows for the declared window.
- `AMBIGUOUS`: data exists but cannot support the declared interpretation.
- `NOT_APPLICABLE`: the result intentionally has no bar-based coverage requirement.

### Measurement vocabulary

Preferred common keys, when applicable:

- `net_points`
- `range_points`
- `path_points`
- `up_excursion_points`
- `down_excursion_points`
- `efficiency` (numeric ratio)
- `volume_total`
- `volume_average`
- `local_volume_ratio`
- `baseline_volume_ratio`
- `duration_minutes`
- `bar_count`
- `recovery_ratio`
- `follow_through_points`

Do not put future outcome or predictive meaning into `measurements`.

### Features and labels

`features` contains named booleans, ratios, or structured evidence such as `volume_expansion`, `contest_proxy`, or `boundary_failure`.

`labels` contains interpretations such as `direction`, `strength`, `shape`, `scenario`, `phase`, or `outcome_cohort`. A label must be traceable to features or measurements; unknown values are `null` or `UNKNOWN`, never silently inferred.

### Comparisons

Use `comparisons` for relationships between sessions, windows, resolutions, or aggregation periods. Store `count`, `denominator`, and `rate` for rates. A comparison is descriptive unless a later, explicitly approved study establishes a predictive claim.

## Window representation

```json
{
  "name": "early_turn",
  "start_utc": "2026-08-04T10:20:00Z",
  "end_utc": "2026-08-04T10:35:00Z",
  "expected_bars": 15,
  "observed_bars": 15,
  "coverage_status": "COMPLETE"
}
```

The end timestamp is exclusive. The same rule applies to the start timestamp of the next window.

## Resolution and aggregation

`resolution` describes bar size: `5sec`, `15sec`, `1min`, or another explicit value.

`aggregation_period` describes the study period: `1d`, `3d`, `7d`, or `all_available`. These are separate concepts; 15-second bars are not a 15-day aggregation period.

## Legacy adapters

An adapter must:

1. Read the source schema without changing the source file.
2. Map values explicitly into the common envelope.
3. Convert ticks to points using the declared NQ tick size where appropriate.
4. Preserve original values in `legacy` when lossless conversion is uncertain.
5. Report unresolved mappings in `warnings`.
6. Include source path/module/version in `source`.

No existing scanner output is considered contract-compliant until an adapter and validation test exist.

## Validator enforcement

`contract_validator.py` enforces the normalized envelope beyond the example shape:

- required metadata and `UTC` time basis;
- valid coverage status values;
- expected/observed/missing/duplicate counts for bar-based results;
- internal consistency for `COMPLETE` and `MISSING` coverage;
- numeric point/ratio measurements when a common measurement key is present;
- object/list types for nested result sections;
- structured warning objects with string `code` and `message` fields.

The validator accepts normalized examples only. Legacy scanner JSON remains non-compliant until a real adapter maps it into this envelope and the adapter is tested.

Warnings are structured objects, not only strings:

```json
{"code": "LEGACY_TICK_FIELD", "path": "legacy.resistance.range_ticks", "message": "Retained legacy tick field; normalized point value is in measurements."}
```

Common warning codes include `INCOMPLETE_COVERAGE`, `MISSING_BARS`, `DUPLICATE_BARS`, `AMBIGUOUS_LABEL`, `LEGACY_FIELD`, `UNMAPPED_FIELD`, and `DESCRIPTIVE_ONLY`.

## Current Step 2 decision

The verified late-hour MVP, movement layer, and resistance study are **contract inputs**, not rewritten files. Their next integration step is to add explicit adapters and validation tests after the feature matrix is approved.
