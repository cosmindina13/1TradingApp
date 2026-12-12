# 10-11am Open FEATURE MATRIX — what exists, what to borrow

**Purpose:** so nobody reinvents a wheel. **All times UTC.** Half-open `[lo, hi)`.

## 0. How to use this file

Read the capability matrix first. `⭐ **SHARED**` means import it from `shared/` and never
copy it. `🔒 **section**` means it belongs to this section and must be re-parameterised
deliberately, never lifted without a verdict.

The traps table in §4 is the highest-value part: every row there has already produced a
wrong answer once. The eight rows below are the whole tool set — there is no ninth
detector in this section, and a "missing" one must be added to this table before it ships.

## 1. Capability matrix

| # | capability | status | location | reuse | note |
|---|---|---|---|---|---|
| 1 | shape taxonomy, 09:50-10:20 core + 09:45-10:25 context ring | live | `tools/shape_0950_1020.py` | 🔒 **section** | direction-neutral labels; calibrated thresholds are the section's IP |
| 2 | event length / first-second surge, 09:00-10:00 | live | `tools/event_length_measurer.py` | 🔒 **section** | `shared/structure.detect_runs` is a *different* measurement |
| 3 | multi-leg phase classifier (leg detector) | live | `tools/event_phase_classifier.py` | 🔒 **section** | LEG detector, not an anchor detector; `range_pts`/`net` index bugs FIXED 2026-11-09 (KI-1, KI-6) |
| 4 | late-hour window table + three calibrated scalars | live | `tools/late_hour_windows.py` | 🔒 **section** | 8-window table + `MIN_LEG_POINTS` / `MIN_RECOVERY_RATIO` / `LOCAL_SPIKE_RATIO` |
| 5 | cross-day market movement (current vs previous day) | live, not a stage | `tools/market_movement_layer.py` | 🔒 **section** | no shared cross-day comparator exists; `shared/trend.py` refuses a gap |
| 6 | late-hour stage adapter | live | `pipelines/late_hour_cli.py` | 🔒 **section** | thin adapter; population from `shared/population.py` |
| 7 | resistance / outcome study | built, gated | `pipelines/resistance_outcome.py` | 🔒 **section** | V9 gate CLOSED at RESISTED = 1; not a `STAGES` entry |
| 8 | cross-day spike measurements + trailing LIVE episodes, 10:00-11:00 (pre-roll 09:00) | live, standalone | `pipelines/spike_measurements.py` | ⭐ **SHARED** detectors / 🔒 **section** window | body from `shared/spike_builder` + `shared/spike_recurrence` + `shared/consumption`; the 10:00-11:00 window, pre-roll and the trailing 30/1.3 LIVE view are section-owned; NOT a `STAGES` entry |

### Shared primitives these tools import (not section tools)

| module | supplies | adopted |
|---|---|---|
| `shared/population.py::usable_sessions` | the canonical 17-of-20 session list, as a TUPLE `(sessions, meta)` | yes, every sweep |
| `shared/measurements.py::segment_metrics` | net / path / range / efficiency primitives, caller-owned thresholds | adopted by `tools/shape_0950_1020.py` for net/range/path (Phase 2B-1; efficiency stays `|net|/path`) |
| `shared/structure.py::detect_legs`, `_build_leg`, `bucket_by_start` | leg segmentation + start-time bucketing | adopted by `tools/event_phase_classifier.py` (V3 REPLACE, Phase 2B-1) |

## 2. The borrow list

| step | report | ingredients | status |
|---|---|---|---|
| 1 | `findings/aggregate_event_data.json` | 1min bars 09:00-10:00, `usable_sessions` | done |
| 2 | `findings/aggregate_phase.json` | 1min bars 08:45-10:00, `usable_sessions` | done |
| 3 | `findings/shape_0950_1020_both_all.json` | 1min + 15sec bars, 09:45-10:25 context ring | done |
| 4 | `context/findings/late_hour_movement_all.json` | 1min bars 09:50-11:15, `usable_sessions` | done (14 -> 17 fixed 2026-11-09) |
| 5 | `context/findings/market_movement_all.json` | 1min bars, previous-day join | done |
| 6 | `context/findings/resistance_outcome_all.json` | late-hour artifact | built, NOT publishable (cohort n=1) |
| 7 | `reports/10-11am.md` | the five JSON artifacts above | done |
| 8 | `findings/spike_measurements_1011.json` | 1min bars 09:00-11:00, `shared/spike_builder.build_spike_events`, `shared/spike_recurrence.episodes` | done, standalone |

## 3. Verified decisions

- **Population is one query.** `shared/population.py::usable_sessions` is the only source:
  17 usable sessions of 20 candidates. The rollover days 2026-07-31 / 2026-08-05 /
  2026-08-11 have no intraday session and are excluded, never called missing. No date
  literal drives a sweep.
- **Legs are not anchors.** `tools/event_phase_classifier.py` is a **LEG detector**;
  `shared/start_of_hour.py` is an **ANCHOR detector**. Verified 2026-09-30; neither
  replaces the other. `shared/start_of_hour.py:20-24` says the opposite and that docstring
  is wrong — see `docs/SECTION_HANDOFF.md` §1 and `docs/EVENT_INVENTORY.md:74-76`.
- **Two different efficiency definitions — do not substitute.**
  `tools/shape_0950_1020.py` computes efficiency as `|net| / path` (`:190`), where `path`
  is the distance travelled bar by bar. `shared/measurements.segment_metrics` computes
  `|net| / range` (`measurements.py:12`), where `range = high - low`. They are DIFFERENT
  definitions: a choppy session can be efficient against path and inefficient against
  range. Never feed one into a threshold calibrated on the other.
- **The late-hour population is 17, not 14 (fixed 2026-11-09).** The 14 came from a
  hardcoded `DATE_START = 2026-07-30` / `DATE_STOP = 2026-08-22` range that swapped the
  three September sessions for three rollover days. `pipelines/late_hour_cli.py:36-40`
  now calls `usable_sessions(conn)` and unpacks `(sessions, meta)`.

## 4. Borrowed-filter semantics — the traps

| trap | what goes wrong | the rule that prevents it |
|---|---|---|
| the range bug (FIXED 2026-11-09) | the retired classifier used `rng = max(open) - min(high)`, so `range_pts` could go negative (`-0.25` on 2026-08-17) | range now comes from `shared/structure._build_leg` (max(high)-min(low)); see KI-1 |
| the `event_phase_classifier` fence | treating the LEG detector as an anchor detector invites merging it into `shared/start_of_hour.py` and losing the leg definition | the fence in `docs/SECTION_HANDOFF.md` §1: LEG detector vs ANCHOR detector, verified 2026-09-30 |
| the 14-session late-hour defect | a hardcoded `2026-07-30 … 2026-08-22` range returned 14 sessions, swapping three September sessions for rollover days; the artifact looked complete | population always from `shared/population.py::usable_sessions`; read `len(sessions)` before quoting a late-hour rate |
| the shape scanner's population source (FIXED 2026-11-09) | it used to derive dates from DB coverage instead of `shared/population.py` | it now calls `shared.population.usable_sessions` like every other survivor (Phase 2B-1) |
| shape scanner `--resolution` default | without `--resolution both` the scanner writes `shape_*_1min_all.json` and leaves the paired `both_all` evidence stale; `--check` then watches a file nothing updates | `run_section.py` always passes `--resolution both` |
| `usable_sessions` return shape | it returns `(sessions, meta)`, not a list; unpacking it as a list yields a tuple of two items and every downstream loop breaks | always `sessions, meta = usable_sessions(conn)` |

## Shared vs section-locked

**Must move to `shared/` (clock-free, one home):** segment metrics (net / path / range /
efficiency) and leg segmentation. Both are adopted now (Phase 2B-1): `segment_metrics` by the
shape scanner and `structure` by the phase classifier. The late-hour contest arithmetic is the one
LIFT proposal
(~~`shared/contest_shape.py`~~).

**Must NOT move into `shared/`:**

- the 09:50-10:20 core / 09:45-10:25 context ring and the shape taxonomy
- the 8-window late-hour table and `MIN_LEG_POINTS` / `MIN_RECOVERY_RATIO` / `LOCAL_SPIKE_RATIO`
- the phase classifier's bucket literals (09:00-09:24 / 09:25-09:59 / 09:10-09:40)
- the cross-day same-time comparator (no shared equivalent; `shared/trend.py` refuses a gap)

## Related

| File | Holds |
|---|---|
| `docs/EVENT_INVENTORY.md` | every identifier, window, owner, NOT-TRACKED table |
| `docs/SECTION_HANDOFF.md` | what a new maintainer must not break |
| `docs/KNOWN_ISSUES.md` | open and fixed defects |
| `docs/PHASE1_TOOL_VERDICTS.md` | per-tool verdicts and the target tree |
| `../shared/` | the clock-free library every tool imports |

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `shared/contest_shape.py` | never existed in any commit |
