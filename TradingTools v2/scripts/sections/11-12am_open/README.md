# 11–12am section — tool index

**READ THIS FIRST.** One file to navigate the whole section. Do not read the
scripts to find out what exists.

**All times UTC. Instrument NQ. Data: `replaydata.duckdb`, `bars_1min`.**

> `historicaldata.duckdb` is **not** used here — it holds only 2 days for hour
> 11 and zero full-coverage 15s days.

---

## Status: 5 of 5 tools built. The structure library is DONE.

| # | Tool | Status | Answers | Code | Report |
|---|---|---|---|---|---|
| 1 | **event_1100_opening** | ✅ done | What shape is the 11:00 event? | `event_1100_opening/` | `event_1100_opening.md` |
| 2 | **event_1100_ladder** | ⚠️ built, superseded | What is the market *doing*? | `event_1100_ladder/` | `event_1100_ladder.md` |
| 3 | **event_1100_smc** | ✅ done | Did the trend keep going, or turn? | `event_1100_smc/` | `event_1100_smc.md` |
| 4 | **event_1100_consumption** | ✅ done | Is the move given back? Does it try again? | `event_1100_consumption/` | `event_1100_consumption.md` |
| 5 | **event_1100_structures** | ✅ done | **BOX / V / direction — SMC decides** | `event_1100_structures/` | `event_1100_structures.md` |

**⚠️ NOTHING HERE IS CALIBRATED.** Every threshold is a first estimate.
Every day measured so far is a *named* example day, which can falsify a
detector but never calibrate one (`.retired/20261109_193420_PLAN.md` §4). n < 30 means descriptive
only.

### The structural decision (2026-09-29)

Two filters worked and disagreed, and we cannot check every day to see which
is right. So **SMC is the authority on structure**; the atom census is the
record, not the authority. The census's `V`/`BOX`/`LADDER` grammar named
~6% of shapes (1.38 bars/segment — grain too fine) and is **superseded** by
tool 5, which builds the same vocabulary from pivot legs.

Three rules came out of that decision:

1. **A structure is named only when it is a major event.** Micro-movements
   are reported as legs and never named — they do not repeat at the same
   place and time, so there is nothing to validate.
2. **The two numbers per event are length and value lost** versus the
   initial leg that initiated it, as a percentage of that leg.
3. **A ladder is a count of same-direction steps**, not a named shape. Two
   V's that alternate direction are a zigzag, not a staircase.

---

## How to run

All commands use the project venv, never bare `python`.

```bash
V="E:/1TradingApp/.venv/Scripts/python.exe"
S="E:/1TradingApp/TradingTools v2/scripts"

# tests
"$V" -m pytest "$S/shared/tests" -q                          # 38
"$V" -m pytest "$S/11-12am_open/event_1100_ladder/tests" -q  # 39

# tool 1 — the four-phase 11:00 event
cd "$S/11-12am_open/event_1100_opening" && "$V" measure_four_directions.py

# tool 2 — atom census + pivots
cd "$S/11-12am_open/event_1100_ladder"
"$V" run_pilot.py 2026-08-18
"$V" compose_report.py 2026-08-18 2026-08-14
"$V" run_ab.py 2026-08-18 2026-08-14

# tool 3 — SMC structure breaks
cd "$S/11-12am_open/event_1100_smc" && "$V" run_smc.py 2026-08-18 2026-08-14

# tool 4 — consumption (all sessions)
cd "$S/11-12am_open/event_1100_consumption" && "$V" run_consumption.py

# tool 5 — SMC-defined structures (BOX / V / direction), all sessions
cd "$S/11-12am_open/event_1100_structures" && "$V" run_structures.py
"$V" run_structures.py 2026-08-18 2026-08-14        # two named days only
```

Reports read **only** `reports/*.json`. They never re-query the market, so
presentation can change without changing measurement.

---

## Layout

```text
11-12am_open/
├── .retired/                  ← retired planning docs (nothing deleted)
│   ├── 20261109_193420_what_i_noticed.md  ← the user's observations, AUTHORITATIVE
│   └── 20261109_193420_PLAN.md            ← decisions, corrections, withdrawn numbers
├── README.md                  ← this file
├── HOW_IT_WORKS.md            → in event_1100_ladder/, the technical explanation
├── docs/KNOWN_ISSUES.md       ← symptom → root cause → fix → prevention
├── DETECTORS.md               ← legacy T1-T6 index, superseded
│
├── docs/
│   ├── EVENT_INVENTORY.md     ← LIVE-SESSION crib sheet: every event tracked
│   └── 11-12AM_FEATURE_MATRIX.md  ← what's shared vs local, every threshold
│
├── event_1100_opening/        tool 1 code (+ archive/)
├── event_1100_ladder/         tool 2 code (+ tests/, HOW_IT_WORKS.md)
├── event_1100_smc/            tool 3 code
├── event_1100_consumption/    tool 4 code
├── event_1100_structures/     tool 5 code — the STRUCTURE AUTHORITY
├── legacy_scaffold/           ← superseded T1-T6 code, kept for provenance
│
├── event_1100_*.md            ← one report per tool
├── event_1100_ladder_BASELINE.md   retired — see docs/RETIRED_REPORTS.md
├── event_1100_ladder_vs_pivots.md  ← census vs pivot A/B
└── reports/                   ← JSON storage; reports rebuild from it
```

> **Trading live right now?** Read `docs/EVENT_INVENTORY.md` first. It lists
> every event identifier in this section with its window, definition, and run
> command, plus an explicit **"NOT tracked"** table so you never quote a
> number that was never measured.

Per-tool convention: `event_<name>/` for code, `event_<name>.md` at the root
for the report, `reports/event_<name>.json` for storage.

---

## Reusable primitives — import, never copy

In `scripts/shared/`. Clock-free and instrument-agnostic.

| Module | Provides | Used by |
|---|---|---|
| `smc_events.py` | **pivot legs, BOX / V, retrace, direction, ladder count** | **tool 5 — the structure authority** |
| `consumption.py` | Event 7: wide-event detection, wipe %, 100% cap, section wipe | tool 4 |
| `smc_structure.py` | thin `pyvsmc` boundary — swings, BOS/CHOCH | tool 3, tool 5 |
| `zigzag.py` | pivot-confirmed legs with wick suppression | legacy |
| `trend.py` | hourly direction/strength, persistence | candidate |
| `volume.py`, `coverage.py`, `measurements.py`, `query_market_features_30m.py`, `spike_recurrence.py` | volume baselines, coverage accounting, window slicing, derived-table reads | as needed |

`smc_events.py` is **clock-free and instrument-agnostic** — the windows come
from the caller — so a later section reuses it unchanged. That is why it lives
in `shared/` and not in `event_1100_structures/`.

`pivot_separation.py` lives in `event_1100_ladder/` because it is still being
calibrated. **Promote it to `shared/` once its depth is calibrated** — the
structure library will need it in every section.

---

## Chart verification — the only calibration available

| Event | Verdict |
|---|---|
| 2026-08-18 11:19 BOS bear | ✅ confirmed |
| 2026-08-18 11:28 CHOCH bull | ✅ confirmed (user: 11:26) |

Event 7 named-day check: **8 of the user's 8 named days** read PARTIAL or
FULL after the anchor fix. Before the fix, Aug-14 and Aug-18 read HELD.

---

## Known defects

### 1. ~~Atom census is too fine — 1.38 bars/segment~~ — SUPERSEDED 2026-09-29

It re-labels nearly every candle, and its `V`/`BOX`/`LADDER` grammar named
only ~6% of shapes. **Tool 5 (`event_1100_structures`) now builds the same
vocabulary from pivot legs with SMC as the authority**, and that is the
answer this defect was waiting for. The census is kept as the record that
discards nothing; it is no longer the authority for shape names.

### 2. ~~Event 7 anchor~~ — FIXED 2026-09-28

The event origin is now the **last local extreme before the peak**, not the
first bar of the search window. A quiet stretch is no longer absorbed into the
event's size.

Effect: **≥50% consumed went 11/17 (65%) → 13/16 (81%)**; `HELD` fell 6 → 3;
Aug-14 and Aug-18 moved from `HELD` to `PARTIAL`. **All 8 of the user's named
days now classify as `PARTIAL` or `FULL`.**

The pre-fix report is preserved at
`reports/archive/event_1100_consumption_PRE_ANCHOR_FIX.md` so the correction
is auditable.

### 3. Event 7 has no size floor

Duration is the only gate. A 10pt 20-minute drift qualifies. Real sessions
happened to have no such case (0 events under 15pt), so this is untested
rather than observed. **Tool 5 is immune** — its yardstick is the event's own
initial leg, so there is no absolute size gate to misfire.

### 4. `CONFLICT` is ~31% of all bars

Probably just what a 1-minute NQ bar looks like, not a signal. Needs its own
calibration. Census-only; tool 5 does not use the census labels.

### 5. ~~Ladder detector returned 0 forever~~ — FIXED 2026-09-29

**Symptom:** `max_same_direction_steps` was 0 on every session, and
`test_ladder_counts_a_real_staircase` failed with `1 == 3`.

**Root cause — structural, not a threshold.** Consecutive pivot legs *always*
alternate direction; that is what a pivot is. "Two consecutive legs in the
same direction" is unreachable by construction. This is precisely why
"ladder / wave as a top-level label on pivot legs" sat in the REJECTED table.

**Fix:** a staircase step is a progress-direction leg whose *intervening
counter-leg is small* (up, small down, up). A `pending` flag preserves the
pause so the next progress leg counts as another step. The first fix
attempt detected the pause and then discarded it, so a real staircase still
counted as 1 — the test caught it.

**Prevention:** `test_legs_alternate_by_construction` asserts the trap
cannot be reintroduced, and
`test_ladder_detector_rejects_a_naive_consecutive_run` asserts a
same-direction run with no counter-leg is not rewarded.

### 6. ~~Retrace counted the leg's own defining bar~~ — FIXED 2026-09-29

**Symptom:** `retraced_pct_of_leg` read 100% for legs that had barely moved
— a 20pt leg ending at 120 whose end bar opened at 100 measured 100% instead
of the real 75%. BOX would have fired on everything.

**Root cause:** the retrace loop started *at* `leg["end_idx"]`, but that bar
**is** the extreme that defined the leg, so its own low/high was counted as
give-back.

**Fix:** start at `end_idx + 1`.

**Effect:** the fix is not cosmetic. Aug-18's `11:23–11:26` leg now reads a
true **82.0%** lost instead of 70.5%, and the session's median value lost
moved to **104%** — which is correct, because price genuinely overshot the
initial leg before reversing. `test_retrace_ignores_the_leg_end_bar_itself`
guards it.

---

## Rejected — do not rebuild

| Rejected | Why |
|---|---|
| 10-minute anchor grid | **NULL.** 71%/73%/69% on-grid vs 70% by chance. |
| 11:17–11:23 acceleration | Removed by the user. Not visible at 1-min. |
| Ladder / wave as top-level labels on pivot legs | Pivot legs always alternate direction. **Partially revived 2026-09-29**: ladder survives only as a derived *step count* with a small-counter-leg rule, never as a named shape. |
| Ladder as a *named* structure on pivot legs | Same trap. A staircase is inferred from progress legs, not declared. |
| 15-second bars as the base | Fewer, longer legs. Smooths, doesn't add structure. |
| News / external cause | Out of scope by user decision. |
| L2 / book depth | Data is present (1020/1020 rows), user-deferred. |
| pyvsmc as a replacement | 64% pivot overlap with ours; kept for the BOS/CHOCH *concept* only — **and now as the structure authority's engine.** |
| The census `V`/`BOX`/`LADDER` grammar as the shape authority | Named ~6% of shapes. Superseded by tool 5. |
| An absolute size threshold for naming structures | Would fire on a violent day and stay silent on a quiet one. The yardstick is the event's own initial leg. |
| Naming micro-movements | The user: they never repeat at the same place and time, so there is nothing to validate. Legs are counted; shapes are not invented. |

---

## Calibration status

Event 7 (tool 4) is the only tool with **graded** sensitivity ladders
(`event_1100_ladder/HOW_IT_WORKS.md` §4b). All three free parameters are
swept and the results are graded **robust / probable / uncalibrated** in the
report itself.

The standout: **a retry is worth ~1.0x the initial leg, stable across both
5pt and 10pt thresholds.** Threshold-independent, so it is a property of the
market rather than of the detector.

**Tool 5 publishes ladders but is NOT calibrated.** Its two free parameters
are swept and shown in `event_1100_structures.md`:

| parameter | ladder | behaviour across it |
|---|---|---|
| `box_pct` | 33 / 50 / 67 / 80 % | 276 → 195 → 135 → 104 boxes of 327 named structures. **Monotonic, and every session keeps ≥1 box at every setting** — the BOX signal is threshold-robust, which is the first robustness result in this section outside Event 7. |
| `counter_leg_frac` | 0.40 / 0.50 / 0.60 / 0.75 | 0 → 2 → 5 → 12 of 17 sessions reach a 3-step ladder. **Highly threshold-sensitive**, so ladder counts must never be quoted without their threshold. |

**Tools 1, 2 and 3 are NOT calibrated.** No ladders published yet.

### What the all-session run shows (n=20, all named days)

- **17/20** sessions produced at least one named structure.
- **195/327** named structures are registered give-backs at the 50% threshold.
- Median session is near-flat on net points: most days land inside ±60pt of
  zero. **The 11:00–12:00 window is a churn window, not a directional one** —
  which is the same conclusion Event 7 reached from the other direction
  (flat net, 1.4× range, 0.8× retry).
- Direction splits **8 UP / 9 DOWN**. With n=20 that is a coin flip and is
  labelled as such: **no directional claim.**

This is the *expected* result for a basic-structure layer and is **not** a
weakness. Cross-session association is not the goal at this grain; the goal
is that the tool runs end to end on every session, never crashes, never
discards a leg, and produces the two required numbers per event. It does.

---

## Rules that must not break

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

## migrate stage

The `migrate` stage runs `<section>/pipelines/migrate_*_findings.py` (`11-12am_open/pipelines/migrate_1112_findings.py`) and writes `section_findings` rows (`event_1100_ladder`) for 21 dates. `--check` asserts 21 distinct `session_date`.
