# REPLAY PREDICTION PROTOCOL — 2026-10-01

**Location:** `07-09am_open/docs/prediction_protocol/2026-10-01/`
**Section:** 07–09am (`TradingTools/miniend/scripts/07-09am_open/`)
**Population:** 17 usable NQ sessions (2026-07-30 → 2026-09-15)
**Times:** UTC only. **Prices:** points. **Every rate ships numerator + denominator.**

## Purpose

Answer one question, and nothing else:

> **For each visible movement on the graph, what did the reports already know
> about it — before it happened?**

This is **not** a coaching session. The outcome of each test session is known
to the user in advance. That is the point: it makes the session free ground
truth for measuring whether the reports have *forward* value.

## Why the outcome being known matters

Every cross-day rate in this section was computed with the test day **inside
the sample**. A rate like `13/17` is therefore true and worthless as a
prediction. The only way to know whether a finding has forward value is to
stand at a locked clock, state a call, then unlock and score it.

**So the two questions are always separate, and both are recorded:**

| | Question | Source |
|---|---|---|
| **A** | What does the report say happened? | report row, any tool |
| **B** | What could the report have said *in advance*? | only fields with a forward rate |

A claim only moves the score if it survives B.

## Roles

| Who | Does |
|---|---|
| **User** | plays trader: declares the date, walks the clock forward, states direction, levels, magnitude, and the falsifier |
| **Agent** | plays analyst: answers ONLY from locked bars and existing report sections, cites the source of every claim, and never reveals the actual outcome until the user asks for it |

The agent's job is not to be right. It is to be **traceable**: every claim
cites either a locked bar or a named report section.

## The loop

1. **Declare** the date. Verify bars exist for it before anything else.
2. **Lock** the clock at the user's stated time. Query with a hard
   `bucket <= LOCK` filter and print the last bar's timestamp so the lock is
   verifiable. **Never** `ORDER BY bucket DESC LIMIT N` without the `<=`.
3. **Answer** in this fixed order, one block per turn:
   1. **DIRECTION + confidence** — and state plainly if there is none
   2. **LEVELS** — specific, each with the reason it matters (VWAP, session
      extreme, round number, measured band)
   3. **MAGNITUDE** — the size band and its source row
   4. **REPORT EVIDENCE** — the rate, its denominator, and whether it is
      flagged structural
   5. **FALSIFIER** — what observation would prove the call wrong
4. **Score.** The user calls the next time; unlock to it, reveal, score.
5. **Log** the call in `CASES.md` before advancing.

## Scoring

```text
CORRECT     direction AND level both as predicted
PARTIAL     one right, one wrong
WRONG       direction opposed
IRRELEVANT  the call did not apply to what happened
NO CALL     nothing predicted — a recorded gap, not a win
```

An unscored guess counts in neither direction. **A prediction that was never
written down was not made.**

## The four dimensions

Every case is scored on all four, because a trade needs all four and they fail
independently.

| Dimension | Question | Where the section stands |
|---|---|---|
| **EXISTENCE** | Will something move at all? | strongest — recurrence windows carry real rates |
| **DIRECTION** | Which way? | **weakest — treat as null outside the 08:00 high-volume cell** |
| **SIZE** | How far, in points? | median published; a *band* is not |
| **EXIT** | When to take profit? | best measured — consumption is the section's real edge |

## Rules the agent must not break

1. **Never reveal the outcome** before the user asks. Not in the bars, not in a
   hint, not in the ordering of which section is quoted.
2. **Never quote a rate without its denominator**, and never quote a
   round-hour rate without the structural caveat.
3. **Never mix tools in one number.** `event_french_market_v4` anchors at
   07:07 on 09-15; `start_of_hour` anchors at 07:04. The same leg reads 37.3pt
   or 30.0pt depending on the file. Pick one tool per trade.
4. **Never promote a pattern because it worked on the day under test.** One
   day is an observation; promotion needs a counter and a null across all 17,
   then survival on days nobody tuned it against.
5. **"Not tracked" is a complete answer.** INVENTORY §2 is quoted, not
   improvised around. Filling a documented gap with a guess is the failure this
   protocol exists to prevent.
6. **Score honestly, including what the reports got wrong.** A record that
   only collects hits teaches nothing.
7. **THE REPEATABILITY GATE — check recurrence before coverage.** A movement
   enters the audit only if it recurs on **≥2 distinct sessions** within a
   declared tolerance, with a leg ≥10% of the section's own range, **in either
   direction.** If it does not recur it is a **unique movement**: excluded, and
   recorded as such. Never grade a one-off as a report failure — there is
   nothing to have missed. Full definition: [`PLAN.md` §1b](PLAN.md).
8. **TOLERANCE IS A LADDER, never one value.** Report ±2 / ±5 / ±10 min
   together. The spread is the finding: recurs at all three = a shape, not a
   clock; recurs at ±10 only = suspect boundary inflation.
9. **DEDUCTIONS COME FROM REPORTS, NOT FROM THE ANSWER KEY.** Event definitions
   come from the reports' own vocabulary — range-table clusters,
   `start_of_hour` anchors, recurrence windows. The test day's per-session bars
   are used **only to score the outcome**, never to define the event or support
   a deduction. Precise bars for the day under test are the answer key; using
   them to define what counts as an event flatters the reports and inverts the
   test.
10. **Direction is excluded from the gate on purpose.** The section has
    established direction is null outside the 08:00 high-volume cell, so a
    recurrence test that required matching direction would return zero rows and
    prove nothing.

## Correcting the first audit pass

Rule 9 invalidates how Cases A–J were derived. The movements were split by
reading precise 1-minute bars for 2026-09-15 — the answer key — and only then
were the reports asked whether they covered them. **That is backwards**, and the
cases must be rebuilt:

| Step | Uses | Never uses |
|---|---|---|
| **1. Define** the event | the report's own vocabulary: a range-table cluster, an anchor, a recurrence window | per-session bars |
| **2. Gate** it | recurrence across 17 sessions at ±2/±5/±10 | per-session bars |
| **3. Score** it | per-session bars for the test day | — |

**Consequence for Case D.** It was recorded as the session's coverage gap. Under
rule 7 the first question is not "which report should cover this?" but **"does
it recur?"** If the 07:24→07:36 grind has no cross-day counterpart, there was
nothing to track and Case D is **not** a limiting factor. Only a *recurring*
movement with no report row is a gap.

**Consequence for the tally.** The earlier `FULL 5 · PARTIAL 4 · NONE 1` counts
coverage of movements that may not recur, and cannot be cited until each passes
the gate.

## Secondary verification

A known day also tests the tooling. After the session, re-run the section's
per-session tool and check every field the reports claim for that date against
the bars. **A field that disagrees is a bug in the report** — and a cross-session
aggregate cannot catch it, because a rate can be right on average while one
day's row is wrong.

## Files in this directory

| File | Holds |
|---|---|
| `README.md` | this protocol |
| `PREDICTIVE_SCORECARD.md` | the four values of one trade, and the 10-session tracker |

**Archived 2026-10-03** → `../../.retired/20261003_213000/` (recoverable):
`PLAN.md`, `CASES.md`, `REPORT_TEMPLATE_CHANGES.md`, `OPENING_STRUCTURE_STEPS.md`,
`TWO_STEP_V.md`, `TWO_STEP_V_MAGNITUDE.md`, `SHAPE_LADDER_06_55_07_15.md`,
`Intro.md.txt` — all eight superseded by
`reports/07_00am_opening_index.md` §8, which records the six negative results
and the reason they are impossible.

## Related

- `../INVENTORY.md` §2 NOT TRACKED · §3 verified facts · §5 START-OF-HOUR · §6 alignment
- `../FEATURE_MATRIX.md` — what can be borrowed, and from where
- `../../reports/07-09am_spike_measurements.md` — the population report under audit
- `../../../findings/pre_london_latest.json` — per-session raw tool output (JSON evidence; no human-readable report)