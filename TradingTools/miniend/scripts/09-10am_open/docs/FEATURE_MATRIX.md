# 09–10am Feature Matrix

**Status: AS-BUILT | as-of 2026-11-07**

This file is a live **capability × reuse** matrix, not a classification exercise. It answers
the only two questions that matter before a detector is written: *what already exists that I
must import rather than rebuild*, and *what belongs to this section because the window itself
is the perspective*? 07–09am's `FEATURE_MATRIX.md` earns its keep for exactly this reason —
it carries SHARED / SECTION-LOCKED / NOT BUILT plus a traps table. 07–09am's `INVENTORY.md`
is the better *inventory* pattern, but that is a different file with a different job; do not
merge the two. What must **not** be mirrored from 07–09am: its 30-minute grader, its
start-of-hour anchor ladder, its pre-London scanner, and its
`07_00am_opening_index.md` opening-shape report. Those are different windows and different
event grammars — they are neighbours, not duplicates.

## 1. Capability matrix

| Capability | Status | Location | Reuse |
|---|---|---|---|
| Session population rule | SHARED | `shared/population.py` (`usable_sessions`) | Import. The one population rule; never re-derive the date list. |
| Bar coverage / half-open windows | SHARED | `shared/coverage.py` | Import for every result envelope. |
| Segment metrics (net/range/path) | SHARED | `shared/measurements.py` (`segment_metrics`) | Import; do not copy the arithmetic. |
| Swings & structure breaks | SHARED | `shared/smc_structure.py` (`structure_breaks`, `swings`) | Import. |
| SMC legs / classification / analysis | SHARED | `shared/smc_events.py` (`build_legs`, `classify`, `analyse`) | Import. `MIN_LEG_BARS`, `LEG_RANGE_FRAC` are the calibrated instruments — pass, don't fork. |
| Consumption detection & grading | SHARED | `shared/consumption.py` (`detect_event7`, `grade_wipe`) | Import. `NOTABLE_PCT=50.0`, `FULL_PCT=100.0`. |
| Price normalisation | SHARED | `shared/measurements.py` (`normalize_surge`) | Import. Relocated here 2026-11-17 from `shared/price_normalizer.py` (retired; file in `shared/.retired/20261117_price_normalizer/`). |
| Spike recurrence | SHARED | `shared/spike_recurrence.py` (`SpikeConfig`, `episodes`) | Import. |
| Cross-day spike builder (LOO) | SHARED | `shared/spike_builder.py` (`build_spike_events`) | Import — the cross-day leave-one-out builder both sections now use. |
| Volume primitives | SHARED | `shared/volume.py` | Import. |
| Leg / box detection | SHARED | `shared/structure.py` (`detect_legs`, `detect_boxes`) | Import. |
| Causal prior-session query | SHARED | `shared/query_market_features_30m.py` | Serves `market_features_30m` only. `query_prior_session_rows` is kept for its no-self-in-baseline rule but has **no live caller**. |
| Event phase decomposition | SHARED **+ BLOCKER** | `shared/event_phase.py` | **Blocked.** Hardcodes the 11:00 event (`flow_hi = 660`, `event_min = 660`, 10:40–11:00 windows). Must be parameterised before any other section reuses it. |
| 30-min market features / regime baselines | READ-ONLY GLOBAL LAYER | `market_features_30m`, `market_regime_baselines_30m` | Read-only. This section's own 30-minute regime ratio is **RETIRED 2026-11-07**. |
| 09:00–09:10 FH/SH grammar | **PROMOTED 2026-11-26** | `../shared/opening_shape.py` | Was section-locked; now runs on all 8 anchors. Published in `report_start_of_hour.md` §2b. |
| 09:15–10:00 W1–W9 / A-B-C-D grammar | SECTION-LOCKED | `tools/event_0915_1000_patterns.py` | Do not lift. |
| 09:19 drop scanner | SECTION-LOCKED | `tools/event_0919_drop_scanner.py` | Do not lift. |
| BOX / FLAG scanner | SECTION-LOCKED | `tools/event_box_pattern_scanner.py` | Do not lift. |
| London opening engine | SECTION-LOCKED | `tools/event_london_opening.py` | Do not lift. |
| Two caller-owned leg threshold sets | SECTION-LOCKED | `tools/legs.py` | Caller owns the literals. |
| Outcomes windows | SECTION-LOCKED | `tools/consumption_0910.py` | Caller owns the windows. |
| Section numerics (`numeric_summary`/`stats`) | SECTION-OWNED, move candidate | `render_parts/report_parts_v2/common.py` | Candidate for a shared home — **not moved in this pass**. |
| Wick-rejection geometry | NOT BUILT | — | No 09–10am tag window exists; do not invent one. |
| Minute-of-day volume-recurrence leaderboard | NOT BUILT | — | Cross-day recurrence **RETIRED 2026-11-07**; volume timing is the spike-measurements census, not a "hot minute" list. |
| Prediction / trade rule | NOT BUILT | — | Deliberately absent. Descriptive measurements only. |
| L2 / book depth | PRESENT, UNUSED | `l2_snapshots_1sec` (~940k rows) | Available, not consumed. |
| News / causal trigger | OUT OF SCOPE BY DECISION | — | Not a data gap; a decision. |

## 2. Borrow rules and traps

| Rule | Why it bites |
|---|---|
| Reuse the HOW, not the WHAT | Shared modules give you the arithmetic; the event definition stays local. |
| Never copy a shared measurement body | Delete the copy and import the primitive — a forked body drifts silently. |
| Caller owns window + threshold | Shared code takes them; it never decides them. |
| `containment` is an absolute-point band | Not day-relative. Scaling it by session range produces nonsense. |
| `REVERSAL_TURN` is the first leg's end | Not the section extreme — conflating them mislabels every reversal. |
| A trailing baseline at a round hour manufactures false positives | 08:00/09:00 edges fabricate signals. Structural claims use the cross-day leave-one-out baseline. |
| `--date` is a read, not a filter | Every stage is cross-session; a "date filter" breaks the baseline. |
| A shared module takes every window as a REQUIRED keyword argument | Never default a clock — a forgotten window becomes a silent, wrong event. |

## 3. What is not mirrored from 07–09am

- **30-min grader** — grades a different event grammar at a different window; sharing it would import 07–09am's labels into 09–10am's.
- **Start-of-hour anchor ladder** — built on 07:00/08:00 anchors; the 09:00 anchor here has its own FH/SH grammar.
- **Pre-London scanner** — a pre-06:45 instrument; 09–10am has no pre-London phase.
- **`07_00am_opening_index.md` opening-shape report** — a report artifact for the 07:00 open, not a measurement this section consumes.

## 4. Reuse boundary for new work

- **Measure before you build.** Grep the section for an existing detector/measurement first; if it exists, import it. Duplication is proven line-by-line, not assumed.
- **If the measurement is genuinely new**, lift the arithmetic to `shared/` and leave the section owning only its literals + SQL slice.
- **Add a parity test** pinning the published totals — events 127 / BOTH 110 / VOL_ONLY 15 / PRICE_ONLY 2 / trailing 57 — so detector drift fails CI instead of quietly changing a report.
