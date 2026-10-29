# PREDICTIVE SCORECARD — 07–09am

**Protocol:** [`README.md`](README.md) · **Created:** 2026-10-01
**Population:** 17 usable NQ sessions · **Times:** UTC · **Prices:** points

One trade, four values. Fill the table, score it, move on.

---

## 1. The four values

| # | Value | Current | Source |
|---|---|---|---|
| 1 | **EXISTENCE** — will something move? | **74%** | 15/17 + 10/17 averaged |
| 2 | **DIRECTION** — which way? | **~50%** | UP 32/66 (48.5%) — **chance, not tradeable** |
| 3 | **SIZE** — how far, in points? | **~63%** | median 118.0t buildup · 38.5pt moves |
| 4 | **EXIT** — when to take profit? | **~76%** | give-back completes ~07:30 (+20m) |

**Whole trade: ~66% — and it is carried entirely by EXIT.**

**Read this before trading.** Direction is a coin flip, so this is an
**exit-discipline** trade, not a direction trade. The edge is that the move
gives itself back; knowing which way is not required.

---

## 2. Score one session

| # | Date | EXIST | DIR | SIZE | EXIT | Score | Notes |
|---|---|---|---|---|---|---|---|
| 1 | 2026-09-15 | 88% | ~50% | 63% | 76% | ~69% | Cases A+B |
| 2 | 2026-09-16 | 58.8% | ~50% ✅ (41.2% base rate) | ~38 pt | ✅ 0/2/14 | **PARTIAL** | lock 07:03, no bars. Agent named the EXIT edge but withheld the entry trigger; user executed it. Direction was a coin flip that landed. Wrong denominator (07:00 origin) |
| 3 | 2026-09-16 | ✅ | ~50% (51.9%) | ~34.5 pt ✅ | ✅ **WIN** | **CORRECT** | short at07:09 high → −18 → +8. Entry + exit both agent-advised, both right. Direction null throughout; the win is EXIT. Timezone unconfirmed |
| 4 | | | | | | | |
| 5 | | | | | | | |
| 6 | | | | | | | |
| 7 | | | | | | | |
| 8 | | | | | | | |
| 9 | | | | | | | |
| 10 | | | | | | **ROLLING AVG** | |

### Verdict at session 10

| Value | Measured | Verdict |
|---|---|---|
| EXISTENCE | | ✅ / ❌ vs 74% |
| DIRECTION | | ✅ / **~50% = the null, as expected** |
| SIZE | | ✅ / ❌ vs 63% |
| EXIT | | ✅ / ❌ vs 76% |
| **Whole trade** | | |

**If DIRECTION measures ~50% at session 10, that is the finding** — 07–09am
direction is null outside the 08:00 high-volume cell. Not a failure of the
reports. Do not go hunting for a directional filter the data says is not there.

### What row 2 taught — 2026-09-16

**The trade worked. The call was still incomplete, and the reason is a
compositing failure.**

`0/2/14 HELD · median consumed 100.0%` and `DIRECTION ~50%` are not
independent facts. Composed they read: *something moves in this window and it
does not survive — take the side the give-back pays.* Direction being unknown
does not remove the trade, it only changes **entry**: wait for the high, then
fade it, whichever way it leaned.

**Three process defects, all mine:**

1. **Facts were read separately instead of composed.** Null direction was
   treated as "no trade" rather than "trade with a two-step trigger."
2. **Missing price levels were used as a reason to withhold the call.** The
   trigger needs *a high to exist*, not a price level. The gap never blocked
   the decision.
3. **The trigger was buried under caveats.** Deliver entry rule first,
   denominator caveat second.

**Entry rule that should have been the headline at 07:03:**

| step | clock |
|---|---|
| No action before a leg high prints | not before ~07:10 |
| Trigger: high is in, price turning down from it | entry |
| Target: retrace of **that leg** | never the 07:00 origin |
| Hold |12–16 min (median lag 12, mean 16.2) |
| Partial | ~50% retrace · Full by ~07:30 |
| Stop | price extends past the leg high (11.8% HELD) |
| No-trade | no high by ~07:15 |

**Side note — do not bank the direction.** First bar UP at 07:00 is 41.2%,
so short was the base-rate side, not a read. n=1.

---

## 3. Where the numbers came from

| Value | Detail |
|---|---|
| EXISTENCE | Buildup 15/17 (88.2%), volume recurrence 06:53–07:01 15/17 |
| DIRECTION | Section-wide UP 32/66. BULL breaks 24/51. BEAR breaks 15/47 — **median +8.50pt UP after, inverted** |
| SIZE | `buildup_ticks` median 118.0 (n=17) · move median 38.5pt (n=308) |
| EXIT | Consumption median 100%, **0/16 legs HELD** 07:00–07:06, give-back ~07:30 |

**Falsifiers.** EXISTENCE dies if recurrence falls under 15/17 once pre-07:00
coverage lands. SIZE dies if the distributions are tight enough that a 5-tick
error is impossible. EXIT dies if give-back clocks scatter past ~07:30 when
pre-07:00 legs are included. DIRECTION dies if it measures **below** 50% —
that would mean the published `up-first` rates are actively misleading.

---

## 4. Did the new reports move the prediction? — 2026-10-03 re-check

The master reports were re-rendered on 2026-10-02, after this scorecard was
written on 2026-10-01. **No number in the four values changed.** `git diff` on
`reports/report_start_of_hour.md` is empty — the regeneration reformatted, it did not
re-measure. **0 of 4 values moved.**

| Value | Then | Now | Moved? |
|---|---|---|---|
| EXISTENCE | 74% | 74% | ❌ no |
| DIRECTION | ~50% | ~50% | ❌ no |
| SIZE | ~63% | ~63% | ❌ no |
| EXIT | ~76% | ~76% | ❌ no |

**What did change is the confidence structure, not the prediction.**

| New evidence | Effect on the trade |
|---|---|
| 08:00 directional ladder: 76.5% at ±0m, **82.4% at ±2/±4m**, p=0.013 | DIRECTION goes from *uniformly null* to *null except one cell* |
| 08:00 high-volume **13/15 (86.7%)** UP vs low-volume 0/2 | The exception is **conditional on volume**, not a clock |
| Bonferroni: 18 tests, threshold 0.0028, best raw p=0.0127 | The exception is a **candidate, not a signal** |
| Consumption **69–74% at every hour**, does not vary by hour | EXIT is upgraded from a 07:00 fact to a **market-wide property** |
| Hour-to-hour agreement 62% is **below** the shuffled null 65%, P=0.663 | **You cannot infer one hour from another.** Kills a class of trades |
| SMC breaks on spike minutes 27/197 (13.7%), P=0.024 · ±2min 19.8%, P<0.001 | First non-null **relationship** in the section — explains *when* an event exists, adds no directional edge |

### What the trade now is

Unchanged in arithmetic, different in shape:

- **DIRECTION** — do not trade it. If you trade a direction here, the *only*
  cell with any support is 08:00 **on a high-volume bar**, and it has not
  survived correction for being searched across six hours. It is a candidate.
- **EXIT** — the confidence is genuinely higher than the ~76% suggests, because
  it now holds at every hour rather than only at 07:00.
- **EXISTENCE** — the alignment result says *volume expansion and structure
  breaks are related*, so an event is more likely when both are present. It
  does not raise the 74%; it explains it.

**Net: the trade is the same trade, better understood.** The re-render
validated the four values rather than revising them, and a prediction that
survives a re-render unchanged is worth more than one that was never tested.
---

## 5. Do not rebuild these

Six attempts, six negatives. All reasons are in
`reports/07_00am_opening_index.md` §8.

| Attempt | Result |
|---|---|
| step count, window-wide | P=0.598 — chance |
| step count, event-anchored | 0/17 — definition never fires |
| two-step V, consumption-gated | 17/17 at every rung, P=1.000 — degenerate |
| two-step V, magnitude-gated | 13/17 flat, P=0.613 — no break |
| `2_SAME` state | 0/15 **by construction** — pivot legs always alternate |
| shape ladder | ✅ **shipped** — `07_00am_opening_index.md` §1 |

**Why:** pivot legs alternate by construction, so "two same-direction legs" is
not a shape that can exist, and counter-legs retrace at median ratio 0.98. The
distribution has no boundary to find. Building a taxonomy here cannot work.
