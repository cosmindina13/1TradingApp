# miniend Scanner Induction Guide

**Audience:** new developers, researchers, and AI agents adding or modifying a scanner under `E:/1TradingApp/TradingTools/miniend/scripts`.

**Purpose:** explain how to build a new event scanner consistently with the current miniend architecture, data sources, result contract, shared tools, adapters, tests, and orchestrator.

**Read before coding:**

1. `scripts/README.md`
2. `scripts/ROADMAP.md`
3. `scripts/IMPLEMENTATION_PLAN.md`
4. `scripts/docs/INVENTORY.md`
5. `scripts/docs/FEATURE_MATRIX.md`
6. `scripts/docs/RESULT_CONTRACT.md`
7. The relevant time-window folder's `README.md`, `PLAN.md`, and `STATUS.md`

This guide is the onboarding reference. It does not replace the result contract or the feature matrix.

## 1. The project in one minute

miniend is a UTC-based NQ market-event research system. It reads bars from canonical DuckDB stores, measures descriptive market behavior, and writes local JSON/Markdown evidence. It is not currently a live trading decision engine.

```text
E:/1TradingApp/TradingTools/data/replaydata.duckdb
        │
        ▼
market-data query boundary
        │
        ▼
shared coverage + measurement primitives
        │
        ▼
event-specific analyzer
        │
        ▼
legacy result or normalized adapter
        │
        ▼
miniend.result/1.0 validator
        │
        ▼
separate result files + compact manifest
```

The key architectural rule is:

> Share how measurements are calculated. Keep event definitions, thresholds, and labels owned by the event analyzer.

## 2. Before writing a new scanner

Answer these questions first. If any answer is unclear, write a short design note before coding.

### 2.1 What is the research question?

Write one sentence. Examples:

- Measure the fixed 08:00–09:00 early-London movement.
- Measure whether a 10:48 contest is followed by aligned or opposed travel.
- Measure the duration of a detected directional leg.
- Compare a 1-minute result with a 15-second overlay.

Avoid vague questions such as “find the London pattern.” A scanner must say what it measures and when.

### 2.2 What is the exact window?

Record:

- Instrument: normally `NQ`.
- Time basis: `UTC`.
- Core window.
- Context window.
- Optional prior/follow-up windows.
- Bar resolution: `1min`, `15sec`, `5sec`, etc.
- Boundary convention: normalized code uses half-open `[start, end)`.

A 08:00–09:00 core has 60 one-minute bars. A 10:20–10:35 core has 15 one-minute bars.

### 2.3 Is this a measurement, detector, or study?

Use the classification from `docs/FEATURE_MATRIX.md`:

| Type | Owns | Examples |
|---|---|---|
| `GLOBAL_PRIMITIVE` | Reusable calculation | coverage, range, net movement |
| `GENERAL_EVENT_MEASUREMENT` | Event-relative measurement | leg metrics, recovery ratio |
| `EVENT_SPECIFIC` | Named event rules | 09:19 drop, box detector, contest proxy |
| `TIMEFRAME_SPECIFIC` | Fixed clock assumptions | 09:50–10:20 shape grammar |
| `DESCRIPTIVE_ONLY` | Observed statistics | counts, rates, medians |
| `GENERAL_TOOL` | Reusable CLI/service | volume baseline scanner |
| `ORCHESTRATOR` | Coordination only | `orchestrator/run.py` |

### 2.4 What data is authoritative?

Use:

- Replay bars: `E:/1TradingApp/TradingTools/data/replaydata.duckdb`.
- Historical bars: `E:/1TradingApp/TradingTools/data/historicaldata.duckdb`.
- Trade performance: `E:/1TradingApp/TradingTools/data/perf.db` only for trade-performance questions.

For scanner work, normally use replay DuckDB. Do not roam through external data directories unless the task explicitly requires another authority.

## 3. Where new code belongs

### 3.1 Time-window module

A new time-window module belongs under its verified section, for example:

```text
E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open/
E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open/
E:/1TradingApp/TradingTools/miniend/scripts/10-11am_open/
```

Do not create a new folder from a guessed time window. Verify the event's actual UTC window first.

### 3.2 Shared code

Put code in `scripts/shared/` only when it is a genuinely reusable primitive. Current shared modules are:

```text
E:/1TradingApp/TradingTools/miniend/scripts/shared/measurements.py
E:/1TradingApp/TradingTools/miniend/scripts/shared/coverage.py
```

These modules may contain calculations such as:

- net movement;
- range;
- path length;
- efficiency;
- point/tick conversion;
- expected timestamps;
- missing/duplicate bar accounting.

They must not contain:

- 09:19 thresholds;
- 07:16 resistance rules;
- 10:48 contest definitions;
- fixed time-window grammar;
- event labels;
- scenario or prediction rules.

### 3.3 Adapter

An adapter converts a legacy/source result into the common result contract. Keep it separate from the original scanner whenever possible.

Example:

```text
07-09am_open/early_london_measurement.py  # descriptive source result
07-09am_open/early_london_adapter.py      # normalized result
```

The adapter must not rewrite the source JSON. It reads the source result and emits a new normalized result.

### 3.4 Orchestrator

The orchestrator is a control layer. It may:

- select a module and date;
- call a module function directly;
- validate inputs;
- write separate result files;
- write a manifest;
- report failures and warnings.

It must not:

- reimplement scanner logic;
- merge all raw data into one giant JSON;
- silently change scanner thresholds;
- hide failed or incomplete sessions;
- pass a future outcome into the detector.

## 4. Standard scanner lifecycle

Use this sequence for every new event feature.

### Phase A — Design

Create a short contract before implementation:

- research question;
- classification;
- core/context windows;
- resolution;
- data source;
- raw measurements;
- derived features;
- labels;
- no-label cases;
- follow-up boundary;
- known limitations.

### Phase B — Tests first

Write focused tests for:

- start/end boundaries;
- missing bars;
- duplicate bars;
- empty data;
- incomplete data;
- flat movement;
- up and down movement;
- volume baseline behavior;
- no-label behavior;
- no future leakage.

### Phase C — Minimal implementation

Implement only what the contract requires. Keep thresholds visible and named. Do not add filters that were not requested.

### Phase D — Pilot

Run one known-good date. Inspect raw bars and verify that labels describe the observed structure. A label must not depend on a future horizon unless the result is explicitly an outcome study.

### Phase E — Full study

Run all candidate sessions. Retain:

- candidate session count;
- valid session count;
- incomplete/missing count;
- reasons for exclusion;
- every rate's numerator and denominator.

### Phase F — Normalize

Create an adapter if downstream tools need a common schema. Preserve source-specific fields under `legacy` when conversion is uncertain.

### Phase G — Validate and document

Run:

```bash
E:/1TradingApp/.venv/Scripts/python.exe -m pytest <focused-tests> -q
E:/1TradingApp/.venv/Scripts/python.exe E:/1TradingApp/TradingTools/miniend/scripts/contract_validator.py <normalized-json>
```

Update the relevant `STATUS.md` with the exact command and result.

### Phase H — Freeze

After the measurement layer is stable, mark the feature frozen. Do not tune thresholds based on a small sample or add predictive claims without a separate approved study.

## 5. Data access conventions

### 5.1 Use the project venv

```bash
E:/1TradingApp/.venv/Scripts/python.exe script.py --date YYYY-MM-DD
```

Do not use bare `python` for project verification.

### 5.2 Use UTC explicitly

Use `UTC` in names, documentation, timestamps, and result metadata. Do not introduce local-time or daylight-saving assumptions.

### 5.3 Use half-open windows in new code

```python
rows_for_core = [
    row for row in rows
    if core_start <= row.timestamp < core_end
]
```

The legacy 07–08am pre-London scanner currently uses inclusive SQL end timestamps. Do not silently “fix” that frozen scanner. Record the difference and handle it in the adapter.

### 5.4 Keep raw bars out of result files

Result JSON should contain measurements and evidence, not a full copy of every bar. Raw data remains in DuckDB.

## 6. Units and measurements

### 6.1 Standard units

| Quantity | Normalized unit |
|---|---|
| Price distance | points |
| Explicit tick evidence | named `_ticks` field |
| Volume | integer/count from source |
| Ratio | numeric decimal |
| Percentage in JSON | numeric value; formatting belongs in Markdown |
| Rate | count + denominator + rate |
| Time | UTC ISO-8601 or documented time object |

NQ uses `TICK = 0.25` points. Do not divide a price value by a tick value to calculate a percentage. A percentage ratio must use the same unit for numerator and denominator.

### 6.2 Separate layers

Use these semantic layers:

```text
measurements = observed numeric facts
features     = derived evidence/indicators
labels       = interpretations/categories
comparisons  = relationships between observations
warnings     = quality or mapping problems
```

Example:

```json
{
  "measurements": {
    "net_points": 12.5,
    "range_points": 40.0,
    "efficiency": 0.3125
  },
  "features": {
    "core_volume_expanded": false
  },
  "labels": {
    "direction": "UP",
    "strength": "WEAK"
  }
}
```

Do not place a future outcome or prediction inside `measurements` as if it were an observed feature.

## 7. Result contract

The common contract is documented in:

```text
E:/1TradingApp/TradingTools/miniend/scripts/docs/RESULT_CONTRACT.md
```

Current version:

```text
miniend.result/1.0
```

A normalized result must include the envelope fields defined by the contract. Important coverage states are:

```text
COMPLETE
PARTIAL
MISSING
AMBIGUOUS
NOT_APPLICABLE
```

A `COMPLETE` result cannot have missing bars. An incomplete session must remain visible in output and be excluded from the valid denominator.

Validate a normalized result with:

```bash
E:/1TradingApp/.venv/Scripts/python.exe E:/1TradingApp/TradingTools/miniend/scripts/contract_validator.py path/to/result.json
```

The validator validates the envelope. It does not prove that a trading hypothesis is correct.

## 8. Copyable module template

Use this as a starting skeleton, not a license to copy old scanner thresholds.

```python
"""Event description.

Core window:
Context window:
Purpose:
Non-goals:
"""

from __future__ import annotations

import argparse
import json
from datetime import date, datetime, time
from pathlib import Path
from typing import Any

import duckdb

DB_PATH = Path("E:/1TradingApp/TradingTools/data/replaydata.duckdb")
INSTRUMENT = "NQ"
TIME_BASIS = "UTC"
RESOLUTION = "1min"


def load_session(
    session_date: date,
    db_path: Path = DB_PATH,
) -> list[tuple[Any, ...]]:
    """Load only the bars required by the declared windows."""
    connection = duckdb.connect(str(db_path), read_only=True)
    try:
        return connection.execute(
            """
            SELECT bucket, open, high, low, close, volume
            FROM bars_1min
            WHERE instrument = ?
              AND bucket >= ?
              AND bucket < ?
            ORDER BY bucket
            """,
            [INSTRUMENT, datetime.combine(session_date, time(8, 0)),
             datetime.combine(session_date, time(9, 0))],
        ).fetchall()
    finally:
        connection.close()


def analyze_session(
    session_date: date,
    db_path: Path = DB_PATH,
) -> dict[str, Any]:
    """Return source-format descriptive measurements for one session."""
    bars = load_session(session_date, db_path)
    return {
        "date": session_date.isoformat(),
        "status": "COMPLETE" if bars else "MISSING",
        "resolution": RESOLUTION,
        "measurements": {},
        "features": {},
        "labels": {},
        "warnings": [],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", required=True, help="YYYY-MM-DD UTC")
    parser.add_argument("--db", type=Path, default=DB_PATH)
    args = parser.parse_args()
    print(json.dumps(analyze_session(date.fromisoformat(args.date), args.db), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

Before using the template, replace the placeholder windows and define the real contract.

## 9. Test template

A focused test should prove behavior without depending on the full database:

```python
from datetime import date, datetime


def rows(start_minute: int, count: int):
    result = []
    for index in range(count):
        minute = start_minute + index
        timestamp = datetime(2026, 8, 10, minute // 60, minute % 60)
        result.append((timestamp, 100.0, 101.0, 99.0, 100.5, 100))
    return result


def test_half_open_window_excludes_end():
    selected = slice_rows(rows(480, 2), date(2026, 8, 10), time(8, 0), time(8, 1))
    assert len(selected) == 1


def test_missing_bar_is_partial():
    assert coverage(rows(480, 59), date(2026, 8, 10), "core")["status"] == "PARTIAL"


def test_empty_data_is_missing():
    assert coverage([], date(2026, 8, 10), "core")["status"] == "MISSING"
```

Use the project's pytest conventions and the project venv.

## 10. Orchestrator registration

The current orchestrator is:

```text
E:/1TradingApp/TradingTools/miniend/scripts/orchestrator/run.py
```

The current early-London example is:

```bash
E:/1TradingApp/.venv/Scripts/python.exe E:/1TradingApp/TradingTools/miniend/scripts/orchestrator/run.py --module early_london --date 2026-08-10
```

When adding a module:

1. Keep its measurement function callable directly.
2. Add a module entry to the orchestrator only after its focused tests pass.
3. Write one result per module/date.
4. Write a compact manifest entry.
5. Do not merge all result payloads into one file.
6. Add a failure or incomplete-result test.

## 11. Generated outputs and Git

Generated JSON and Markdown are research evidence, not source code. Keep them in the relevant `findings/` or orchestrator output directory and keep them ignored unless explicitly requested otherwise.

Before source changes:

```bash
cd /d E:/1TradingApp
git status
git diff --cached --stat
```

Create a checkpoint branch or reviewed commit before restructuring, moving files, changing imports, or changing output schemas.

Never commit:

- DuckDB files;
- secrets;
- temporary files;
- unrelated workspace files;
- generated results that the project has chosen to ignore.

## 12. Anti-patterns

Do not:

- create a new scanner by copying a complete old script tree;
- call an event-specific threshold “global” without proving the definition is identical;
- use `net_pts`, `net_t`, and `net_points` interchangeably in a new normalized output;
- mix points and ticks in a percentage formula;
- use a future bar to create a supposedly present-tense label;
- silently exclude missing dates;
- report a rate without a denominator;
- modify a frozen scanner merely to make a new module look cleaner;
- put orchestrator logic inside a measurement module;
- put event labels inside `shared/`;
- claim predictive power from a small descriptive sample;
- create a new time-window folder before verifying the actual event window.

## 13. Pre-merge checklist

### Ownership

- [ ] Correct time-window folder selected.
- [ ] `README.md`, `PLAN.md`, and `STATUS.md` read.
- [ ] Existing similar scanners searched and classified.
- [ ] Frozen files identified.

### Contract

- [ ] Research question written.
- [ ] Core/context windows written.
- [ ] UTC and resolution written.
- [ ] Data source written.
- [ ] Units written.
- [ ] Coverage states written.
- [ ] Raw measurements separated from features/labels.
- [ ] Future leakage prevented.
- [ ] Denominators defined.

### Implementation

- [ ] Shared helpers used only where approved.
- [ ] Event thresholds remain local.
- [ ] Raw bars are not embedded in results.
- [ ] Legacy fields are preserved or mapped explicitly.
- [ ] Errors and incomplete data are visible.

### Verification

- [ ] Focused tests pass.
- [ ] Python compilation passes.
- [ ] Pilot session reviewed manually.
- [ ] All-session denominator recorded.
- [ ] Normalized output validates when applicable.
- [ ] Registered in `docs/INVENTORY.md` and `docs/FEATURE_MATRIX.md`; `docs/MANIFEST.json` regenerated.
- [ ] Section `README.md` updated with exact commands and results (`STATUS.md` only while a section is under development).
- [ ] Git checkpoint exists.

## 14. Current project status note (updated 2026-09-25)

- `09-10am_open/` is **closed**. Its modernization plan is complete and retired
  (the plan document was deleted; the work it described is finished and verified).
- The 09–10am section is the **reference implementation** of the finished structure.
  Read `09-10am_open/README.md` before starting a new section.
- `10-11am_open/` is **frozen** pending a decision on its pre-rename module names.
  Do not modify it while frozen.
- `shared/` is implemented and approved. Import from it instead of re-implementing
  coverage, tick/point conversion, segment metrics, period queries, or volume
  baselines. See the registry in `docs/INVENTORY.md`.
- Global 30-minute feature/baseline infrastructure is implemented and verified.
  Event-specific thresholds stay in the owning section.

### The finished section structure — follow this for a new window

A completed section looks like this. Copy the shape, not the thresholds:

1. **Detector / analyzer modules** named for what they detect
   (`event_<what>_<shape>.py`), one window each.
2. **A build adapter** (`build_event_data.py`) that runs every module in memory and
   writes one normalized JSON record per module per session.
3. **Composer scripts** (`compose_*_report.py`) that render Markdown *from* the JSON
   and never scan the market themselves.
4. **One entry point** (`run_section.py`) that runs build → both reports → a
   consistency check, and **exits non-zero on drift**.
5. **A section `README.md`** holding run instructions, the module inventory,
   calibration constants, and interpretation limits.
6. **Tests** covering every guard the engine depends on.

Storage contract: normalized per-session JSON is the **authority**; Markdown is
generated output and is never hand-edited. Do not generate one Markdown file per
module per session — that produced 160 files that drifted out of sync. Roll up
into a small number of reports instead.

## 15. One-command verification baseline

For the current scripts tree:

```bash
E:/1TradingApp/.venv/Scripts/python.exe -m pytest \
  E:/1TradingApp/TradingTools/miniend/scripts/tests \
  E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open/tests \
  E:/1TradingApp/TradingTools/miniend/scripts/10-11am_open/context/tests \
  -q --disable-warnings
```

For syntax:

```bash
E:/1TradingApp/.venv/Scripts/python.exe -m compileall -q E:/1TradingApp/TradingTools/miniend/scripts
```

For the manifest (regenerate `docs/MANIFEST.json` after adding or removing modules):

```bash
E:/1TradingApp/.venv/Scripts/python.exe E:/1TradingApp/TradingTools/miniend/scripts/tools/build_manifest.py \
  --output E:/1TradingApp/TradingTools/miniend/scripts/docs/MANIFEST.json
```

Only the JSON manifest is kept. The Markdown rendering was redundant.

For a completed section, prefer its own one-command runner, which also verifies
report freshness:

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open
E:/1TradingApp/.venv/Scripts/python.exe run_section.py --check
```

## 16. Where to ask for help

When a task is unclear, provide:

- the exact file path;
- the active UTC window;
- the data resolution;
- the desired output schema;
- whether the feature is descriptive or predictive;
- the known valid-session denominator;
- the command already tried;
- the expected versus actual result.

This prevents a new implementation from silently choosing a different architecture.
