# 07–09am FEATURE MATRIX — what exists, what to borrow

**Status: AS-BUILT | as-of 2026-10-26**

**Purpose:** so nobody reinvents a wheel. Every capability that could serve
07–09am, whether it exists, where it lives, and whether it is *shared* or
*section-locked*. Read this before writing a new detector.

**All times UTC.** All windows half-open `[lo, hi)`. Prices in POINTS.

---

## 0. How to use this file

1. Look up the question you want to answer in §1.
2. If a **SHARED** row exists → **import it**. Never copy it.
3. If a **SECTION-LOCKED** row exists → read its source, then import
   `shared/` underneath it. Do not fork the section folder.
4. If the answer is **NOT BUILT** → that is a legitimate answer. Say it.

---

## 1. Capability matrix

| # | Capability | Status | Location | Reuse | Note |
|---|---|---|---|---|---|
| 1 | **Cross-day volume-spike recurrence** | ✅ BUILT | `shared/spike_recurrence.py` | ⭐ **SHARED** | `build()`, `find_recurring_windows()`. Complete-linkage clustering, ≥3 distinct days, emits `dates` for hand-verification. **Already does step 1 of the build order.** |
| 2 | **Spike marking (trailing baseline)** | ✅ BUILT | `shared/spike_recurrence.py` | ⭐ SHARED | `mark_spike_bars()`, `session_spikes()`. ⚠️ trailing baseline — see §3 |
| 3 | **BOS / CHoCH — structure breaks** | ✅ BUILT | `shared/smc_structure.py` | ⭐ SHARED | `structure_breaks(bars, window=2, break_mode="close")`. **The only causal signal in the app.** Emits `idx` = bar where break HAPPENED, not when knowable. Do not drop that field. |
| 4 | **Swing highs/lows** | ✅ BUILT | `shared/smc_structure.py` | ⭐ SHARED | `swings()` — fractal pivots, `tie="first"` (pyvsmc 0.3.x default floods flat tops) |
| 5 | **Legs, boxes, ladders, direction** | ✅ BUILT | `shared/smc_events.py` | ⭐ SHARED | `build_legs()`, `classify()`, `market_direction()`, `ladder_count()`, `analyse()`. The 11–12am `STRUCT_BOX` / `STRUCT_V` live here |
| 6 | **Consumption / give-back** | ✅ BUILT | `shared/consumption.py` | ⭐ SHARED | `find_wide_event()`, `measure_wipe()`, `grade_wipe()`, `section_wipe()`, `count_secondary_attempts()`. **This is the "is price consumed after a spike" tool the user asked for.** Built for E7 11–12am, but window-agnostic |
| 7 | **Return-to-origin / containment / census** | ✅ BUILT | `shared/returns.py` | ⭐ SHARED | `return_to_origin()`, `containment()`, `minute_census()`. ⚠️ `containment` is an absolute-point band — **not day-relative**; violent and quiet days are not comparable |
| 8 | **Window-agnostic leg detection** | ✅ BUILT | `shared/structure.py` | ⭐ SHARED | `detect_legs()`, `bar_sign()` |
| 9 | **Half-open coverage + missing bars** | ✅ BUILT | `shared/coverage.py` | ⭐ SHARED | `expected_timestamps()`, `coverage()`. Use for every window |
| 10 | **Bar loading from DuckDB** | ⚠️ AD-HOC | duplicated per script | ❌ **not shared** | Each script hardcodes `DB_PATH`. `../shared/query.py` **exists** (99 lines: `resolve_period`, `query_feature_rows`, `query_period_rows`, `query_prior_session_rows`) but reads **derived feature tables**, not `bars_1min`. Do not re-create it — extend it |
| 11 | **30-min features + baselines** | ✅ BUILT | `09-10am_open/` | 🔒 section | 06:00–13:30 UTC. **Closed and self-verifying** (`--check` exits 2 on drift). **This section does NOT cover 07:00–09:00 — a gap worth closing** |
| 12 | **Shape taxonomy V/BOX/drift** | ✅ BUILT | 12–1pm `OPENING_SHAPE` | 🔒 section | Definitions reusable; **window is 12:00, must be re-parameterised** |
| 13 | **Reversal turn semantics** | ✅ BUILT | 12–1pm `REVERSAL_TURN` | 🔒 section | ⚠️ `REVERSAL_TURN` = **first leg's end**, NOT the section extreme. Confusing these is a known past bug |
| 14 | **Churn signature (travel-far/end-near)** | ✅ BUILT | 11–12am E7 | 🔒 section | Retry ≈ 1.0× initial leg |
| 15 | **7–8am pre-London scanner** | ✅ BUILT | `07-09am_open/tools/event_french_market_v4.py` | 🔒 own section | 06:45–07:50, resistance 07:16–07:19. ⚠️ **zero unit tests**. ⚠️ docstring lies — calls itself `pre_london_scanner_v4` |
| 16 | **8–9am descriptive module** | ❌ RETIRED 2026-09-30 | `early_london_measurement.py` (in `.retired/`) | 🔒 own section | 5 windows incl. `pre_boundary` 07:50–08:00. Descriptive only |
| 17 | **Result normalization** | ❌ RETIRED 2026-09-30 | `early_london_adapter.py` (in `.retired/`) | 🔒 own section | → `miniend.result/1.0`. The template for wiring a new runner |
| 18 | **General spec engine** | ❌ RETIRED 2026-09-30 | `event_measurer.py` (in `.retired/`) | — | Only `pre_london` registered. The `early_london` spec is **commented out** |
| 19 | **Section runner** | ✅ **BUILT** | `07-09am_open/run_section.py` | — | Orchestrator-visible; `--check` exits 2 on drift, `--date` is a read. Step 0 of the build order is done |
| 20 | **Resistance / level map** | ❌ not built for 07–09 | — | — | 07:16–07:19 tag exists but is a scanner field, not a recurrence analysis |
| 21 | **Event length stats** | ❌ not built | — | — | The user's next ask: average length of an event |
| 22 | **News / causal trigger** | ❌ out of scope | — | — | By user decision. Do not imply one exists |
| 23 | **L2 / book depth** | ⚠️ present, unused | `l2_snapshots_1sec` | — | Data exists (940k rows). User-deferred |

---

## 2. The borrow list for 07–09am, in build order

Each row = one report. Everything comes from ⭐ SHARED unless noted.

| Step | Report | Ingredients (all shared) | Status |
|---|---|---|---|
| 0 | `run_section.py` | adapter pattern from #17 | ✅ **BUILT** |
| 1 | **Volume census** | #1, #2 | ✅ **works today** — see §3 |
| 2 | **SMC value-change map** | #3, #4, #5 | ✅ importable now |
| 3 | **Consumption after spike** | #6 + #1 | ✅ importable now |
| 4 | **Shape taxonomy** | #5, #7 + 12–1pm defs | ⚠️ re-parameterise |
| 5 | **Event length stats** | #1 (`duration_bars` already emitted) | ⚠️ aggregate only |
| 6 | **Resistance map** | #4 swings + level clustering | ❌ build |
| 7 | **Orchestrator wiring** | one line in `RUNNERS` | ❌ build |

---

## 3. VERIFIED 2026-09-29 — the volume baseline decision

Three baselines run head-to-head, 17 usable days (07-31 / 08-05 / 08-11
excluded: <600 min, overnight rollover). Script:
RETIRED scratch script (path no longer exists).

| Baseline | Perfect-rate round hours | 08:00 | 07:30 | Verdict |
|---|---:|---:|---:|---|
| **A** trailing 30-min | **6** (06,07,08,09,12,13) | 17/17 | 13/17 | ❌ artifacts |
| **B** whole-day leave-one-out | 5 (15,16,17,20,21) | 15/17 | **1/17** | ❌ **worse** |
| **C** cross-day hour-slot | **0** | 15/17 | 13/17 | ✅ structural |

- **A is contaminated.** Every round hour reads 17/17 at 2.1–4.8×. The
  trailing window straddles *dead air* at a data/session boundary, so the
  denominator collapses. This is the "peak every day only because the
  window has data" artifact.
- **B is actively harmful.** The day mean is dragged up by the 14:30–14:41
  settlement block (5–9× normal), which **suppresses** real morning
  activity — 07:30 collapses 13/17 → 1/17.
- **C is the forecast baseline.** Compare each minute to the same clock
  hour on *other* days, leave-one-out.

**⇒ Ship both, different jobs.**
- trailing-30 = **reactive/live** — "is this minute big right now"
- hour-slot = **structural/forecast** — "is this minute big for its hour"

A minute high on both is a real event. Trailing-only is a suspect boundary.
**Never report a trailing-baseline round-hour spike as a market event.**

`shared/spike_recurrence.py` ships the **trailing** baseline (its
`SpikeConfig.baseline_minutes` is strictly trailing by design). That is
correct for its stated purpose — "is this minute big right now". To get
the structural read, add hour-slot as a **second, separate** measurement.
Do not silently swap one for the other.

---

## 4. Borrowed-filter semantics — the traps

Reusing a detector does **not** mean reusing its numbers. These have each
already caused a wrong answer somewhere:

| Trap | Rule |
|---|---|
| `hold_minutes` vs `side_hold_minutes` | "parked within 1pt" (measured 0/17 alone) vs "the reversal held". **Different questions** |
| Retracement % vs return-to-origin | 99% give-back can pass one and fail the other. `consumption` asks %; `returns` asks price level |
| `REVERSAL_TURN` | = **first leg's end**, NOT the section extreme. The 12:30 turn was **dropped** — two definitions both read 0/17 in opposite directions |
| `E7_WIPE` vs `E7_SECTION_WIPE` | vs the event's own size vs vs the pre-11:00 level. **Never mix anchors** |
| `containment` | absolute-point band, **not day-relative**. Don't call a violent day "undecided" |
| Denominator = window? | A % whose denominator is a *window* not a *structure* is always suspect |
| `pyvsmc` window sizes | 2 = microstructure, higher = swing scale. Changing it changes what a "break" even means |

---


---

## RETIRED 2026-09-30 — this list changed

Archived in `.retired/20260930_035333/`, recoverable.

| Was | Why retired |
|---|---|
| RETIRED `early_london_measurement.py` | 4 of 5 windows duplicated `market_features_30m` (06:00–13:00, 17 sessions, same net/range/path/efficiency/volume fields). Only `pre_boundary` 07:50–08:00 was unique, and it was judged not worth a module |
| RETIRED `early_london_adapter.py` | adapter for the above |
| RETIRED `event_measurer.py` | verified byte-identical to `event_french_market_v4.py` |
| `run_section.py` | superseded by `scan_07_09am.py` |
| `tests/test_early_london_*.py` | covered the retired tools |

**Still available, do not rebuild:** `tools/event_french_market_v4.py`,
`volume_filter_scanner.py`, and everything in `shared/`.

**Known gap:** `event_french_market_v4.py` has **no unit tests**, so the
section currently has none.

## Related

| File | Holds |
|---|---|
| `INVENTORY.md` | every identifier, window, definition, run command |
| **`GRADER_BASELINE.md`** | **the 30-min grader as a candidate input — documented, deliberately NOT adopted. Read before writing a filter that uses it.** |
| `../../PRODUCTION_SESSION.md` | blind-day protocol + forecast contract |
| `../../PRODUCTION_BRIEFING.md` | project-wide map |
| `../docs/12-1pm_open/../../docs/SCANNER_INDUCTION_GUIDE.md` | method for building a new section |

---

## 5. The 30-min grader — candidate input, not adopted

`../../30min_map_prototype/` grades every block **07:00–13:00 UTC** on three
axes (`DIR` −3…+3, `ACT` 0…3, `POS` −3…+3) plus raw `path`, calibrated
**per clock block, leave-one-day-out across the same 17 sessions**.

**All four of this section's blocks — 07:00, 07:30, 08:00, 08:30 — are
present and verified.** Read them with **no rescan** from
`findings/grade_scale.json`.

**Reuse verdict: document it, do not adopt it.** Its own lag-1 continuation
test reads **51.3% (61/119)** against a null p95 of **56.7%** — inside noise.
Its link rule states no section may cite it until a claim survives a null
model, and that rule is **still binding**.

Legitimate uses *today*:
- **condition** on a new filter ("only test this when 08:00 was ordinary")
- **reference** for "was this block usual, or out of the ordinary?"
- reading `net_ratio` against **that block's own median** — never a
  cross-block average

Forbidden uses:
- reporting a grade as a prediction or a directional call
- treating `DIR 0` as "flat" (it means net finished inside a third of that
  block's own typical move — 08:00 on 2026-09-15 was `DIR 0` on **434.75pt
  of path**)
- narrowing the grid and reusing these numbers (medians are per-grid)

Full numbers, the Sep 15 worked example, and the import recipe:
**`GRADER_BASELINE.md`**.

---

## Why `reports/report_start_of_hour_all_sections.md` is NOT replaced by `30min_map_prototype`

Recorded 2026-10-01, because the two were about to be confused for duplicates.
They overlap heavily — **and the user's read was largely correct.**

### The overlap is real

`30min_map_prototype/findings/30min_map.json` has a 15-block grid from 06:00
to 13:00 in 30-minute steps: `06:00, 06:30, 07:00, 07:30, 08:00, … 13:00`.
**All six of the start-of-hour anchors (`07:00`–`12:00`) are members of that
grid.** So the prototype is not a different universe; it is the same clock
axis sampled at twice the density.

### What each tool actually measures

| | `start_of_hour_all` (this section) | `30min_map_prototype` |
|---|---|---|
| Clock axis | 6 exact hour anchors, 07:00–12:00 | 15 half-hour blocks, 06:00–13:00 |
| Source table | `bars_1min` + spikes, **raw bars stored** | `market_features_30m` (pre-aggregated) |
| Resolution | 1-min microstructure | 30-min net/range/path summary |
| Per-block fields | `ladder` (tolerance 0/2/4), `measurement`, **`bars`** (volume, delta, CVD, book imbalance, liquidity, spread, trade_count), `spikes` | `direction`, `net_points`, `strength`, `range_points`, `efficiency`, `volume_total` |
| Uniqueness | tolerance ladder + raw microstructure + spike context | block→block **transitions** at lag 1/2/3 |
| Null model | sign test vs `n=1/2` binomial, outlier flags | **shift null** (whole grid rotated) |
| Answers | "is 09:00 more reliable than 11:00?" | "does one 30-min block predict the next?" |

### The honest verdict

- **Same underlying clock, yes.** The prototype is the wider, coarser net.
- **Not a replacement, because of resolution.** The section's tool reads
  **1-minute** bars and stores the raw microstructure for each anchor. The
  prototype reads a **pre-aggregated 30-minute** feature table. The 30-min
  table cannot answer a question about a 1-min rejection wick, and re-deriving
  it from 30-min data would be a rescan of the wrong granularity — exactly the
  rescan the fat snapshot exists to prevent.
- **Not a replacement, because of purpose.** The prototype's own header is
  explicit: *"It claims no section, feeds no section, and is referenced by no
  section's report…* it *does not get linked to a section until a correlation
  here survives the null model."* It is a **prototype**, deliberately not wired
  into any section.

### Recommendation

Keep **both**. Retire neither. If the 30-min tempo result ever survives its own
null model, it becomes a **cross-section** artifact like `soh_all` — it should
move out of `07-09am_open` and become its own shared/prototype artifact, not
delete this section's 1-min anchor measurement.
