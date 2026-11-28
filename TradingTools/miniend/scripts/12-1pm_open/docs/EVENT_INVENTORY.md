# 12–1pm Event Inventory

**Status:** Section inventory — read this before asking "are we tracking that?"
**Scope:** every event identifier measured in the 12:00–13:00 section
**Time basis:** UTC · Instrument NQ · 1-minute bars
**Source of the user's observations:** `../Events_i_see.md` — **AUTHORITATIVE**

> If you are trading and want to know whether something is already measured,
> this is the one file. If an identifier is not here, **it is not tracked**,
> and an untracked thing must not be quoted as a finding.

---

## 1. Windows — the whole design rests on these

| Window | UTC | Role |
|---|---|---|
| scan | 11:50–13:10 | context both sides; the user widened the scan from 11:40 for this |
| opening | 12:00–12:30 | the 12:00 open event |
| section | 12:00–13:00 | the section proper, and the denominator for all size gates |
| close | 12:45–13:10 | the 1pm event |
| direction | 12:15–12:45 | the "last 30 min" the user compares the close event against |

Half-open `[lo, hi)`, everywhere. Reports read only `reports/*.json`.

---

## 2. The named events

| Identifier | Owner | Window | Definition | Measurements | Live? | Calibration |
|---|---|---|---|---|---|---|
| `OPENING_SHAPE` | `pipelines/run_events.py` | 12:00–12:30 | First structure of the window, BOX or V at the 50% gate | shape, first leg dir/start/end, minutes, pts, % of window | ✅ yes | box gate ladder |
| `OPENING_SCALE` | ↑ same | ↑ same | Was the opening **one decisive bar** or a drift? One bar = ≥50% of the window's own range | biggest bar hm/pts/share, `one_bar` bool | ✅ yes | 50% single value |
| `REVERSAL_TURN` | ↑ same | 12:00–13:00 | **The first leg's end.** Not the section extreme — see §4 | turn hm, offset from 12:30 | ✅ yes | none |
| `REVERSAL_HALF_RANGE` | ↑ same | ↑ same | First bar covering **half the section's own range** from the origin. Clock-free | hm, offset from 12:30, agree-with-leg-end | ✅ yes | none |
| `REVERSAL_RETURN` | `shared/returns.py` | ↑ same | Did price return to the **price level** it left from? NOT a retracement ratio | reached, reached_at, bars_to_reach | ✅ yes | tolerance ladder |
| `REVERSAL_HOLD` | ↑ same | ↑ same | Two distinct holds — see §3 | `hold_minutes` (level), `side_hold_minutes` (reversal) | ✅ yes | **15 min, user-set** |
| `REVERSAL_SUCCESS` | ↑ same | ↑ same | Returned **and** side-held ≥15 min | bool | ✅ yes | user-set |
| `EXTRA_SWINGS` | ↑ same | ↑ same | Legs beyond the simple V. Reported, never used to disqualify | count, median | ✅ yes | none |
| `CLOSE_FIRST_BAR` | ↑ same | 12:45–13:10 | UP / DOWN / FLAT of the first bar of the close window | direction | ✅ yes | none |
| `CLOSE_MARKET_DIR` | ↑ same | 12:15–12:45 | The market direction the close event is compared against | UP/DOWN/FLAT | ✅ yes | none |
| `CLOSE_WITH_MARKET` | ↑ same | 12:45–13:10 | Did the first bar go **with** or **against** that direction | both bools | ✅ yes | none |
| `CLOSE_LEG` | ↑ same | ↑ same | The direction-free movement itself: first leg, duration | dir, start hm, minutes | ✅ yes | none |
| `CLOSE_RECOVERY` | ↑ same | ↑ same | Bars until the market tries to recover the leg's own origin | reached, bars_to_recover | ✅ yes | tolerance ladder |
| `structural_break_delay_bars` | ↑ same | ↑ same | Bars from the first **structural break** in the leg's direction | delay in bars | ✅ yes | none |
| `CENSUS` | `shared/returns.py` | 12:00–13:00 | One row per minute. **Labels nothing.** | range, range÷day-median, body, volume, volume÷day-median, delta, trade_count | ✅ yes | none |
| `CONTAINMENT` | ↑ same | 12:00–13:00 | Fraction of bars inside a band around the window's own median close, and the first escape | inside_pct, band÷range, escaped, escape_at | ✅ yes | ⚠️ **not yet day-relative** |

---

## 3. The hold distinction — a ruling, not a detail

The user's rule is *"if the V shape happens it should be considered a success,
it should hold for at least +15min"*. That is **two different questions**, and
conflating them made `held` read **0/17 on every single session**:

| Field | Question | Typical |
|---|---|---|
| `hold_minutes` | did price **park** within tolerance of the origin level? | 1–3 bars; almost never 15 |
| `side_hold_minutes` | did the **reversal hold** — stay on the far side of the origin? | can accumulate |

**`REVERSAL_SUCCESS` thresholds the SIDE hold.** A market that recovers and
keeps going is the success; a market that returns and then sits still is not.

**The recovery side comes from the LEG, never from the touch bar.** A rally
that passes 99.5 on its way to 101 touches *below* the origin, and reading
the side off that bar counted the rally backwards. Regression test:
`test_the_recovery_side_comes_from_the_leg_not_from_the_touch_bar`.

---

## 4. Why there is no 12:30 gate

**Ruling 2026-09-29: the ±5-minute gate was DROPPED.** Two definitions of
"the turn" were built and both read **0/17**, in *opposite* directions:

| definition | where it lands | why it cannot be a gate |
|---|---|---|
| the section's extreme | 12:41–12:59 | the biggest excursion of a whole hour is nearly always late in it |
| the first leg's end *(kept)* | 12:04–12:20 | the first leg of an hour begins at the window edge by construction |

The second is kept because it is the better **measurement** — it raised
returns 6/17 → 9/17 and shortened median turn→return from 10.5 to 7 bars —
**not** because it lands near 12:30. It does not.

A gate that reads 0/17 by construction is a **structural artifact** (the
same class as the 10-minute anchor grid in 11–12am), not a finding. The turn
is therefore **reported as a distribution**, never judged.

Observed: the two definitions land on the same bar in **2/17** sessions. A
median offset of **−21 min** (leg end) against **+7 min** (half-range) — they
genuinely disagree, and the disagreement is the signal.

---

## 5. Direction is never a gate

**User ruling 2026-09-29:** *"i should like to start by detecting movement
first, direction is irrelevant… direction will mostly be determined by the
tempo of the market + predetermined market direction."*

So the close event is detected **direction-free**, and direction is only ever
an **output** compared afterwards. `CENSUS` carries no direction at all and
is guarded by a test asserting it contains no label, score, or class field.

---

## 6. Results (n=17, ALL NAMED DAYS — falsification only)

| | |
|---|---|
| Sessions with a complete section | **17/20** |
| Opening `V` / `BOX` | **9/17** / **8/17** |
| One-bar openings | **8/17** |
| Returned to the section origin | **9/17** |
| Returned AND side-held ≥15 min | **1/17** |
| Median bars, turn → return | **7** (n=9) |
| Median extra swings beyond a simple V | **9** (max 12) |
| Close first bar UP / DOWN | **10/17** / **7/17** |
| First bar **with** the 12:15–12:45 direction | **9/17** |
| First bar **against** it | **8/17** |

**No cross-session claim is made from any of this.** Every day is a named
day. The 10/17 and 9/17 figures are what a coin flip looks like at n=17 and
are published with their denominators, not interpreted.

**The one number worth acting on:** extra swings median **9**. The hour is
far choppier than a simple V — consistent with the user's own note that
"+1 or +2 major movements" is common, and with the 11–12am churn signature.

---

## 7. Explicitly NOT tracked

| Not tracked | Why |
|---|---|
| ~~40% consumption rule~~ | ✅ **wired** into `event_1200_major_moves` — ladder 40/50/60/67/80, two readings (`concluded` vs `concluded_by_major`). Working default 60% |
| **12:00 volume event** | Legacy 11–12am T4 was never implemented. Do not assume one exists |
| **Spike recurrence windows** | `shared/spike_recurrence.py` exists but recurrence claims are barred: n=17, all named days |
| **L2 / book depth** | Data present, user-deferred |
| **News / external cause** | Out of scope by user decision |
| **15-second resolution** | Rejected in 11–12am; smooths without adding structure |
| **Any directional claim for the close event** | The coin-flip numbers are descriptive only |
| **Day-relative containment** | §2 marks it ⚠️; the band is absolute points, so violent and quiet days are not comparable yet |

---

## 8. How to run

```bash
V="E:/1TradingApp/.venv/Scripts/python.exe"
S="E:/1TradingApp/TradingTools/miniend/scripts"
D="$S/12-1pm_open"

# tests — 104 passing (93 shared + 11 section)
"$V" -m pytest "$S/shared/tests" "$D/tests" -q

# the named events (opening / reversal / close / census / containment)
cd "$D/event_1200_events" && "$V" run_events.py
"$V" run_events.py 2026-08-18 2026-08-14    # two named days only

# tool 1, from the previous build
cd "$D/event_1200_major_moves" && "$V" run_major_moves.py
```

Reports read **only** `reports/*.json`, so re-running presentation never
re-queries the market and never changes a measurement.

---

## 9. Threshold inventory — every free parameter

| Parameter | Owner | Ladder | Used | Source |
|---|---|---|---|---|
| `box_pct` | `smc_events.py` | 33/50/67/80 % | 50 | inherited from 11–12am |
| `RETURN_TOL_PTS` | `returns.py` | 0.5/1/2/3 pt | 1 | estimate |
| `HOLD_MIN` | `run_events.py` | **15 min** | 15 | ✅ **user decision** |
| `MID_TOLERANCE` | — | — | — | ❌ **removed, was 5 min** |
| `ONE_BAR_SHARE` | `run_events.py` | 50% of window range | 50 | estimate |
| `WINDOWS` | `run_events.py` | 2/3/5 | 2 | inherited |
| `SCAN_LO/HI` | `run_events.py` | 710/790 | — | user, 11:50–13:10 |
| `CONTAINMENT_BAND` | report | 2/5/10 pt | 5 | ⚠️ absolute, not day-relative |

`HOLD_MIN` is the only value here from a direct user answer, alongside
`NOTABLE_PCT = 50` in 11–12am. Both are user decisions and are never retuned
without changing the spec.

---

## 10. Reused, never copied

| Module | Provides |
|---|---|
| `shared/smc_events.py` | `build_legs`, `analyse`, `classify` (BOX/V/LADDER), `retrace`, `market_direction` |
| ~~`shared/smc_structure.py`~~ | the only **causal** signal — BOS/CHOCH, used for `structural_break_delay_bars` |
| `shared/returns.py` | **new to this section** — `return_to_origin`, `containment`, `minute_census` |
| `shared/consumption.py` | Event 7 engine — the home of the 40% rule, not yet wired |

`returns.py` is clock-free and will be reused by every later section. It was
built here because this is the first section to ask "did price come back to
where it started" as a *price-level* question rather than a ratio.

---

## 11. The rules that must not break

1. A zero is a result — never lower a threshold to force a fire.
2. Every rate carries numerator **and** denominator.
3. n < 30 means descriptive only. No recurrence claims.
4. Named days falsify; random days calibrate. Never the reverse.
5. Publish the threshold ladder, never one chosen value.
6. Structural artifacts are labelled as such — **§4 exists because of this**.
7. ≥3 DISTINCT days to justify investigating a pattern.
8. Prices in POINTS, thresholds named with their unit.
9. Half-open windows `[lo, hi)`.
10. Reuse `shared/`, never copy a script folder.

---

## Related

| File | What it holds |
|---|---|
| `../Events_i_see.md` | **The user's observations — AUTHORITATIVE** |
| `../README.md` | Section index and status |
| `../12-1pm_events.md` | This section's generated report |
| `../12-1pm_moves.md` | tool 1 — major moves |
| `../../11-12am_open/docs/EVENT_INVENTORY.md` | The format this file copies |

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `shared/smc_structure.py` | retired in `c77d549` (2026-11-19) |
