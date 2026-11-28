# 07–09am — SHARED TOOL USAGE

**Status: AS-BUILT | as-of 2026-11-17 · all times UTC**

This is the **section-A slice** of `Organising reports/_shared_tool_usadge.md`
(section key **A** = `07-09am_open/`), answering the questionnaire in
`Organising reports/default template of questions.md` **one shared tool at a
time**, in the user's own order.

**Census baseline (2026-11-16):** section A = 42 `.py` files (excl. `.retired`),
marker row says **6 shared imports** while its own matrix shows **5**.

**Measured on disk for this document** — `grep -rn "from shared\|import shared" --include=*.py`:

> **6 shared modules, 11 import statements, 5 files.**
> `anchors`, `smc_events`, `spike_builder`, `spike_recurrence`, `zigzag`, **and
> `start_of_hour`** — the last is the row the census marks `○`; it is a false
> negative (its AST pass did not see `from shared import start_of_hour as SOH`).
> That resolves the 6-vs-5 disagreement: the header count was right, the matrix
> was wrong by one.

**The six questions, per module** (the template's "boring part", unchanged):

1. What does the tool do?
2. Which report section does it generate — of *which* report?
3. If a report is created from it, does the report print everything the tool
   offers, or is it truncated?
4. What part of the report does it produce?
5. Does it fit other sections?
6. Does each respected section have a close equivalent?

---

## 0. Answers at a glance

| shared module | LOC | where A calls it | A's report(s) it reaches | printed in full? | fit elsewhere | A-unique? |
|---|---:|---|---|---|---|---|
| `anchors.py` | 174 | `scan_start_of_hour.py`, `tests/live_check_start_of_hour.py` | `report_start_of_hour.md` §1; `report_start_of_hour_all_sections.md` §2, §5 | **ladder: yes. thresholds: no** (JSON only) | 10-11 imports `ANCHORS`; 4 more anchors declared for other sections | no — shared declaration point |
| `zigzag.py` | 310 | `scan_start_of_hour.py` | `report_start_of_hour_all_sections.md` §5 (histogram only) | **NO — stored, never rendered** | 0 other sections | **yes — only A imports it** |
| `smc_events.py` | 378 | `scan_07_09am.py` (constants), `scan_07_00am_opening.py` (`analyse`), `report_parts/common.py` (`build_legs`) | `07_00am_opening_index.md` §1–§3; `07-09am_large_event_french_market_v4.md` D/E/F | **partly** — legs + shape ladder yes, boxes/ladders/retrace no | 5/7 sections | no — most-adopted |
| `spike_builder.py` | 418 | `scan_07_09am.py` | `07-09am_spike_measurements.md` §1, §2, §3, Consumption, §4, §5 | **yes for clusters; per-event rows not listed** | 5/7 sections; **1-230 has none** | no — the standard |
| `spike_recurrence.py` | 311 | `scan_07_09am.py` (`episodes`), `scan_start_of_hour.py` (`session_spikes`) | `07-09am_spike_measurements.md` §3b (full); `start_of_hour.json` payload **never rendered** | **half** — §3b full, the SOH payload not at all | 3/7 sections (A, B, C) | no |
| `start_of_hour.py` | 368 | `scan_start_of_hour.py`, `tests/live_check_start_of_hour.py` | `report_start_of_hour.md` §1,§2,§3,§5,§6; `…_all_sections.md` §1,§2,§5 | **yes** (ladder + per-day rows) | 10-11 imports `measure_ladder` | no — the engine idea 1 was built for |

---

## 1. `anchors.py` — 174 lines

**1 · What it does.** The **per-section start-of-hour anchor declaration**: the
`StartOfHourConfig` dataclass (anchor minute, pre/post padding, tolerance,
event-minimum, pre-load fraction, every zigzag/consumption/spike threshold), the
`TOLERANCE_LADDER = (0, 2, 4)`, the `ANCHORS` dict (6 declared hours), and
`anchor_for(hhmm)`, which **raises** on an undeclared anchor rather than
defaulting silently.

It exists because `shared/start_of_hour.py` is deliberately **clock-free**. The
project rule it enforces: *clock-free algorithm → shared; window parameters →
`anchors.py`; labels and fixed windows → the owning section.* The trap it names:
`shared/event_phase.py` hardcodes `EVENT_MIN = 660`, which is why that module
cannot be deployed to a second section without editing it.

**2 · Which report section.** `report_start_of_hour.md` **§1 "The
anchor-tolerance ladder"** (2 anchors × 3 rungs = 6 rows, with binomial p), and
the per-anchor grouping of **§6 per-day raw rows**. In
`report_start_of_hour_all_sections.md`: **§1 Coverage**, **§2 Tolerance ladder,
all six anchors** (6 × 3 = 18 rows), **§5 Per-anchor detail**.

**3 · Printed in full, or truncated?** **Split answer, and the split matters.**

- ✅ The **ladder** is printed in full for every anchor the caller asked for —
  all three rungs side by side, never collapsed. That is the module's own stated
  rule ("a signal that exists at one rung and not another is a strong infrequent
  event… the ladder is not optional").
- ⚠️ The **anchor table is truncated to the caller's argv**: `soh` passes
  `--anchor 07:00 --anchor 08:00`, so 2 of the 6 declared anchors are published
  there; only `soh_all` prints all six.
- ❌ The **thresholds are not printed anywhere.** `as_dict()`
  (`anchor_minute`, `pre_window`, `search_window`, `resolution_hi`,
  `event_min_minutes=3`, `pre_load_min_frac=0.15`, `reversal_pts=10.0`,
  `min_leg_pts=5.0`, `spike_ratio=1.3`, `baseline_minutes=30`,
  `wipe_cap_pct=100.0`, `status`) is stored **inside every record** of
  ~~~~`findings/start_of_hour.json`~~~~ and appears in **no** rendered report. A reader
  quoting §1 cannot see from the report that the event minimum is 3 minutes.

**4 · What part of the report it produces.** The **row set and the row
identity** of the ladder tables — which anchors exist, which tolerances exist,
and what "the event" is allowed to be. It produces no numbers of its own; the
numbers come from `start_of_hour.measure_ladder()`.

**5 · Does it fit other sections?** Yes, by design — it is the **only** place a
section is supposed to declare an hour. `ANCHORS` already carries entries tagged
`section="09-10am_open"` (the 09:00 default, inherited from
`event_london_opening.py`), `"10-11am_open"`, `"11-12am_open"`, `"12-1pm_open"`.
`10-11am_open/tools/start_of_hour_cli.py` imports `ANCHORS` today. A new section
adds a row here; it does not add a literal.

**6 · Close equivalent elsewhere?** None that is healthy.
`shared/window_registry.py` (190 lines, **0 importers**) generalises the same
idea to arbitrary windows and was built 2026-11-16 precisely because every
section still hard-codes its windows. `10-11am_open/tools/late_hour_windows.py`
and `tools/market_movement_layer.py` hard-code theirs instead.

**Verdict: correct, minimal, keep.** The gap is presentational (thresholds
invisible), not architectural.

---

## 2. `zigzag.py` — 310 lines

**1 · What it does.** Pivot-based leg segmentation: `ZigzagConfig`,
`detect_zigzag`, `classify_legs`, `measure_retraces`. A pivot must be
**confirmed** twice over — `confirm_bars` (the extreme must hold) and
`wick_max_frac` (the extreme bar must close inside its own range) — and legs are
sized **pivot-extreme to pivot-extreme**, not close-to-close, because a
close-based probe measured a median leg size of **0.0 pt** with ≥25% of legs at
zero net displacement. `close_net_pts` is still emitted for callers that want it.
Clock-free; the caller supplies the window and every threshold.

**2 · Which report section.** Only **`report_start_of_hour_all_sections.md`
§5 "Per-anchor detail"** — and only as a **leg-count histogram**
(`window_leg_count_distribution`, e.g. `1:4, 2:9, 3:4`).

**3 · Printed in full, or truncated?** **Heavily truncated — effectively
withheld, and the code says so.**

`scan_start_of_hour.py` stores `window_legs` (every leg: start, end, direction,
points) and `window_leg_count` into ~~~~`findings/start_of_hour.json`~~~~.
`report_start_of_hour.md` **§4 "leg count" was RETIRED 2026-10-10** by user
decision, and the renderer keeps the reason inline (`renderer` lines 172–187):
the zigzag was run over the **full fetched span** — `lo = cfg.pre_lo - 60`,
`hi = cfg.resolution_hi`, i.e. ~110 minutes — so it was counting **18–22 minute
legs across nearly two hours** for an event that lasts 1–4 minutes, and it
claimed a "2–5 band" that its own table contradicted (10/17 at 07:00, 12/17 at
08:00).

- ❌ `window_legs` — **never rendered anywhere.**
- ❌ `aftermath.post_leg_count` (the *correct* ~20-minute post-event window,
  median 1) — measured and stored, **never published.**
- ✅ only the count histogram survives, in one report.

**4 · What part of the report it produces.** One cell per anchor in §5 of the
all-sections report. That is the whole published footprint.

**5 · Does it fit other sections?** The algorithm is generic and clock-free, yet
**no other section imports it.** Leg segmentation elsewhere is done by
`shared/structure.detect_legs` (09-10 `tools/legs.py`, 10-11
`event_phase_classifier.py`) and `shared/smc_events.build_legs` (5 sections). So
the project carries **three leg engines**, and the one with the most careful
pivot-confirmation logic is the least used.

**6 · Close equivalents elsewhere?**
`shared/structure.py` `detect_legs` (`LegConfig`, `TICK`) — the 09-10/10-11
route; and `shared/smc_events.build_legs` — consecutive **alternating** swing
pivots, the route the tools report's D/E/F tables use. Neither applies wick
suppression. No section re-implements zigzag locally.

**Verdict: keep the module, fix the consumer.** The measurement is sound; the
window it was pointed at was not. Any future leg publication must use a window
**inside** the event and must publish `post_leg_count`, not the whole-span count.

---

## 3. `smc_events.py` — 378 lines

**1 · What it does.** SMC-defined structure: `build_legs` (alternating swing
pivots), `analyse` (legs + boxes + ladder + verdicts in one call), `retrace`,
`classify`, `market_direction`, `ladder_count`. Every size judgement is a
**percentage of the event's own initial leg**, never of price and never an
absolute point floor — that is what lets one tool work on a violent day
(9.00 pt median bar) and a quiet one (5.62 pt) without retuning. Clock-free;
pyvsmc is pure price geometry. `BOX_PCT_LADDER`, `COUNTER_LEG_LADDER`,
`MIN_LEG_BARS`, `LEG_RANGE_FRAC` are public constants.

**2 · Which report sections.** Three separate reaches, in three files:

| call site | what it feeds | report section |
|---|---|---|
| `scan_07_00am_opening.py` → `smc_events.analyse(b)` | `findings/07_00am_opening.json` | **`07_00am_opening_index.md` §1 shape ladder, §2 first-leg direction, §3 per-session leg rows** |
| `render_parts/report_parts/common.py` → `build_legs(bars, window=2)` | `reports/07-09am_large_event_french_market_v4.md` | **§D leg structure, §E per session, §F per phase** |
| `scan_07_09am.py` → `MIN_LEG_BARS`, `LEG_RANGE_FRAC` (constants only) | `findings/07-09am_scan.json` `config.significance` | the **provenance line** of `07-09am_spike_measurements.md` ("SMC-calibrated: leg ≥ *N* bars AND ≥ *X*% of the section's own range") |

**3 · Printed in full, or truncated?** **Partly — and A uses the narrowest slice
in the project.**

- ✅ `07_00am_opening_index.md` prints the shape ladder **exhaustively**
  (`SINGLE_MOVE` 3/15 20.0%, `V_REVERSAL` 5/15 33.3%, `SEQUENCE_OF_VS` 7/15
  46.7%), the first-leg split (UP 9/15, DOWN 6/15), and **every session's legs in
  full** — clock, direction, points — plus the retired `TWO_SAME_DIRECTION` state
  and why it reads 0/15 **by construction**.
- ✅ D/E/F print leg counts in the `medium`/`large` bands. The engine applies
  **no size floor**, so those are counts, and nothing is censored out.
- ❌ **Not used at all in A:** `BOX`, `BOX_PCT_LADDER`, `COUNTER_LEG_LADDER`,
  `LADDER_STEP`, `ladder_count`, `retrace`, `classify`, `market_direction`. Two
  of six public entry points (`build_legs`, `analyse`) do all of A's work. The
  staircase/box vocabulary that 11-12 publishes does not exist in a 07-09am
  report.

**4 · What part of the report it produces.** The **leg lattice itself**: how many
moves, in which direction, over how many points, in what sequence — the skeleton
every A/B/C and D/E/F table is measured on.

**5 · Does it fit other sections?** Yes — it is the joint most-adopted shared
module (**5/7** sections, 6 import sites). A is one of five, not the owner.

**6 · Close equivalents elsewhere?** Two, and neither is a duplicate:
`09-10am_open/tools/legs.py` is a correct **adapter** over
`shared/structure.detect_legs` (owns `start_ticks`/`start_min_bars`), and
`09-10am_open/tools/event_box_pattern_scanner.py` runs
`shared/structure.detect_boxes` — a *different, non-SMC* box detector. `11-12`
consumes the full ladder vocabulary.

**Verdict: healthy, under-used here.** A borrows the leg engine and leaves the
ladder/box half on the shelf.

---

## 4. `spike_builder.py` — 418 lines

**1 · What it does.** **The** cross-day spike builder: `build_spike_events`. A
spike is `volume ≥ SPIKE_X × leave-one-out mean of the SAME clock minute on
OTHER days` (needs ≥2 samples, `FLOOR`), **not** a trailing baseline — a
trailing baseline manufactures false positives at round hours (see
`INVENTORY.md` §3.4). Spike + structure break within `NEAR` minutes = one event.
Significant leg = `LEG_BARS` forward, ≥ `MIN_LEG_BARS` and ≥ `LEG_RANGE_FRAC` of
the section's own range. Consumption via `shared/consumption.py`, anchored on the
leg's own origin extreme. Clustering: `TOL=5` complete-linkage, `MIN_DAYS=2`;
**any cluster with `n_days < 2` is DROPPED** — only repeated patterns are
reported, never unique events.

**2 · Which report section.** `07-09am_spike_measurements.md` — **§1 "Where both
happen — spike *and* structure break together"** (the section's one non-null
result), **§2 Where volume spikes tend to happen**, **§3 Where bull/bear
structure changes tend to happen**, **Consumption — how much of a move
survives**, **§4 Half measure — spike, no move**, **§5 Half measure — move, no
spike**, **§6 What this does and does not say**.

**3 · Printed in full, or truncated?** **Full for the published population —
complete by construction, not by omission.**

- ✅ Every surviving cluster is printed with its own `n_days`, `dates`,
  window, mean ratio and the population denominator; the four event classes are
  all published.
- ⚠️ **Per-event rows are not printed** — clusters only. A reader cannot ask
  "what happened on 08-12" from this report.
- ⚠️ **`n_days < 2` clusters are dropped before the report ever sees them.** That
  is the module's rule, so the report is complete for *repeated* patterns and
  silent about one-offs. The report states this.
- The `length` distribution is published **only as an aggregate** — individual
  durations are not listed (this is the "event LENGTH statistics" gap named in
  `INVENTORY.md` §2).

**4 · What part of the report it produces.** The **clusters** — i.e. essentially
the whole of §1–§3 and the consumption tables. This module *is* the report's
skeleton.

**5 · Does it fit other sections?** Yes — **5/7** sections import it (A, B, C, D,
E). It was lifted, not rewritten, from
`09-10am_open/pipelines/spike_measurements.py`, which now imports it back. The
one gap: **`1-230pm_open` has no spike builder at all** (backlog item #8).

**6 · Close equivalent elsewhere?** No competing cross-day builder. There is a
**deliberately different second method**: `shared/spike_recurrence.py`
(trailing baseline) feeds §3b, and `tools/volume_filter_scanner.py` feeds §3c.
Three methods, kept to compare over time — agreement is corroboration,
disagreement is a finding. That is stated in the code, not a duplication
accident.

**Verdict: the section's most load-bearing shared module. Keep, and never
"simplify" the leave-one-out baseline into a trailing one.**

---

## 5. `spike_recurrence.py` — 311 lines

**1 · What it does.** Cross-day volume-spike **recurrence** by trailing baseline:
mark every 1-min bar reaching `spike_ratio` × the mean of the preceding
`baseline_minutes`; take the single peak bar per session per cluster; group
minutes within `tolerance_minutes`; keep clusters seen on ≥ `min_sessions`
**distinct** days. Every cluster carries its own session count and denominator,
and `dates` is always emitted so a pattern can be checked by hand. Public API:
`SpikeConfig`, `mark_spike_bars`, `session_spikes`, `episodes`,
`find_recurring_windows`, `build`.

**2 · Which report sections.** Two reaches:

| call site | what it feeds | published? |
|---|---|---|
| `scan_07_09am.py` → `episodes(warm, cfg, contiguous=True)`, warmed from 06:00 | `findings/07-09am_scan.json` `trailing_episodes` | ✅ **`07-09am_spike_measurements.md` §3b "Trailing-baseline episodes — LIVE view"** — every episode, full row |
| `scan_start_of_hour.py` → `SR.session_spikes(...)` with the anchor's own `spike_ratio`/`baseline_minutes` | ~~~~`findings/start_of_hour.json`~~~~ `records[].spikes` | ❌ **no report section reads it** |

**3 · Printed in full, or truncated?** **Half published, half stored.**

- ✅ §3b prints the **full kept list** — session, start UTC, end UTC, duration,
  peak volume, mean volume, baseline — for every episode whose **peak lands at or
  after 07:00**. That gate is stated in the report. Warmed from 06:00 on
  purpose: a trailing baseline at the open is starved, and every early bar would
  otherwise be judged against almost nothing.
- ❌ The `spikes` payload inside ~~~~`findings/start_of_hour.json`~~~~ is **never
  rendered** — `render_start_of_hour_report.py` contains no reference to
  `spikes` at all. It is measured per anchor per session and thrown away at
  render time.
- ❌ A does **not** call `find_recurring_windows` or `build`. The cross-day
  *recurrence table* A publishes comes from `spike_builder`'s clusters (hour-slot
  baseline) and from `volume_filter_scanner.py` (§3c) — **not** from this
  module's own clusterer.

**4 · What part of the report it produces.** One whole section: **§3b**, the live
trailing-baseline view. Its `SpikeConfig` values (`baseline_minutes=30`,
`spike_ratio=1.3`) also define what "a spike" means for that table and are
printed with it.

**5 · Does it fit other sections?** Yes — **3/7** (A, B, C), 3 import sites. It
is the shared home for "trailing baseline" wherever a section needs it.

**6 · Close equivalents elsewhere?** `shared/spike_measurement.py` (223 lines,
**0 importers**) holds `spike_minutes_by_date`, `recurrence_table` and
`published_rate` — the *reporting arithmetic* for exactly this kind of table, and
it is orphaned while 10-11/11-12/12-1 hand-copy 17-line bodies of it. Inside A,
`tools/volume_filter_scanner.py` is a third, independent recurrence
implementation (§3c).

**Verdict: keep §3b, and either render or stop computing the SOH `spikes`
payload.** Computing per anchor per session and publishing nothing is the one
genuinely wasted call in the section.

---

## 6. `start_of_hour.py` — 368 lines *(the census's missing row)*

**1 · What it does.** The **one clock-free start-of-hour engine**: per anchor per
session it measures **padding** (:45→:00, and whether that load agrees with the
event), **event** (the significant move at/after the anchor, located by size not
by a fixed bar), **leg count**, **coin flip** (first bar sign) and **aftermath**
(the countermove, and whether it consumes the event). `measure`,
`measure_ladder`, `locate_event`, `measure_paddding`, `measure_aftermath`,
`measure_coin_flip`; status constants `ST_COMPLETE`, `ST_NO_EVENT`,
`ST_NO_BARS`, `ST_UNSCALABLE`. There is no hour literal in the file — the anchor
arrives from `anchors.py`.

**2 · Which report sections.** `report_start_of_hour.md` **§1 ladder**, **§2
coin-flip × volume**, **§3 what happens after the event**, **§5 pre-anchor
padding**, **§6 per-day raw rows**; and `report_start_of_hour_all_sections.md`
**§1 Coverage**, **§2 all six anchors**, **§5 Per-anchor detail**.

**3 · Printed in full, or truncated?** **Printed in full, with two documented
retirements.**

- ✅ The ladder, the volume-conditioned split, the consumption grades, the
  padding vote and the per-day rows are all published. `NO_EVENT` sessions are
  **stored, not dropped** — the denominator is stated.
- ⚠️ **§4 leg count retired 2026-10-10** (zigzag §2 above).
- ⚠️ **"One contrast that is real" retired 2026-10-10** from the all-sections
  report by user decision — every number in it survives in
  `07-09am_spike_measurements.md`, which also carries the Bonferroni caveat
  (18 tests, threshold 0.0028, best raw p 0.0127 → **candidate, not signal**).

**4 · What part of the report it produces.** **All of it.** Both start-of-hour
reports are this module's output plus formatting.

**5 · Does it fit other sections?** Yes — `10-11am_open/tools/start_of_hour_cli.py`
imports `measure_ladder`. This is the module `INVENTORY.md` §5 says replaced
**four** duplicated implementations.

**6 · Close equivalents elsewhere?** Yes, and all four are the ones it replaced:
`09-10am_open/tools/event_london_opening.py` (the **surviving newer copy** — still
active there, **not owned by 07-09am and deliberately left alone**),
`10-11am_open/event_london_open_v1.py` (**superseded**),
`10-11am_open/tools/event_phase_classifier.py` (a **different** measurement — leg
detector over three fixed windows; delegates legs to
`shared/structure.py` and keeps its own literals), and `shared/event_phase.py`
(11-12am — **hardcodes `EVENT_MIN = 660`**, which is why it is un-deployable
and is the cautionary tale `anchors.py` is built around).

**Verdict: correct and central.** It needs a census correction, not a code change.

---

## 7. Cross-cutting notes for section A

**Local forks, measured (from the census, PART II):** A carries **no** local copy
of a shared module — its 5 fork rows are the `hhmm`/`_hm` minute→HH:MM formatter,
copied ×3 inside A (`chart/report_parser.py`, ~~`docs/Tutorials/normalize_trades.py`~~,
`tools/measure_event_extension.py`) with 2 more copies elsewhere. The shared
owner, `spike_builder._hm`, is a 3-line formatter; five copies of it exist across
the project. This is the only duplication family A participates in.

**Orphans A could adopt (census §7):** `spike_measurement`, `query_market_features_30m`, `coverage`.
`coverage.py` is the cheapest: 23 lines, and A re-derives its own session
validity inline (`scan_07_09am.py` keeps a session only when ≥115 of the 120
window bars are present) instead of calling `population.usable_sessions` /
`coverage`. `population.py` is imported by **5 sections and not by A** — A
hard-codes the 17-session rule in prose and in a bar count.

**What A does that no other section can:** it is the only importer of
`zigzag.py`, one of two importers of `anchors.py`, and it publishes the only
`TOLERANCE_LADDER` contrast in the project (two adjacent hours, same engine,
**opposite** answers: 07:00 lands on chance at 52.9% p=1.000; 08:00 strengthens
to 82.4% p=0.013). A single pooled "start-of-hour coin flip" would have averaged
those two into noise.

## 8. Local forks in section A — verified

The census (PART II, section 4) records the `hhmm` / `_hm` minute-to-HH:MM formatter family.
Every 07-09am site was re-checked on disk on 2026-11-17:

| shared owner | section-A site | symbol | verified | note |
|---|---|---|---|---|
| `spike_measurement.hhmm` | `chart/report_parser.py:30` | `def hhmm` | **verified** | reformatter over a parsed table; separate semantics |
| `spike_measurement.hhmm` | ~~`docs/Tutorials/normalize_trades.py~~:83` | `def hhmm` | **verified** | returns `int h*100+m` — **different semantics**, not a drop-in |
| `spike_measurement.hhmm` | `tools/measure_event_extension.py:75` | `def hhmm` | **verified** | regex-extracts from a timestamp string |
| `spike_builder._hm` | `render_parts/report_parts/common.py:87` | `def _hm` | **verified** | body byte-identical to `shared/spike_builder.py:73`, plus a `None` guard |

**Census context:** the family is **5 copies across 3 sections** — the three above inside
section A, plus `09-10am_open/pipelines/outcomes.py:86` and
`1-230pm_open/pipelines/build_event_data.py:176` elsewhere. The shared owner,
`spike_builder._hm`, is a three-line formatter, so this is a low-value duplication family:
nothing breaks, but five bodies of the same three lines exist.

**No other local fork exists in section A.** Every other shared module is imported, never
copied — there is no `◐` row for section A in the census matrix.

## 9. Orphans and fit verdict

The census (section 6 and the orphan-rescue order in section 7) names three modules section A
could adopt. Each was measured against what A actually does:

| module | LOC | what A does instead, measured | verdict | reason |
|---|---:|---|---|---|
| `coverage.py` | 23 | re-derives session validity inline: `scan_07_09am.py:69` keeps a session only when `>=115` of the 120 window bars are present; `scan_07_00am_opening.py:60` gates on `len(b) < 5`; `tools/event_french_market_v4.py:391` has a local `_coverage_status` | **adopt** | `coverage_from_counts(observed, expected, status)` is the same signature and the same three-way status; three hand-rolled copies of one 23-line idea |
| `query_market_features_30m.py` | 112 | every query in the section hits `bars_1min` / `bars_15sec` | **no fit** | serves `market_features_30m` only (`session_date`, `window_start_utc`), a table this section never reads. A general bar-loading hub was considered and **REJECTED 2026-11-17** (measured) |
| `spike_measurement.py` | 223 | hand-rolled formatters only — the `hhmm` family in section 8 | **keep local** | what remains after the formatters are already-shared bodies; the surviving local functions have different semantics (see `normalize_trades.py` above) |

**Also worth recording:** `population.py` — the project's session roster — is imported by
**5 sections and not by section A**. A restates the 17-of-20 rule in prose (`README.md`,
`INVENTORY.md` §3) and in a bar count, rather than calling `usable_sessions`. That is the
single largest correctness risk in the list: the roster is a shared constant with one owner,
and A duplicates it as text.

## Do not claim

- **n=17, descriptive only.** Nothing in this document is a signal, a filter, or a rule.
- **"Importable" is not "published".** Two of the six modules have output measured and
  stored but never rendered (`zigzag.window_legs`, `spike_recurrence.session_spikes`).
  A tool being called is not evidence that its number reached a report.
- **"Shared" is not "correct for this section".** Usage counts say how many sections import
  a module, not whether the measurement survives a null.
- **Do not quote a start-of-hour rate without its anchor and its ladder rung.** The 07:00 and
  08:00 answers point in opposite directions.

---

## Related

| File | Holds |
|---|---|
| `Organising reports/_shared_tool_usadge.md` | the full census, all 20 modules × 7 sections (this file is its section-A slice) |
| `Organising reports/default template of questions.md` | the six questions, verbatim |
| ~~`docs/LIST_OF_TOOLS.md`~~ | every section-local module and its wiring |
| `docs/REPORT_INDEX.md` | every report, its producer and evidence |
| `docs/INVENTORY.md` | tracked vs deliberately untracked events |

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `docs/LIST_OF_TOOLS.md` | retired in `ff5d41a` (2026-11-27) |
| `docs/Tutorials/normalize_trades.py` | retired in `8306029` (2026-11-19) |
| `findings/start_of_hour.json` | never existed in any commit |
