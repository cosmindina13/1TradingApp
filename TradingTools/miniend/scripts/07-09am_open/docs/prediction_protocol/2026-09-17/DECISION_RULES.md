# DECISION RULES — communication & data presentation

**Origin:** 2026-10-03, derived from the 07–09am session tracked in
`../2026-10-01/` (the derivation, trades and P&L stay there)
**Purpose:** rules, not prose. Each one is checkable in one glance at the
moment it matters. Each was written because following it would have changed
a real outcome.

---

## THE FORMAT — how every call opens

```
VERDICT: <one imperative sentence>
BIAS:    <direction + n/d, or "NONE MEASURED">
SIZE:    <pts typical, max>
HOLD:    <minutes, from this window's measured lag>
CONFIDENCE: <MEASURED | CANDIDATE | NONE>
```

**The verdict is sentence one, always.** No preamble, no event inventory, no
caveats before the decision. A reader who stops after line one still has the
right answer.

---

## R1 — A WINDOW'S DIRECTIONAL BIAS IS A BANNER, NOT A TABLE ROW

When a window carries a directional lean, it is **the first line of the call**,
in bold, with its denominator. Never row 4 of a comparison table.

> **07:49–07:55 is UP-leaning: 12/14 sessions.**
> Do not short here.

**Why:** the 86%-UP window was shorted because the number existed only in my
table, third from the bottom. A buried number is not a warning.
*(Derivation: `../2026-10-01/DECISION_RULES.md` R1.)*

## R2 — ONE SIDE PER WINDOW

**You may not take the opposite side inside the same named window** unless a
**new** trigger fires and is named as such.

You went **long 07:52:41 → lost, short 07:54:27 → lost more.** 106 seconds
apart, opposite directions, same window. Two losses, one reflex.

**Reversal is not a signal. Reversal is a reaction.** If you want the other
side, say *"new trigger:___"* and I will re-rate the window from scratch.

## R3 — HOLD LENGTH IS PART OF THE ENTRY

Never publish an entry without its hold. **The edge is the hold.**

In the session that produced this rule, the **two longest holds were the two
best trades** and the worst loss was a short hold on the wrong side. Length and
direction are **separate axes** — you need both.

Publish the hold with the entry, in minutes, from that window's own lag.
*(Per-trade derivation: `../2026-10-01/SESSION_TRANSCRIPT.md`.)*

## R4 — LOW RECURRENCE + STRONG BIAS = FRAGILE. SAY SO.

| recurrence | bias | verdict to publish |
|---|---|---|
| 12/14 | UP 86% | **but only 7/17 sessions have this window at all** |
| 13/17 | — | ✅ tradeable window |
| 5/17 | — | ❌ do not trade |

**A strong lean measured on few days is not an edge — it is a small sample.**
Publish both numbers together or neither.

## R5 — OPPOSING THE BIAS COSTS A STATED AMOUNT

If you enter against a published bias, the agent must state the expected
adverse excursion **in points**, before you commit:

> You are shorting an 86%-UP window on 7 sessions.
> Historical adverse excursion on this window: **~34 pt**.
> Confirmed?

Naming the cost is the whole job. Silence reads as endorsement.

## R6 — THE 5-QUESTION BRIEF BEFORE EVERY ENTRY

The user answers these in text; I read them from the chart in seconds.

1. **Has a leg high printed?** when
2. **Direction into the high**
3. **Volume on the peak bar** — heavy or light
4. **Price now vs that high**
5. **Window I'm in, and its bias**

If any answer is unknown, **that is a NO TRADE** — not a guess.

## R7 — CADENCE IS SET BY POSITION STATE, NOT BY COMFORT

| state | check-in |
|---|---|
| inside a named event, no trigger | **3 min** |
| trigger fired, position open | **1–2 min** |
| flat, nothing forming | 5–10 min |
| moved against you | **immediate, no waiting** |

You were told at 07:51 the window was 7/17 sessions and it chopped 20 minutes.
**A flat agent should say "nothing here" and mean it.**

## R8 — FLAG THE DECAY OUT LOUD

When move size halves, **say so as a headline** — it ends the session:

> 08:56–08:59: **5/17 days, mean 15.6 pt, max 22.**
> The section is dying. Nothing worth entering.

## R9 — CONFIDENCE MUST BE ONE OF THREE WORDS

| word | meaning | example |
|---|---|---|
| **MEASURED** | survives correction, cross-day | consumption 0/2/14, n=331 |
| **CANDIDATE** | significant but failed multiplicity | 08:00 UP 13/15 — **fails Bonferroni** |
| **NONE** | null, do not trade | section-wide direction 48.5% |

**"13/15 = 86.7%" without the word CANDIDATE is a misrepresentation.**
The 08:00 cell is a *prior to size against*, not an edge to bet.

## R10 — ARTIFACT vs SIGNAL, EVERY RATE

A rate of **16–17/17** is usually structural. Real signals read **13–15/17**.

> 08:00 volume 17/17 — ⚠️ **round-hour artifact.** Real = 13–15/17.
> Trade the window (07:55–08:01, 13/17), not the 17/17.

## R11 — THE DAILY P&L GATE

| trigger | action |
|---|---|
| Loss ≥ 2× the day's best win | **FLAT. No new positions.** |
| Two consecutive losses in one window | **that window is closed for the day** |
| Any loss taken *against a published bias* | **treat as tuition, not a trade** — stop for that window |

A loss taken against a published bias, immediately after a flip loss, is
exactly the sequence this gate exists to break. **The gate would have closed
that window and preserved most of the day.**

## R12 — SCORE THE AGENT TOO, EVERY TIME

A transcript that records only the user's misses is a defence file. Log:
entry trigger delivered?, hold published?, bias warned?, minutes wasted on
irrelevant context?

---

## THE SEVEN THAT MATTER MOST

If only seven survive:

1. **R1** — bias is the first line, bold, with n/d
2. **R2** — one side per window, no unprompted flips
3. **R3** — never publish an entry without its hold
4. **R5** — opposing a bias costs a stated number in points
5. **R7** — cadence by state; flat means say "nothing here"
6. **R9** — MEASURED / CANDIDATE / NONE, always
7. **R11** — daily P&L gate closes the session

---

## WHAT THE FORMAT MUST NEVER DO

- **Open with inventory.** No "here are the windows" before the verdict.
- **Bury the number.** A lean in a table row is not a warning.
- **Present a statistic where a trigger belongs.** "High is in and price
  turned" beats "median consumed 100%".
- **Let a null read as a veto** — null direction changes the *entry*, it does
  not cancel the *trade*.
- **Quote beyond ±30 min.** A distant signal dressed as support is worse than
  silence.
- **Hedge the decision.** Three readings = three decisions. Pick one, publish
  the falsifier.