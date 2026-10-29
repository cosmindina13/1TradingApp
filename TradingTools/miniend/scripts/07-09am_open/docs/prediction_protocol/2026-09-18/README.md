# REPLAY PREDICTION PROTOCOL — 2026-09-18

**Location:** `07-09am_open/docs/prediction_protocol/2026-09-18/`
**Section:** 07–09am · **Population:** 17 usable NQ sessions (2026-07-30 → 2026-09-15)
**Times:** UTC literal · **Prices:** points · **Every rate ships numerator + denominator.**

> **No bars exist for 2026-09-18.** Verified: `replaydata.duckdb` max bucket
> = `2026-09-15 23:59`. That absence is the **experimental control** — I cannot
> read the outcome, so the call must be built from published rates alone.
> This is the first session in the section run **forward** rather than backward
> over a day already used as ground truth.

---

## Target for this session

**The 07:00 opening event.** It carries the section's strongest recurrence
window — buildup `15/17` (88.2%), volume recurrence 06:53–07:01 `15/17`.

**What the measurement says about it today** (full ladder in
`PREDICTIVE_SCORECARD.md` §2):

| Dimension | Standing | Verdict |
|---|---|---|
| EXISTENCE | `15/17` | ✅ **MEASURED** |
| SIZE | median 118.0t | ✅ **MEASURED** |
| EXIT | consumption median 100%, `0/16` HELD | ✅ **MEASURED** |
| **DIRECTION** | base rate `9/17` (52.9%) | ⚪ **NONE** |

**A conditional directional filter was tested today and rejected.** Pre-event
drift looks useful at a 15-min lookback (`6/9` vs `3/8`, p=0.009) but
**reverses sign** as the window lengthens and **fails Bonferroni** (best raw
0.0090 vs threshold 0.00417). It is a **CANDIDATE**.

**So the 07:00 trade is a FADE, not a directional bet:** something moves, and
it does not survive. The side is not knowable — and today's evidence says so
loudly.

---

## Roles

| Who | Does |
|---|---|
| **User** | trader: declares the clock, states the call, holds the outcome. Manages playback speed. |
| **Agent** | analyst: answers ONLY from published reports/findings plus the live chart. Cites the source of every claim. Never reveals or infers the outcome. |

**Traceability is the job, not being right.** Every claim cites a report row,
a findings key, or a locked bar.

## Permitted evidence

1. Section **reports** — `reports/*.md`, `reports/sections/*.md`
2. Section **findings** — `findings/*.json`
3. Section **tools**, re-run against the population
4. The **live NT chart** — what the user is doing right now

> **Removed 2026-10-10.** `reports/sections/` was a pure projection of these reports (verified: 0 unique lines across 21 sections); it is gone, along with `render_pending_sections.py`. Promote content into `reports/07-09am.html` directly.

**Forbidden:** any 09-18 outcome; any peek past the lock; any hint in which
section gets quoted. **A single session's bar path is never evidence** — only
population rates are. *(Learned the hard way in the 09-17 warmup.)*

## The loop

1. **Declare the clock.** If playback is running, the lock is void — pause it.
2. **Name the event** and when it ends.
3. **Answer in this order, no other:** VERDICT → BIAS → SIZE → HOLD →
   CONFIDENCE → TRIGGER → EVIDENCE → FALSIFIER
4. **Score** when the user releases the clock. Log both sides.

## Scoring

```text
CORRECT     direction AND level both as predicted
PARTIAL     one right, one wrong
WRONG       direction opposed
IRRELEVANT  the call did not apply to what happened
NO CALL     nothing predicted — a recorded gap, not a win
```

**"NO CALL" is a recorded gap, not a win.** An unscored guess counts in
neither direction. **A prediction that was never written down was not made.**

## Rules the agent must not break

1. **Never reveal or infer the outcome.**
2. **Never quote a rate without its denominator**, nor a round-hour rate
   without the structural caveat.
3. **Never mix tools in one number** — `event_french_market_v4` anchors 07:07
   on 09-15, `start_of_hour` anchors 07:04; the same leg reads 37.3pt or 30.0pt.
4. **Never promote a pattern because it worked on the day under test.**
5. **"Not tracked" is a complete answer.** INVENTORY §2 is quoted, not
   improvised around.
6. **Score honestly, including what the reports got wrong.**
7. **A mean or median cannot represent a rare event** — plot max/median/min.
8. **Chart bands are published rates only.**
9. **Every conditional must survive a ladder.** If it flips sign across
   window definitions, or fails multiplicity, it is a **CANDIDATE** and is not
   traded. *(Learned in this session's pre-flight.)*

## Operational rules

| | |
|---|---|
| **Timezone** | **UTC literal.** Never convert. The playback panel is the authoritative clock — it *states* the time. Axis labels are spaced and never resolve a time. |
| **Playback speed** | At 20x, 3 playback-minutes ≈ 9 real seconds. **Pause before asking** — a lock on a running clock is void. |
| **Current price** | The **black box / ATM panel only**. The **blue box is VWMA** and can never anchor a call. If they disagree, say so. |
| **Capture** | `vision/capture_nt.py`, screen-surface grab. NT8 is WPF + DirectComposition; `PrintWindow` misses the bars. **Chart must be topmost.** |

## What transfers, and what does not

**Carries:** the seven rules that cost money (R1, R2, R3, R5, R7, R9, R11),
the call format, the confidence vocabulary, the UTC-literal rule, the
five-box model, pause-to-lock.

**Does not carry:** every clock stop, marker, P&L and method defect from
`../2026-09-17/` and `../2026-10-01/`. Those stay with their sessions. **This
folder holds the rules, not the receipts.**

## Known blockers

1. 🔴 **`local_window_report.py` does not exist.** For 07:15–07:50 the reports
   give recurrence and size but no direction.
2. 🔴 **Vision GGUFs are gone.** `E:/1TradingApp/models/` does not exist.
   Screenshot → `vision_analyze` works; `screenshot_and_audit.py` does not.
3. 🟡 **UTC-vs-ET** — *resolved for this session*: the user stated NT's clock
   is UTC and no conversion will be performed.

## Files

| File | Holds |
|---|---|
| `README.md` | this protocol |
| `PREDICTIVE_SCORECARD.md` | four values, the 07:00 event test, forward tracker |
| `SESSION_TRANSCRIPT.md` | pre-flight, clock stops, both sides scored |
| `DECISION_RULES.md` | the 12 communication/data rules |
| `LOCAL_EVIDENCE_DOCTRINE.md` | how to act mid-event |
| `NT_SCREEN_READ_CALIBRATION.md` | the five-box model, clock authority, capture facts |