# 11–12am Detector Index

**Purpose:** point from a movement you can see on a chart to the tool that should
detect it, and to the file/line that produces it.

**Status: all six built and running on real data. All thresholds are
`status: unvalidated` — first estimates, not calibrated.** Pilot: 2026-08-18
plus the full 17-session probe. Optimisation is the next phase.

Times are UTC. Prices in POINTS. Every rate must be read with its denominator.

---

## LAYOUT CHANGED 2026-09-28

The T1-T6 code this file indexes now lives in `legacy_scaffold/`. The
section's canonical index is `README.md`; the technical explanation of the
current tools is `event_1100_ladder/HOW_IT_WORKS.md`.

**Read `README.md` first.** This file is kept for the T1-T6 thresholds and
names, not for navigation.

## SUPERSEDED IN PART (2026-09-28)

This index describes the T1-T6 scaffold. Three newer detectors now exist and
are documented in `event_1100_ladder/HOW_IT_WORKS.md`:

| New | Replaces / adds to |
|---|---|
| `detect_atoms.py` census | the raw V/BOX/LADDER grammar here (T6) |
| `pivot_separation.py` legs | leg detection (T1) - same shape grammar, real bodies |
| `shared/smc_structure.py` | nothing - adds BOS/CHOCH trend verdicts |

T2 (spike gate), T3 (consumption) and T4 (12:00 event) are NOT superseded -
they measure volume and retracement, which neither newer tool touches.

**Known open defect:** the census still runs at 1.38 bars/segment, so its
shapes are built from 1-min candle bodies rather than from legs. The shape
library is being rebuilt on pivot legs. Until then, treat every T1/T6 shape
name here as unverified.

## The six tools at a glance

| # | What it detects | File | Function |
|---|---|---|---|
| T1 | **Zigzag legs** — directional moves between confirmed pivots | `shared/zigzag.py` | `detect_zigzag()` |
| T2 | **11:00 volume spike gate** | `11-12am_open/detectors.py` | `detect_spike_gate()` |
| T3 | **Consumption** — is the 11:00–11:30 move given back | `11-12am_open/detectors.py` | `detect_consumption()` |
| T4 | **12:00 volume event** | `11-12am_open/detectors.py` | `detect_midday_event()` |
| T5 | **Per-slot displacement magnitude** | `11-12am_open/detectors.py` | `measure_slots()` |
| T6 | **V / reverse-V** over the opening split | `11-12am_open/detectors.py` | `detect_v_shape()` |

Run order matters: **T2 is a gate.** T3, T5 and T6 should be reported conditioned
on it, with both denominators shown, because a probe found the 11:00 spike
*suppresses* the hour's displacement (spike ≥1.5× → median +0.8pt; spike <1.5×
→ median +6.8pt).

---

## Scenario → tool lookup

Use this when you see something on a chart and want to know what should catch it.

| What you see | Tool | Key output to check |
|---|---|---|
| Repeated up-down-up-down movement all through the hour | **T1 legs** | `leg_count`, `duration_min`, `start_time`, `zone` |
| One long push, a pause, then a push the other way | **T1 legs** | `net_pts` per leg, `retrace_pts`, `pause` flag |
| Legs that keep stalling before reversing | **T1 legs** | `paused_legs` vs `leg_count` |
| Big volume print right at 11:00 | **T2 spike gate** | `ratio`, `grade` (NONE/MODERATE/STRONG) |
| 11:00 quiet, nothing happening at the open | **T2 spike gate** | `fired: false` — a real result, keep it |
| A move up (or down) by ~11:25 that "went nowhere" later | **T3 consumption** | `giveback_pct`, `grade` (HELD/MOSTLY_CONSUMED/CONSUMED) |
| A move that never got going — tiny net by 11:30 | **T3 consumption** | `status: BELOW_MOVE_FLOOR` — excluded on purpose, not a zero |
| A big volume spike at 12:00 | **T4 midday** | `ratio` (probe found 1.91×) |
| Want to know *when* in the hour the movement happened | **T5 slots** | `net_pts` / `abs_pts` per 5-min slot |
| Price slides steadily through 11:20–11:30 | **T5 slots** | 11:25 slot `abs_pts` — read as MAGNITUDE only |
| A V or inverted-V in the first ten minutes | **T6 V shape** | `label` (V / REV_V / FLAT / **MIXED**) |
| First ten minutes went nowhere | **T6 V shape** | `label: FLAT` or `MIXED` |
| Wants to know what the 10:40–11:00 run-up did | *(none)* | See "Known gaps" |

---

## What each tool measures, precisely

### T1 — Legs (`shared/zigzag.py::detect_zigzag`)

The primary object. A leg is one directional move between two confirmed pivots.

- **Size is measured pivot-extreme to pivot-extreme**, not close-to-close. An
  earlier probe measured closes and found a median leg size of **0.0pt** with
  ≥25% of legs at zero displacement. That was a measurement artefact — a leg that
  spikes and closes where it started has zero close displacement but a real
  excursion. `close_net_pts` is still reported separately if you need it.
- **Two wick guards**, both parameters:
  - `confirm_bars` — the extreme must be held this many bars before a reversal
    against it counts. This *delays* a pivot rather than deleting it.
  - `wick_max_frac` — the extreme bar must close within this fraction of its own
    range. A bar that spikes to 130 and closes at 101 is a wick.
- **Per-leg fields:** `start_time`, `end_time`, `duration_min`, `bars`,
  `direction`, `net_pts`, `net_ticks`, `close_net_pts`, `start_price`,
  `end_price`, `zone` (EARLY_LEG / LATE_LEG / OTHER), `retrace_pts`, `pause`.
- **`zone`** is exclusive and the buckets sum to the leg count.

**Important limitation — ladders and waves are NOT representable here.**
Pivot-confirmed legs always alternate direction; there is no input for which two
consecutive legs share a direction. So the market's "2-3 steps in one direction"
ladder is *not* a top-level label. It is sub-structure **inside** a leg. If you
see a clear ladder on the chart, T1 will report it as one leg with internal
pauses, not as three legs. Catching ladders properly needs a separate
non-pivot trend-step detector — not yet built.

**Calibration knob:** `reversal_pts`. Pilot ladder on 2026-08-18:

| reversal_pts | legs | pivots | up/down |
|---|---:|---:|---|
| 6 | 1 | 2 | 1/0 |
| 10 | 2 | 3 | 1/1 |
| 15 | 2 | 3 | 1/1 |

Three thresholds giving the same answer is a signal that this particular day is
coarse at 1-min resolution. Do not read it as a stable parameter choice.

### T2 — 11:00 spike gate (`detectors.py::detect_spike_gate`)

11:00 bar volume ÷ mean(10:55–11:00). Probe: median 1.57×, ≥1.3× on **13/17**
days, ≥1.5× on 10/17.

- `ratio`, `grade`, `fired`, `denominator` (baseline bars).
- **4/17 days do not spike.** That is a result. Do not lower the threshold to
  force a fire.

### T3 — Consumption (`detectors.py::detect_consumption`)

Was the 11:00–11:30 displacement given back by 12:00?

- **Instrument: adverse excursion from the 11:30 close.** *Not* net displacement
  of 11:30–12:00 — a continued trend plus a partial giveback nets to "same sign"
  and hides consumption. This was measured wrong once already (claimed 65%/141%,
  withdrawn) and the plan records the correction.
- **`min_move_pts = 10.0` is mandatory.** 7/17 days have a near-zero 11:00–11:30
  move; a 0.5pt move giving back 2pt scores 400%. Days under the floor return
  `status: BELOW_MOVE_FLOOR` and are excluded, never scored as zeros.
- **Corrected probe result at a 10pt floor: 8/10 days give back ≥half;
  5/10 fully consumed; median giveback 91%.** n=10, descriptive only.

### T4 — 12:00 event (`detectors.py::detect_midday_event`)

12:00–12:10 mean volume ÷ trailing 30-min mean. Probe found **1.91×** while the
whole preceding hour ran 0.94–0.95×. Widest margin in the section.

- **This window deliberately extends past 12:00.** The event is only
  identifiable with the bars after it. Not a scope error.
- **Nothing scheduled opens or closes at 12:00 UTC.** It is a market event. Do
  not name it after a session boundary.

### T5 — Slot displacement (`detectors.py::measure_slots`)

Per 5-min slot: `net_pts`, `abs_pts`, `range_pts`, `path_pts`, `direction`.

**Read as MAGNITUDE ONLY.** 11:25 has the largest median and mean absolute move,
but **11/17 up is 65% — a coin flip.** The positive median comes from a few
large up-days pulling it. "11:25 goes up" is not supportable.

### T6 — V shape (`detectors.py::detect_v_shape`)

11:00–11:05 vs 11:05–11:10 around the midpoint. `V`, `REV_V`, `FLAT`, `MIXED`.

- **MIXED must be reported as prominently as the clean labels.** At a 6pt band
  the probe gave 3 V / 10 REV_V / 4 FLAT / **10 MIXED** — only 13/17 classify
  cleanly. Hiding the mixed third would make this look far better than it is.

---

## Pilot result — 2026-08-18

The day you described from the chart. All six tools ran on real bars
(10:40–12:30, 110 bars).

| Tool | Result |
|---|---|
| T2 spike gate | **FIRED**, ratio **1.471**, MODERATE (8956 vs 6090 baseline) |
| T3 consumption | **BELOW_MOVE_FLOOR** — 11:00–11:30 net only −0.5pt |
| T4 midday | **FIRED**, ratio **1.82**, **STRONG** (7181 vs 3945) |
| T5 slots | 11:25 **+18.75**, 11:45 **+20.25** — the two largest moves of the hour |
| T6 V shape | **FLAT** (first half +4.50, second +5.25 — neither reached 6pt) |
| T1 legs | 2 legs at 10pt and 15pt, 1 leg at 6pt |

**What this confirms.** The 12:00 event fires strongly, the 11:00 spike fires
moderately, and the two biggest moves land at 11:25 and 11:45 — consistent with
your reading of zig-zag activity concentrating after 11:20.

**What it also shows, honestly.** Your description of Aug 18 was a *zig-zag
sequence through the hour*, but at 1-min resolution this day resolves to only
**2 legs** at 10pt and 15pt. The 5-min slot table shows far more structure
(+18.75, −15.50, +20.25, −10.00) than the leg detector does. **T1 at 1-min is
probably under-detecting on this day.** That is the single most important thing
to check in optimisation, and it argues for testing T1 on 15-second bars.

The consumption tool excluding this day is *correct behaviour*, not a failure:
the 11:00–11:30 move genuinely was too small to measure a ratio against.

---

## Known gaps — not built, do not expect these

| Gap | Why it matters | Status |
|---|---|---|
| **Ladder / wave detection** | Your "2-3 steps in one direction" is real market structure and T1 cannot represent it. Needs a separate non-pivot trend-step detector. | Not built — highest priority |
| **15-second leg resolution** | Aug-18 pilot suggests 1-min under-detects. T1 accepts any bar series; only the caller's window changed. | Not tested |
| **L2 / resistance levels** | `bid_depth_0_5`, `ask_depth_0_5`, `book_imbalance_0_5`, `weighted_mid` are **fully populated** in hour 11 (1020/1020 1-min rows, 4080/4080 15s rows). No ETL needed. | Deferred by you until basics are accurate |
| **Pause as a first-class field** | `retrace_pts` and `pause` exist and are computed, but the pause threshold is untested. | Built, uncalibrated |
| **The 10-minute grid** | Tested and **NULL** — 71%/73%/69% on-grid vs 70% by chance. Do not build. | Rejected |
| **11:20 "acceleration"** | Removed by you. The 5-min effect is real; the 6-min window was not visible at 1-min. | Rejected |
| **News / external cause** | You decided to ignore it. Not tracked, not investigated. | Out of scope |

---

## Data source — read this before trusting any run

**Use `replaydata.duckdb`, not `historicaldata.duckdb`.**

`historicaldata.duckdb` holds only 2 days (07-27, 07-28) for hour 11 and **zero**
full-coverage 15-second days. `replaydata.duckdb` holds the 17 days with full
1-min and 15-sec coverage. Two days you named as examples — **2026-09-03 and
2026-09-04** — have no data at all in the 10:00–13:00 window.

---

## How to run

```python
import sys, duckdb
sys.path.insert(0, "E:/1TradingApp/TradingTools/miniend/scripts")
sys.path.insert(0, "E:/1TradingApp/TradingTools/miniend/scripts/11-12am_open")
from detectors import *
from shared.zigzag import ZigzagConfig, detect_zigzag

con = duckdb.connect("E:/1TradingApp/TradingTools/data/replaydata.duckdb", read_only=True)
bars = con.execute("""SELECT bucket,open,high,low,close,volume FROM bars_1min
  WHERE instrument='NQ' AND CAST(bucket AS DATE)=DATE '2026-08-18'
  AND bucket >= TIMESTAMP '2026-08-18 10:40'
  AND bucket <  TIMESTAMP '2026-08-18 12:30' ORDER BY bucket""").fetchall()

detect_spike_gate(bars)      # T2
detect_consumption(bars)     # T3
detect_midday_event(bars)    # T4
measure_slots(bars)          # T5
detect_v_shape(bars)         # T6
detect_zigzag([b for b in bars if 660 <= b[0].hour*60+b[0].minute < 720],
              ZigzagConfig(reversal_pts=10, confirm_bars=2,
                           wick_max_frac=0.5, min_leg_pts=5, pause_pts=3.0,
                           buckets=(("EARLY_LEG",660,689),("LATE_LEG",690,719))))
```

Every config is a frozen dataclass with named fields — change a threshold in the
call, never in the algorithm. That is how the calibration pass will work without
editing any detector code.

---

## Optimisation order (next phase)

1. **Test T1 on 15-second bars.** The Aug-18 pilot suggests 1-min under-detects.
   Highest-value single check.
2. **Build the ladder detector.** T1's known structural blind spot.
3. **Calibrate the reversal threshold** across all 17 days, publishing the ladder
   rather than one number.
4. **Calibrate T3's `min_move_pts`** — 10pt is a guess that costs 7 of 17 days.
5. **Sweep T2's conditioning effect** on T3/T5/T6 with both denominators.
6. **Only then** consider the L2 layer.
