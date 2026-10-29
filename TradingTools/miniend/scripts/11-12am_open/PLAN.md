# PLAN — 11–12am event library

**Status:** events specified by observation (`what_i_noticed.md`), not yet built.
**Created:** 2026-09-26 UTC
**Supersedes:** the Phase 1–3 scaffold plan. Phases 1–2 below already ran as probes;
their results are recorded here as the baseline.

## 0. Probe results already obtained (2026-09-26)

Data source is `replaydata.duckdb`, **not** `historicaldata.duckdb`.
`historicaldata` holds only 2 days (07-27, 07-28) for hour 11 and zero
full-coverage 15s days. `replaydata` holds 17 days with **full** 1-min and 15s
coverage for hour 11, and full 10:00–13:00 1-min coverage. 17 days, all NQ.

Two of the days the user names as examples — **2026-09-03 and 2026-09-04** — have
no data at all in the 10:00–13:00 window. Every other named day (08-12, 08-13,
08-14, 08-17, 08-19, 09-01, 09-02) is present. Those two need ETL before they can
confirm or refute anything.

### E1 — volume spike at 11:00 — **SUPPORTED**
11:00 bar volume ÷ mean(10:55–11:00): min 0.73, median **1.57**, max 3.42.
`>=1.3x` on **13/17** days, `>=1.5x` on **10/17**.
A 4-day minority does not spike. The detector must report a no-spike outcome.

### E2 — V / reverse-V — **PARTIALLY SUPPORTED, threshold-sensitive**
Split 11:00–11:10 into two 5-min halves, midpoint at 11:05. With a 6pt flat band:
`REV_V` 10, `V` 3, `FLAT` 4, `MIXED` 10 (n=17).
Only 13/17 classify as a clean V-shape at all. Direction is skewed reverse-V but
n=17 makes that a description, not a bias. **This is `OPEN_FH`/`OPEN_SH` from
09–10am with the 09:00 anchor moved and the flat threshold re-set to 6pt.**

### E3 — box after the V — **NOT YET MEASURED**
Defer. Depends on E5 (need the zigzag legs first to define "flat for 3–6min").

### E4/E5 — 11:20 trap and 11:30 news — **THE STRONGEST SIGNAL IN THE HOUR**

10-minute displacement grid, 17 days, net points per slot:

| Slot UTC | median net | mean abs | mean path |
|---|---:|---:|---:|
| 11:00–11:10 | -3.8 | 12.6 | 10.8 |
| 11:10–11:20 | +0.8 | 11.1 | 9.9 |
| **11:20–11:30** | **+10.2** | 10.6 | 10.0 |
| 11:30–11:40 | +2.0 | 10.9 | 10.3 |
| 11:40–11:50 | +3.5 | 11.2 | 10.3 |
| 11:50–12:00 | +2.5 | 11.0 | 9.4 |

**11:20–11:30 is the only slot with a directional bias**, median 10.2pt against a
~11pt mean absolute move in every other slot. Price goes *somewhere* on a schedule
in that one slot. This is the strongest clock-locked finding in the section and it
corroborates the user's 11:17–11:23 acceleration note.

Zigzag leg count per session is entirely threshold-driven and must be reported as a
ladder, never a single number:

| Reversal threshold | min | median | max | mean |
|---|---:|---:|---:|---:|
| 6 pt | 31 | 57 | 60 | 51.4 |
| 8 pt | 11 | 42 | 60 | 41.1 |
| 10 pt | 3 | 30 | 57 | 31.8 |
| 12 pt | 0 | 22 | 55 | 24.6 |
| 15 pt | 0 | 10 | 41 | 14.5 |
| 20 pt | 0 | 4 | 24 | 7.4 |
| 25 pt | 0 | 0 | 12 | 2.6 |

The user's "basic level" (movements at :00/:10/:20/:30/:40/:50 ±3min) is
achievable at roughly the 15–20pt reversal threshold, where the hour resolves into
4–24 legs. At 10pt it is 30 legs — noise. **The threshold is the calibration
decision and it is the first thing to settle.**

### E6 — 12:00 — **SUPPORTED, and it is a session-level event, not an 11–12am one**

| Slot UTC | median net | mean abs | median vol × trailing 30min |
|---|---:|---:|---:|
| 11:30–11:40 | +2.0 | 10.9 | 0.94 |
| 11:40–11:50 | +3.5 | 11.2 | 0.95 |
| 11:50–12:00 | +2.5 | 11.0 | 0.94 |
| **12:00–12:10** | **+5.2** | **14.5** | **1.91** |
| 12:10–12:20 | -2.8 | 13.9 | 1.04 |

**12:00–12:10 carries 1.91× normal volume while the entire preceding hour runs at
0.94–0.95×.** The largest mean absolute move of any 10-min slot (14.5pt). There is
a genuine event at 12:00 UTC and it announces itself with volume, which is
detectable and not a guess.

The user's question "do we know what type of market opens or closes at 12am" —
answer: **nothing scheduled opens or closes**. 12:00 UTC is 08:00 ET, mid-New
York morning, and CME equity index futures trade ~23h. The spike is a *market*
event, not an exchange one. Do not name it after a session boundary.

### E7 — 11–12am movement gets consumed — **SUPPORTED, 9 of the user's own examples confirm**

Definition tested: extreme reached during a 10:40–11:00 build (≥20pt), then the
fraction of that build retraced by 12:00–12:25. n=16 (one day had no qualifying
build).

| Retracement | Days | Rate |
|---|---:|---:|
| >=50% | 14/16 | 88% |
| >=70% | 13/16 | 81% |
| >=80% | 11/16 | 69% |
| >=100% | 11/16 | 69% |

Median retracement **126%** — the typical outcome is not "retraced" but *overshot*,
i.e. the market goes past the pre-11:00 origin. 9 UP / 7 DOWN builds, so no
directional skew. Only 2026-09-15 is the real exception at 27%.

**Anchor sensitivity — the single most important caveat on E7.** The same question
asked with a different anchor gives a different answer:

| Anchor | Question | Result |
|---|---|---|
| 10:40–11:00 build extreme | fraction of the *build* retraced by 12:25 | **11/16 (69%)** fully retraced |
| 11:00–12:00 displacement sign | does the *hour* flip sign after 12:00 | **7/17 (41%)** sign flip |

Mean |11:00–12:00| = 25.8pt vs mean |12:00–12:25| = 34.4pt, so the post-12:00
move is *larger*, not smaller — which is why a sign-flip test is a poor instrument
here. E7 is real **as stated by the user** (the 11–12am move is consumed relative to
the pre-11:00 build), and weak if restated as "the hour reverses". Do not let a
later detector quietly swap the anchor and inherit the weaker number.

**This is the most actionable finding in the section**, and it reframes the hour:
11:00–12:00 is best modelled as a *disposable* move whose significance is decided
after 12:00, not as an independent hour. It is also a scope change — the detector
needs 10:00 and 12:25 data, so it does not belong to an "11–12am" window at all.

## 1. The structural decision this forces

Events E1–E6 are **within** the hour and belong to this section. **E7 is not** —
its window is 10:40–12:25. Two options:

- **Option A — keep E7 in this section**, rename the section's scope to
  "11:00–12:00 plus its resolution window". Cheap, but the section name lies.
- **Option B — E7 becomes a section-owned module with its own scan window**,
  configured in `section_config.py` like everything else, documented in the README
  as crossing the section boundary. The algorithm is a retracement/extreme
  detector and belongs in `shared/` — it is clock-free.

Recommend **B**. The user chose to note E7 here; nothing stops the *detector* being
shared and the *observation* being recorded in this section's docs.

## 2. Build order

Ordered by evidence strength, cheapest-first, so each step is independently useful
and a failure costs little.

| # | Build | Why now | Threshold status |
|---|---|---|---|
| **1** | **Zigzag leg detector** in `shared/structure.py` | Everything in E3–E5 depends on it. The threshold ladder above is the calibration artefact. | Needs a decision: 15pt or 20pt |
| **2** | **10-min anchor grid report** | Already computed, clock-free, zero new logic. Publishes E4 and the "match time not size" principle. | No threshold — pure partition |
| **3** | **12:00 event detector** (volume ratio ≥1.5× + displacement) | 1.91× is a wide margin; near-zero false-positive risk. Independent of E1–E5. | Wide margin, effectively set |
| **4** | **E7 retracement detector** in `shared/` | Highest trading value, already validated 88%/69%. Needs 10:00 + 12:25. | 20pt build floor + retracement bands |
| **5** | **11:00 volume-spike detector** | 13/17 at 1.3×. Simple. | 1.3× / 1.5× both defensible |
| **6** | **V / reverse-V** | Reuse 09–10am `OPEN_FH`/`OPEN_SH` grammar, re-anchor to 11:00. 13/17 clean. | 6pt flat band, `status: unvalidated` |
| **7** | **E3 box-after-V** | Needs legs from step 1 to define "flat 3–6min". | Deferred by design |
| **8** | **11:20 acceleration** | The 11:20–11:30 bias is real but the *acceleration* sub-claim (11:17–11:23) is untested. Test before building. | Deferred pending test |

Steps 1–5 need no new data. Only E7 needs the widened window, and two named
example days need ETL.

## 3. Gates before any of it is called a finding

- **n=17 < 30.** Every number above is descriptive. No recurrence claim.
- **Rate needs numerator AND denominator.** Done in this document throughout.
- **Threshold sensitivity must be published, not just the chosen value.** The
  zigzag ladder is the model.
- **A zero is a result.** 4/17 days have no 11:00 volume spike; 3/17 have no
  qualifying build for E7; 4/17 show no clean V.
- **Named example days are a check, not a sample.** Seven of the user's nine named
  days appear in the 16-day E7 table with high retracement, which is corroboration.
  It is not independent evidence and must not be counted as such.

## 4. Answers to the user's questions

**"Should we use random days to measure accuracy, or is that confusing?"**
Neither. Random days are exactly right for *calibration* — you need days that were
not chosen because they looked like the pattern, or you will fit the noise. What
is confusing is using named days to *validate*. So: calibrate the zigzag threshold
and the flat bands on random days, then check the named days as a falsification
test. If a named day fails, that is information about the detector, not about the
market.

**"Do we know what opens at 12am?"** No. Nothing scheduled. See E6.

## 6. Decisions taken from `what_i_noticed.md` (2026-09-26, user)

| Event | Decision |
|---|---|
| E1 11:00 volume spike | BUILD |
| E2 V / reverse-V | BUILD (6pt band, publish mixed rate) |
| E3 box after V | **FOLD INTO zigzag** — not a separate detector. It is the "zig-pause-zag" leg pattern. |
| E4 11:17–11:23 acceleration | **REMOVED** — user verdict: "not an event", it is the box/zigzag caught at a different scale |
| E5 11:20–11:30 | BUILD as displacement, naming left open (zig-zag / ladder / wave are all acceptable) |
| E6 12:00 | BUILD |
| E7 consumption | BUILD, shared detector, boundary-crossing window |
| Cause of 11:30 move | **OUT OF SCOPE.** User: "if it's not easy to find out what it is we can just ignore it, the market movements is what we care". Do not build a news-calendar detector. Measure the movement only. |

User's naming note: "some call it zig-zag, others call it a ladder if it's 2-3
steps in one direction, others call it a wave if it gets larger. Naming is not
important as long as we can measure it." — **The section should use ONE internal
term and note the synonyms once.** Recommend `leg` (already the term in
`shared/structure.py`) with a glossary line: *leg — also called zig-zag, ladder,
or wave depending on scale.*

## 7. Two findings that constrain the build

### 7a. The 10-minute grid is NULL — do not build it

The user's "basic level" test was: do zigzag turns land on :00/:10/:20/:30/:40/:50
±3min? Measured on-grid rates, all 17 days:

| Threshold | On-grid | Rate | Chance rate |
|---|---:|---:|---:|
| 10 pt | 383/541 | 71% | 70% |
| 15 pt | 180/246 | 73% | 70% |
| 20 pt | 87/126 | 69% | 70% |

A ±3min window covers 7 of every 10 possible offsets, so **chance alone produces
70%.** All three measured rates sit on top of it. There is no evidence the turns
prefer a 10-minute grid. This does not *disprove* the user's observation — their
grid may be a chart-reading artifact of where they chose to look — but as a
*measurement* it is empty. **Do not build the anchor-grid detector.** The
10-minute *displacement* grid (E5) is a different and valid thing; that one stands.

### 7b. The 11:20–11:30 effect is magnitude, not direction

Correcting the earlier reading in this document. Close-to-close, 5-min slots:

| Slot | median | up | dn | flat |
|---|---:|---:|---:|---:|
| 11:15 | -3.0 | 5 | 12 | 0 |
| 11:20 | +3.2 | 9 | 8 | 0 |
| **11:25** | **+6.2** | **11** | 6 | 0 |
| 11:30 | -2.5 | 7 | 10 | 0 |
| 11:35 | -2.2 | 8 | 9 | 0 |

11:25 has the largest median and mean absolute move, but **11/17 up is 65% — barely
above a coin flip.** The median is positive because a few large up days pull it,
not because the slot reliably goes up. So E5 must be specified as a
**displacement-magnitude** detector, not a directional one. Claiming "11:25 goes up"
would be wrong and the raw counts prove it.

### 7c. 1-minute zigzag legs are degenerate

Leg size distribution, hour 11 only:

| Threshold | legs/session | median leg size | p25 |
|---|---:|---:|---:|
| 10 pt | 30 | **0.0 pt** | 0.0 |
| 15 pt | 10 | 1.5 pt | 0.0 |
| 20 pt | 4 | 3.9 pt | 0.0 |

At least a quarter of all legs have **zero net displacement** — the detector is
splitting on wicks, not on movement. Multi-leg structure does persist (≥3 legs on
14–17/17 days at 12–20pt), so zig-zag is real, but the leg *measurement* is not
yet sound. **Consequence: the first calibration task is suppressing wick-legs, not
picking a threshold.** Candidate rules: require the leg extreme to hold for ≥2
bars, or measure leg size as high-to-low range rather than close-to-close.

## 8. Overlap — measured, and it changes the architecture

Events are not independent. Measured, n=17:

| Pair | Result | Meaning |
|---|---|---|
| 11:00 volume spike vs hour displacement | spike ≥1.5× → median +0.8pt; spike <1.5× → median **+6.8pt** | **The 11:00 event suppresses the hour.** Nearly 9pt difference. |
| 11:20 direction vs 12:00 direction | same sign 9/17 (53%) | **No relationship.** Coin flip. |

**Consequence:** E1 becomes **step 1 of the pipeline** — a gate, not a parallel
detector. Every downstream measurement is reported conditioned on spike/no-spike,
with both denominators. E5 does *not* lead into E6; do not chain them.

## 9. Revised build order

| # | Build | Note |
|---|---|---|
| 1 | **11:00 spike gate** | promoted. Conditions everything downstream |
| 2 | **Zigzag legs, wick-suppressed** | 7c first, then threshold ladder |
| 3 | **12:00 volume event** | widest margin, independent |
| 4 | **E7 retracement** | shared, boundary-crossing, anchor locked to build extreme |
| 5 | **11:20–11:30 displacement** | magnitude only, never direction |
| 6 | **V / reverse-V** | 6pt band, publish mixed |
| ~~7~~ | ~~anchor grid~~ | **dropped — 7a, null result** |
| ~~8~~ | ~~E3 box~~ | **folded into 2** |
| ~~9~~ | ~~E4 acceleration~~ | **removed by user** |



## 10. Decisions round 2 + validation (2026-09-26, user)

### 10.1 Scope decisions (user, authoritative)

- **E7 stays INSIDE the 11:00–12:00 frame.** Rationale given: before 11:00
  "it can mean anything, nothing is confirmed"; after 12:00 "it's too late to
  act". The deduction and the decision both happen in-frame. **Consequence:** the
  10:40–11:00 build is *unconfirmed context* and must be reported separately from
  in-frame evidence, never merged into an in-frame rate. The retracement
  *resolution* window (to 12:25) is the one exception and is user-sanctioned.
- **Cause of the 11:30 move: user does not care. Dropped entirely.** No
  news-calendar check, no external-cause note. Not in scope, not a question.
- **Zigzag is the PRIMARY object.** All its 2×, 3× variations (the "pause" in
  zig-pause-zag) are in scope, not a secondary refinement. E3 is inside it.
- **L2 / resistance levels: DEFERRED by user** — "add it as a variable once we
  have the basic done and its accurate". Recorded here so it is not lost.
- **Priority for the zigzag: duration, count ("abound"), and location** — not
  size. Size is secondary and must be adjustable, not hard-coded.

### 10.2 We DO have L2 — verified, for the later phase

`bars_1min` and `bars_15sec` both carry `bid_price_0`, `ask_price_0`, `spread`,
`spread_bps`, `weighted_mid`, `bid_depth_0_5`, `ask_depth_0_5`,
`book_imbalance_0_5`. **Fully populated in hour 11: 1020/1020 1-min rows and
4080/4080 15-sec rows have book data.** No ETL needed. Deferred per user, but the
data is there and no migration is required when the time comes.

### 10.3 CONSUMPTION — CORRECTED 2026-09-26. Earlier numbers were inflated.

**This section supersedes 10.3's original claim of "65% opposing, 141% overshoot".
Those figures were produced by a faulty measure and are withdrawn.**

The original test compared the *net displacement* of 11:00–11:30 against the net
displacement of 11:30–12:00. That is the wrong instrument: a large continued trend
plus a partial giveback nets out to "same sign", so the test systematically hides
consumption. Three methods, same 17 days, same question — "is the 11:00–11:30 move
given back?":

| # | Method | Result | Measures |
|---|---|---:|---|
| 1 | net-displacement sign flip (11:00-11:30 vs 11:30-12:00) | 8/17 (47%) | end-to-end net only — **weakest** |
| 2 | adverse excursion from the 11:30 close, out to 12:00 | 12/17 (71%) | the actual claim |
| 3 | same, out to 12:25 | 13/17 (76%) | the actual claim, wider window |

**Method 2/3 are correct; method 1 is not.** But method 2 has its own defect that
the per-day table exposes: it divides giveback by the move size, and 7 of 17 days
have a near-zero 11:00–11:30 move (min 0.5pt). A 0.5pt move that gives back 2pt
scores "5000% consumed". Those days are meaningless in a ratio test.

**Corrected result with a 10pt minimum-move floor — n=10, the honest sample:**

| Move size floor | n | >=50% given back | >=100% (consumed) | median giveback |
|---|---:|---:|---:|---:|
| 0 pt | 17 | 15/17 | 12/17 | 246% |
| 5 pt | 11 | 9/11 | 6/11 | 101% |
| **10 pt** | **10** | **8/10** | **5/10** | **91%** |
| 15 pt | 6 | 5/6 | 3/6 | 91% |
| 20 pt | 5 | 4/5 | 2/5 | 80% |

**At a 10pt floor: 8/10 days (80%) give back at least half the 11:00–11:30 move
within hour 11, and 5/10 (50%) fully consume it. Median giveback 91%.**

The effect is real and directionally exactly as the user described. It is
**weaker than first reported and never as strong as "predictable".** n=10 after the
floor, from 17 candidate days. Per the user's own >=3-distinct-days rule this
clears the bar; per the n>=30 recurrence gate it does not. **Do not quote 65% or
141% in any report.**

`section_config.py` must carry `CONSUME_MIN_MOVE_PTS = 10.0` as a named parameter
and every consumption rate must publish its own denominator and its floor.

### 10.4 "Legs get longer after 11:30" — NOT SUPPORTED as a general rule

Leg duration, 11:00–11:30 vs 11:30–12:00:

| Threshold | 11:00–11:30 median | 11:30–12:00 median |
|---|---:|---:|
| 10 pt | 1 min | 0 min |
| 15 pt | 1 min | 1 min |
| 20 pt | 1 min | 1 min |

**No change at any threshold.** The user's Aug-18 example showed 2 movements
after 11:30 against ~10min legs before — that is a property of *that day*, not of
the window. Do not encode "legs lengthen after 11:30" as a rule. Leg *count* per
half-hour may still differ (untested); duration does not.

### 10.5 Revised primary object

The section's central measurement is now **legs within 11:00–12:00**, with:

- **wick-suppression** as the first calibration task (see 7c) — mandatory, since
  ≥25% of legs currently have zero net displacement;
- **duration** and **count** as primary outputs (user priority);
- **size** as a secondary, adjustable parameter, never a fixed threshold;
- **pause detection** (the flat middle of zig-pause-zag) as a first-class field
  from the start, not a later addition;
- **zone attribution** — every leg tagged EARLY_LEG / LATE_LEG per `section_config.py`;
- conditioning on the **11:00 spike gate** (step 1) for every reported rate.

## 11. Anchor choice and forward horizons (2026-09-26)

### 11.1 10:40 is a good anchor — and the evidence says it is near-optimal

Build-window start varied, consumption measured to 12:25, all 17 days:

| Anchor | n qualifying | >=70% retraced | >=100% | median retracement |
|---|---:|---:|---:|---:|
| 10:20 | 17 | 11 | 9 | 137% |
| 10:30 | 17 | 12 | 10 | 119% |
| **10:40** | **16** | **13** | **11** | **126%** |
| 10:45 | 15 | 12 | 12 | 153% |
| 10:50 | 11 | 8 | 8 | 186% |

10:40 sits at the top of the >=70% column with a healthy denominator (16 of 17).
Later anchors (10:45, 10:50) show higher percentages but **collapse the
denominator** — 10:50 drops to 11 days because most sessions have no >=20pt build
in those 10 minutes. An early anchor measures the *build*; a late anchor measures
*how big the last little push was*, which is a different and less useful quantity.

**User's position confirmed: 10:40 is sufficient, and earlier movement does not
need to be captured.** Going back further (10:20, 10:30) adds no signal — it just
lengthens the window. `section_config.py` anchor = 10:40.

### 11.2 Forward horizons — consumption completes early

Fraction of the 11:00–11:30 move given back, by clock (no floor, n=17 — see 10.3 for
why the unfloored ratio is unreliable at the tail):

| By | median | >=50% | >=100% |
|---|---:|---:|---:|
| 11:40 | 101% | 12/17 | 9/17 |
| 11:50 | 218% | 15/17 | 12/17 |
| 12:00 | 246% | 15/17 | 12/17 |
| 12:30 | 391% | 16/17 | 13/17 |
| 13:00 | 480% | 16/17 | 13/17 |

**Most of the consumption happens by 11:50 — inside the frame.** The 12:30 and 13:00
horizons the user asked about add only 1 additional day each, and the median
keeps climbing only because later adverse excursions inflate the ratio on
near-zero-move days. **Practical conclusion: the decision horizon the user
described (deduce in-frame, act by 12:00) is supported, and extending the
measurement to 12:30/13:00 is low value.** The 10:40–11:00 build plus the in-frame
legs is sufficient to characterise the setup; 12:30/13:00 should be a *separate
later section*, not an extension of this one.

## 12. Legs-first — YES, correct, and it is the only defensible order

The user asks whether to build the zigzag (legs) first and the rest after.
**Yes**, for four reasons that are measurable rather than stylistic:

1. **The other events are not independently measurable.** E2 (V/reverse-V) and
   E3 (box) are both *defined* in terms of legs — a V is two legs, a box is
   leg-pause-leg. Building them before legs means building them twice.
2. **Legs are the only primitive that is unconditional.** Every other finding in
   this plan is a *rate conditioned on something* (on the 11:00 spike gate, on a
   >=10pt move, on a clock slot). Legs exist on every day, so they are the only
   detector with a denominator of 17 that needs no precondition.
3. **The wick-leg defect blocks the others.** >=25% of legs currently have zero
   net displacement. Until that is fixed, any pattern built on legs inherits the
   noise. It is a prerequisite, not a parallel task.
4. **The section's stated purpose is timing.** The user's own priority — duration,
   count, location, "match the time rather than the size" — is precisely what a
   leg detector outputs. The other events answer questions the user has already
   deprioritised (cause, V-vs-reverse-V classification).

**Build order therefore becomes:**

| # | Build | Blocking? |
|---|---|---|
| 1 | **Leg detector + wick suppression** | blocks 2, 3 |
| 2 | **11:00 spike gate** (conditioning for all rates) | blocks nothing, but every rate needs it |
| 3 | **Consumption**, anchored to legs, 10pt floor | depends on 1 |
| 4 | **12:00 volume event** | independent |
| 5 | **11:20–11:30 displacement magnitude** | depends on 1 for leg attribution |
| 6 | **V / reverse-V** (2-leg pattern) | depends on 1 |
| 7 | ~~box~~ / ~~anchor grid~~ / ~~acceleration~~ | folded in, null, removed |
| — | L2 resistance layer | deferred by user |

## 13. Current build state

**BUILT — 5 of 5 tools, wired behind `run_section.py`.** This section is no
longer a plan awaiting implementation; it is a working library. (An earlier
revision of this section said "Nothing is built yet." That was true on
2026-09-26 and was left stale for a month — corrected 2026-10-27.)

| Tool | Stage key | Report |
|---|---|---|
| `event_1100_opening` — four-phase 11:00 event | `opening` | `event_1100_opening.md` |
| `event_1100_consumption` — Event 7 | `consumption` | `event_1100_consumption.md` |
| `event_1100_structures` — **structure authority** | `structures` | `event_1100_structures.md` |
| `event_1100_smc` — trend continuation vs turn | `smc` | `event_1100_smc.md` |
| `event_1100_ladder` — atom census (superseded) | `ladder`, `ladder_ab` | `event_1100_ladder.md` |

`run_section.py` is the ONE entrypoint; `--check` verifies evidence freshness.
See `README.md` for the run commands.

**The caveats above still govern and are not retired by the code existing:**

- **10.3 — the consumption measure was corrected.** The original
  net-displacement instrument and its 65% / 141% figures are **withdrawn**.
  Do not quote them.
- **7a — the 10-minute anchor grid is a NULL result.** Do not build it.
- **7b — the 11:20–11:30 effect is magnitude, not direction.**
- **n = 17–20.** Every rate in every report is descriptive. No recurrence claim.

**Built ≠ calibrated.** Every threshold remains a first estimate, and every day
measured so far is a *named* example day — falsification only, never calibration
(§4).

## 14. Related documents

- `what_i_noticed.md` — the user's observations, verbatim, authoritative
- `README.md` — section operating guide
- `KNOWN_ISSUES.md` — defects and how to retarget these detectors to another window
- `../09-10am_open/docs/INVENTORY.md` — donor event identifiers
- `../docs/FEATURE_MATRIX.md` — shared-vs-local classification rules
