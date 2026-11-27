# Spike measurements — impact on the 09-10am report

**STATUS: CLOSED 2026-11-07 — historical impact note.** Its conclusions were implemented (5a removed, 5c retired, 5b relocated to the spike-measurements report). Kept because `renderers/render_spike_measurements.py` and the frozen report cite it.

**Verdict up front.** The new artifact is not a duplicate of anything in `reports/09-10am.md`.
It is a *third* definition of "spike" for the same hour, and it is the only one of the three
whose baseline is not contaminated by the session's own recent activity.

- **5a and 5b must be adjusted** (a wrong clock label, and a word that means something
  different there than it does here).
- **5c contradicts the new artifact on the headline number and on scope**: it publishes 65
  "spikes" over a window that actually starts at 08:00, and a 17/17 occurrence rate for
  09:00–09:06 that the new artifact reads as 12/17 on a stricter gate.
- **Chapters 2 and 3 do not conflict** — they measure different objects — but two of their
  numbers are now more readable beside the new artifact than without it.
- **The new artifact has two defects of its own** (§1 title, last-minute rows) that should be
  fixed before anything is integrated.

No chapter should be removed. One of 5b/5c must stop calling its counters "spikes".

---

## The definitional fault line

Three detectors, one hour, three answers:

| | new artifact | 5b episodes | 5c recurrence |
|---|---|---|---|
| window | 09:00–10:00 | 09:00–10:00 | **fetch starts 08:00**; table claims 09:00–10:00 |
| baseline | **same clock minute on OTHER days** (leave-one-out, needs ≥2 days, floor 0.20) | preceding 30 min *within the session* (trailing) | preceding 30 min *within the session* (trailing) |
| threshold | **2.0x** | 1.3x | 1.3x |
| collapse | one event per minute | contiguous above-threshold bars ⇒ one episode | one representative peak per 5-min group |
| recurrence gate | clusters peaks, TOL 5, complete linkage, ≥2 distinct days | none (per-session listing) | clusters peaks, TOL 10, ≥3 distinct sessions |
| what it counts | **51 spikes** | **27 episodes** (24 of them single-minute) | **65 spikes**, 9 windows, 62 inside, 3 dropped |
| sessions | 17 | 14 | 17 |

Neither baseline is "wrong". They answer different questions, and they cannot share a table.

**Why a trailing baseline manufactures round-hour false positives.** For the 09:00–09:10 bars
the "preceding 30 minutes" are 08:30–09:00 — the pre-open lull. The denominator is deflated
precisely where the numerator is the opening burst, so a fixed 1.3x clears almost by
construction. The same mechanism suppresses the middle of the hour: once a few heavy bars are
inside the trailing window they dominate it, so the *next* real expansion has to beat the
day's own earlier burst rather than a stable cross-day level. A trailing detector is
therefore loudest at the open and quietest in the middle, which is the opposite of what a
recurrence study wants.

**Why the new artifact's baseline has neither bias.** The 09:00 bar is compared with the mean
of the other sixteen sessions' 09:00 bars. The lull is not in the denominator, the day's own
afternoon cannot inflate it, and the comparison is stable across the hour.

**Why 5a reads 1.0 and always will.** 5a is *not* trailing — despite reading like it. It
scores each session's 30-minute volume against the mean of the same 30-minute window over
the same 17 sessions, **including the session itself** (`baseline_count: 17`,
`baseline_mean 7494.02` for the 09:00 window and `4957.16` for 09:30). The mean of
`v_i / mean(v)` over the same 17 observations is 1.0 by arithmetic. `1.0` is not a finding
about NQ volume; it is the shape of a leave-in mean.

---

## Section-by-section

### 5a. 30-minute regime ratio — **CONTRADICTS** (label and implied meaning)

**Numbers.** Published: `09:00:00`–`10:00:00` mean baseline ratio `1.0`, high-volume
candidate sessions `4`; `09:30:00`–`10:00:00` mean `1.0`, candidates `6`.
Underlying evidence: the first row's `window_end_utc` is `09:30:00`, `baseline_count 17`,
`baseline_mean 7494.0235`; the second row is `09:30:00`–`10:00:00`, `baseline_mean
4957.1569`. New artifact: **51 spike-minutes**, strongest tile `09:00–09:06` at **12/17**,
median consumed **100.0%**, give-back `~09:23 (+14m)`.

**Why.** Two separate problems. (1) The first row's clock label is wrong: it reads
`09:00:00`–`10:00:00` for a 09:00–09:30 window. The second row is correct, so exactly one of
the two labels is defective. (2) A 30-minute average cannot see a one-minute spike at all: 51
spike-minutes can sit inside a block whose mean ratio is 1.0, and the candidates `4` and `6`
count 30-minute *blocks* above 1.3x, not spikes. A reader who takes "mean ratio 1.0" as "the
hour is unremarkable" is being misled by an arithmetic identity.

**Recommendation — ADJUST** `reports/09-10am.md` §5a: fix the first row label to
`09:00:00`–`09:30:00`, state that the baseline is a leave-in cross-day mean so 1.0 is
expected, and add one line pointing to the spike artifact for minute-level resolution. Do not
remove — the 30-minute context is the only volume view that is not detector-shaped.

### 5b. Exact 1-minute spike episodes — **CONTRADICTS** (count), **COMPLEMENTS** (duration)

**Numbers.** Published: **27 episodes across 14 sessions**; 24 of the 27 are single-minute,
the exceptions being 09-01 (7 min), 09-02 (3 min) and 09-15 (3 min). New artifact for the same
hour: **51 spikes across 17 sessions**.

**Why.** Four mechanisms move 27 and 51 apart in opposite directions, and the compression
wins:

1. Threshold 1.3x vs 2.0x would, alone, make 5b the *larger* count.
2. Contiguous collapsing does the opposite: a sustained expansion is one episode in 5b and
   several spike-minutes in the new artifact.
3. The self-inflating trailing baseline hides mid-hour expansions.
4. **5b structurally cannot test the 09:00 bar.** The episode loop starts at `i = 0` with
   `prior = volumes[0:0]` — an empty window — and skips it (`if not baseline`). The single
   most repeatable volume minute in the section is therefore invisible to this detector,
   while the new artifact reports it on 12 of 17 days.

**Recommendation — ADJUST** §5b: relabel it "trailing-baseline 1-minute episodes (not spike
counts)", state that the 09:00 bar is untestable by construction, and keep the table — episode
*durations* (7 min, 3 min) are evidence nothing else in the section produces. If one spike
count must be published, it should be the new artifact's, not this one's.

### 5c. Recurring volume windows — **CONTRADICTS** (scope and rate)

**Numbers.** Published: **65 spikes**, **9 windows**, 62 inside windows, 3 dropped; top window
`09:00-09:06`, **17/17 sessions (100.0%)**, mean peak **3.63x**. New artifact, same clock
neighbourhood: **12/17** at `09:00–09:06` at 2.0x, median consumed 100.0%.

**Why.** Three distinct problems, in order of severity.

- **Scope.** `volume_context.fetch()` starts at `time(8, 0)`, so the 65 spikes span
  08:00–10:00 while the chapter's window says 09:00–10:00. **Four of the nine published
  windows start before 09:00** — `08:13-08:23`, `08:25-08:33`, `08:36-08:46`, `08:47-08:52`.
  A chapter inside a 09–10am report is publishing pre-09:00 events. The often-quoted split
  "43 of the 65 are at or after 09:00" is **unverified from disk**: the stored record keeps
  only summary counters and `recurring_windows`, no per-spike list. It is consistent with the
  mechanism but it is not provable from the artifact, and should not be quoted as if it were.
- **The 17/17.** Unlike 5b, 5c *can* test the 09:00 bar, because its 30-minute baseline
  reaches back into 08:30 — the lull. The deflated denominator makes 09:00 clear 1.3x on
  nearly every session; the ±10-minute clustering then labels the neighbourhood `09:00-09:06`
  and counts all 17 dates. 17/17 is a statement about the pre-open lull meeting the opening
  burst, not about a structural event at 09:03.
- **Comparability.** The new artifact uses TOL 5 and ≥2 days; 5c uses TOL 10 and ≥3 sessions.
  5c is *wider* in time and *narrower* in sample, so its windows are broader objects than the
  new artifact's tiles and its rates are not a second opinion on them.

One further trap: the new artifact's cluster `end` is **exclusive** (`_hm(g[-1] + 1)`) while
5c's `window_end_utc` is the inclusive last spike minute. `09:00–09:06` therefore denotes
different intervals in the two files even when both print six.

**Recommendation — ADJUST** §5c: either restrict `fetch()` to 08:30–10:00 and drop
pre-09:00 windows from the table, or relabel the chapter's window honestly as 08:00–10:00;
publish the 17/17 with the lull caveat attached; and stop calling the counters "spikes" while
a differently-defined spike count is published in the same section. Keep the recurrence-window
*view* — it is the only cross-day table in the report — but let the new artifact own the count.

### 2a–2b. Opening shape and resistance/flow timing — **COMPLEMENTS**

**Numbers.** `CONTINUATION` 7 (41.2%), `REV_V_SHAPE` 5 (29.4%), `V_SHAPE` 3 (17.6%),
`FH_FLAT_SH_MOVE` 1, `FH_MOVE_SH_FLAT` 1; first-half direction UP 9 / DOWN 8. Resistance at
`09:06` on **10/17 (58.8%)**. New artifact: `09:00–09:06` **12/17**, 1.3 events/day, up-first
7/16, median consumed 100.0%, H/P/F 4/1/11, give-back `~09:23 (+14m)`, mean 55.1 pts, max
147.0.

**Why no conflict.** 2b times a *structural label* (resistance identified from price); the new
artifact times a *volume/price event* with a consumption outcome. They agree that the
09:00–09:06 band is the busiest of the hour — 10/17 and 12/17 are the same neighbourhood seen
through two instruments — but neither number is evidence for the other.

**Recommendation — INTEGRATE**, one cross-reference line in §2b: volume expansion in the same
band recurs on 12/17 and is fully given back by ~09:23, so the 09:06 resistance tag is
consistent with a repeating opening burst rather than a separate finding. No table changes.

### 2c–2d. 15-second surge and London-open engine — **COMPLEMENTS**

**Numbers.** Post-open peak **17/17 (100.0%)**; confirmed fade (peak + terminated sell)
**11/17 (64.7%)**; fade end reasons `no_sell_bar 5`, `stopped 11`, `window_exhausted 1`. New
artifact: 51 spike-minutes, 115 significant legs, median consumed 89.8%, give-back median
09:40 with median lag 9 min (n=50 timed).

**Why no conflict.** 2d already states that a post-open peak is not an event and that the
confirmed fade is. The new artifact's 09:00–09:06 tile is the same opening burst at 1-minute
volume resolution, and its 115 legs are measured on SMC's calibration, not the engine's
15-second gate. The one apparent tension — 5c's 17/17 versus 2d's 17/17 versus the new
artifact's 12/17 — is the baseline problem described above, not a difference of opinion about
the market.

**Recommendation — INTEGRATE** (cross-reference only). Note that the new artifact's give-back
median of 09:40 is measured across the whole 09:00–10:00 window and is therefore later than
the engine's 09:00–09:30 sell bars; the two are not the same clock and must not be read as
one.

### 3a / 3c / 3d. Structure, phases and legs — **COMPLEMENTS**, with a denominator warning

**Numbers.** 09:15–10:00 structure `A_TREND_CONTINUATION` 11/17 (64.7%) vs
`B_CHOP_RECOVERY_DROP` 6/17 (35.3%); phase classifier legs **66**; sustained 15-tick legs
**27** across 17 sessions (UP 13 / DOWN 14). New artifact: **115 significant legs**
(≥2 bars and ≥10% of the section's own range, measured over 10 bars), HELD 19 / PARTIAL 46 /
FULL 50, mean consumed 79.1%, median 89.8%.

**Why no conflict, but a real trap.** Three leg counts now exist in one section on three
definitions: 27 baseline-relative 15-tick legs, 66 leg-relative 20-tick phase legs, and 115
SMC-calibrated legs. Chapter 8 already forbids adding or averaging the first two. The third
must join that list immediately, or a reader will add 27 + 66 + 115.

**Recommendation — ADJUST** one sentence in §3d naming the 115 significant legs as a third,
non-comparable population.

---

## Defects in the new artifact (fix before integrating)

1. **§1 title overstates the table.** The heading says "spike **and** structure break
   together", but `BOTH` is assigned on significance alone in the break-only branch
   (`spike_measurements.py:263-277`). Arithmetic: 127 events = 51 spike events + 76 break-only
   events; break-only events split into 74 `BOTH` + 2 `PRICE_ONLY`, so `BOTH` 110 = 74
   break-derived + 36 spike-derived (51 spikes − 15 `VOL_ONLY`). So **74 of the 110 rows in
   that table have a structure break and a significant leg but no spike within 5 minutes**. Rename it ("spike or break, with a significant leg") or split the table into
   spike+break and break+leg.
2. **The last row of §3 and §5 is unmeasurable, not zero.** `09:59–10:00` (PRICE_ONLY, 2/17)
   has a 09:59 bar with fewer than two bars left in the window, so `_leg_stats` returns zeros
   for `len(win) < 2`. The renderer now prints `-` for those cells (a bare `0.0` read as "the
   move was zero", which is a different claim), but the row's `consumed`, H/P/F and pts columns
   are all unmeasurable and the reading rules should say so. A 09:59 event cannot be graded
   inside a window that ends at 10:00 — that is a structural limit of the section, not a
   finding.
3. **`~09:23 (+14m)` rests on 11 of 16 legs** in that tile (`n_timed: 11`), and the tile's
   `consumed_mean_pct` is 82.4 while the table prints the median 100.0. Both are correct; the
   report should say "median (n=11 timed)" so the timing column is not over-read.

## Summary table

| section | verdict | key disagreement | recommendation |
|---|---|---|---|
| 5a regime ratio | CONTRADICTS | first row labelled `09:00:00`–`10:00:00`, real window ends 09:30; leave-in baseline ⇒ 1.0 by construction | **ADJUST** label + state leave-in |
| 5b episodes | CONTRADICTS | 27 episodes / 14 sessions vs 51 spikes / 17 sessions, same hour | **ADJUST** relabel "episodes, not spikes"; note 09:00 untestable |
| 5c recurrence | CONTRADICTS | 65 spikes over 08:00–10:00, 4/9 windows pre-09:00; 17/17 vs 12/17 at 09:00–09:06 | **ADJUST** scope + lull caveat; demote its "spike" counters |
| 2a–2b opening | COMPLEMENTS | none; resistance 09:06 10/17 vs volume 12/17 in the same band | **INTEGRATE** cross-reference |
| 2c–2d London engine | COMPLEMENTS | none; 17/17 peak already declared structural, not an event | **INTEGRATE** cross-reference |
| 3a/3c/3d legs | COMPLEMENTS | 27 / 66 / 115 legs on three definitions | **ADJUST** add the third to the do-not-add list |

## Recommended sequence

1. **Adopt the new artifact as the section's spike count.** It is the only detector whose
   denominator is not the session's own recent volume, and the only one that can test 09:00
   honestly.
2. **Fix 5a's first row label** (`09:00:00`–`09:30:00`) and state that the 1.0 is a leave-in
   identity. Cheapest, highest-value repair in the report.
3. **Relabel 5b** as trailing-baseline episodes; add the 09:00-untestable note. Keep the
   duration evidence.
4. **Rescope 5c.** Either start `fetch()` at 08:30 and drop pre-09:00 windows, or restate the
   chapter window as 08:00–10:00. Publish 17/17 with the lull caveat. Stop calling its
   counters spikes while another spike count is published.
5. **Fix the new artifact's §1 title** (and the 0.0-pts last row, and the `n_timed` note).
   Do this before anything cites the table.
6. **Publish or delete the "43 of 65" figure.** It needs a per-spike dump in
   `spike_recurrence/0910.json` to be verifiable; until then it is a mechanism-consistent
   estimate, not a measurement.
7. **Only then re-render.** `run_section.py`, `render_parts/`, `event_data/` and
   `reports/09-10am.md` are untouched by this assessment and are the responsibility of
   whoever owns the section's generator chain.

## What this document does not claim

- 17 sessions is a small descriptive sample. Every rate here is an observed frequency, not a
  probability.
- No claim is made about profitability, edge, or which way to trade. Consumption measures how
  much of a move survives; it says nothing about direction.
- No number in this document was produced by a model. Every figure is copied from
  `reports/09-10am.md`, `reports/09-10am_spike_measurements.md`,
  `findings/spike_measurements_0910.json`, `event_data/context_diagnostics.json`,
  or the two pipeline sources (the normalized spike-recurrence JSON it once listed is
  retired — deleted 2026-11-07).
- Times are UTC and taken literally. Nothing is converted.
- The one figure explicitly marked **unverified** ("43 of the 65") stays unverified.

---

*Written 2026-11-07. Assesses `reports/09-10am_spike_measurements.md` and
`findings/spike_measurements_0910.json` against `reports/09-10am.md` chapters 2, 3, 5a, 5b,
5c at their state of that date. Regenerate the artifact with
`pipelines/spike_measurements.py` → `renderers/render_spike_measurements.py`; this assessment
must then be re-read, not re-used blindly.*
