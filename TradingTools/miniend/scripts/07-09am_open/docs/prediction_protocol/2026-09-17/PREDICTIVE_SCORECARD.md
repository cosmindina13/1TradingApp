# PREDICTIVE SCORECARD — 07–09am

**Protocol:** [`README.md`](README.md) · **Started:** 2026-10-08
**Session date:** 2026-09-17 · **Population:** 17 usable NQ sessions
**Times:** UTC · **Prices:** points

> **No bars exist for 2026-09-17.** Every value below is the section's
> *published* standing, carried forward from the 17-session population. Nothing
> here was fitted to the test day — **there is no test day data to fit to.**
> The session's job is to measure whether these four numbers hold up when
> they are called forward, before any bar is seen.

---

## 1. The four values

| # | Value | Published | Basis |
|---|---|---|---|
| 1 | **EXISTENCE** — will something move? | **74%** | 15/17 + 10/17 averaged |
| 2 | **DIRECTION** — which way? | **~50%** | UP 32/66 (48.5%) — **chance, not tradeable** |
| 3 | **SIZE** — how far, in points? | **~63%** | median 118.0t buildup · 44.5pt moves |
| 4 | **EXIT** — when to take profit? | **~76%** | give-back completes ~07:30 (+20m) |

**Whole trade: ~66% — carried entirely by EXIT.**

**Read this before trading.** Direction is a coin flip. This is an
**exit-discipline** trade, not a direction trade. The edge is that the move
gives itself back; knowing which way is not required.

---

## 2. Forward tracker — one row per clock stop

Scores are written **after** the user releases the clock. Nothing is scored
before the outcome is visible.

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

**If DIRECTION measures ~50%, that is the finding** — 07–09am direction is
null outside the 08:00 high-volume cell. Not a failure of the reports. Do not
go hunting for a directional filter the data says is not there.

---

## 3. Where the numbers came from

| Value | Detail |
|---|---|
| EXISTENCE | Buildup 15/17 (88.2%), volume recurrence 06:53–07:01 15/17 |
| DIRECTION | Section-wide UP 32/66. BULL breaks 24/51. BEAR breaks 15/47 — **median +8.50pt UP after, inverted** |
| SIZE | `buildup_ticks` median 118.0 (n=17) · move median 44.5pt |
| EXIT | Consumption median 100%, **0/16 legs HELD** 07:00–07:06, give-back ~07:30 |

**Falsifiers.** EXISTENCE dies if recurrence falls under 15/17 once pre-07:00
coverage lands. SIZE dies if the distributions tighten enough that a 5-tick
error is impossible. EXIT dies if give-back clocks scatter past ~07:30 when
pre-07:00 legs are included. DIRECTION dies if it measures **below** 50% —
that would mean the published `up-first` rates are actively misleading.

---

## 4. Confidence structure — what the 2026-10-03 re-check established

The master reports were re-rendered 2026-10-02 after the original scorecard
was written. **No number in the four values changed** — the regeneration
reformatted, it did not re-measure. **0 of 4 moved.** A prediction that
survives re-measurement is worth more than one never tested.

| Evidence | Effect |
|---|---|
| 08:00 ladder: 76.5% at ±0m, **82.4% at ±2/±4m**, p=0.013 | DIRECTION goes from *uniformly null* to *null except one cell* |
| 08:00 high-volume **13/15 (86.7%)** UP vs low-volume 0/2 | The exception is **conditional on volume**, not a clock |
| Bonferroni: 18 tests, threshold 0.0028, best raw p=0.0127 | The exception is a **candidate, not a signal** |
| Consumption **69–74% at every hour**, does not vary | EXIT upgraded from a 07:00 fact to a **market-wide property** |
| Hour-to-hour agreement 62% < shuffled null 65%, P=0.663 | **You cannot infer one hour from another.** Kills a class of trades |
| SMC breaks on spike minutes 27/197 (13.7%), P=0.024 · ±2min 19.8%, P<0.001 | First non-null **relationship** — explains *when* an event exists, adds no directional edge |

### What the trade is

- **DIRECTION** — do not trade it. The only supported cell is 08:00 **on a
  high-volume bar**, and it has not survived multiplicity correction. **CANDIDATE.**
- **EXIT** — confidence genuinely higher than ~76% suggests; it holds at every
  hour, not only at 07:00.
- **EXISTENCE** — volume expansion and structure breaks are related, so an
  event is more likely when both are present. It explains the 74%; it does not
  raise it.

---

## 5. The visual channel

One generated 4-panel HTML carries the visual load during the session.

| Panel | Draws | Read it for |
|---|---|---|
| **price** | blue line, red triangle-down markers on spike minutes | leg highs — where a fade would trigger |
| **volume** | bars, spike minutes marked | EXISTENCE — is a spike printing *now* |
| **spike ratio** | ratio line, hour-slot baseline | which minute is genuinely unusual for its time of day |
| **recurrence** | per-window bars across the population | which published window you are inside |

**Verify the render, never the JSON.** Headless Chrome → PNG → `vision_analyze`,
then quote what is actually visible. The same HTML rendered twice is
byte-identical, so an unchanged byte count proves a refactor was
behaviour-neutral.

**The honesty rule:** every band is a *published rate*. If it is not in a
report, it does not go on the chart. The chart draws the reports; it never
becomes a competing source of truth.

---

## 6. What does not transfer from the previous session

The derivation behind every rule — including the six trades and their P&L —
stays in `../2026-10-01/`. This folder carries the **rule**, not the receipt:

- the individual trades, their entries, exits and P&L
- scorecard rows measured on 09-15 and 09-16
- the NT export CSV
- the per-session outcome narrative

**Transferable and kept here:** the four values, the seven rules that cost
money, the call format, and the confidence vocabulary.

---

## 7. Do not rebuild these

Six attempts, six negatives — all in `reports/07_00am_opening_index.md` §8.

| Attempt | Result |
|---|---|
| step count, window-wide | P=0.598 — chance |
| step count, event-anchored | 0/17 — definition never fires |
| two-step V, consumption-gated | 17/17 at every rung, P=1.000 — degenerate |
| two-step V, magnitude-gated | 13/17 flat, P=0.613 — no break |
| `2_SAME` state | 0/15 **by construction** — pivot legs always alternate |
| shape ladder | ✅ **shipped** — `07_00am_opening_index.md` §1 |

**Why:** pivot legs alternate by construction, so "two same-direction legs"
cannot exist as a shape, and counter-legs retrace at median ratio 0.98. The
distribution has no boundary to find. Building a taxonomy here cannot work.