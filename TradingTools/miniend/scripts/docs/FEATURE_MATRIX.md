# miniend Feature Matrix

**Created:** 2026-09-24 UTC  
**Updated:** 2026-09-25 UTC  
**Status:** Phase 3 classification; `shared/` extraction partially complete  
**Purpose:** Decide what can be shared as measurement infrastructure versus what must remain owned by an event or time-window analyzer.

## Classification rules

- `GLOBAL_PRIMITIVE`: same mathematical/data-quality operation across unrelated windows.
- `GENERAL_EVENT_MEASUREMENT`: reusable measurement applied to event-relative or event-defined ranges, without carrying event thresholds.
- `EVENT_SPECIFIC`: detector rule or feature that depends on a named event and its thresholds.
- `TIMEFRAME_SPECIFIC`: fixed clock/window, session context, or study assumption.
- `DESCRIPTIVE_ONLY`: observed comparison/statistic; not a predictor or recommendation.

A feature is not global merely because its name appears in multiple files. The definition, units, and baseline must also be compatible.

## Global primitive candidates

| Feature/operation | Definition and units | Current implementations | Decision |
|---|---|---|---|
| UTC half-open window slicing | Select rows where `start <= bucket < end`; timestamps normalized to UTC | **`shared/`** (partial), `late_hour_core.py`, `market_movement_layer.py`, shape scanner, volume scanner | **Partially extracted.** `shared/query_market_features_30m.py` slices `market_features_30m` only (single-table reader, no bar loading); migrate remaining scanners |
| Expected timestamp generation | Generate expected bar timestamps from resolution and window | **`shared/coverage.py::expected_timestamps`** | **Extracted.** Use it |
| Coverage accounting | Expected/observed/missing/duplicate bars and coverage status | **`shared/coverage.py::coverage`** | **Extracted.** Use it; keep module-specific extra reasons |
| Net movement | `last close - first open`, stored as points | **`shared/measurements.py::segment_metrics`**, all movement/pattern modules | **Extracted.** Use it |
| Range | `max(high) - min(low)`, stored as points | **`shared/measurements.py::segment_metrics`** | **Extracted.** Use it |
| Path length | Sum of bar high-low ranges, stored as points | Movement layer, shape scanner, exploratory code | Extract candidate after definition check; do not assume tick/path semantics are identical |
| Excursion | Maximum up/down distance from the relevant start or boundary | Movement layer, shape scanner, pre-London tools | Extract generic calculation; caller supplies anchor definition |
| Efficiency | `abs(net) / range` where both are same units | `late_hour_core.py`, `market_movement_layer.py`, shape scanner | Extract candidate; preserve each module's flat threshold policy |
| Direction | UP/DOWN/FLAT from signed movement and caller policy | Movement layer, late-hour core, pattern scanners | Extract calculation, not global thresholds |
| Strength | WEAK/MODERATE/STRONG/FLAT from efficiency policy | Movement layer and late-hour core | Extract only after threshold policies are compared; currently candidate, not identical |
| Volume totals/averages | Sum/mean of bar volume | Most scanners | Extract candidate |
| Local/baseline volume ratio | Target volume divided by declared local or session baseline | `volume_filter_scanner.py`, `late_hour_core.py`, pre-London, orchestrator | Extract calculation; baseline definition remains caller-specific |
| Bar range/body measurements | High-low range, open-close body, body percentage | Shape scanner, pre-London, box scanner | Extract primitive measurements; event labels remain local |
| Event start/end/duration | Start timestamp, end timestamp, elapsed minutes, bar count | Phase classifier, length measurer, late-hour core | General event measurement candidate |
| Recovery ratio | Recovered amount divided by prior decline/drop amount | Pre-London, late-hour core, normalized engine | General formula candidate; anchor and sign policy are event-specific |
| Descriptive distribution | Count, denominator, rate, mean, median, min/max | Volume scanner, shape scanner, late-hour aggregate, resistance study | Shared statistical helper candidate |
| Result envelope validation | Validate common metadata, coverage, types, and warnings | `contract_validator.py` | Already implemented; shared infrastructure |
| Tick ↔ point conversion | NQ tick size 0.25; 4 ticks per point | **`shared/measurements.py`** | **Extracted.** Use it — this is the recurring points/ticks bug source |
| Leg segmentation | Directional move splitting on `n` opposite bars; qualifying legs bucketed by start minute | **`shared/structure.py`** | **Extracted** from `event_leg_segmenter`. Bucket boundaries stay per-section |
| Sustained directional runs | Maximal same-direction sequence `n` bars from a baseline close | **`shared/structure.py`** | **Extracted** from `event_directional_run_counter`. Thresholds in TICKS |
| BOX/FLAG detection | Drop → band-bound shelf → recovery back out of the band | **`shared/structure.py`** | **Extracted** from `event_box_pattern_scanner`; band-limit bug fixed at extraction. Bands in POINTS |
| Cross-day spike recurrence | Mark bars >= Nx the trailing mean, cluster peaks within a tolerance, keep windows seen on >= M distinct sessions | **`shared/spike_recurrence.py`** | **Extracted.** `GENERAL_PRIMITIVE`; answers "where does volume expand repeatedly" |
| Local volume expansion | Bar volume ÷ trailing-window mean; contiguous runs as episodes | `11-12am_open/build_volume.py` | `GLOBAL_PRIMITIVE` in shape; migrate to ~~~~`shared/volume.py`~~~~ once a second section needs it |

## General event measurements

These are reusable when the caller supplies an event range or anchors, but they do not define the event.

| Measurement | Event-relative inputs required | Current status | Boundary |
|---|---|---|---|
| Leg metrics | Start/end timestamps and bars | Phase classifier, late-hour core, movement layer | Caller owns leg qualification |
| Shape metrics | Ordered bars and detected legs | Frozen shape scanner, late-hour V/reverse-V logic | Shape vocabulary and thresholds are not global |
| Contest metrics | Prior boundary, contest range, volume baseline, efficiency | Late-hour core, resistance-outcome study | Contest definition is late-hour-specific for now |
| Follow-through metrics | Event/contest end and future horizon | Resistance-outcome study | Future-looking field belongs to outcome study, not baseline measurement |
| Continuation/exhaustion metrics | Prior direction, next leg, efficiency/volume evidence | Pattern scanners and late-hour modules | Interpretation remains event-specific |
| Reversal/absorption evidence | Direction change, rejection/absorption criteria | Pre-London, 09–10am, late-hour | Criteria must be calibrated per event |
| Cross-resolution comparison | Same event/segment measured at 1m and 15s | Shape scanner, London engines | Requires matching coverage and explicit resolution semantics |

## Event-specific and timeframe-specific features

| Feature | Owner | Why it is not global | Current status |
|---|---|---|---|
| `pre_london` buildup/peak/sell | 07–09am pre-London tools | Uses 06:45–07:50 and calibrated pre-London thresholds | Frozen/active baseline |
| 07:16–07:19 resistance zone | 07–09am pre-London tools | Fixed clock zone and pre-London calibration | Frozen |
| `early_london` | 07–09am descriptive measurement module | `early_london_measurement.py` measures fixed 08:00–09:00 movement; `event_measurer.py` retains a historical commented template | Implemented/normalized; descriptive only |
| 09:00–09:10 pattern | 09–10am `event_0900_0910_patterns` | Fixed window, resistance/flow definitions, 1m threshold | Frozen |
| 09:15–10:00 A/B pattern | 09–10am `event_0915_1000_patterns` | Fixed five-minute chop windows and early-direction logic | Frozen |
| 09:19 drop category | 09–10am `event_0919_drop_scanner` | Named 09:19 micro-event and aftermath rules | Frozen |
| BOX/FLAG detector | 09–10am `event_box_pattern_scanner` | Three-phase drop/box/recover algorithm and tuned band | Frozen with known bug |
| London-open resistance/momentum | `event_london_opening` | 08:45–09:15 event stages and resolution thresholds | Active, multi-resolution |
| `EARLY_LEG`, `LATE_LEG`, `OVERLAP_ZONE` start-time buckets | `event_leg_segmenter` | Fixed 09:00–09:24, 09:25–09:59, 09:10–09:40 windows | Frozen/legacy copy |
| 09:50–10:20 shape labels | Frozen shape scanner | Anchor windows and calibrated shape grammar | Frozen |
| 09:50–10:30 movement segments | `market_movement_layer` | Fixed first/middle/core/aftermath segmentation | Frozen |
| 10:20–11:15 late-hour windows | `late_hour_core` | 10:20 turn, 10:48 contest, 11:00 transition, 11:15 follow-through | Complete MVP |
| `contest_proxy` | Late-hour core/outcome study | Requires late-hour prior direction, boundary, efficiency, and volume conditions | Complete separate study |
| 5/10/15-minute outcome horizons | `resistance_outcome` | Deliberate post-contest outcome design and small descriptive sample | Complete separate study |
| `scenario_primary` | Frozen shape scanner | Calibrated path-shape grammar | Frozen |
| `prediction` fields in 09–10am | Legacy scanners/orchestrator | Existing field may imply future meaning; not promoted to global feature | Legacy, audit before reuse |
| `flow`/`resistance` in 09:00–09:10 | 09–10am pattern scanner | Definition depends on first-half direction and second-half bar selection | Frozen/timeframe-specific |

## Unit and label incompatibilities

| Issue | Affected areas | Required action |
|---|---|---|
| Points vs ticks | 09–10am scanners, pre-London, London engines, movement tools | Normalize at adapter boundary; retain explicit `_ticks` legacy fields |
| Field names: `net_pts` vs `net_points` vs `net_t` | 09–10am, late-hour, shape/movement layers | Map explicitly; do not rename in frozen source |
| Field names: `range_t` vs `range_points` vs `range_ticks` | Multiple modules | Use contract key in normalized output; preserve source in `legacy` |
| Point/tick percentage bug risk | Pre-London sell/recovery calculations | Validate numerator/denominator units in each adapter/test |
| Percentages as numeric vs display strings | Orchestrator, resistance study, Markdown reports | JSON stores numeric values; Markdown formats percent signs |
| Rate denominators | Aggregates and outcome study | Every rate includes count and eligible denominator |
| Incomplete status vocabulary | Different modules use `INCOMPLETE`, `MISSING_CURRENT`, `MISSING_PREVIOUS` | Map to contract coverage states; retain source status in `legacy` |

## Extraction status (updated 2026-09-25)

Steps 1–2 are **done** — `shared/coverage.py` and `shared/measurements.py` exist and
are approved. Steps 3–4 are partially done (~~~~`shared/volume.py`~~~~, `shared/query_market_features_30m.py`).
Remaining work is migrating the frozen scanners onto them.

| # | Extraction | Status | Import from |
|---|---|---|---|
| 1 | UTC window helpers | Done | `shared/query_market_features_30m.py` |
| 2 | Points/ticks + segment metrics | Done | `shared/measurements.py` |
| 3 | Volume with caller baseline | Done | ~~~~`shared/volume.py`~~~~ |
| 4 | Distribution/denominator helpers | Partial | inline `statistics` today; candidate for `shared/` |
| 5 | Adapt late-hour/movement outputs | Not started | — |
| 6 | Adapt 09–10am outputs | Not started | — |

**New sections must import from `shared/` rather than re-implementing these
primitives.** Do not extract event thresholds, labels, scenario grammar, or fixed
windows into the shared package — those stay with the owning section.

## Phase 3 acceptance decision

All major current features are classified. The matrix identifies both approved extraction candidates and explicit non-candidates. No source behavior changes are required for this classification step.

---

## 07–09am — borrow list and build order (moved here 2026-11-19)

The section's own `docs/FEATURE_MATRIX.md` was retired 2026-11-19; it duplicated
this file's capability classification. Its two unique parts now live at:

- **§3 volume-baseline decision** → `07-09am_open/docs/REPORT_INDEX.md` §6.3
- **Build order** → superseded by `Organising reports/PLAN_shared_tool_report_integration.md` §8.5
  (the shared-tool report rollout: window_registry → coverage → market_features →
  spike_recurrence → smc_events → event_phase → consumption → legs)

Historical 2026-09-29 build order, kept for provenance:

| Step | Report | Ingredients (all shared) | Status at the time |
|---|---|---|---|
| 0 | `run_section.py` | adapter pattern from #17 | ✅ BUILT |
| 1 | Volume census | #1, #2 | ✅ works today |
| 2 | SMC value-change map | #3, #4, #5 | ✅ importable |
| 3 | Consumption after spike | #6 + #1 | ✅ importable |
| 4 | Shape taxonomy | #5, #7 + 12–1pm defs | ⚠️ re-parameterise |
| 5 | Event length stats | #1 | ⚠️ aggregate only |
| 6 | Resistance map | #4 swings + level clustering | ❌ build |
| 7 | Orchestrator wiring | one line in `RUNNERS` | ❌ build |

Two of those steps have since been superseded: step 3 became
`07-09am_large_event_french_market_v4.md` §B, and step 7 became the
`shared_*` renderer pattern described in the PLAN.

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `shared/volume.py` | retired in `c77d549` (2026-11-19) |
