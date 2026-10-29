# LOCAL EVIDENCE DOCTRINE — how to act mid-event

**Written:** 2026-10-03 · **Why:** at 07:03 on 2026-09-16 I quoted the 08:00
cell and a 57-minute-out table to a user standing inside a live event. Wrong
frame, wrong cadence, wrong order.

---

## 1. THE RULES

### R1 — LOCAL HORIZON. 15–30 minutes. Never further.

**You are trading the next 15–30 minutes. So may the evidence be.**

A number about 08:00 is not evidence for 07:03. It is context at best. When
asked "what now", every figure quoted must have a clock inside ±30 min of the
user's current position. Anything beyond that is background and is labelled
as such or dropped.

**Why it matters:** a distant signal looks like support and isn't. Quoting a
far-off finding at a user mid-event is how a 50% call gets dressed up as an
80% one.

### R2 — NAME THE EVENT YOU ARE INSIDE, FIRST

Before any number, answer:

> **What structured event am I currently inside, and when does it end?**

This section has named windows with published distributions. Standing inside
one, its rows are your evidence. Outside one, say so plainly.

| event | window | when it applies |
|---|---|---|
| **07:00 opening shape ladder** | 06:55–07:15 | at 07:03 **you are inside this** |
| pre-London event | 06:45–07:50 | peaks 06:45–07:48 |
| start-of-hour anchors | 07:00, 08:00 | ±0/±2/±4 min of the hour |
| spike+break clusters | 6-min bands | per the range table |

**At 07:03 the correct opening line is:** *"You are inside the 06:55–07:15
opening window. Its distribution is X. It ends at 07:15."*

### R3 — THE CADENCE. 3 MINUTES, NOT 7.

**Default update interval while inside a live event: ~3 minutes.**

| state | cadence |
|---|---|
| inside a named event, no trigger yet | **3 min** |
| trigger fired, managing an open position | **1–2 min** |
| flat, nothing forming | 5–10 min |
| between events | 15+ min |

**Why 3:** the section's own median leg is 8 bars and median band 11 bars. At
1-min resolution a 3-minute gap is ~⅓ of a leg — tight enough to catch the
peak, loose enough that the user isn't narrating ticks. My "wait until 07:10"
was 7 minutes: two whole legs. Wrong cadence, invented from nothing.

### R4 — ENTRY RULE BEFORE CAVEATS. ALWAYS.

Order is fixed:

1. **Action** — do this / don't do this
2. **Trigger** — the observable that fires it
3. **Evidence** — the rates, with denominators
4. **Falsifier** — what proves it wrong

Caveats last. The 07:03 call buried the trade under three hedges. Three people
reading it would get three different conclusions.

### R4b — TRIGGER BEFORE STATISTIC

**A trigger is an observation you can make in one glance.**

- ✅ *"a leg high is in and price has turned down from it"*
- ❌ *"median consumed 100.0% across 331 legs"*

A statistic is evidence. A trigger is an instruction. Lead with the instruction.

# 2. WHY THE 07:03 CALL FAILED — the compositing error

Two facts. I read them separately:

| fact | how I used it |
|---|---|
| `DIRECTION ~50%` | "no side" |
| `EXIT76–88%`, `0/2/14` | "not yet" |

Composed, they are one instruction: **something moves in this window and it
does not survive.** Direction being unknown doesn't remove the trade — it
changes the **entry**. Enter late, on the high. Exit on the give-back.

**A null metric is not a veto. It relocates the trigger.**

**Three defects, all mine:**

1. Facts read separately, not composed → null read as "no trade"
2. Missing price levels used as licence to withhold → the trigger needs *a
   high to exist*, not a price level
3. Caveats before the trigger → the user had to extract the trade themselves

**One more, from this thread:** quoting 08:00 at a user at 07:03. The 08:00
cell is 57 minutes out. Under R1 it should not have been quoted as evidence.

# 3. THE TRIGGER TABLE

The 07:03 trade, written correctly. **Local only — everything inside ±30 min.**

| step | clock | action |
|---|---|---|
| 1 | now → **07:10** | **no action.** Named window (06:55–07:15) is live and incomplete |
| 2 | **~07:10** | **high has printed** → trigger |
| 3 | ~07:10 | **enter**, side chosen by leg direction |
| 10 | **07:20** | **partial at ~50% retrace** |
| 12–16 | from high | **full exit** · median turn **08:06** |
| — | — | **stop:** price extends past the leg high (the 11.8% HELD) |
| — | — | **no-trade:** no high by **07:15**, the window's own edge |

**Note the cadence column.** 07:10 trigger, 07:20 partial, 07:20–07:26 full
exit. Everything resolves inside 26 minutes of the trigger. You are never
waiting on evidence that lives an hour away.

**Direction at the trigger is NOT a coin flip once a high exists** — it's an
observation. Not a published rate. Not the null. An observation.

**And this is what composition actually looks like:** "wait for the high, then
take the side the give-back pays." Wait for the high, then take the side the
give-back pays.

# 4. OPEN QUESTION

**Does the stored evidence support 15–30 min local decisions?**

Named windows exist (§2 R2). Median leg 8 bars, band 11. But **no tool
currently outputs "given where I am at 07:03, here is the distribution for
07:03–07:33."** That is a real gap. A `local_window_report.py` covering
±15/±30 min around any clock, pulling spike rates, leg size, consumption
grade, and give-back clock, is the missing piece.

Until it exists, the doctrine above is what stands in for it.