# 07–09am EVENT INVENTORY — what is tracked, and what is not

**Status: AS-BUILT | as-of 2026-10-26**

**Purpose:** so a live session never has to ask *"are we tracking this?"* or
quote a number never measured. **All times UTC.** Half-open `[lo, hi)`.
Prices in **POINTS**. Every rate carries **numerator and denominator**.

**Development state:** 07–09am is UNDERDEVELOPED. Most rows below are *available but
not yet run as a report*. "AVAILABLE" means the shared tool exists and has
been verified importable — it does **not** mean a report exists.

---

## 1. Tracked events and windows

| Identifier | Window | Definition | Threshold / source | Run command | State |
|---|---|---|---|---|---|
| `PRE_LONDON` | 06:45–07:50 | pre-London reference scan: buildup, peak, sell, phase, confidence | `event_french_market_v4.py` internals | `python event_french_market_v4.py --date <d>` | ✅ FROZEN on 2026-08-10 |
| `PRE_LONDON_RESISTANCE` | 07:16–07:19 | resistance tag, 15-sec bars | scanner internal | same | ✅ FROZEN, ⚠️ **0 unit tests** |
| `PRIOR_CONTEXT` | 06:45–07:50 | prior 7–8am context feeding the 8–9am module | RETIRED `early_london_measurement.WINDOWS` | RETIRED `python early_london_measurement.py --date <d>` | ✅ implemented |
| `PRE_BOUNDARY` | 07:50–08:00 | the 10-min seam between pre-London and the 08:00 core | `WINDOWS["pre_boundary"]` | same | ⚠️ a **feature**, never an event in its own right |
| `EARLY_LONDON_CORE` | 08:00–09:00 | the 08:00–09:00 descriptive core | **tool retired 2026-09-30** | — | ❌ superseded by `market_features_30m` |
| `EARLY_LONDON_CONTEXT` | 07:30–09:15 | context window | `WINDOWS["context"]` | same | ✅ implemented |
| `FOLLOW_THROUGH` | 09:00–09:15 | post-core follow-through | `WINDOWS["follow_through"]` | same | ✅ implemented |
| `VOL_SPIKE` | per-minute | volume ≥ `spike_ratio` × mean of prior `baseline_minutes` | `SpikeConfig` 1.3 / 30 min | `shared/spike_recurrence.session_spikes()` | ✅ **SHARED, verified** |
| `RECUR_WINDOW` | clustered | ≥ `min_sessions` **distinct** days within `tolerance_minutes` | `SpikeConfig` 3 days / 10 min | `shared/spike_recurrence.build()` | ✅ **SHARED, verified** |
| `SMC_BOS` | bar-level | break of structure, close-through | `pyvsmc` `break_mode="close"` | `shared/smc_structure.structure_breaks()` | ✅ importable, **no 07–09am report** |
| `SMC_CHOCH` | bar-level | change of character | same | same | ✅ importable, **no 07–09am report** |
| `SWING_HIGH` / `SWING_LOW` | fractal | pivot, `window=2`, `tie="first"` | `pyvsmc` | `shared/smc_structure.swings()` | ✅ importable, **no report** |
| `STRUCT_BOX` / `STRUCT_V` | leg-level | registered give-back vs opposite-direction leg | `shared/smc_events` | `shared/smc_events.analyse()` | ✅ importable, **no report** |
| `CONSUMPTION` | event-level | was the move given back? % + `consumed_at_time` + post-drift | `shared/consumption.measure_wipe()` | `shared/consumption` | ✅ importable, **no 07–09am report** |
| `RETURN_TO_ORIGIN` | leg-level | did price return to the level it left from (a PRICE, not a %) | `shared/returns.return_to_origin()` | `shared/returns` | ✅ importable, **no report** |
| `CONTAINMENT` | section-level | flux / undecided | `shared/returns.containment()` | `shared/returns` | ⚠️ **absolute band, not day-relative** |
| `MINUTE_CENSUS` | per-minute | direction-free, labels nothing | `shared/returns.minute_census()` | `shared/returns` | ✅ importable |

---

## 2. NOT TRACKED — say this out loud, do not fill the gap

| Not tracked | Why | What to say |
|---|---|---|
| **00:00–07:00** | no detector exists. The earliest clock reading in the whole section is 06:45, and it is the *baseline* for a London event | *"that is not tracked"* |
| **07:02 opening conditions** | no snapshot tool. Being built (build-order step 2) | *"we have no 07:02 reference yet"* |
| **Pre-open / overnight levels** | `daily_sessions` has a snapshot but 07–09am never reads it | *"07–09am does not read the overnight table"* |
| **Event LENGTH statistics** | `duration_bars` is emitted per spike but never aggregated into a distribution | *"lengths are recorded per event, not summarised"* |
| **Resistance / level recurrence** | the 07:16–07:19 tag is a scanner field, not a cross-day analysis | *"there is no level-recurrence analysis for 07–09am"* |
| **Value-change (SMC) TIMING distribution** | `structure_breaks` works, but no one has bucketed break times by clock hour | *"we can detect breaks; we have not counted when they cluster"* |
| **Spike → SMC confirmation rate** | the two halves exist; nobody has joined them | *"we can tell you the spike and the break, not yet how often they agree"* |
| **Volume regime by day type** | no FOMC/CPI/NFP tagging anywhere | *"we do not classify days by event"* |
| **Cross-session carryover** | overnight 07:00 start level vs prior close not measured | *"not tracked"* |
| **News / causal trigger** | out of scope **by user decision** | *"we deliberately do not use news"* |
| **L2 / book depth** | data present (940k rows), user-deferred | *"the data exists but nothing reads it"* |
| **1–2:30pm** | deliberately last | *"separate section, not started"* |
| **30-min block grades as a trading input** | the grader at `../../30min_map_prototype/` produces `DIR`/`ACT`/`POS` for 07:00/07:30/08:00/08:30 and they are **documented but deliberately NOT adopted** — its own continuation test is 51.3% vs a null p95 of 56.7%, inside noise, and its link rule forbids a section citing it | *"the 30-min grader exists as a reference table, not as a signal; nothing here trades on it"* |
| **08:00 internal sign-flip as a rule** | measured **13/17 (76%)** that the first and last 10-min sub-scores point opposite ways, but adjacent sub-scores are **not independent samples** and no null has been run | *"the flip rate is a hypothesis, not a rule"* |

---

## 3. Verified historical facts (do not re-derive, do not misquote)

**Population: 17 usable sessions.** 2026-07-31, 08-05, 08-11 are
**excluded** — their bars rolled over into 00:00–04:59, so they contain
overnight data, not an intraday NQ session. 20 distinct dates exist; 17
have a complete session. **Every rate below is /17 unless stated.**

### 3.1 Volume-spike recurrence — `../shared/spike_recurrence.py`, DEFAULT config

Run: `build(bars_by_session, SpikeConfig())`. 742 spikes, 79 recurring
windows, 63 dropped as non-recurring.

| Center | Width | Days | Rate | Mean ratio | Window |
|---|---:|---:|---:|---:|---|
| 09:03 | 6 | 17/17 | 100% | 3.63 | 09:00–09:06 |
| 20:59 | 0 | 17/17 | 100% | 4.96 | 20:59 |
| 06:05 | 10 | 16/17 | 94.1% | 2.32 | 06:00–06:10 |
| 12:04 | 9 | 16/17 | 94.1% | 3.74 | 12:00–12:09 |
| 06:34 | 10 | 15/17 | 88.2% | 2.07 | 06:30–06:40 |
| 06:58 | 8 | 15/17 | 88.2% | 2.42 | 06:53–07:01 |
| **08:05** | **9** | **15/17** | **88.2%** | **4.47** | **08:00–08:09** |
| 13:04 | 8 | 15/17 | 88.2% | 2.24 | 13:00–13:08 |
| 14:33 | 7 | 15/17 | 88.2% | 7.39 | 14:30–14:37 |
| 19:59 | 7 | 15/17 | 88.2% | 1.84 | 19:55–20:02 |
| 10:05 | 10 | 14/17 | 82.4% | 1.81 | 10:00–10:10 |
| 11:04 | 10 | 14/17 | 82.4% | 1.90 | 10:59–11:09 |
| 05:30 | 10 | 13/17 | 76.5% | 1.66 | 05:25–05:35 |
| **07:30** | **1** | **13/17** | **76.5%** | **1.98** | **07:30–07:31** |
| 20:24 | 10 | 13/17 | 76.5% | 1.77 | 20:20–20:30 |

### 3.2 Same tool, STRICT config (ratio 2.0, tolerance 5, min 5 days)

274 spikes, only 12 windows survive. **This is the honest, high-confidence
list.** 08:00 and 07:02 both survive at 2× — they are not marginal.

| Center | Days | Rate | Mean ratio | Note |
|---|---:|---:|---:|---|
| 20:59 | 17/17 | 100% | 4.96 | session reopen boundary |
| **08:00** | **16/17** | **94.1%** | **4.79** | ⚠️ round-hour artifact (see §3.4) |
| 12:00 | 16/17 | 94.1% | 3.99 | ⚠️ round-hour artifact |
| 09:00 | 14/17 | 82.4% | 3.85 | ⚠️ round-hour artifact |
| **07:02** | **13/17** | **76.5%** | **2.71** | ✅ **not** a round hour — genuine |
| 14:32 | 13/17 | 76.5% | 7.90 | settlement block |
| 23:02 | 13/17 | 76.5% | 5.91 | session reopen |
| 13:02 | 11/17 | 64.7% | 2.60 | round-hour artifact |
| 06:01 | 8/17 | 47.1% | 2.67 | round-hour artifact |
| 13:27 | 7/17 | 41.2% | 6.69 | settlement |
| 14:00 | 6/17 | 35.3% | 2.53 | |
| 10:00 | 5/17 | 29.4% | 2.29 | ⚠️ only 5/17 — weak |

### 3.3 The genuine 07–09am candidates — 2026-09-29 reading, SUPERSEDED (see §6.4)

Only **two** survive scrutiny, and only one is clean:

| Time | Days | Rate | Mean ratio | Verdict |
|---|---:|---:|---:|---|
| **07:02–07:05** | 13/17 | 76.5% | 2.71 | ✅ **the one clean signal.** Not a round hour, survives 2× threshold, survives 5-min clustering |
| 07:30–07:31 | 13/17 | 76.5% | 1.98 | ⚠️ plausible, but does **not** survive the strict config |
| 08:00 | 16/17 | 94.1% | 4.79 | ❌ round hour — contaminated (see §3.4) |
| 09:00 | 14/17 | 82.4% | 3.85 | ❌ round hour |

**82 of 742 spikes (11.1%) land in 07:00–09:00.** The section is genuinely
quiet — that is a real finding, not a gap in the data.

### 3.4 ⚠️ The round-hour artifact — read this before quoting any rate

`spike_recurrence` uses a **strictly trailing** baseline. Where the data has
a gap (session boundaries, overnight), the trailing window straddles dead
air, the denominator collapses, and the ratio explodes. Result: **every
round hour reads 15–17/17 at 2.1–4.8×.** 08:00 and 12:00 both read 16/17.

**A perfect rate at a round hour is a data artifact, not a market event.**
The cross-day hour-slot baseline (FEATURE_MATRIX §3, config C) produced
**zero** perfect-rate round hours while preserving 08:00 at 15/17 and 07:30
at 13/17 — i.e. it separates the real part of the signal from the artifact.

**⇒ 07:02 is the only 07–09am reading this pass would stand behind — but read
§6.4 first: it is real only at `spike_ratio>=2.0`, and the section's only
non-null result is the break/spike coincidence, not 07:02.**

---

## 4. What to say when the user points at the live chart

1. **Name the clock.** UTC, exactly as said. Never convert.
2. **Classify the question:** spike? value change? consumption? length?
3. **Quote the row above with its denominator**, or say *"that is not
   tracked"* (§2). Both are complete answers.
4. **Falsification order:** direction first → grain → only then thresholds,
   and publish the **ladder**, never one value.
5. **n=17.** Descriptive only. No recurrence claim beyond what §3 states.

---


---

## RETIRED 2026-09-30 — this list changed

Archived in `.retired/20260930_035333/`, recoverable.

| Was | Why retired |
|---|---|
| RETIRED `early_london_measurement.py` | 4 of 5 windows duplicated `market_features_30m` (06:00–13:00, 17 sessions, same net/range/path/efficiency/volume fields). Only `pre_boundary` 07:50–08:00 was unique, and it was judged not worth a module |
| RETIRED `early_london_adapter.py` | adapter for the above |
| RETIRED `event_measurer.py` | verified byte-identical to `event_french_market_v4.py` |
| `run_section.py` | superseded by `scan_07_09am.py` |
| `tests/test_early_london_*.py` | covered the retired tools |

**Still available, do not rebuild:** `event_french_market_v4.py`,
`volume_filter_scanner.py`, and everything in `shared/`.

**Known gap:** `event_french_market_v4.py` has **no unit tests**, so the
section currently has none.

## Related

| File | Holds |
|---|---|
| `FEATURE_MATRIX.md` | what to borrow, and from where |
| `../../PRODUCTION_SESSION.md` | blind-day forecast contract + confidence bands |


---

## 5. START-OF-HOUR — BUILT 2026-09-30, supersedes the four private copies

| Identifier | Window | Definition | Threshold / source | Run command | State |
|---|---|---|---|---|---|
| `START_OF_HOUR` | anchor −15 → +15 (resolution to +35) | one row per anchor per session: padding, event, leg count, first-bar sign, countermove | `../shared/start_of_hour.py` + `../shared/anchors.py` | `python scan_start_of_hour.py --anchor 08:00` | ✅ **BUILT**, all 6 anchors × 17 sessions = **102/102 COMPLETE** |
| `SOH_LADDER` | ±0 / ±2 / ±4 min | the event may arrive 2–4 min late; all three rungs published | `TOLERANCE_LADDER` in `../shared/anchors.py` | same, `ladder[]` in the JSON | ✅ published side by side, never collapsed |
| `SOH_PARITY` | ~~09:00~~ | **REMOVED 2026-10-10** — the parity harnesses audited *other sections'* legacy tools (09–10am, 11–12am) at anchors outside this section. 07–09am anchors are measured by `START_OF_HOUR` above. | — | — | ~~deleted — not a 07–09am measurement~~ |

**Replaces four duplicated implementations:** the London-open engine that lives in the
09–10am section (still active there for its multi-resolution and normalized sell scan —
it is NOT owned by 07–09am and is deliberately left alone), `../10-11am_open/event_london_open_v1.py`
(10–11am, **SUPERSEDED**), `../10-11am_open/event_phase_classifier.py` (10–11am), and
`../shared/event_phase.py` (11–12am, still hardcodes `EVENT_MIN = 660`).

Only the GENERIC hour-start measurement was unified here. The event-specific London
peak stayed section-owned because it measures 5/15-sec behaviour at one exchange open
— see `FEATURE_MATRIX.md` for the shared-vs-event-specific split.

**Verified findings — read before quoting:**

- **08:00 is a candidate, NOT a confirmed signal.** First event bar UP **13/17 (76.5%)**, and **14/17 (82.4%)** at ±2/±4 min, raw p=0.0127. But that is the best of **6 anchors × 3 rungs = 18 tests**; the Bonferroni threshold is **0.0028**, so it **does not survive correction.** It is however clearly distinct from the other five hours pooled (13/17 vs 35/85, z=2.66). **Both facts ship together.**
- **Every other hour is chance** (35–47% UP, p ≥ 0.33). Pooling all six gives ~48% — the pooled "start-of-hour coin flip" is a null and must never be quoted.
- **Volume conditioning is the surviving form** of the coin flip, and only at 08:00: high-volume sessions 13/15 (87%) UP vs low-volume near chance. Same split shows nothing at 07:00.
- **Volume terciles were dropped as a dead flag** — the event bar landed top-tercile on 14/17 sessions because it *is* the heaviest bar around the anchor. A threshold ladder replaced it.

**Do NOT claim:** that the padding leads the event (it is measured, not shown to lead); that any of this is tradeable at n=17; that 09:00–12:00 inherit 08:00's result.

---

## 5b. OPENING SHAPE LADDER — BUILT 2026-10-01

| Identifier | Window | Definition | Threshold / source | Run command | State |
|---|---|---|---|---|---|
| `OPENING_SHAPE` | 06:55–07:15 | one shape per session from the named legs of `smc_events.analyse()`: `SINGLE_MOVE` / `V_REVERSAL` / `SEQUENCE_OF_VS` | leg count only; **no price threshold** | `python run_section.py --only opening` | ✅ **BUILT**, 15 valid sessions |

| state | sessions | rate |
|---|---:|---:|
| `SINGLE_MOVE` — one named leg | 3/15 | 20.0% |
| `V_REVERSAL` — two named legs, opposite | 5/15 | 33.3% |
| `SEQUENCE_OF_VS` — three or more | 7/15 | 46.7% |

**`TWO_SAME_DIRECTION` is RETIRED** — it reads 0/15 **by construction**:
consecutive pivot legs always alternate, so the state is undefined on pivot
legs. `smc_events.ladder_count`'s docstring names this exact trap. Five prior
attempts at a two-step V failed for this and related reasons (see
`docs/prediction_protocol/2026-10-01/`); all five are recorded there.

**Limits:** n=15 of20 candidate dates (3 rollover days with no bars, 2
`NO_LEGS`). Descriptive only — **no null model was run**, and first-leg
direction (UP 9/15, DOWN 6/15) is chance and **not tradeable**.

**Evidence:** `findings/07_00am_opening.json` (authority) →
`reports/07_00am_opening_index.md` (generated, never hand-edited).

**Start here:** `reports/07_00am_opening_index.md` — ONE report for the whole
07:00 opening. §1–3 are the shape ladder straight from the JSON; §4 extracts
every other known figure from four evidence files; §5 maps each question to
its source. The former `07_00am_opening.md` and the hand-written
`docs/07_00AM_OPENING_INDEX.md` were merged into it on 2026-10-01 so one window
has one report.

---

## 6. VOLUME vs STRUCTURE — chronological record, one current verdict

**Read §6.4 for the verdict.** §6.1-§6.3 are kept in the order the claims were
made, because each step corrects the one before it. Nothing was deleted — only
the framing and the duplication changed, so a reader can see *why* the current
verdict is what it is.

### 6.1 2026-09-29 — the first reading: 07:02-07:05 looked like the one clean signal

The original pass ranked every recurring minute and kept two 07-09am candidates:
**07:02-07:05 (13/17, 76.5%, mean ratio 2.71)**, called "the one clean signal",
and **07:30-07:31 (13/17)**, called "plausible". The full table is in **§3.3**
and its *counts* are unchanged and still correct. What changed is what those
counts are allowed to mean. **This reading is superseded by §6.2.**

### 6.2 2026-09-29 — CORRECTION: 07:02-07:05 was a 2x THRESHOLD ARTIFACT

**Supersedes §3.3's verdict (not its counts).** The earlier claim that 07:02-07:05 was
"the one clean signal" was **wrong in framing**. It is real at `spike_ratio>=2.0`
(13/17) but **absent at the shared tool's default 1.3x** — it does not appear
in the top-26 minutes at 1.3x. A signal that only exists at a threshold the
market rarely reaches is a *strong* signal, not a *frequent* one. Do not quote
it as "where volume happens to be".

### Verified opportunity ranges, ratio 1.3x, kernel +-5 min, n=17

Chance level: **16.4 of 120 minutes** carry a spike (13.6% of the window).

| Threshold | Ranges | Minutes of 120 | Contamination |
|---|---|---:|---|
| >=3/17 days | 07:25-07:35 (10m), 07:55-08:17 (22m) | 32 (27%) | 2nd contains 08:00 |
| >=4/17 | 07:55-08:15 (20m) | 20 (17%) | contains 08:00 |
| >=5/17 | 07:56-08:13 (17m) | 17 (14%) | contains 08:00 |
| >=7/17 | 07:58-08:10 (12m) | 12 (10%) | contains 08:00 |
| >=10/17 | 08:02-08:07 (5m) | 5 (4%) | clean |

**Two candidate ranges, not one.** 07:25-07:35 and 07:55-08:15. Every range
above 4/17 contains the 08:00 round hour and is therefore **partly
contaminated** — see 3.4. The **only** range that clears without touching a
round hour is **07:25-07:35**, and it does so at >=3/17 only.

### Per-band detail (ratio 1.3x, n=17)

| Band | Days | Length median / mean | Direction +10 bars |
|---|---:|---|---|
| 07:25-07:35 | 17/17 * | 11 / 10.8 bars | UP 13/22 (59.1%), median +3.25pt |
| 07:55-08:15 | 17/17 * | 11 / 11.0 bars | UP 10/19 (52.6%), median +1.00pt |
| whole section | — | 8 / 8.1 bars | UP 32/66 (48.5%), median -0.50pt |

\* "days" is the **union across the band's minutes** — every day has *some*
spike somewhere in the band. Individual minutes are far weaker (07:26 = 0/17,
07:27 = 1/17). A band being covered daily is not every minute being covered.

### Spikes are NOT clustered

Median gap between spikes in a session: **19 min**, mean 21.6. Only 10/55 gaps
are <=10 min. Spacing is near what independent occurrence would produce, so
**a spike gives no warning that another is coming.**

### Direction is chance — and the sample is BIASED

Pooled direction is UP 32/66 (48.5%). That is a coin flip. **But the sample
is biased and must not be read as a clean null:** direction is only measured
for peaks with a full 10-bar forward window inside 07:00-09:00, which
**discards every spike after ~08:49**. Late spikes are systematically
missing. Direction claims need a forward window that runs past 09:00.


---

### 6.3 2026-09-29 — SMC breaks vs volume spikes (the alignment)

**This is the first non-null result in the section.** Method: `pyvsmc`
`break_mode="close"`, window=2, detected on 06:00-09:00 so a break at 07:04
sees pre-section swings; only breaks LANDING in 07:00-09:00 counted.
Spikes use the hour-slot 2x criterion (`FEATURE_MATRIX.md` §3, config C).

### Volume: there is NO hot clock minute

Chance level 10.3% of minutes carry a spike on a given day. Best minute
**07:09 = 4/17 (24%)**. 4,000-trial random-placement model: median best
minute = 4, 95th pct = 5, **P(random >= observed) = 0.977**.

**VERDICT: no minute in 07:00-09:00 is distinguishable from chance.**
08:00, 07:02, 07:30 were artifacts. **Volume timing is a dead filter here.**

### Breaks: abundant and near-uniform in time

| Kind | Count in window |
|---|---:|
| BULL (bos_bullish) | 51 |
| BEAR (bos_bearish) | 47 |
| C-BULL (choch_bullish) | 47 |
| C-BEAR (choch_bearish) | 52 |
| **TOTAL** | **197** |

**17/17 sessions** had at least one break. Best single minute only 6/17.

### ALIGNMENT — the real finding

| Measure | Observed | Random model | p |
|---|---:|---|---:|
| break on a spike minute | **27/197 (13.7%)** | median 21, 95th 25 | **0.024** |
| break within +/-2 min of a spike | **39/197 (19.8%)** | - | **<0.001** |

Breaks land on spike minutes **more often than chance** and the +/-2 min
coincidence is highly significant. Volume expansion and structure breaks
are **related, not independent** - the first real signal in 07-09am.

Direction of the relationship is NOT established: the offset histogram is
bimodal with heavy edge piles (-15: 26, +15: 35) which are boundary
artifacts of clamping, not a lead/lag. **Do not claim volume leads price
or vice versa.**

### Break direction vs what price did (+10 bars) — WEAK, and biased

| Kind | Agrees | Median fwd |
|---|---:|---:|
| BULL | 24/51 (47.1%) | +0.00pt |
| BEAR | 15/47 (31.9%) | +8.50pt |
| C-BULL | 18/47 (38.3%) | +3.25pt |
| C-BEAR | 25/52 (48.1%) | +1.00pt |

**BULL breaks agree with the next 10 bars only 47.1% of the time - chance.**
BEAR is *inverted* (31.9% agree, median +8.50pt UP after a bearish break),
which is suspicious and needs the window-edge fix before interpretation.
**Do not trade a 07-09am break on its own direction.**

### 6.4 CURRENT VERDICT — 2026-10-26 (this is the only verdict in the section)

Three claims, three different fates. Quote them together or not at all.

| Claim | Current status | Number |
|---|---|---|
| **Volume timing** — some minute is "the" volume minute | ❌ **DEAD FILTER** | best minute 07:09 = 4/17; random-placement P=0.977. 08:00, 07:02, 07:30 were artifacts |
| **07:02-07:05 as "the clean signal"** | ⚠️ **REAL BUT NARROW** — true at `spike_ratio>=2.0`, absent at the shared default 1.3x | 13/17 at 2.0x; not in the top-26 minutes at 1.3x |
| **Breaks coincide with spikes** | ✅ **THE ONE NON-NULL RESULT** | 27/197 (13.7%) on a spike minute, p=0.024; 39/197 (19.8%) within ±2 min, p<0.001 |
| **Direction from a break** | ❌ **NOT ESTABLISHED** — and the sample is biased | BULL 24/51 (47.1%); BEAR inverted at 15/47 (31.9%) |

**How to state it in one breath:** *volume timing in 07:00-09:00 is a dead
filter; the only real structure is that breaks land on volume-spike minutes
more often than chance; no direction claim survives.*

**Do NOT claim:** that volume leads price or price leads volume (the offset
histogram is bimodal with boundary piles at ±15, not a lead/lag); that 07:02 is
"where volume happens" (it is a threshold reading, not a clock location); that
BEAR breaks are bearish (they read inverted, and need the window-edge fix
before interpretation); anything at all beyond **n=17 — descriptive only**.

**Still open:** the direction sample discards every spike after ~08:49 because
it requires a full 10-bar forward window inside 07:00-09:00. A forward window
that runs past 09:00 is the fix, and until then the direction rows above are a
biased sample, not a null.

---

## The section's one command — flags

`run_section.py` matches `../../docs/SECTION_TEMPLATE.md` §4. Flags verified
2026-10-01:

| Flag | Effect here | Verified |
|---|---|---|
| *(none)* | full rebuild + reports + check | `[check] OK` |
| `--reports-only` | re-render, no rescan | `[check] OK` |
| `--check` | verify only, exit 2 on drift | `[check] OK` |
| `--only soh` | one stage | `[check] OK` |
| `--date YYYY-MM-DD` | per-session **read**, exit 2 on a bad date | evidence checksums unchanged |

`--date` deliberately does **not** re-scan. `DATE_CAPABLE_STAGES` is empty and
that is a fact about this section, not a gap: every stage measures all 17
sessions because the cross-session rate IS the product. `scan_start_of_hour.py`
has no single-date mode at all. Passing `--date` routes to the per-session
tool `event_french_market_v4.py` and prints, leaving every evidence file
byte-identical.

---

## Verification (updated 2026-10-01)

| Check | Command | Result |
|---|---|---|
| Unit tests | `python -m pytest TradingTools/miniend/scripts/07-09am_open -q` | **161 passed** |
| Section consistency | `python run_section.py --check` | **OK** |
| Frozen baseline | `tools/event_french_market_v4.py --date 2026-08-10 --to 07:50` | **byte-identical** across two runs — evidence `findings/pre_london_2026-08-10_run1.json` = `run2.json` (sha 37f6a536) |
| Coverage | all 17 valid sessions | **17/17 `COMPLETE`** |

`tests/test_event_french_market_v4.py` (48 tests, no database required) pins four
defects that were previously silent: the ~344,000-minute stall arithmetic, the
resistance baseline that contained its own first bar, the `aggregate()` KeyError,
and the malformed-`--date` traceback.

## Reports and their evidence

| Report | Generated from | Regenerated by |
|---|---|---|
| `reports/07-09am_spike_measurements.md` / `.html` | `findings/07-09am_scan.json` | `renderers/render_report.py` |
| `reports/07-09am_large_event_french_market_v4.md` | `findings/07-09am_tools_study.json` + `findings/0716_spike_event.json` + `findings/event_extension_0830.json` | `renderers/render_tools_report.py` |
| ~~`reports/07-09am_tool_volume_filter_scanner__cross_day_volume.md`~~ | `findings/07-09am_tools_study.json` | **RETIRED 2026-10-02** — redundant with `07-09am_spike_measurements.md` §3b; same evidence, rendered once |
| `reports/report_start_of_hour.md` | `findings/start_of_hour.json` | `renderers/render_start_of_hour_report.py` |
| `reports/report_start_of_hour_all_sections.md` | `findings/start_of_hour_all.json` | `renderers/render_all_sections_report.py` |
| ~~`reports/07-09am_pre_london.md`~~ | **REMOVED 2026-10-01** — a JSON fence nobody read. Now `findings/pre_london_latest.json` | `pipelines/render_pre_london_report.py` |

> **Removed 2026-10-10.** `reports/sections/` was a pure projection of these reports (verified: 0 unique lines across 21 sections); it is gone, along with `render_pending_sections.py`. Promote content into `reports/07-09am.html` directly.

Reports are generated, never hand-edited.

### Renderer structure (2026-10-02)

Both renderers are thin orchestrators; their sections live in packages.

| renderer | orchestrator | package | rule |
|---|---:|---|---|
| `render_report.py` | 211 lines | `report_parts_main/` | `common.py` owns the numbers, parts own the wording, `ORDER` owns the order |
| `render_tools_report.py` | 82 lines | `report_parts/` | same |

Reorder or hide a section by editing `ORDER` — never by editing line ranges.
An earlier attempt at that deleted 570 lines and six verified sections.

Retired 2026-10-02: `.retired/20261002_194500/render_report.py` is the
pre-split renderer. It printed the deferred footer **twice**; the split fixed
that, verified as the single difference against its own output.

## Related tool outside this section — NOT a duplicate

`30min_map_prototype/` samples the same clock axis at **twice the density**
(15 half-hour blocks, 06:00–13:00) and all six hourly anchors here are members
of that grid. It is **kept alongside**, not substituted, because:

- it reads the pre-aggregated `market_features_30m` (30-min net/range/efficiency),
  while this section reads and stores **1-min raw bars** with volume, delta, CVD,
  book imbalance, liquidity, spread, trade count and spike context;
- it answers a different question (block-to-block transitions at lag 1/2/3 under
  a shift null) than this section's exact-hour-boundary comparison;
- its own header forbids linking a section to it until a correlation survives
  the null model.

Full comparison: `FEATURE_MATRIX.md` § "Why `reports/report_start_of_hour_all_sections.md`
is NOT replaced by `30min_map_prototype`".
