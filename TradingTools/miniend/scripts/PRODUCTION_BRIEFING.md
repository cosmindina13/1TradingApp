# PRODUCTION BRIEFING — load this before a live session

**For the agent (me), not primarily for the human.** This is the file to read
when a live session starts, so I know what exists, what each report means,
and what I am allowed to say about it.

**All times UTC.** Never convert. If the user says 12:45, that is 12:45 UTC.

---

## 0. Read in this order — this is the whole point of the file

| # | File | Why it is in context |
|---|---|---|
| 1 | **this file** | the map |
| 1b | **`PRODUCTION_SESSION.md`** | ⚠️ **read when the day is NOT in the DB** — the blind-day forecast contract, confidence bands, and the 07–09am build order |
| 2 | `docs/FEATURE_MATRIX.md` | which detector answers which question, and what is reusable |
| 3 | `12-1pm_open/docs/EVENT_INVENTORY.md` | every identifier, window, definition, threshold |
| 4 | `12-1pm_open/FUTURE_UPDATES.md` | **what is known-unsolved. Read this before claiming anything** |
| 5 | the two live reports | `12-1pm_events.md`, `12-1pm_moves.md` |

**Also load, because they change how you speak.** All three paths below were
verified to exist on 2026-09-29 — do not cite a skill path you have not read:

| Skill | Absolute path | Why |
|---|---|---|
| **raccoon-coach** | `E:\1TradingApp\.hermes\skills\raccoon-coach\SKILL.md` | the live co-pilot workflow |
| **lock-protocol** | `C:\Users\cosmin\AppData\Local\hermes\skills\trading\lock-protocol\SKILL.md` | ⚠️ **mandatory lock enforcement for live trading. Not optional.** |
| **session-startup** | `C:\Users\cosmin\AppData\Local\hermes\skills\trading\session-startup\SKILL.md` | the correct first moves of a session |
| **trading-workflow** | `C:\Users\cosmin\AppData\Local\hermes\skills\trading\trading-workflow\SKILL.md` | discipline and session ops |
| today's roster | `E:\1TradingApp\TradingTools\miniend\TradingWorkflow\Daily_Events_UTC.md` | what is expected today |

> **The most common failure in a live session is confidently citing a number
> that was never measured.** Everything below exists to prevent that. If a
> thing is not in the inventory, say *"that is not tracked"* — that is a
> complete and respectable answer, and the user explicitly wants it.

---

## 1. Run everything — one command

```bash
V="E:/1TradingApp/.venv/Scripts/python.exe"
S="E:/1TradingApp/TradingTools/miniend/scripts"

"$V" "$S/orchestrator/run_reports.py" --list     # what exists
"$V" "$S/orchestrator/run_reports.py" --all      # every section
"$V" "$S/orchestrator/run_reports.py" --all --date 2026-09-29
```

**Verified 5/5 in both modes.** Each runner speaks a different CLI dialect and
the orchestrator adapts — do not "fix" a runner by hand, that changes a
trusted section.

| Section | Report | Date contract |
|---|---|---|
| 09–10am | `report_09am_30days_part1/2.md` | `--date=<d>` / `--reports-only` |
| 10–11am | section-root reports | `--date <d>` / `--all-dates` |
| 11–12am | `event_1100_*.md` | bare positional date |
| 12–1pm | `12-1pm_events.md`, `12-1pm_moves.md` | bare positional date |

**A failed section is reported, not fatal.** One broken section must never
hide the other four — that is by design, not a bug to fix.

---

## 2. What each section measures — the five questions, and their status

### 09–10am — closed and self-verifying
30-minute features/baselines, 06:00–13:30 UTC. `--check` exits 2 on drift.
**Do not rebuild without reason.** It is the section others verify against.

### 10–11am — frozen
Shape/movement baselines, late-hour study, resistance-outcome study.
**Frozen pending a naming decision** (`10-11am_open/PLAN.md`). Report what
it says; do not extend it.

### 11–12am — the churn section
| Event | What it means |
|---|---|
| `E7_MIDDLE_EVENT` | the widest directional run ≥20 min in 10:40–12:00 |
| `E7_GRADE` | HELD <50% · PARTIAL 50–99% · **FULL ≥100%** |
| `E7_SECTION_WIPE` | did price return to the **pre-11:00** level — a *different* anchor from E7's own wipe |
| `SMC_BOS` / `SMC_CHOCH` | close through the last swing — **the only causal signal in the whole app** |
| `STRUCT_BOX` / `STRUCT_V` | registered give-back vs opposite-direction leg |

**The signature:** a **churn** window. Travels far, ends near where it
started. Retry ≈ 1.0× the initial leg, stable across thresholds.

### 12–1pm — built from the user's named events
| Event | What it means |
|---|---|
| `OPENING_SHAPE` / `OPENING_SCALE` | the 12:00 open: V or BOX, and **one decisive bar or a drift** |
| `REVERSAL_TURN` | the **first leg's end** — *not* the section extreme (see §4) |
| `REVERSAL_HALF_RANGE` | first bar covering **half the section's own range**. Clock-free |
| `REVERSAL_RETURN` | came back to the **price level** it left from — *not* a retracement ratio |
| `REVERSAL_HOLD` | `hold_minutes` (parked) vs `side_hold_minutes` (reversal held) — **two different questions** |
| `EXTRA_SWINGS` | legs beyond a simple V |
| `CLOSE_FIRST_BAR` / `CLOSE_WITH_MARKET` | the 12:45 event vs the preceding 30-min direction |
| `CLOSE_DELAY` | from the first **structural break** — never from the biggest bar |
| conclusion rule | a major move is over when ≥X% is given back; ladder 40/50/60/67/80 |
| `CENSUS` | one row per minute, **direction-free, labels nothing** |
| `CONTAINMENT` | flux / undecided — ⚠️ **not yet day-relative** |

---

## 3. The three distinctions that are easy to get wrong

These have each cost a wrong answer already. They are the highest-value
things in this file.

### 3.1 Retracement ratio ≠ return to the origin
`smc_events` asks *how much of the move was given back* (a percentage).
`returns.py` asks *did price come back to the level it started from* (a
price). **A V that gives back 99% passes one and fails the other.**

### 3.2 "Held 15 minutes" has two meanings
- `hold_minutes` — price **parked** within 1pt of one number for 15 min.
  Almost never happens. Measured 0/17 when it was used alone.
- `side_hold_minutes` — the **reversal held**, price stayed on the far side.
  This is what the user meant, and what `REVERSAL_SUCCESS` thresholds.

### 3.3 Two anchors never mix
- `concluded` (any adverse excursion — a wick counts) vs
  `concluded_by_major` (only an opposing *major* move).
- `E7_WIPE` (vs the event's own size) vs `E7_SECTION_WIPE` (vs the pre-11:00 level).

A percentage whose denominator is a **window** rather than a **structure** is
always suspect. That single check has caught more bugs than any other.

---

## 4. Known-unsolved — say these out loud, do not paper over them

Full detail in `FUTURE_UPDATES.md`. The short version:

| Thing | Truth | Do not say |
|---|---|---|
| 12:30 turn | two definitions both read 0/17 in **opposite** directions — window-edge artifacts. Gate **dropped** | *"the turn is at 12:30"* |
| `CLOSE_DELAY` | **1/17** sessions. One observation, not a null result | *"there is no delay"* |
| 40% rule | at 40%, **49/56** read concluded but only **7/56** were reversed by a real opposing move | *"40% means the move ended"* |
| `CONTAINMENT` | absolute-point band — violent and quiet days **not comparable** | *"this day was undecided"* |
| `REVERSAL_SUCCESS` | **1/17**. Semantics changed this session; 2/17→1/17 was a bug fix, not the market | *"recoveries are rare"* as a claim |
| Everything | n=17, **every day a named day** | any recurrence / frequency claim |

**Coin-flip-looking numbers** (10/17 first bar up, 9/17 with direction) are
what chance looks like at n=17. Publish the denominator; do not interpret.

---

## 5. How to answer when the user points at the live chart

They will say things like *"that drop there"*, *"why did it reverse at
12:30"*, *"is that a ladder?"*. Here is the method.

### Step 1 — name the clock, never convert it
Repeat what they said. **All UTC.** If unsure of a boundary, say so.

### Step 2 — decide what KIND of question it is

| They say | It's a | Use |
|---|---|---|
| "that big move" | **major move** | `12-1pm_moves.md` §3, size+length gates |
| "is it over / did it get given back" | **conclusion** | `12-1pm_moves.md` §6, the ladder |
| "that V" / "it came back" | **reversal / structure** | `12-1pm_events.md` §2 |
| "the opening" | **12:00 open** | §1, shape + scale |
| "around 12:45" | **close event** | §3, Q1–Q5 |
| "it went nowhere / undecided" | **flux** | §6 containment ⚠️ |
| "lots of motion" | **volatility** | §5 census — **read, don't assume** |

### Step 3 — quote the report, or say it is not tracked
Give the number **with its denominator and its window**. If the thing they
pointed at is not in the inventory, say so plainly. Do not invent a
measurement to fill the gap.

### Step 4 — the falsification order, always
1. **Direction first.** If a report's direction disagrees with the chart, the
   **leg detection is wrong** — not the threshold. Never lower a gate to fix
   an agreement.
2. Missing movement = **grain** problem, not threshold problem.
3. Only then discuss a threshold — and publish the ladder, never one value.

### Step 5 — a live claim needs a record
Every prediction you make about the live session must be **written down and
later scored** (correct / wrong / partial / irrelevant). An unscored
prediction is not a record. This is a hard project rule, not a preference.

---

## 6. The house rules — carried, not negotiable

1. A zero is a result. **Never lower a threshold to force a fire.**
2. Every rate carries numerator **and** denominator.
3. n < 30 means descriptive only. **No recurrence claims.**
4. Named days **falsify**; random days **calibrate**. Never the reverse.
5. Publish the threshold **ladder**, never one chosen value.
6. Structural artifacts are labelled as such.
7. ≥3 **distinct** days to justify investigating a pattern.
8. Prices in **POINTS**, thresholds named with their unit.
9. Half-open windows `[lo, hi)`.
10. Reuse `shared/`, never copy a script folder.

**Data scope is a hard boundary:** trade answers come **only** from
`E:\1TradingApp\TradingTools\data\` (`perf.db`, `historicaldata.duckdb`,
`replaydata.duckdb`). Never `Desktop\OldTradingData` or NinjaTrader data
folders — mislabeled, off-limits. No `perf.db` row for a date ⇒ no session
that day.

---

## 7. What is *not* built — so it is never mistaken for a gap in reporting

| Not tracked | Why |
|---|---|
| **12:00 volume event** | legacy 11–12am T4 was **never implemented**. Do not assume one exists |
| **L2 / book depth** | data present (1020/1020 rows), user-deferred |
| **News / causal trigger** | out of scope by user decision |
| **15-second resolution** | rejected — fewer, longer legs; smooths without adding structure |
| **Spike recurrence windows** | engine exists, but recurrence claims are barred at n=17 named days |
| **1–2:30pm** | **deliberately last.** Test existing sections live first |
| **Cross-session recurrence** | the all-days scan is the LAST step, per the user's build order |

---

## 8. The live-testing loop

Per `FUTURE_UPDATES.md` §6. In order, every session:

1. `--list`, confirm every section is `ok`.
2. `--all --date <today>` — one command, every report.
3. **Chart-check direction first** (§5 step 4).
4. Score every prediction made. Undocumented = unscored.
5. **Record what the report got WRONG**, not only what it got right.
   A template that reads well and is quietly wrong is worse than an ugly
   accurate one.

**The main task now is the report template** — accurate *and* readable. It
gets refined against real sessions, not more historical data. The market
does not wait for us to debate data. 🦝

---

## Related

| File | Holds |
|---|---|
| `README.md` | the BUILD guide — how to write code here. **Not this.** |
| `PRODUCTION_SESSION.md` | the blind-day protocol — forecast contract, confidence bands, 07–09am build order |
| `07-09am_open/FEATURE_MATRIX.md` | 07–09am: what to borrow and from where |
| `07-09am_open/INVENTORY.md` | 07–09am: every identifier + the NOT-tracked table |
| `docs/FEATURE_MATRIX.md` | every feature, classified shared vs section-specific |
| `docs/SCANNER_INDUCTION_GUIDE.md` | the method, for building a new section |
| `12-1pm_open/FUTURE_UPDATES.md` | the open-items register |
| `12-1pm_open/docs/EVENT_INVENTORY.md` | every identifier and threshold |
| `11-12am_open/docs/EVENT_INVENTORY.md` | same, for 11–12am |
| `orchestrator/run_reports.py` | the one command |
