# 11–12am Feature Matrix

**Status:** Section feature matrix
**Scope:** what is computed here versus what is reusable across sections
**Time basis:** UTC · Instrument NQ · 1-minute bars

> Companion to `EVENT_INVENTORY.md`. The inventory says **what is tracked**;
> this file says **what is owned here and what should be promoted to
> `shared/`**. Read this before copying anything out of this section.

---

## 1. Ownership at a glance

| Layer | Status | Where it lives |
|---|---|---|
| Data access | shared | `shared/query_market_features_30m.py` (market_features_30m only) |
| Bars → pivot legs | **shared** | `shared/smc_events.py::build_legs` |
| Bars → BOS / CHOCH | **shared** | ~~`shared/smc_structure.py`~~ |
| Leg → BOX / V | **shared** | `shared/smc_events.py::classify` |
| Leg → value lost | **shared** | `shared/smc_events.py::retrace` |
| Net market direction | **shared** | `shared/smc_events.py::market_direction` |
| Ladder step count | **shared** | `shared/smc_events.py::ladder_count` |
| Event 7 wide event / wipe | **shared** | `shared/consumption.py` |
| Atom labels (UP/DOWN/FLAT/CONFLICT) | **shared, superseded for shapes** | `shared/zigzag.py`, `event_1100_ladder/detect_atoms.py` |
| Four-phase 11:00 split | local | `event_1100_opening/` |
| Clock windows (10:40 / 12:30 / 12:45) | local | each runner |
| Report composition | local | each runner |
| Calibration ladders | local | each report |

**The rule:** if a calculation is clock-free and instrument-agnostic, it
belongs in `shared/`. If it embeds a clock window or a report layout, it stays
here.

---

## 2. Reusable — already promoted to `shared/`

These are the section's real export. Any later section should **import** them.

| Module | Provides | Used by | Notes |
|---|---|---|---|
| `smc_events.py` | pivot legs, BOX/V classification, retrace, direction, ladder count | **tool 5**, and any later section | Clock-free. Windows come from the caller. Newest export. |
| `smc_structure.py` | thin `pyvsmc` boundary — `swings()`, `structure_breaks()` | tools 3 and 5 | Lazy imports; a missing pyvsmc degrades to a clear error, not an import-time crash |
| `consumption.py` | Event 7: wide-event detection, wipe %, 100% cap, section wipe, secondary attempts, geometry | tool 4 | Clock-free. Direction-symmetric by user decision. |
| `measurements.py`, `coverage.py`, `query_market_features_30m.py`, `volume.py` | window slicing, coverage accounting, derived-feature-table reads, volume baselines | tools 1–4 | |

---

## 3. Candidate for promotion — not yet shared

| Module | Why it is not shared yet | What would unblock it |
|---|---|---|
| `event_1100_ladder/pivot_separation.py` | **Depth is uncalibrated.** It sits here because its scale knob is still a first estimate. | Calibrate `depth` on random days, publish the ladder, then promote. The structure library needs it in every section. |
| `event_1100_opening/measure_four_directions.py` | The four phases are specific to the 11:00 event, and `SPIKE_MAX_HI = 667` is a hard clock cap. | Extract the phase-splitting core; keep the clock constants local. |
| ~~`legacy_scaffold/detectors.py`~~ | **DELETED 2026-09-29.** Legacy T1–T6, superseded or never implemented. | Nothing — retired. Recoverable from git. |

---

## 4. Local by design

| Thing | Why it must not be shared |
|---|---|
| `SCAN_LO/HI = 640/750` | 10:40–12:30 is this section's window — **four tools only** (`detect_atoms.py:40`, `run_structures.py:51`, `run_smc.py:36`, and `run_pilot`/`run_ab` via `detect_atoms`). `run_consumption.py:39` uses its **own** scan `630/780` for Event 7; the two windows are not interchangeable |
| `SEARCH_LO/HI = 640/720` | Event 7's search window is spec-locked to 10:40–12:00 |
| `RES_LO/HI = 720/765` | 12:00–12:45 excludes 1pm — other events pollute it |
| `PRE_LO/HI = 630/660` | Pre-11:00 extreme, the separate `E7_SECTION_WIPE` anchor |
| `MEASURED_LO/HI = 660/720` | Which breaks count as "in frame" |
| Report markdown layout | Presentation may change without changing measurement |
| `WINDOWS = (2,3,5)` fractal ladder | The scale knob for tool 5 — swept, not calibrated |

---

## 5. Feature status matrix

| Feature | Built | Tested | Ladder published | Calibrated | Chart-verified | Sessions run |
|---|:--:|:--:|:--:|:--:|:--:|:--:|
| Four-phase 11:00 event | ✅ | ✅ | ❌ | ❌ | ❌ | partial |
| Atom census | ✅ | ✅ | ❌ | ❌ | ❌ | 2 named days |
| `ATOM_STRUCTURE` grammar | ✅ | ✅ | ❌ | ❌ | ❌ | **superseded** |
| `PIVOT_LEG` | ✅ | ✅ | ✅ depth 1–10 | ❌ | ❌ | 2 named days |
| SMC BOS/CHOCH | ✅ | ✅ | ✅ window 1–5 | ❌ | ✅ **2 events** | 2 named days |
| Event 7 — consumption | ✅ | ✅ | ✅ **graded** | ⚠️ partial | ✅ 8 named days | **20** |
| `STRUCT_BOX` / `STRUCT_V` | ✅ | ✅ | ✅ 33–80% | ❌ | ❌ | **20** |
| `STRUCT_LADDER` | ✅ | ✅ | ✅ 0.40–0.75 | ❌ | ❌ | **20** |
| `STRUCT_DIRECTION` | ✅ | ✅ | n/a — no threshold | ❌ | ❌ | **20** |
| 12:00 volume event (T4) | ❌ | ❌ | — | — | — | — |
| L2 / book depth | ❌ | ❌ | — | — | — | data present, deferred |
| News / external cause | ❌ | ❌ | — | — | — | out of scope |

**Legend:** ✅ done · ❌ not done · ⚠️ partial · n/a — nothing to calibrate

The only **chart-verified** detectors in the entire section are the two SMC
events (2026-08-18 11:19 BOS bear, 11:28 CHOCH bull) and Event 7's eight named
days. Everything else rests on internal consistency alone.

---

## 6. Threshold inventory — every free parameter in one place

Per rule 5, every one of these is published as a **ladder**, never as a
single chosen value.

| Parameter | Owner | Ladder | Mid-range value | Calibrated? |
|---|---|---|---|---|
| `box_pct` | `smc_events.py` | 33 / 50 / 67 / 80 % | 50 | ❌ |
| `counter_leg_frac` | `smc_events.py` | 0.40 / 0.50 / 0.60 / 0.75 | 0.60 | ❌ |
| `LEG_RANGE_FRAC` | `smc_events.py` | 0.10 (single value) | 0.10 | ❌ |
| `MIN_LEG_BARS` | `smc_events.py` | 2 (single value) | 2 | ❌ |
| SMC `window_size` | `run_smc.py:38` | 1 / 2 / 3 / 5 | 2 | ❌ |
| structures `WINDOWS` | `run_structures.py:54` | 2 / 3 / 5 | 3 | ❌ |
| `break_mode` | `smc_structure.py` | `close` only | `close` | ✅ deliberate |
| `min_minutes` | `consumption.py` | 20 / 25 / 30 | 20 | ⚠️ graded |
| `max_lookback` | `consumption.py` | 15 / 25 / 40 / 60 | 40 | ⚠️ graded |
| `min_attempt_pts` | `consumption.py` | 5 / 10 | 5 | ⚠️ graded |
| `min_attempt_minutes` | `consumption.py` | 5 (single value) | 5 | ❌ |
| `depth` | `pivot_separation.py` | 1 / 2 / 3 / 4 / 5 / 6 / 8 / 10 | 3 | ❌ |
| `relative_flat_frac` | `detect_atoms.py` | 0.6 (single value) | 0.6 | ❌ |
| `conflict_body_frac` | `detect_atoms.py` | 0.3 (single value) | 0.3 | ❌ |
| `min_run_bars` | `detect_atoms.py` | 3 → 2 (lowered, measured) | 2 | ❌ |
| `SPIKE_MAX_HI` | `measure_four_directions.py` | 667 = 11:07 hard cap | 667 | ❌ |
| `NOTABLE_PCT` | `consumption.py` | 50 (user-set) | 50 | ✅ user decision |

`NOTABLE_PCT = 50` is the only threshold in the section that comes from a
direct user answer rather than an estimate.

---

## 7. Verification commands

```bash
V="E:/1TradingApp/.venv/Scripts/python.exe"
S="E:/1TradingApp/TradingTools/miniend/scripts"
D="$S/11-12am_open"

# the full suite — 110 tests
"$V" -m pytest "$S/shared/tests" "$D/event_1100_ladder/tests" -q

# just the structure engine — 19 tests
"$V" -m pytest "$S/shared/tests/test_smc_events.py" -q

# rebuild every report from stored JSON
cd "$D/event_1100_structures"  && "$V" run_structures.py
cd "$D/event_1100_consumption" && "$V" run_consumption.py
cd "$D/event_1100_smc"         && "$V" run_smc.py 2026-08-18 2026-08-14
```

Reports read **only** `reports/*.json`, so re-running a report never
re-queries the market and never changes a measurement.

---

## 8. Known structural traps

Three things that look like bugs but are properties of the data. Each has a
test that fails if the trap is reintroduced.

| Trap | Why it bites | Guard |
|---|---|---|
| **Consecutive pivot legs always alternate** | "Two consecutive same-direction legs" is unreachable by construction, so a naive ladder detector returns 0 forever | `test_legs_alternate_by_construction` |
| **A leg's end bar IS its defining extreme** | Counting its own low/high as give-back makes every leg read 100% retraced, and BOX fires everywhere | `test_retrace_ignores_the_leg_end_bar_itself` |
| **More legs does not mean more direction** | Aug-18 has 13 DOWN legs against 10 UP and still finishes UP by 5pt | `test_market_direction_uses_points_not_leg_count` |

---

## 9. Related documents

| File | What it holds |
|---|---|
| `docs/EVENT_INVENTORY.md` | **Every event identifier, window, definition, and run command** |
| `README.md` | Section index, status, defects, rejected approaches |
| `event_1100_ladder/HOW_IT_WORKS.md` | Technical explanation of the whole stack |
| `docs/KNOWN_ISSUES.md` | Symptom → root cause → fix → prevention |
| `.retired/20261109_193420_PLAN.md` | Decisions, corrections, withdrawn numbers — **retired 2026-11-09**, provenance only |
| `.retired/20261109_193420_what_i_noticed.md` | The user's observations — **retired 2026-11-09**, provenance only; AUTHORITATIVE for intent |

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `shared/smc_structure.py` | retired in `c77d549` (2026-11-19) |
