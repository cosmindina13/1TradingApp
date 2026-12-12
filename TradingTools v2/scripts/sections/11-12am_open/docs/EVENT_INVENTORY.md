# 11–12am Event Inventory

**Status:** Section inventory — read this before asking "are we tracking that?"
**Scope:** every event identifier measured in the 11:00–12:00 section
**Time basis:** UTC · Instrument NQ · 1-minute bars

> **Live-session crib sheet.** If you are trading and want to know whether
> something is already measured, this is the one file. Find the identifier in
> the table, read its window and definition, then run the command in the last
> section. If it is not here, **it is not tracked** — and that is worth
> knowing, because an untracked thing must not be quoted as a finding.

---

## How to read this

| Column | Meaning |
|---|---|
| **Identifier** | The stable name. Use it in conversation; it is what the reports print. |
| **Owner** | The file that computes it. One owner per identifier. |
| **Window** | The clock range it is measured over, in UTC. |
| **Definition** | What must be true for it to fire. |
| **Measurements** | What it reports. |
| **Live?** | `yes` = runnable right now · `built, superseded` = still runs, not the authority |
| **Calibration** | `ladder` = thresholds published and swept · `none` = no ladder yet |

**A zero is a result.** No identifier here is loosened to make something fire.

---

## 1. The 11:00 opening event — the four phases

| Identifier | Owner | Window | Definition | Measurements | Live? | Calibration |
|---|---|---|---|---|---|---|
| `OPEN_1100_FOUR_PHASE` | `event_1100_opening/measure_four_directions.py` | 10:40–11:27 | The 11:00 event split into four phases, each measured as a share of the WHOLE event range | per-phase direction (`UP`/`DOWN`/`FLAT`), bounded magnitude 0–100%, sequence string | ✅ yes | none |
| `FLOW` | ↑ same | 10:40 → flow extreme | Dominant excursion from the 10:40 open | direction, % of event range | ✅ yes | none |
| `PRIMING` | ↑ same | flow extreme → 11:00 | Counter-move from the flow extreme into 11:00 | direction, % of range | ✅ yes | none |
| `SPIKE` | ↑ same | 11:00 → 11:07 hard cap | Initial impulse to its own extreme | direction, % of range, end reason | ✅ yes | none |
| `POST` | ↑ same | spike extreme → 11:27 | Everything after the spike | direction, % of range | ✅ yes | none |

Each phase starts where the previous one ended, so the four signed values sum
to the event's own displacement. **The user removed the 11:17–11:23
acceleration from the spec** — it is not visible at 1-minute resolution.

---

## 2. Event 7 — "major event but it happens often" (the consumption event)

This is the user's own event, and the **only** one with graded calibration.
Spec locked 2026-09-28. Do not retune a constant without changing the spec.

| Identifier | Owner | Window | Definition | Measurements | Live? | Calibration |
|---|---|---|---|---|---|---|
| `E7_MIDDLE_EVENT` | `event_1100_consumption/` + `shared/consumption.py` | 10:40–12:00 search | Largest directional run **≥20 min**, start **not** fixed | direction, start, peak, minutes, move points | ✅ yes | **ladder — graded** |
| `E7_WIPE` | ↑ same | peak → 12:45 | Adverse excursion from the peak as % of the event's own size, **capped at 100%** | wipe pts, wipe %, consumed-at time, post-consumption drift | ✅ yes | **ladder — graded** |
| `E7_GRADE` | ↑ same | — | `HELD` <50% · `PARTIAL` 50–99% · `FULL` ≥100% | grade, notable, successful | ✅ yes | **ladder — graded** |
| `E7_SECTION_WIPE` | ↑ same | pre-11 extreme → 12:45 | Did price return through the **pre-11:00** level? A *different* anchor from the event wipe | reached yes/no, level | ✅ yes | **ladder — graded** |
| `E7_SECONDARY` | ↑ same | after consumption | A fresh move in the **same** direction, ≥5 bars and ≥5pt. An opposite move is a reversal, **not** a retry | attempt count, per-attempt pts, open-at-window-end flag | ✅ yes | **ladder — graded** |
| `E7_GEOMETRY` | ↑ same | origin → 12:45 | Initial leg vs everything after the peak | leg pts, net after peak, post-peak range, secondary ÷ leg | ✅ yes | **ladder — graded** |

**The two anchors are never mixed** — the middle event is measured against its
own size; the section wipe is measured against the pre-11:00 level. A middle
event can be fully consumed while the section has not returned to its pre-11
level, and vice-versa.

**Result (n=20, all named days):** ≥50% given back on **13/16 (81%)**;
fully consumed **7/16 (44%)**. All 8 of the user's named days read `PARTIAL`
or `FULL`. The standout: **a retry is worth ~1.0x the initial leg, stable
across both the 5pt and 10pt thresholds** — threshold-independent, so it is a
property of the market rather than of the detector.

---

## 3. Structure breaks — BOS / CHOCH

| Identifier | Owner | Window | Definition | Measurements | Live? | Calibration |
|---|---|---|---|---|---|---|
| `SMC_BOS` | `event_1100_smc/` + ~~`shared/smc_structure.py`~~ | 10:40–12:30 | Price **closed** through the last swing **in the trend's direction** — the trend CONTINUED | bar index, time, direction, **broken level** | ✅ yes | none |
| `SMC_CHOCH` | ↑ same | ↑ same | Price **closed** through the last swing **against** the trend — the trend FLIPPED | bar index, time, direction, **broken level** | ✅ yes | none |
| `SMC_SWINGS` | ↑ same | ↑ same | Fractal swing highs and lows (`window=2`, `tie="first"`) | count | ✅ yes | none |

`break_mode="close"` is deliberate: **a wick through a level is not a
structural break.** A flat top is one pivot, not four.

Uses **no volume whatsoever** — verified, the word does not appear in pyvsmc
outside one type hint. It is pure price geometry, which is why it contributes
vocabulary rather than precision.

---

## 4. BOX / V / direction — the structure authority

**Built 2026-09-29. SMC decides structure.** The two filters that both worked
disagreed, and we cannot check every day to see which is right — so the
verdict filter that survived the noise became the authority, and the atom
census became the record.

| Identifier | Owner | Window | Definition | Measurements | Live? | Calibration |
|---|---|---|---|---|---|---|
| `STRUCT_LEG` | `event_1100_structures/` + `shared/smc_events.py` | 10:40–12:30 | Consecutive **alternating** pivots. Leg size is **extreme-to-extreme**, never close-to-close | start/end, direction, bars, points, % of window range | ✅ yes | none |
| `STRUCT_BOX` | ↑ same | ↑ same | A give-back **registered** at/above `box_pct` of the leg that initiated it. The user's definition: *a real drop happened* | event bars, initial leg pts, **lost pts, lost % of leg**, time of loss, verdict | ✅ yes | **ladder (33/50/67/80%)** |
| `STRUCT_V` | ↑ same | ↑ same | The next leg is the **opposite** direction and the give-back is below `box_pct` | as above | ✅ yes | **ladder** |
| `STRUCT_LADDER` | ↑ same | ↑ same | **A count**, never a named shape: progress leg → **small** counter-leg → progress leg. Consecutive pivot legs always alternate, so this is the only reachable form | max same-direction steps, is-ladder flag | ✅ yes | **ladder (0.40–0.75), highly sensitive** |
| `STRUCT_DIRECTION` | ↑ same | ↑ same | Net direction of the window | UP/DOWN leg **count** *and* UP/DOWN **points**, both reported because they can disagree | ✅ yes | none |
| `STRUCT_VERDICT` | ↑ same | ↑ same | The BOS/CHOCH label attached to a leg's end bar | `bos_bullish`/`bos_bearish`/`choch_bullish`/`choch_bearish` | ✅ yes | none |

**Magnitude's only job is BOX-vs-V.** A V and a ladder step are separated by
*structure* — the next leg's direction — which costs no threshold at all. A V
can retrace 99% and still be a V.

### Three rules from the 2026-09-29 ruling

1. **A structure is named only when it is a major event.** Micro-movements
   are reported as legs and never named — they do not repeat at the same
   place and time, so there is nothing to validate.
2. **The two numbers per event are length and value lost** versus the initial
   leg that initiated it, as a percentage of that leg.
3. **A ladder is a count of same-direction steps**, not a named shape.

### All-session result (n=20, all named days)

- **17/20** sessions produced at least one named structure.
- **195/327** named structures are registered give-backs at the 50% threshold.
- Direction splits **8 UP / 9 DOWN** — with n=20 that is a coin flip and is
  labelled as such: **no directional claim.**
- Net points per session are near-flat (most inside ±60pt): the window is a
  **churn window**, not a directional one. Event 7 reached the same conclusion
  from the other direction (flat net, 1.4× range, 0.8× retry).

---

## 5. The atom census — the record, not the authority

Kept because **it discards nothing** and every bar keeps its own label. **Not
the authority for shape names.**

| Identifier | Owner | Window | Definition | Measurements | Live? | Calibration |
|---|---|---|---|---|---|---|
| `ATOM_LABEL` | `event_1100_ladder/detect_atoms.py` | 10:40–12:30 | Every bar → one label from two independent axes: `CONVICTION = |close−open|/(high−low)`, `TRAVEL = (high−low)/day_median_range` | `LEG_UP`/`LEG_DOWN`/`CONFLICT`/`FLAT` per bar | ✅ yes | none |
| `ATOM_SEGMENT` | ↑ same | ↑ same | Consecutive same-label bars merged | label, start/end, bars, extent, zone, confirmed | ✅ yes | none |
| `ATOM_STRUCTURE` | ↑ same | ↑ same | Greedy left-to-right composition | `V_UP`/`V_DOWN`/`BOX_UP`/`BOX_DOWN`/`LADDER_UP`/`LADDER_DOWN`/`UNNAMED` | ⚠️ **superseded** | none |
| `PIVOT_LEG` | `event_1100_ladder/pivot_separation.py` | ↑ same | Minimum-index-separation pivots (`find_peaks(distance=depth)`), numpy reimplementation | pivots, legs, direction, pts, bars, sub-floor | ✅ yes | **ladder (depth 1–10)** |

`ATOM_STRUCTURE` is superseded because it named only **~6% of shapes**
(1.38 bars/segment — the grain is too fine). **`PIVOT_LEG` is the direct
ancestor of `STRUCT_LEG`** and is what tool 5 was built from.

`CONFLICT` is **~31% of all bars** — probably just what a 1-minute NQ bar
looks like, not a signal. Needs its own calibration.

---

## 6. Legacy T1–T6 — RETIRED, code deleted 2026-09-29

The T1–T6 code was removed. **Nothing current imports it**, and its three test
modules were already broken (they could not resolve `shared` and failed at
collection). It remains recoverable from git. Full history in `DETECTORS.md`.

| Identifier | Legacy definition | Status now |
|---|---|---|
| `T1` zigzag legs | directional moves between confirmed pivots | superseded by `STRUCT_LEG` |
| `T2` 11:00 volume spike gate | volume ratio at 11:00 vs baseline | **never implemented** in the current set |
| `T3` consumption | is the 11:00–11:30 move given back | superseded by `E7_*` |
| `T4` 12:00 volume event | volume ratio at 12:00 | **never implemented**. Do not quote a 12:00 volume number from this section — there is none. |
| `T5` slot displacement | per-5-min magnitude | **never implemented** |
| `T6` V / reverse-V | two-sided shape over the opening split | superseded by `STRUCT_V` |

---

## 7. Explicitly NOT tracked

If you are about to measure one of these, it is new work, not a gap in the
reporting.

| Not tracked | Why |
|---|---|
| **12:00 volume event** | Legacy T4 only; no current implementation |
| **L2 / book depth** | Data is present (1020/1020 rows) but **user-deferred** |
| **News / external cause** | Out of scope by user decision |
| **15-second resolution** | Rejected: fewer, longer legs; smooths without adding structure |
| **Census `CONFLICT` as a signal** | 31% of bars — almost certainly a 1-min bar artifact |
| **Recurrence claims of any kind** | n=20 and every day is a *named* day. Descriptive only. |
| **A 10-minute anchor grid** | **NULL.** 71%/73%/69% on-grid vs 70% by chance |

---

## 8. How to run each one

```bash
V="E:/1TradingApp/.venv/Scripts/python.exe"
S="E:/1TradingApp/TradingTools/miniend/scripts"
D="$S/11-12am_open"

# tests — 110 passing (19 of them for the structure engine)
"$V" -m pytest "$S/shared/tests" "$D/event_1100_ladder/tests" -q

# 1. the four-phase 11:00 event
cd "$D/event_1100_opening" && "$V" measure_four_directions.py

# 2. atom census + pivot legs
cd "$D/event_1100_ladder"
"$V" run_pilot.py 2026-08-18
"$V" compose_report.py 2026-08-18 2026-08-14
"$V" run_ab.py 2026-08-18 2026-08-14

# 3. structure breaks (BOS / CHOCH)
cd "$D/event_1100_smc" && "$V" run_smc.py 2026-08-18 2026-08-14

# 4. Event 7 — consumption, all sessions
cd "$D/event_1100_consumption" && "$V" run_consumption.py

# 5. BOX / V / direction — the structure authority
cd "$D/event_1100_structures" && "$V" run_structures.py
"$V" run_structures.py 2026-08-18 2026-08-14    # two named days only
```

Reports read **only** `reports/*.json`. They never re-query the market, so
presentation can change without changing measurement.

---

## 9. Data and coverage

| | |
|---|---|
| Store | `replaydata.duckdb` — **not** `historicaldata.duckdb` |
| Table | `bars_1min`, instrument `NQ` |
| Sessions with data | **20** (2026-07-30 … 2026-09-15); 2026-09-03/04 absent |
| Scan window | 10:40–12:30 |
| Named days | **all 20 are user-named** — falsification only, never calibration |

`historicaldata.duckdb` holds only 2 days for hour 11 and zero full-coverage
15s days, so it is **not used here**.

---

## 10. The rules that must not break

1. A zero is a result — never lower a threshold to force a fire.
2. Every rate carries numerator **and** denominator.
3. n < 30 means descriptive only. No recurrence claims.
4. Named days falsify; random days calibrate. Never the reverse.
5. Publish the threshold ladder, never one chosen value.
6. Structural artifacts are labelled as such.
7. ≥3 DISTINCT days to justify investigating a pattern.
8. Prices in POINTS, thresholds named with their unit.
9. Half-open windows `[lo, hi)`.
10. The census never discards.

---

## 8. PARITY VERDICT 2026-09-30 — the four-phase tool is KEPT, not superseded

Compared `event_1100_opening/measure_four_directions.py` against
`shared/start_of_hour.py` on the canonical 17 sessions
(parity harness deleted 2026-10-10 — re-verify against `shared/start_of_hour.py` before citing).

| Field | Result |
|---|---|
| `SPIKE.pts` vs core `move_pts` | **0/17 agree.** Median legacy 13.0 pt vs core 39.2 pt; core larger on **17/17** |
| Direction | 7/17 (41.2%) agree |
| Core events ending after 11:27 | **15/17** |

**They measure different events, so neither is wrong.** The four-phase tool
measures the *initial impulse* inside a fixed 10:40–11:27 range. The core
measures the *largest qualifying directional event at/after the anchor*, whose
end can fall beyond 11:27 — which the legacy's fixed window cannot represent
at all. Direction disagreement follows from the different anchors.

**⇒ `OPEN_1100_FOUR_PHASE` remains ACTIVE and section-specific.** It is the
only tool that reads FLOW → PRIMING → SPIKE → POST as a sequence on one
denominator. Do not force it into the shared core and do not quote the core's
`move_pts` as this section's spike size.

**Definitional splits, recorded so nobody "fixes" them:** FLOW+PRIMING (two
phases) vs core padding (one number); POST (share of event range) vs core
aftermath (consumption vs the event's own move).


---

## Related documents

| File | What it holds |
|---|---|
| `README.md` | The section index, status, and defects |
| `event_1100_ladder/HOW_IT_WORKS.md` | The technical explanation of the whole stack |
| `event_1100_structures.md` | The structure report — BOX/V/direction, all sessions |
| `event_1100_consumption.md` | The Event 7 report |
| `docs/KNOWN_ISSUES.md` | Symptom → root cause → fix → prevention |
| `.retired/20261109_193420_PLAN.md` | Decisions, corrections, withdrawn numbers — **retired 2026-11-09** |
| `.retired/20261109_193420_what_i_noticed.md` | The user's observations — **retired 2026-11-09**, AUTHORITATIVE for intent |

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `shared/smc_structure.py` | retired in `c77d549` (2026-11-19) |
