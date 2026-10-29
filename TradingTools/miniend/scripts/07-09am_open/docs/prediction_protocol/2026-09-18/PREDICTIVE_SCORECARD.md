# PREDICTIVE SCORECARD — 07–09am · 2026-09-18

**Protocol:** [`README.md`](README.md) · **Started:** 2026-10-08
**Test day:** 2026-09-18 · **Population:** 17 usable NQ sessions
**Times:** UTC literal · **Prices:** points

> **No bars exist for 2026-09-18.** Everything below is the section's
> *published* standing over 17 sessions. The job today is to find out whether
> any of it survives being called forward, before a bar is seen.

---

## 1. The four values

| # | Value | Published | Basis |
|---|---|---|---|
| 1 | **EXISTENCE** | **74%** | buildup 15/17 (88.2%) · volume recurrence 06:53–07:01 15/17 |
| 2 | **DIRECTION** | **~50%** | UP 32/66 (48.5%) — **chance, not tradeable** |
| 3 | **SIZE** | **~63%** | median 118.0t buildup · 44.5pt moves |
| 4 | **EXIT** | **~76%** | consumption median 100%, `0/16` legs HELD 07:00–07:06 |

**Whole trade ~66%, carried entirely by EXIT.**

**Target for today: the 07:00 event.** Setup `15/17` — the strongest
recurrence window in the section.

---

## 2. THE 07:00 EVENT — measured today

**Question asked:** *is the first leg more likely UP when price is already
trending up before 07:00?*

**Method.** For each of the 17 sessions: pre-event drift = `close(06:59) −
close(06:45)`. Leg direction = whichever side is larger over 07:00→07:07
(`high−open` vs `open−low`). Then a 2×2 test.

### Headline — looks significant

```
P(leg UP | pre-UP)   = 6/9 = 66.7%
P(leg UP | pre-DOWN) = 3/8 = 37.5%
BASE RATE leg UP     = 9/17 = 52.9%
chi2 = 7.64, df=1  →  p < 0.05
```

### The ladder — and why it is NOT an edge

Re-tested across different **pre-event window** definitions, same data:

| pre-window | P(leg UP \| pre-UP) | P(leg UP \| pre-DOWN) | Fisher p |
|---|---|---|---|
| **06:45–06:59** | 6/9 = 66.7% | 3/8 = 37.5% | **0.0090** ✅ |
| 06:40–06:59 | 6/10 = 60.0% | 3/7 = 42.9% | 0.0345 |
| 06:50–06:59 | 5/9 = 55.6% | 4/8 = 50.0% | 0.0294 |
| 06:30–06:59 | 6/10 = 60.0% | 3/7 = 42.9% | 0.0345 |
| **06:00–06:59** | 7/13 = 53.8% | 2/4 = 50.0% | **0.1029** ❌ |
| **05:30–06:59** | 4/9 = 44.4% | 5/8 = 62.5% | **0.0824** ❌ |
| **05:00–06:59** | 5/11 = 45.5% | 4/6 = 66.7% | **0.1023** ❌ |

**The effect REVERSES sign** as the window lengthens past ~30 min. Early, the
conditional looks useful; over a longer lookback it inverts and dies.

Leg-definition ladder: **12/12 combos reached p<0.05, median p = 0.0294.**

**But Bonferroni over those 12 tests = 0.00417**, and the best raw p is
**0.0090**. **Nothing clears it.**

### Verdict

> **CANDIDATE — NOT A SIGNAL. Do not trade a side on it.**

**R9 vocabulary, applied honestly:**

| | |
|---|---|
| **EXISTENCE** at 07:00 | ✅ **MEASURED** — `15/17` (88.2%) |
| **DIRECTION** at 07:00 | ⚪ **NONE** — base rate `9/17` (52.9%), conditional is a CANDIDATE that fails multiplicity |
| **SIZE** at 07:00 | ✅ **MEASURED** — median buildup 118.0t |
| **EXIT** | ✅ **MEASURED** — consumption median 100%, `0/16` HELD |

**So there is still a real trade at 07:00 — a fade.** Something moves
(`15/17`) and it does not survive (`0/16` HELD). Knowing the side is not
required, and today the evidence says **you cannot know the side.**

**A separate check: does a bigger pre-move predict a bigger leg?** Pearson
**r = −0.051** (n=17). **No.** Drift magnitude carries no size information.

---

## 3. Forward tracker

| # | Clock | EXIST | DIR | SIZE | EXIT | Score | Notes |
|---|---|---|---|---|---|---|---|
| 1 | | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |
| 4 | | | | | | | |
| 5 | | | | | | | |
| 6 | | | | | | | |
| 7 | | | | | | | |
| 8 | | | | | | | |
| 9 | | | | | | | |
| 10 | | | | | | **ROLLING AVG** | |

### Verdict at row 10

| Value | Measured | Verdict |
|---|---|---|
| EXISTENCE | | ✅ / ❌ vs 74% |
| DIRECTION | | ✅ / **~50% = the null, as expected** |
| SIZE | | ✅ / ❌ vs 63% |
| EXIT | | ✅ / ❌ vs 76% |
| **Whole trade** | | |

**If DIRECTION measures ~50%, that is the finding.** Do not go hunting for a
directional filter the data says is not there.

---

## 4. Confidence structure

| Evidence | Effect |
|---|---|
| 08:00 ladder 76.5% ±0m → **82.4% ±2/±4m**, p=0.013 | direction null except one cell |
| 08:00 high-volume **13/15 (86.7%)** vs low-volume 0/2 | exception is conditional on volume |
| Bonferroni 18 tests → 0.0028; best raw 0.0127 | **candidate, not signal** |
| Consumption **69–74% at every hour** | EXIT is market-wide, not 07:00-only |
| Hour agreement 62% < shuffled null 65%, P=0.663 | **cannot infer one hour from another** |
| SMC breaks on spike minutes 27/197 (13.7%) P=0.024 · ±2min 19.8% P<0.001 | first non-null relationship — *when*, not *which way* |

---

## 5. The visual channel

| Panel | Draws | Read it for |
|---|---|---|
| **price** | candles + VWMA overlay, trade markers | the leg high — where a fade fires |
| **RSIP / volume** | bars, spike minutes | EXISTENCE — is a spike printing now |
| **MACD / MFI** | oscillators | momentum state at the high |
| **recurrence** | per-window bars, population | which published window you are in |

**Verify the render, never the JSON.** Every band is a **published rate** — if
it is not in a report, it does not go on the chart.

---

## 6. Do not rebuild these

| Attempt | Result |
|---|---|
| step count, window-wide | P=0.598 — chance |
| step count, event-anchored | 0/17 — definition never fires |
| two-step V, consumption-gated | 17/17 at every rung, P=1.000 — degenerate |
| two-step V, magnitude-gated | 13/17 flat, P=0.613 — no break |
| `2_SAME` state | 0/15 **by construction** — pivot legs always alternate |
| **pre-event drift → leg direction** | **CANDIDATE, fails Bonferroni — sign flips across window definitions** |
| shape ladder | ✅ shipped — `07_00am_opening_index.md` §1 |

**Two things cannot work here, and why.** Pivot legs alternate by
construction, so "two same-direction legs" is a shape that cannot exist. And a
17-session sample cannot support a conditional direction filter: at a 53%
base rate, detecting a true 65% conditional needs ~150 sessions, not 17.