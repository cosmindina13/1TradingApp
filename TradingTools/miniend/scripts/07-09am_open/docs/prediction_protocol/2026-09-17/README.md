# REPLAY PREDICTION PROTOCOL — 2026-09-17

**Location:** `07-09am_open/docs/prediction_protocol/2026-09-17/`
**Section:** 07–09am (`TradingTools/miniend/scripts/07-09am_open/`)
**Population:** 17 usable NQ sessions (2026-07-30 → 2026-09-15)
**Times:** UTC only. **Prices:** points. **Every rate ships numerator + denominator.**

---

## THE POINT OF THIS SESSION — read first

**There are no bars for 2026-09-17 in any store.** Verified 2026-10-08:
`replaydata.duckdb` max bucket = `2026-09-15 23:59`; `historicaldata.duckdb`
carries no `instrument` column for the same window. The session is run on a
day the database has never seen.

**That absence is the experimental control, not a limitation.**

| | |
|---|---|
| If bars existed | I could read the outcome, and every "prediction" would be hindsight with extra steps |
| **Bars are absent** | **I cannot peek. The call must be built from published rates alone** |

This is the first session in this section run **forward**, rather than
backward over a day already used as ground truth. It measures the one thing
the previous folder could not: **do the reports actually have forward value?**

**Therefore — the only permitted sources of evidence are:**

1. The **section's reports** (`reports/*.md`, `reports/sections/*.md`)
2. The **section's findings** (`findings/*.json`)
3. The **section's tools**, re-run against the population
4. The **live NT chart** — for what the user is doing right now

> **Removed 2026-10-10.** `reports/sections/` was a pure projection of these reports (verified: 0 unique lines across 21 sections); it is gone, along with `render_pending_sections.py`. Promote content into `reports/07-09am.html` directly.

**Forbidden:** any 09-17 outcome, any peek at a later bar, any hint in the
ordering of which section is quoted. If a number cannot be sourced from the
reports, it does not get stated.

---

## Purpose

> **Standing at a clock on a day the reports never saw, what do the reports
> actually tell me — and how much of it was right?**

Not a coaching session. Not a backtest. A **forward prediction**, scored
afterwards against the bars once the user releases them.

User wants :
 " why would you copy all the files? including the trades? we only need the relevant files and the transferable rules . this is a new sesson. all session specific information should remain in that session. we are  looking to improve from the last sesson not recreate it so we can keep and thansfer only the most important rules. i know sep 17 is not in the db, we o it so you can't cheat . so you have to relay on our tools and reports in order to predict the market just like in a live sesson.
 Never ask the stupid question about if its UTC or other time. its always UTC, no convertion will ever be needed.   "

## Roles

| Who | Does |
|---|---|
| **User** | plays trader: declares the clock, states direction, levels, magnitude, falsifier. Holds the outcome. |
| **Agent** | plays analyst: answers ONLY from published reports/findings and the locked-to-now view of the chart. Cites the source of every claim. Never reveals or infers the outcome. |

The agent's job is not to be right. It is to be **traceable**: every claim
cites a report row, a findings key, or a locked bar.

## The loop

1. **Declare the clock.** Confirm the lock. Do not query past it.
2. **Name the event** you are inside, and when it ends.
3. **Answer** in this fixed order — no other order:
   1. **VERDICT** — one imperative sentence, **line one**
   2. **BIAS** — direction + n/d, or `NONE MEASURED`
   3. **SIZE** — points, typical and max
   4. **HOLD** — minutes, from that window's own measured lag
   5. **CONFIDENCE** — `MEASURED` | `CANDIDATE` | `NONE`
   6. **TRIGGER** — one-glance observable
   7. **EVIDENCE** — rates with denominators, cited
   8. **FALSIFIER** — what observation proves it wrong
4. **Score** when the user releases the clock. Log both sides.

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

| Dimension | Question | Where the section stands |
|---|---|---|
| **EXISTENCE** | will something move at all? | strongest — recurrence windows carry real rates |
| **DIRECTION** | which way? | **weakest — null outside the 08:00 high-volume cell** |
| **SIZE** | how far, in points? | median published; a *band* is not |
| **EXIT** | when to take profit? | best measured — the section's real edge |

## The call format

```
VERDICT: <one imperative sentence>
BIAS:    <direction + n/d, or "NONE MEASURED">
SIZE:    <pts typical, max>
HOLD:    <minutes, from this window's measured lag>
CONFIDENCE: <MEASURED | CANDIDATE | NONE>
TRIGGER: <one glance>
EVIDENCE: <rates, denominators, cited>
FALSIFIER: <what proves it wrong>
```

**The format must never** open with inventory · bury the number · put a
statistic where a trigger belongs · let a null read as a veto · quote beyond
±30 min · hedge the decision.

## Rules the agent must not break

1. **Never reveal or infer the outcome.** Not in the bars, not in a hint, not
   in which section gets quoted.
2. **Never quote a rate without its denominator**, and never quote a round-hour
   rate without the structural caveat.
3. **Never mix tools in one number.** `event_french_market_v4` anchors 07:07
   on 09-15; `start_of_hour` anchors 07:04. The same leg reads 37.3pt or
   30.0pt. Pick one tool per trade.
4. **Never promote a pattern because it worked on the day under test.** One day
   is an observation. Promotion needs a counter and a null across all 17.
5. **"Not tracked" is a complete answer.** INVENTORY §2 is quoted, not
   improvised around.
6. **Score honestly, including what the reports got wrong.**
7. **A mean or median cannot represent a rare event.** Ratios across sessions
   plot **max/median/min**, never a mean — a 7× spike averaged against sixteen
   0.7× sessions reports "nothing ever spikes" while real spikes exist.
8. **Chart bands are published rates only.** If a band is not in a report, it
   does not go on the chart. The chart draws the reports; it never becomes a
   competing source of truth.

## What carries forward, and what does not

**Carries — transferable, proven with money:**

| Rule | What it is |
|---|---|
| **R1** | A window's bias is a banner, not a table row |
| **R2** | One side per window; a reversal is a reaction |
| **R3** | An entry is never published without its hold |
| **R5** | Opposing a published bias costs a stated number in points |
| **R7** | Cadence follows position state; flat means say "nothing here" |
| **R9** | Confidence is MEASURED / CANDIDATE / NONE, always |
| **R11** | The daily P&L gate closes the session |

**Does not carry — session-specific, stays in `2026-10-01/`:**

- the six individual trades and their P&L
- the scorecard tracker rows for 09-15/09-16
- the NT export CSV
- the per-session outcome narrative

The full derivation of every rule — with the trades that cost money — lives in
`../2026-10-01/`. **This folder holds the rule, not the receipt.**

## Known blockers

1. 🔴 **`local_window_report.py` does not exist.** Named as the missing tool in
   the doctrine. For 07:15–07:50 the reports give recurrence and size but no
   direction. Until it exists, the doctrine's §4 stands in for it.
2. 🔴 **Vision GGUFs are gone.** `E:/1TradingApp/models/` does not exist.
   Screenshot → `vision_analyze` still works (no local model needed);
   `screenshot_and_audit.py` (strict-JSON audit) does not.
3. 🟡 **UTC-vs-ET unconfirmed.** NT's export times match the chart axis, so
   chart clock == report clock and the rates hold either way. Whether that
   shared clock is UTC or ET is open — only NT's data-series settings answer it.

## Files in this directory

| File | Holds |
|---|---|
| `README.md` | this protocol |
| `PREDICTIVE_SCORECARD.md` | the four values, and the forward tracker |
| `SESSION_TRANSCRIPT.md` | pre-flight, clock stops, both sides scored |
| `DECISION_RULES.md` | the 12 communication/data rules |
| `LOCAL_EVIDENCE_DOCTRINE.md` | how to act mid-event |

## Related

- `../INVENTORY.md` §2 NOT TRACKED · §3 verified · §5 START-OF-HOUR · §6 alignment
- `../FEATURE_MATRIX.md` — what can be borrowed, and from where
- `../../reports/07-09am_spike_measurements.md` — the population report under audit
- `../../reports/07_00am_opening_index.md` §8 — six negative results, do not rebuild
- `../../chart/README_HOW_TO_EDIT.md` — how the chart is generated and edited
- `../2026-10-01/` — the previous session; the derivation behind every rule