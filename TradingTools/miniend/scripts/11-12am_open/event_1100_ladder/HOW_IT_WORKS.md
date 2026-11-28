# How the 11–12am measurement stack works

**Read this before the scripts.** One file, no code reading required.

Everything below is **PROVISIONAL**. Thresholds are first estimates, never
calibrated. The two days measured so far (2026-08-18, 2026-08-14) are *named
example days* — per `PLAN.md` §4 they can only **falsify** a detector, never
calibrate one. n is far below 30, so nothing here is a recurrence claim.

---

## The problem being solved

The market at 11:00–12:00 is hard to describe because every label is a
trade-off:

- label every bar → 1.38 bars per segment, i.e. noise;
- label only big moves → you throw away the quiet structure you need;
- use a fixed point threshold → meaningless on a violent vs a quiet day.

Three detectors were built to attack this from different angles. **They are
deliberately kept separate and must be verified separately.**

---

## The three detectors

| # | Tool | Question it answers | Unit it produces |
|---|---|---|---|
| 1 | **Atom census** | What is the market *doing* here? | segment, structure |
| 2 | **Pivot legs** | Where are the *turns*, and how big? | leg |
| 3 | **SMC breaks** | *Did the trend keep going or turn?* | BOS / CHOCH event |

They overlap in what they look at and differ in what they say. See
"Why three tools" below.

---

## 1. Atom census — `detect_atoms.py`

### The two axes

Every 1-minute bar gets one of four labels, decided by **two independent
measurements**, never one combined number:

```text
CONVICTION = |close − open| / (high − low)     how much travel was kept?
TRAVEL     = (high − low) / day_median_range  how big was it FOR THIS DAY?
```

| Label | Meaning |
|---|---|
| `LEG_UP` / `LEG_DOWN` | travelled and kept it — directional |
| `CONFLICT` | travelled a lot, gave most of it back — a fight, no winner |
| `FLAT` | barely travelled **relative to this day** |

### Why the day-relative yardstick

A violent day (Aug-18, median bar range 9.00pt) and a quiet day (Aug-14,
5.62pt) cannot share an absolute threshold. `day_scale()` takes the
**median** bar range of that day's own scan window — median, not mean, so one
30pt candle cannot drag the yardstick and flatten the whole session.

The relative rule is what makes `FLAT` reachable at all. Before it, `FLAT`
had a 2.0pt absolute floor and fired **0 times in 110 bars** on Aug-18 — a
label that cannot fire is a design bug, not a finding (`KNOWN_ISSUES` #1).

### Confirmation, not averaging

A directional segment counts as a **leg** only once held ≥ `min_run_bars`
(2). This is deliberately **not** averaging: averaging a 5-minute block over
1-minute bars invents prices that were never traded and leaves half the shape
library undefined. Every bar keeps its own label and is still counted —
confirmation only gates whether a segment may *open a named structure*.

### The shape grammar

Composed left-to-right, greedily. `BOX` and `V` are tested **before** `LADDER`
because a 3-bar directional run satisfies both "a leg" and "a sustained run",
and a two-sided shape is the more informative description.

| Pattern | Meaning |
|---|---|
| `V_UP` / `V_DOWN` | leg, then immediately the opposite leg |
| `BOX_UP` / `BOX_DOWN` | leg, a passive pause, then the opposite leg |
| `LADDER_UP` / `LADDER_DOWN` | 3+ same-direction bars, no opposing leg |
| `UNNAMED` | reported, never deleted |

Suffix = the direction the shape **starts** with, not where it ends.

### The rule that never breaks

**The census never discards.** Every bar belongs to exactly one segment; the
segments partition the window. `verify()` asserts it. A quiet hour returns
segments, not an empty list. Anything below threshold is still counted and
published — a zero is a result.

---

## 2. Pivot legs — `pivot_separation.py`

### Where the idea came from

[`liraeng/ta-zigzag-indicator`](https://github.com/liraeng/ta-zigzag-indicator)
(MIT), a 170-line wrapper around
`scipy.signal.find_peaks(series, distance=depth)`. **One rule was taken:**

> a pivot is only a pivot if it is at least `depth` bars from the previously
> accepted pivot.

The rest was rejected: its deviation filter is a percent of the whole window
range (opposite of a day-relative yardstick); it **deletes** pivots below
that threshold (this census never discards); and its ROI helper references an
undefined `paper_fees` global, so it raises `NameError` on any real input —
it has never run end to end.

**Reimplemented in numpy because scipy is not installed**, with two deliberate
deviations:

| | SciPy | Ours | Why |
|---|---|---|---|
| Series edges | never returns first/last | **returns them** | our window has hard edges at 10:40 and 12:30; that turn is real |
| Flat plateau | every tied index | **one midpoint pivot** | a box top is one pivot, not four |

`depth` is **minimum index separation** (Option 1), *not* "hold the extreme
for N bars" — an earlier draft conflated the two and could never commit a
pivot at `depth > 1`.

### Leg size

Measured **anchor-extreme to anchor-extreme**, never close-to-close.
`PLAN.md` §7c: close-to-close legs came out with a median size of **0.0pt**
and ≥25% of legs at zero displacement, because a bar that spikes and closes
where it started has zero close displacement but a real excursion.

---

## 3. SMC breaks — ~~`shared/smc_structure.py`~~ + `event_1100_smc/run_smc.py`

Engine: **pyvsmc 0.3.7** (MIT), wrapped in `shared/` because every section
will want the same two calls. If pyvsmc is ever replaced, that one file is the
only thing that changes.

### What it says

| Term | Meaning |
|---|---|
| **BOS** | Break Of Structure — price closed through the last swing **in the trend's direction**. The trend **continued**. |
| **CHOCH** | CHange of CHaracter — price broke **against** the trend. The trend **flipped**. |
| `break_mode="close"` | a level must be **closed** through, not wicked. A wick is not a structural break. |

**It uses no volume whatsoever** — verified: the word does not appear in the
package outside one type hint. It is pure price geometry. That is why it is
not more accurate than the pivot detector; it contributes *vocabulary*, not
precision.

### What it adds that nothing else has

A **verdict plus a price level**:

```text
11:19  BOS bear  29717.00
```

Pivots say a turn happened at 11:19. SMC says the trend broke *downward
through 29717.00*. That level is a number you can check against a chart in
seconds — the pivot report has no equivalent anchor.

### What it does not do

No clock, no date, no day-relative notion of "big", no size, no duration, no
shape names, no data access. It never sees 11:00. All windowing, tagging,
storage and reporting are ours.

---

## 4. Consumption — `shared/consumption.py` + `event_1100_consumption/`

The user's event §7, "major event but it happens often". The only tool in the
section that measures something **neither** the pivots nor SMC can: whether
a move is given back.

### Windows (locked 2026-09-28)

```text
scan        10:30-13:00    full view
search      10:40-12:00    where a wide event may live, start NOT fixed
pre_origin  10:30-11:00    the lowest/highest before 11:00
resolution  12:00-12:45    1pm EXCLUDED - other events pollute it
min event   20 minutes
```

### The measurement

1. Find the **largest directional run ≥20 min** anywhere in the search
   window. No clock assumption — 11:07, 11:22 and 11:30 all qualify.
2. Take its **anchor extreme** as the denominator.
3. Measure **adverse excursion from the peak**, out to 12:45.
4. Cap the wipe at **100%**.
5. Track **post-consumption drift** separately — it can never reduce the wipe.

### Grades

| | |
|---|---|
| `HELD` | under 50% |
| `PARTIAL` | 50–99% — "a noticeable drop" |
| `FULL` | 100% or more — the event succeeded |

### The two yes/no validations come FIRST

- **`wide_event`** — was there a ≥20 min sustained move? 17/20 sessions.
- **`full_section_wipe`** — did price return through the pre-11 extreme?
  4/17. This is a **separate measurement** on a **different anchor**
  (pre-11 level, not the event's own size).

### Current result (n=20, all named days)

| Outcome | Days |
|---|---:|
| `FULL` — 100% consumed | 7/16 |
| `PARTIAL` — 50–99% | 6/16 |
| `HELD` — under 50% | 3/16 |
| `NO_WIDE_EVENT` | 1/20 |

At least 50% given back on **13/16 (81%)**. Fully consumed **7/16 (44%)**.

**8 of the user's 8 named days** classify as `PARTIAL` or `FULL`.

### Event geometry — the initial leg vs. everything after it

Split at the peak, so the two halves are never mixed. Two anchors, never
conflated: **points** for size, **percent of the event's own size** for
comparison.

| Measure | Median |
|---|---:|
| initial leg | **59.0 pt** |
| net movement after the peak | **+3.0 pt** (6.6% of the leg) |
| post-peak RANGE | **73.2 pt** |
| post-peak range ÷ initial leg | **1.4×** |
| total secondary movement | **44.8 pt** |
| **secondary ÷ initial leg** | **0.8×** |

### Does it happen once, or twice? — YES, TWICE

A **secondary attempt** is a fresh move in the SAME direction, starting after
consumption, lasting ≥5 bars and travelling ≥5pt. An opposite move is a
reversal, not a retry. A retry still running when the window closes is
counted and flagged `open_at_window_end`.

**10 of 13 days (77%) that reached 50% consumption showed a secondary
attempt.** Single consumption is not the rule.

### The three numbers that matter together

| | |
|---|---:|
| net after the peak | +3.0 pt — the market *ends where it started* |
| post-peak range | 73.2 pt — but it *travels* 1.4× the initial leg |
| secondary total | 44.8 pt (0.8×) — and *tries again in the same direction* |

**The market does not drift after 12:00 — it round-trips, hard, and retries.**
The flat net is the result; the churn is the process. A single "what happened
after 12:00" number hides all of it, which is why the range and the attempt
count are published separately from the net.

### ✅ Anchor fix, 2026-09-28

The event origin is the **last local extreme before the peak**, not the first
bar of the search window. Previously a quiet pre-11 stretch was absorbed into
the event's duration and size, inflating the denominator and depressing every
percentage.

Evidence it was wrong: Aug-14 read `HELD` at 34.6% and Aug-18 at 40.4%, both
described by the user as fully consumed, both anchored at 10:40–10:51 when
the real moves began at 11:13 and 11:25.

Effect: **65% → 81%** at the 50% threshold. The pre-fix report is kept at
`reports/archive/event_1100_consumption_PRE_ANCHOR_FIX.md`.

### Second defect — no size floor

Duration is the only gate; a 10pt 20-minute drift would qualify. No real
session produced one (0 events under 15pt), so this is untested, not observed.

---

## Why three tools instead of one

Measured overlap on 2026-08-18 at equivalent settings:

| | count |
|---|---:|
| Our pivots | 42 |
| pyvsmc swings | 32 |
| **Agree** | **27** (64%) |
| Ours only | 15 |
| pyvsmc only | 5 |

**They find nearly the same turning points.** pyvsmc finds fewer because its
fractal `window=2` is stricter than our `depth=2` separation — a tighter
filter, not a different philosophy.

So the honest summary:

- pivots give **location, size and duration**;
- the census gives **what the market was doing**, and names shapes;
- SMC gives **a verdict and a level**, and nothing else.

Keeping them separate is deliberate. Merging before each is trusted would
hide which detector made which error, and agreement between two detectors
reading the same 1-minute noise proves nothing.

---

## The open problem, stated honestly

**The census is still too fine.** 1.38 bars/segment means it is re-labelling
nearly every candle. `min_run_bars=2` raised confirmed segments from 4/80 to
16/80, but named structures only moved 3/77 → 4/77: the composed shapes are
blocked by the *closing* leg's confirmation, not the first.

The likely fix is **not another threshold**. It is to build V/BOX/LADDER from
*pivot legs* instead of from 1-minute candle bodies — legs have real bodies,
candles do not. A possible second benefit: a leg that breaks structure is a
real leg, and one that does not is not. That would separate structure from
twitch without touching a threshold.

**Untested. Not implemented. Recorded here so it is not lost.**

---

## How to run everything

All commands use the project venv, never bare `python`.

```bash
V="E:/1TradingApp/.venv/Scripts/python.exe"
S="E:/1TradingApp/TradingTools/miniend/scripts"
D="$S/11-12am_open/event_1100_ladder"

# tests (39 census+pivot, 10 smc)
"$V" -m pytest "$D/tests" -q
"$V" -m pytest "E:/1TradingApp/TradingTools/miniend/scripts/shared/tests" -q

# 1. atom census
"$V" "$D/run_pilot.py" 2026-08-18
"$V" "$D/compose_report.py" 2026-08-18 2026-08-14

# 2. pivots, A/B against the census
"$V" "$D/run_ab.py" 2026-08-18 2026-08-14

# 3. SMC structure breaks
"$V" "$S/11-12am_open/event_1100_smc/run_smc.py" 2026-08-18 2026-08-14

# 4. consumption (Event 7, all sessions)
"$V" "$S/11-12am_open/event_1100_consumption/run_consumption.py"
```

### Outputs

```text
event_1100_ladder.md               census report
event_1100_ladder_BASELINE.md      retired — see docs/RETIRED_REPORTS.md
event_1100_ladder_vs_pivots.md     census vs pivot A/B
event_1100_smc.md                  structure breaks
reports/*.json                     the storage; reports are rebuilt from it
```

`compose_report.py` and `run_smc.py` read **only** the JSON. They never
re-query the market, so report presentation can change without changing
measurement.

---

## Chart verification — the only calibration available

Recorded so far:

| Event | Verdict |
|---|---|
| 2026-08-18 11:19 BOS bear | ✅ **confirmed by user** |
| 2026-08-18 11:28 CHOCH bull | ✅ **confirmed** (user: 11:26) |

This is the first external validation any detector in this section has had.
It is n=2 on named days. It is a start, not a result.

---

## Rules that must not be broken

1. **A zero is a result.** Never lower a threshold to force a fire.
2. **Every rate carries its numerator and denominator.**
3. **n < 30 means descriptive only.** No recurrence claims.
4. **Named days falsify; random days calibrate.** Never the reverse.
5. **Publish the threshold ladder, never one chosen value.**
6. **Structural artifacts are labelled as such** — a peak present every day
   because the window has data is not an event frequency.
7. **Isolation is weak evidence.** To justify investigation, the same clock
   window must recur across **≥3 distinct days**.
8. **No news/external-cause detectors.** The user dropped that scope.
9. **Prices in POINTS, thresholds named with their unit.** (`KNOWN_ISSUES` #2 —
   a constant named `_TICKS` that held points cost a 4× error.)
10. **Half-open windows** `[lo, hi)`. (`KNOWN_ISSUES` #12 — an inclusive end
    bound silently produced `sessions=0` with exit code 0.)

---

## Still open

| Item | Status |
|---|---|
| Census grain (1.38 bars/segment) | **unresolved** — the real bug, and what the structure library fixes |
| Event 7 anchor | ✅ **fixed** 2026-09-28 (see above) |
| Event 7 size floor | **open** — no floor yet; 0 real events under 15pt, so untested not observed |
| Secondary-attempt thresholds | **uncalibrated** — 5pt / 5 bars are first estimates |
| `CONFLICT` ≈ 31% of bars | probably just what a 1-min bar looks like |
| Thresholds | uncalibrated, all three tools |
| Sample | 2 of 17 available days |
| L2 / book depth | data present (1020/1020 rows), user-deferred |
| `README.md` vs `DETECTORS.md` | **contradiction still unresolved** |
| pyvsmc dependency | keep for now; the *concept* is worth porting to our pivots, the package may not be |

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `shared/smc_structure.py` | retired in `c77d549` (2026-11-19) |
