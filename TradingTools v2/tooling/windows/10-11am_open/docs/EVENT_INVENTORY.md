# 10–11am Event Inventory

**Status:** Section inventory — read this before asking "are we tracking that?"
**Scope:** every event identifier measured in the 10:00–11:00 section
**Time basis:** UTC · Instrument NQ · 1-minute bars (15-second overlay)

> **Live-session crib sheet.** Find the identifier, read its window and
> definition, then run the command. If it is not here, **it is not tracked** —
> and that is worth knowing, because an untracked thing must not be quoted
> as a finding.

---

## How to read this

| Column | Meaning |
|---|---|
| **Identifier** | The stable name. Use it in conversation. |
| **Owner** | The file that computes it. One owner per identifier. |
| **Window** | The clock range, UTC. |
| **Definition** | What must be true for it to fire. |
| **Measurements** | What it reports. |
| **Live?** | `yes` · `built, superseded` · `retired` |
| **Calibration** | `ladder` = swept · `none` = no ladder yet |

**A zero is a result.** No identifier is loosened to make something fire.

---

## 1. The 10:00 start-of-hour event — shared core

| Identifier | Owner | Window | Definition | Measurements | Live? | Calibration |
|---|---|---|---|---|---|---|
| `START_OF_HOUR` | `shared/start_of_hour.py` + `shared/anchors.py` | 09:45 → 10:35 | One row per anchor per session: pre-anchor padding, event, leg count, first-bar sign, countermove | event start/end, direction, move pts, minutes, leg count, first-bar sign, wipe %, grade, resume % | ✅ yes | ladder (±0/2/4 min) |
| `SOH_LADDER` | ↑ same | widened both sides | The event sometimes arrives 2–4 min late; all three rungs are published, never collapsed | per-rung complete count and first-bar direction | ✅ yes | ladder |
| `SOH_CONSUMPTION` | `shared/consumption.py` | event peak → 10:35 | Adverse excursion as % of the event's OWN move, capped at 100% | wipe pts, wipe %, consumed-at time, post-consumption drift, grade | ✅ yes | ladder — graded |

Measured across the canonical **17 usable sessions**: 10:00 first event bar
UP **7/17 (41.2%)**, consumption HELD 5 / PARTIAL 9 / FULL 3.

---

## 2. Section-specific movement shapes — 09:50–10:20

| Identifier | Owner | Window | Definition | Measurements | Live? | Calibration |
|---|---|---|---|---|---|---|
| `SHAPE_CORE` | `tools/shape_0950_1020.py` | 09:50 → 10:20 | Direction-neutral movement-shape read; labels come from price excursion, overlap, efficiency and bar expansion | shape label, excursion, overlap, efficiency, duration, direction as secondary | ✅ yes | none |
| `SHAPE_CONTEXT` | ↑ same | 09:45 → 10:25 | Context around the core window | same fields, wider span | ✅ yes | none |
| `SHAPE_ANCHORS` | ↑ same | 09:50, 09:55, … | Fixed sub-anchors inside the core for staged reading | per-anchor direction and magnitude | ✅ yes | none |
| `SHAPE_15SEC` | ↑ same | 09:50 → 10:20 at 15s | Duration- and range-aware overlay; explicitly a **refinement**, not an independent claim | overlay fields + refinement flag | ✅ yes | none |

**The 15-second pass is a refinement of the 1-minute definitions.** It is not
a second, independent measurement, and the two must never be averaged.

---

## 3. Event length and the first/second surge

| Identifier | Owner | Window | Definition | Measurements | Live? | Calibration |
|---|---|---|---|---|---|---|
| `EVENT_LENGTH` | `tools/event_length_measurer.py` | 09:00 → 10:00 | Event = sustained move ≥15 ticks from the 09:00 baseline over ≥3 consecutive bars | duration bars, start/end, net, ticks | ✅ yes | none |
| `SURGE_1` / `SURGE_2` | ↑ same | 09:00 → 10:00 | First surge, and second surge after settling near baseline | per-surge start/end, net, bars | ✅ yes | none |
| `RUN_COUNTER` | `tools/event_phase_classifier.py` | 08:45 → 10:00 | Legs bucketed by start time; `EARLY_LEG` / `LATE_LEG` | leg buckets per session, counts | ✅ yes | none |

---

## 4. Multi-leg directional detection

| Identifier | Owner | Window | Definition | Measurements | Live? | Calibration |
|---|---|---|---|---|---|---|
| `PHASE_WINDOW_EVENT` | `tools/event_phase_classifier.py` | scan 08:45 → 10:00 | A leg qualifies at **>20 ticks net over >3 same-direction bars**; ends after 3 consecutive opposite bars | class (`EVENT_1`/`EVENT_2`/`MIDDLE`/`OTHER`), direction, net, range, qualifies | ✅ yes | none |
| `PHASE_PRIORITY` | ↑ same | 09:00–09:24, 09:25–09:59, 09:10–09:40 | `MIDDLE` is suppressed when `EVENT_1` or `EVENT_2` fires | `_ignored_by_priority` flag | ✅ yes | none |

**This is NOT superseded by the shared core.** It is a *leg* detector, not an
*anchor* detector: it reports every qualifying run and buckets them, where
the core reports one event per anchor hour. Verified 2026-09-30.

---

## 5. Spike measurements — 10:00–11:00

| Identifier | Owner | Window | Definition | Measurements | Live? | Calibration |
|---|---|---|---|---|---|---|
| `BOTH` | `pipelines/spike_measurements.py` | 10:00 → 11:00 (pre-roll 09:00) | volume spike AND structure break within 5 min, with a significant leg after it | cluster range, n/17 days, events/day, up-first, consumption, grade, give-back timing, mean/max pts | ✅ yes | none |
| `VOL_ONLY` | ↑ same | 10:00 → 11:00 (pre-roll 09:00) | spike with no significant price move after it | same fields | ✅ yes | none |
| `PRICE_ONLY` | ↑ same | 10:00 → 11:00 (pre-roll 09:00) | structure break with no spike within 5 min and no significant leg | same fields | ✅ yes | none |
| `TRAILING_EPISODE` | ↑ same | 10:00 → 11:00, baselined from 09:00 | 1-min volume >= 1.3x the trailing 30-min mean, contiguous, peak inside [10:00,11:00) | episode start/end, duration, peak/mean volume, baseline | ✅ LIVE view — **NOT the cross-day detector** | none |
| `CONSUMPTION` | `shared/consumption.py` (called by the same pipeline) | leg peak → 11:00 | adverse excursion as % of the leg's own move, anchored on its origin extreme | consumed %, HELD/PARTIAL/FULL grade, give-back clock time, lag | ✅ yes | ladder — graded |

Cross-day detector = leave-one-out same clock minute on OTHER days, ratio 2.0; the trailing row
is the only LIVE view and the two counts are not comparable.

---

## 6. NOT TRACKED — say this out loud, do not fill the gap

| Not tracked | Why | What to say |
|---|---|---|
| **10:00–11:00 section reversal / close** | no equivalent of the 12–1pm reversal filter exists here | *"that is not tracked in 10–11am"* |
| **Shape taxonomy outside 09:50–10:20** | the scanner's window is fixed at module level | *"the shape scanner only reads 09:50–10:20"* |
| **Event LENGTH distribution** | durations are recorded per event, never aggregated into a distribution | *"lengths are per event, not summarised"* |
| **Resistance / level recurrence** | no cross-day level clustering for this window | *"no level-recurrence analysis for 10–11am"* |
| **News / causal trigger** | out of scope **by user decision** | *"we deliberately do not use news"* |
| **Day-type classification** | no FOMC/CPI/NFP tagging anywhere | *"we do not classify days by event"* |
| **Cross-session carryover** | 10:00 start level vs prior close not measured | *"not tracked"* |

---

## 7. Verified facts (do not re-derive, do not misquote)

**Population: 17 usable sessions.** 2026-07-31, 08-05 and 08-11 are
**excluded** — overnight rollover, no intraday session. Source:
`shared/population.py`.

### 7.1 Population was corrected 2026-09-30

`event_length_measurer.py`, `event_phase_classifier.py` and (in 09–10am)
several sibling tools each carried their own copy of the range
`2026-07-30 … 2026-08-22`. That range returns **17 dates but the wrong 17**:
it swapped the three real September sessions (09-01, 09-02, 09-15) for three
rollover days with zero bars, so the tools reported *"Done. 14 sessions"*.

All now read `shared/population.py`. Pinned by
`shared/tests/test_population.py`. **Any pre-2026-09-30 figure in this
section was computed on 14 sessions and is not directly comparable.**

### 7.2 Start-of-hour, 10:00 (canonical 17)

| Measure | Value |
|---|---|
| first event bar UP | 7/17 (41.2%) — chance |
| consumption | HELD 5 · PARTIAL 9 · FULL 3 |
| leg count | 1–8, median 2 |

Direction is chance at this anchor. The shared core's cross-section report
shows **no hour predicts another** (best adjacent agreement 62% vs a shuffled
null median of 65%).

---

## 8. What to say when the user points at the live chart

1. **Name the clock.** UTC, exactly as said. Never convert.
2. **Classify the question:** shape · leg · start-of-hour · length?
3. **Quote the row above with its denominator**, or say *"that is not
   tracked"* (§6). Both are complete answers.
4. **Falsification order:** direction first → grain → only then thresholds,
   and publish the **ladder**, never one value.
5. **n=17.** Descriptive only.

---

## Related

| File | Holds |
|---|---|
| `docs/FEATURE_MATRIX.md` | what to borrow, and from where |
| `docs/SHAPE_SCANNER_OVERVIEW.md` | the 09:50–10:20 shape definitions in full |
| `docs/STATUS.md` | one line per workstream |
| `docs/description.md` | provenance of the copied 09–10am modules |
| `../shared/` | the clock-free library every tool imports |
