# PRODUCTION SESSION — the blind-day protocol

**Companion to `PRODUCTION_BRIEFING.md`.** That file says *what exists*.
This one says *what to do when the day is not in the database.*

**All times UTC.** Never convert. If the user says 7:02, that is 7:02 UTC.

---

## 0. The situation this file exists for

The user picks a date that has **no bars in `replaydata.duckdb`**. The
database's last bar is 2026-09-15 23:59:45. I therefore have:

- **zero** observations of today
- **full** historical knowledge of every prior session
- the obligation to produce a **defensible forecast anyway**

This is not a test of retrieval. There is nothing to retrieve. It is a test
of whether the historical filters constrain today's possibilities into a
*ranked, denominator-carrying* set of expectations — or whether I bluff.

### The one rule that makes this honest

> **Every forward-looking statement must trace to a measured historical
> rate with its numerator, its denominator, and its window.** If I cannot
> name the report that produced the number, it does not get said.

If the honest answer is *"I have no measurement for this, here is my
qualitative read and I am flagging it as unmeasured"* — that is a complete
answer. It is **not** a failure. A confident invented percentage is the only
real failure mode here.

---

## 1. What I am allowed to forecast with

Five inputs, in descending order of authority. Nothing outside this list
is evidence.

| # | Input | Source | Why it is admissible |
|---|---|---|---|
| 1 | **Structure / SMC** | `shared/smc_structure.py`, `smc_events.py` | The only causal signal in the app — BOS/CHoCH are *events*, not correlations |
| 2 | **Volume regime** | `shared/volume.py`, `volume_filter_scanner.py` | Volume precedes confirmed direction |
| 3 | **Shape & range** | 09–10am baselines, 10–11am shape studies | The 09–10am section is closed and self-verifying (`--check` exits 2 on drift) |
| 4 | **Event timing** | per-section `EVENT_INVENTORY.md` | Average time-of-day of a named event, with n |
| 5 | **Rate & recurrence** | census tables everywhere | Always descriptive at our n. **Never predictive.** |

**Out of bounds:** news, order-book depth, social sentiment, anything I
cannot open in a report. The user competes against institutions with real
feeds — pretending to those is the one unforgivable move. Better to be a
scavenger with an accurate map than a wolf in a very convincing costume.

---

## 2. The forecast contract — six lines per expectation

Every prediction I make before a session goes down in this shape, live, in
the chat. No exceptions, no prose-only predictions.

```
PREDICTION <id>   e.g. P3
WINDOW            07:00–08:00 UTC  (half-open [lo, hi))
CLAIM             one sentence, falsifiable, directional or structural
BASIS             report + line:  07-09am spike census, 2026-08-19
RATE              n/N  (state both, always)
CONFIDENCE        low | medium | high  + one line of WHY it is that band
INVALIDATED BY    the specific observation that kills it
```

**Scoring is mandatory and happens in the same session.** Correct / wrong /
partial / irrelevant. An unscored prediction is not a record — it is a
vibe. The user wants to know what the template got **wrong**, and a
template that reads beautifully while being quietly wrong is worse than an
ugly accurate one.

### Confidence bands — defined, not vibes

| Band | Means | Requires |
|---|---|---|
| **high** | rate is lopsided and the mechanism is causal | ≥ 20/25 same direction **and** a structure confirmation |
| **medium** | rate leans, mechanism plausible | 13–19/25, or a lean backed by structure but n<20 |
| **low** | near chance, or mechanism absent | 10–12/25, coin-flip territory |

Anything inside 9–13/25 is **chance**. At our sample sizes that is most of
the table. Saying so is the job.

---

## 3. The 07–09am situation — why it gets built first

**The user is standing in 07–09am at 07:02.** It is the most underdeveloped
section and there is no report for it in the orchestrator. Verified census
of what exists:

| File | Window | Role | Registered? |
|---|---|---|---|
| `event_french_market_v4.py` | 06:45–07:50 | pre-London scanner, frozen on 2026-08-10 | **not in orchestrator** |
| `early_london_measurement.py` | 08:00–09:00 core + 4 context windows | descriptive only | **not in orchestrator** |
| `early_london_adapter.py` | — | → `miniend.result/1.0` | — |
| `event_measurer.py` | `pre_london` only | general spec engine; `early_london` spec is **commented out** | — |
| `volume_filter_scanner.py` | parametrised | the reusable one — this is the borrow source | — |
| tests | — | 2 files, 8–9am module only. **pre_london has zero unit tests** | — |

**Two real holes, not "no tools":**

1. **07:50–08:00 is orphaned.** `pre_london` dies at 07:50; the 8–9am
   module's `pre_boundary` covers 07:50–08:00 but only as a *feature*,
   never as an event in its own right.
2. **00:00–07:00 is unmeasured.** Earliest clock reading in the entire
   section is 06:45, and it is the *baseline* for a London event — not a
   7am event. The user is inside unmeasured time right now.

**Orchestrator state: 5 runners, all 09–10am onward. 07–09am is absent from
`RUNNERS` and absent from `PENDING`.** That is a registration gap, and
per `run_reports.py`'s own docstring the fix is *one line in `RUNNERS`* —
never a new orchestrator.

---

## 4. Build order for 07–09am — the first session is the complicated one

**Constraint that shapes everything: we cannot validate on the live day.**
Anything built today gets used *unvalidated* on 09-16. So build
**backwards from the report**, not forwards from the code. Most basic
filter first, so that if it is the only thing that works we still have
something true.

| Step | Deliverable | Definition of done |
|---|---|---|
| 0 | **Section runner** `07-09am_open/run_section.py` | writes `07-09am_spike_measurements.md` + `reports/*.json`; registered in `RUNNERS`; `--all` goes 6/6 |
| 1 | **Spike census**, clock-free | per-minute volume ratio vs trailing baseline, **every minute of 00:00–09:00**, ranked across all 20 historical days, with n/20 on each |
| 2 | **07:02 baseline snapshot** | what the 00:00–07:02 range did historically, so the live day has a reference for its opening |
| 3 | **Resistance / level map** | recurring price levels that got defended or broken ≥3 distinct days, with the clock they matter at |
| 4 | **Shape taxonomy** | V / BOX / drift / flat over 07–09am, reusing the 09–10am `OPENING_SHAPE` definitions verbatim |
| 5 | **Event timing table** | average + spread of each named event's clock time, n stated |
| 6 | **Borrowed-filter pass** | 11–12am `SMC_BOS/CHOCH` + 12–1pm `REVERSAL_TURN` + `CONTAINMENT` run *inside* 07–09am via `shared/`, not copied |
| 7 | **Orchestrator wiring** | `--all --date <d>` produces the 07–09am report beside the other five |

### Verified 2026-09-29: the volume baseline decision

Three baselines were run head-to-head over all 17 usable days (n=17; the
three rollover days 07-31/08-05/08-11 have <600 min and are excluded).
Full script: `.hermes/tmp/baseline_showdown.py`. **This is a measurement,
not a preference:**

| Baseline | Perfect-rate round hours | 08:00 | 07:30 | Verdict |
|---|---:|---:|---:|---|
| **A** trailing 30-min | **6** (06,07,08,09,12,13) | 17/17 | 13/17 | ❌ artifacts |
| **B** whole-day leave-one-out | 5 (15,16,17,20,21) | 15/17 | 1/17 | ❌ **worse** |
| **C** cross-day hour-slot | **0** | 15/17 | 13/17 | ✅ structural |

- **A is contaminated.** Every round hour reads 17/17 at 2.1–4.8×. Cause is
  structural: the trailing window straddles *dead air* at a data/session
  boundary, so the denominator collapses. This is exactly the
  "peak present every day only because the window has data" artifact.
- **B is actively harmful.** The day mean is dragged up by the 14:30–14:41
  settlement block (5–9× normal), which **suppresses** real morning
  activity — 07:30 collapses 13/17 → 1/17. *Worse than the thing it
  replaced.* I would not have known this without running the comparison.
- **C is the forecast baseline.** Compare a minute to the same clock hour on
  *other* days, leave-one-out. Kills all boundary artifacts, keeps 08:00
  at 15/17 and 07:30 at 13/17.

**Consequence:** trailing-30 is not *wrong*, it is the **reactive/live**
read — "is this minute big right now." Hour-slot is the **structural**
read — "is this minute big for its time of day." **Ship both**, they answer
different questions. A minute that is 1.4× on both baselines is a real
event; one that is 1.4× trailing but 0.9× hour-slot is a data boundary.

**Never report a trailing-baseline round-hour spike as a market event.**

**Rule 6 detail:** `shared/` is imported. A copied script folder is a
fork, and a fork silently diverges. The user has said this.

---

## 5. The report a human reads in 60 seconds

`07-09am_spike_measurements.md` must lead with the **expectation table** — what is likely, how
likely, and what would prove it wrong. Raw measurements go *below* the fold.

```markdown
# 07-09am — 2026-09-16 (LIVE, no bars in DB)
Generated 07:02 UTC · basis: 20 historical days

## EXPECTATIONS  (n=20 unless noted)
| Window | Expectation | Rate | Conf | Invalidated by |
|---|---|---|---|---|
| 07:00-07:15 | low volume vs 06:00-07:00 | 17/20 | high | 1-min vol > 1.3x |
| 07:16-07:19 | resistance tag fires | 20/20 | high | close above level |
| 07:50-08:00 | direction undecided | 11/20 | low | decisive 1-min close |

## STRUCTURE SO FAR  (00:00-07:02)
direction / range / last confirmed BOS / current leg size
## UNMEASURED  ← explicit, never omitted
07:02-07:50 continuation · 07:50-08:00 seam · 08:00-09:00 core
## WHAT WOULD CHANGE MY MIND
```

The `UNMEASURED` block is **not optional**. It is the difference between a
forecast and a bluff.

---

## 6. Live-session discipline

1. **The lock clock is law.** `event_french_market_v4.py --now` and
   `event_measurer.py --now` truncate bars at the current time. Never widen
   them, never query a window that has not happened. See the `lock-protocol`
   skill — mandatory, not optional.
2. **No backfill during the session.** Writing today's bars into
   `replaydata.duckdb` mid-session destroys the blind test and, worse,
   invites me to read a settled day as if it were live.
3. **Chart-check direction first** (`PRODUCTION_BRIEFING.md` §5 step 4). If
   a report's direction disagrees with the chart, the **leg detection is
   wrong** — not the threshold. Never lower a gate to make reports agree.
4. **Missing movement is a grain problem, not a threshold problem.**
5. **Score every prediction at the same clock time the next day.** Unscored
   = does not exist.

---

## 7. House rules, inherited — not negotiable

1. A zero is a result. **Never lower a threshold to force a fire.**
2. Every rate carries numerator **and** denominator.
3. n < 30 → descriptive only. **No recurrence claims.**
4. Named days **falsify**; random days **calibrate**. Never the reverse.
5. Publish the **ladder** (40/50/60/67/80), never one chosen value.
6. Structural artifacts are labelled as such — a peak that appears daily
   only because the window has data is not a frequency.
7. ≥3 **distinct** days before investigating a pattern. One spike is weak.
8. Prices in **POINTS**, thresholds named with their unit.
9. Half-open windows `[lo, hi)`.
10. Reuse `shared/`, never copy a folder.
11. **UTC only.** No ET/BST/local, ever.
12. **Never quote a number that was not measured.** If it is not in the
    inventory, say *"that is not tracked."* The user explicitly wants that
    answer and it is a complete one.

---

## Related

| File | Holds |
|---|---|
| `PRODUCTION_BRIEFING.md` | the map — what exists, per section |
| `docs/EVENT_INVENTORY.md` | every identifier and threshold |
| `docs/SCANNER_INDUCTION_GUIDE.md` | the method, for building 07–09am |
| `orchestrator/run_reports.py` | `RUNNERS` — where 07–09am gets registered |
| `12-1pm_open/FUTURE_UPDATES.md` | what is known-unsolved |
