# KNOWN ISSUES — miniend event sections

Living log of defects, false assumptions, and adaptation traps found while building
the event sections. Read this before adapting a detector to a new time window or
debugging a count that looks wrong.

Format per issue: **Symptom → Root cause → Fix → Prevention rule.**
An issue is closed only when a regression test covers it.

---

## 1. An OVERLAP bucket is either unreachable or double-counting (RESOLVED 2026-09-25 — bucket removed)

**Final decision.** `OVERLAP_ZONE` was removed as a bucket from both 09-10am and
11-12am. If it is ever needed again, expose it as a **boolean field on each leg**,
never as a bucket. The reasoning is in "Why an overlap bucket cannot work" below.

**Symptom.** `OVERLAP_ZONE` reported **0** legs in 11–12am across 17 sessions,
while raw timestamps showed 15 legs starting inside the overlap window.

**Root cause.** `bucket_by_start()` treated every bucket as mutually exclusive
and stopped at the first match:

```python
for name, lo, hi in buckets:
    if lo <= m <= hi:
        counts[name] += 1
        break          # <-- overlap never reached
```

With `EARLY 660-689`, `LATE 690-719`, `OVERLAP 665-695`, the overlap is fully
contained in the two earlier zones, so it could never fire.

**Fix.** `bucket_by_start(legs, buckets, overlap=())` now takes exclusive zones
and overlapping windows separately. A leg can count in both `EARLY_LEG` and
`OVERLAP_ZONE`, which is the intent.

**Prevention.** Mutually exclusive buckets must **sum to the leg count**. Assert
it directly:

```python
assert sum(counts.values()) <= len(legs)
```

That check is now a permanent test (`test_bucket_totals_never_exceed_the_leg_count`).
A suspiciously round zero is a bug, not a finding — but a bucket that *cannot*
fire by construction is a design problem, so check reachability before trusting
either.

### Why an overlap bucket cannot work

The exclusive zones are **contiguous** (11-12am: 660-689 and 690-719; 09-10am:
540-564 and 565-599). A third zone spanning the boundary intersects both, so it
can only behave one of two ways:

1. **Counted unconditionally** — a leg in the overlap is also in EARLY/LATE, so
   it is counted twice. Verified: 11-12am buckets summed to **55 against 40
   actual legs**.
2. **Used as a fallback** — it only fires for a leg inside the overlap and
   outside *both* exclusive zones. With contiguous zones that set is **empty**,
   so it always reads 0.

Both were rejected. The user correctly identified that "additional
classifications" overstates the leg count. `bucket_by_start()` retains an
optional `overlap` argument for a future non-contiguous case, but neither
section passes it today.

**Correct approach if revisited:** add `_crosses_mid_hour: true` to the leg
record and count it in a separate, clearly-labelled column that is *not* summed
with the buckets.

---

## 2. Threshold named `_TICKS` is actually points (FIXED 2026-09-25)

**Symptom.** Porting the run counter produced different results from the
original until the units were matched.

**Root cause.** `event_directional_run_counter.py` had:

```python
TICK_THRESHOLD = 15      # named ticks
TICK_SETTLE = 10
diff = bars[i][3] - baseline   # <- close - baseline, in POINTS
if diff >= TICK_THRESHOLD:    # 15 POINTS, not 15 ticks
```

DB prices are points; 1 pt = 4 ticks. The effective gate was **15 points = 60
ticks**, four times stricter than the name implied.

**Fix.** `shared/structure.py` `RunConfig` states units in the field names and
`11-12am_open` passes `tick_threshold=60.0`, `settle_ticks=40.0`.

**Prevention.** After porting any detector, reproduce ONE known-good session
from the original and compare outputs **element by element** before trusting
it. Write the unit in the constant name (`_TICKS`, `_PTS`). When a parity check
fails, suspect units first.

---

## 3. BOX band could exceed its own limit (FIXED 2026-09-25)

**Symptom.** Legacy `event_box_pattern_scanner.py` produced a box of **15.8
points** with `BOX_BAND_PT = 15.0`.

**Root cause.** The band was mutated before the break test, then "rolled back"
with a no-op assignment that did not restore the previous bounds:

```python
bbox_max = max(bbox_max, hi); bbox_min = min(bbox_min, lo)
if (bbox_max - bbox_min) > BOX_BAND_PT:
    bbox_max, bbox_min = max(bbox_max, hi), min(bbox_min, lo)  # no-op
    break
```

**Fix.** `shared/structure.py::detect_boxes` computes candidate bounds first,
breaks **before** committing them, and reports `band_broken_at_utc`.

**Prevention.** Assert the invariant directly in a test:
`box_height_pt <= box_band_pt` for every detected box.

---

## 4. A recovery bar can still be absorbed into the shelf (documented, not a bug)

**Symptom.** A BOX/FLAG fixture with only 2 authored shelf bars still produced a
box with `body_bars = 4`.

**Root cause.** Not a defect. A bar belongs to the shelf while its **complete
high–low range** stays inside the band. A strong-looking recovery bar whose wick
still fits is legitimately part of the shelf. The box ends at the first TRUE
band break.

**Prevention.** Do not assert on the number of bars you authored. Assert on
`box_height_pt <= band` and that `band_broken_at_utc` is set. A test named
"shelf too short is rejected" will fail for the right reason if the recovery is
weak enough — make the recovery decisively break the band.

---

## 5. Baseline is the FIRST CLOSE, so early bars read FLAT (documented)

**Symptom.** A rising 5-bar ramp produced a run starting at bar 2, not bar 0.

**Root cause.** The run baseline is `bars[0][4]` (the first bar's **close**), so
bar 0 is exactly 0 ticks away and reads FLAT. Only later bars clear the gate.

**Prevention.** When writing run fixtures, state the baseline explicitly and
expect the first bar to be FLAT. The qualifying run starts at the first bar whose
distance from the first close clears the threshold.

---

## 6. Stale module in a persistent session (tooling)

**Symptom.** `bucket_by_start() takes 2 positional arguments but 3 were given`
after editing the function signature.

**Root cause.** The session kernel caches imported modules. The on-disk file was
correct; the in-memory copy was stale.

**Prevention.** `importlib.reload(module)` after editing a module, or run the
check in a fresh `terminal` invocation. Never debug a phantom API mismatch
against a file you have not re-read.

---

## 7. Two run direction fields measure different anchors (FIXED 2026-09-25)

**Symptom.** The detail report showed a *median run displacement of -1.5 ticks*
while runs were labelled UP/DOWN, which reads like a contradiction.

**Root cause.** Not a bug. `direction` is measured close-vs-baseline (that is how
a run qualifies), while the net was measured from the run's **own first open** to
its last close. A run that qualified as DOWN, having started far below the
baseline, can finish slightly above its own first open. Verified across all 32
runs: 0 sign mismatches against `direction`.

**Fix.** `net_ticks` was renamed `run_displacement_ticks` and a second field
`displacement_from_baseline_ticks` was added, so the two anchors are explicit.

**Prevention.** Never let one field named `net_*` silently mix anchors. If two
measurements disagree, name them for what they measure and state the anchor.

## 8. Synthetic fixtures that satisfy a phase but break the next (test design)

**Symptom.** Repeated BOX/FLAG fixture failures while the production algorithm
was correct.

**Root cause.** Fixtures were authored phase by phase: a deep enough drop, then a
shelf that started *below* the drop's own low, or a band that widened as price
climbed. The three phases must be **contiguous and mutually consistent**.

**Prevention.** Build fixtures so that:
- the drop ends at the shelf's level;
- drop + shelf together stay inside the band;
- recovery decisively breaks the band upward;
- assert on invariants, not on counts you invented.

---

## 9. Manifest grouped every module under the drive letter (FIXED 2026-09-25)

**Symptom.** `../../docs/MANIFEST.json` listed `"section": "E:\\"` for all 42 modules.

**Root cause.** `build_manifest.py` used `p.parts[0]` on an **absolute** path.
On Windows that is the drive, not the folder.

**Fix.** `section_of(rel)` now works on the path relative to the scripts root.

**Second-order bug.** The new `11-12am_open` section was not added to
`SECTION_ROOTS`, so its six modules were misfiled as
`11-12am_open/build_evidence.py` instead of section `11-12am_open`.

**Prevention.** `tests/test_manifest.py` now asserts no section contains a colon,
that known sections are present, and that `module_count` matches the listing.
**Add a new section folder to `SECTION_ROOTS` when you create it.**

---

## 10. A shared repo test pinned a stale schema (FIXED 2026-09-25)

**Symptom.** `tests/test_manifest.py` failed with
`assert 'miniend.manifest/1.1' == 'miniend.manifest/1.0'`.

**Root cause.** The test asserted schema 1.0 while the generator had legitimately
moved to 1.1 when the section bug was fixed. The test had never checked the
actual defect.

**Prevention.** A test that only pins a version string will fail the moment you
improve the thing it guards. Assert the **behaviour** that matters instead. The
rewritten test checks grouping, the no-drive-letter invariant, count consistency,
and exclusions. Run `scripts/tests` after any `tools/` change — it is a separate
suite from the per-section ones and is easy to forget.

---

## 11. Single-linkage clustering collapsed an hour into one "window" (FIXED 2026-09-25)

**Symptom.** 11-12am recurrence returned a single window `11:01-12:00` present in
**17/17 sessions (100%)** - which is meaningless, and would have looked authoritative.

**Root cause.** Spikes were clustered with single linkage: each minute joined a
cluster if it was within tolerance of the *previous* minute. So 11:01 + 11:09 +
11:17 + 11:25 chained into one cluster spanning the whole hour.

**Fix.** Complete linkage: a minute joins only if it is within tolerance of the
cluster's FIRST member, which bounds a cluster's full spread to the tolerance.
`window_width_minutes` is now emitted and the runner fails if any window is
wider than the configured tolerance.

**Prevention.** Assert a cluster's spread, not just its membership. And always
report the window's own width - a "recurring window" that spans 59 minutes is a
category error. Tolerance sweep for reference: 1 min -> 9 windows,
5 min -> 9, 10 min -> 5, 15 min -> 4.

## 12. Inclusive end bound made every session "incomplete" (FIXED 2026-09-25)

**Symptom.** Recurrence first reported `sessions=0` for BOTH windows, with a
valid-looking report and exit code 0. No error at all.

**Root cause.** `bucket >= start AND bucket <= end` includes the `12:00:00` bar,
so a one-minute hour returned **61** rows. The builder required exactly 60, so
every session was marked incomplete and every spike list was empty.

**Fix.** Half-open `bucket < end`, which is the project-wide rule anyway.

**Prevention.** Derive the expected bar count from the window and resolution
instead of hardcoding 60, and make the coverage test report
observed-vs-expected so a mismatch is visible. A report that is empty *and*
passes its own check is a bug in the checker, not a finding.

## 13. A shared validator walked an aggregate as if it were a session record (FIXED 2026-09-25)

**Symptom.** 09-10am `run_section.py` failed with
`spike_recurrence/0910.json: bad coverage status None`.

**Root cause.** The checker auto-discovers every folder under
`event_data/normalized/` and asserts each record has a `coverage` block. The new
recurrence file is a cross-day aggregate with a different schema.

**Fix.** `AGGREGATE_DIRS = {"spike_recurrence"}` is excluded from per-session
validation, and the recurrence file is validated on its own terms: every window
must satisfy `session_count >= min_sessions` and
`window_width_minutes <= tolerance_minutes`.

**Prevention.** When adding a new artifact kind, decide up front whether it is a
per-session record or an aggregate, and keep the validators separate. Auto-
discovery is convenient until it validates the wrong schema.

---

## 14. The event origin swallowed the quiet stretch before it (FIXED 2026-09-28)

**Symptom.** Event 7 read `HELD` on days the user described as fully consumed:
Aug-14 at 34.6%, Aug-18 at 40.4%. Both were anchored at 10:40–10:51 when the
real moves began at 11:13 and 11:25.

**Root cause.** `find_wide_event` measured *first close → furthest extreme*.
Any quiet tape before the move was counted into the event's duration AND its
denominator, so the percentage was divided by a number that included the
pre-move drift.

**Fix.** The origin is now `_origin_before()`: the **last** local extreme
before the peak (lowest low for an UP event, highest high for a DOWN event),
bounded by `max_lookback` bars. Taking the *last* extreme, not the first, is
what stops a flat shelf from extending the event backwards.

**Result.** ≥50% consumed went **11/17 (65%) → 13/16 (81%)**. `HELD` fell
6 → 3. All 8 of the user's named days now read `PARTIAL` or `FULL`. The
pre-fix report is archived at
`../../11-12am_open/reports/archive/event_1100_consumption_PRE_ANCHOR_FIX.md` (an 11–12am artifact;
this section has no `reports/archive/`).

**Prevention.** A percentage whose denominator is a *window* rather than a
*structure* is always suspect. When a measure feels too small, check the
anchor before the market — that single check would have caught this.

---

## 15. Post-consumption drift was measured from the peak (FIXED 2026-09-28)

**Symptom.** `post_consumption_drift_pts` was always `0.0`, on every session.

**Root cause.** Drift was computed as `high − peak`. After the event is
consumed, price is by definition on the *far side* of the peak, so that value
can never be positive. The field was structurally dead.

**Fix.** Drift is anchored to the **close at the moment of consumption**, not
to the peak. The 100% cap still applies to the wipe, and drift still cannot
reduce it.

**Prevention.** If a field is exactly `0.0` on every single record, suspect
the definition before the market. A dead field is a bug, not a finding.

---

## 16. A retry still running at the window edge was silently dropped (FIXED 2026-09-28)

**Symptom.** Secondary attempts read 0 in a fixture where the market clearly
pushed back up after consumption.

**Root cause.** A retry run was only recorded on the branch that fires when
the run *ended*. A run still open at the last bar of the resolution window
never closed, so it was never appended.

**Fix.** An open run at the window edge now counts and is flagged
`open_at_window_end: true`, so a truncated attempt is never mistaken for a
completed one.

**Why it matters.** The user asked about "trying very hard again at 12:20 and
12:40" — which is *precisely* an attempt that has not finished. Dropping open
runs would have biased the answer against the thing being asked about.

**Prevention.** Boundary cases deserve a test that names the boundary.


---

## 17. A field that is exactly 0.0 on every record is a dead field (2026-09-28)

**Symptom.** `post_consumption_drift_pts` read 0.0 on every session, forever.

**Root cause.** Drift was computed as `high − peak`. After an event is
consumed, price is by definition on the far side of the peak, so that
expression can never be positive. The field was structurally incapable of
holding a value.

**Prevention, added to the house rules.** If a numeric field is identically
zero or identically constant across a whole run, **suspect the definition
before the market.** A dead field is a bug; a constant one is usually a sign
the anchor is degenerate. This is the same family as issue #14 (a window used
as a denominator) — both were found only by asking "can this expression ever
be non-zero?"

---

## 18. Over-fixing a working rule (2026-09-28)

**Symptom.** Attempting a "departure-based" origin rule to fix a late-start
observation broke 12 tests and returned **no event at all** on clean fixtures.

**Root cause.** The peak is by definition the *last* bar of the search, so a
rule that looks for price "departing from the level going forward" can never
find a departure. The premise was wrong, not the code.

**Fix.** Reverted to the last-extreme rule, which had already passed 52 tests
and had already fixed the two real defects.

**Prevention.** Before changing a rule that currently passes its tests,
write the failing fixture FIRST. If the new rule cannot be demonstrated
failing on a case you actually observed, do not change the rule — record the
observation as an open question instead. Two defects were already fixed here;
a third "fix" that was never verified would have cost the lot.

---

# ADAPTING THESE DETECTORS TO ANOTHER WINDOW

The algorithms are window-agnostic. A new section needs **parameters only**.

## What you do NOT copy

Never copy a section folder. `default scripts/` existed for exactly this reason
and was deleted: duplicate copies drift, and nobody can tell which one a report
came from. Algorithms live in `shared/structure.py`.

## What a new section contains

```text
NN-MMam_open/
├── section_config.py     # window, buckets, thresholds
├── build_evidence.py     # runs shared detectors -> normalized JSON
├── compose_reports.py    # JSON -> Markdown (never scans the market)
├── run_section.py        # build -> reports -> drift check
├── README.md             # how to run, modules, calibration, limits
└── tests/
```

## Adaptation steps

1. **Check data first.** Confirm the hour is actually present:
   ```sql
   SELECT CAST(bucket AS DATE), COUNT(*) FROM bars_1min
   WHERE instrument='NQ' AND EXTRACT(hour FROM bucket)=11
   GROUP BY 1;
   ```
   A section with no bars cannot be built. Never assume coverage.

2. **Choose the measured window and the scan window.** Measured = the hour you
   report on. Scan = measured ± context, so a leg starting just before the hour
   is not truncated and a recovery at the boundary is not cut. Typically
   `scan_start = measured_start - 10 min`, `scan_end = measured_end + 5 min`.

3. **Set `EXPECTED_BARS`** to the measured window's bar count (60 for one hour of
   1-min bars). Coverage is measured on the **measured** window only.

4. **Set the exclusive buckets** for the hour, splitting it at a meaningful
   boundary. **Set any intersecting window as an overlap** (see issue 1).

5. **Import thresholds as first estimates and label them as such.** In
   `09-10am_open` they were calibrated on 09–10am data. Carrying them to another
   window is a starting point, not a finding. Record `status: unvalidated` beside
   every threshold in the output so nobody mistakes them for calibrated values.

6. **Run all available sessions, including the ones with no data.** A missing
   session is a data gap, not a no-fire session. Keep it visible with
   `coverage.status = MISSING` and exclude it from denominators.

7. **Verify with a parity port.** Before trusting a new section, run the *original*
   detector on a session it was calibrated on and confirm the shared
   implementation reproduces it. Element-by-element, not just counts.

8. **Report counts AND denominators.** A detector that fires on 0 sessions is a
   result worth reporting. "This pattern does not appear in this window" is a
   finding; it is not a failure and must never be tuned away just to make the
   number look better.

9. **Do not promote at n<30.** Under 30 valid sessions, everything is
   descriptive. A 70% rate on 17 sessions is not a recurrence claim.
10. **Register the new section in `../../tools/build_manifest.py::SECTION_ROOTS`**
    and update `../../docs/INVENTORY.md` + `../../docs/FEATURE_MATRIX.md`, then regenerate
    `../../docs/MANIFEST.json`.
11. **Run all four test suites**, not just the new section's:
    `../../tests`, `../../09-10am_open/tests`, `../../11-12am_open/event_1100_ladder/tests`,
    `../../10-11am_open/context/tests`.

## A zero is a legitimate result

If a generic pattern does not occur in a window, the correct outcome is to report
the zero with its denominator and move on. Volume-spike detection generally
surfaces the sessions that actually matter, and individual events can then be
documented by hand against the chart. Do not lower thresholds to force a pattern
to fire.

## Quick config reference

| Parameter | Meaning |
|---|---|
| `LegConfig.start_ticks` | net ticks a leg must travel to qualify |
| `LegConfig.start_min_bars` | bars the move must span |
| `LegConfig.end_opp_bars` | opposite bars that terminate the leg |
| `LegConfig.min_report_pts` | noise floor; smaller legs are dropped |
| `RunConfig.tick_threshold` | ticks from baseline to leave FLAT |
| `RunConfig.settle_ticks` | ticks from baseline counted as back home |
| `RunConfig.min_surge` | bars needed for a run |
| `BoxConfig.drop_ticks` | drop that starts a candidate |
| `BoxConfig.box_band_pt` | max total height including wicks |
| `BoxConfig.chop_min_bars` | minimum shelf length |
| `BoxConfig.recover_ticks` / `recover_window` | recovery that confirms a box |

All box bands are in **POINTS**; leg/run thresholds are in **TICKS**.
