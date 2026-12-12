# 07–09am All-Available-Days — Per-Session Tools

- Scope: **17** available NQ session dates (2026-07-30 → 2026-09-15)
- Time basis: UTC. Prices in points, thresholds in ticks.
- Source: `findings/07-09am_tools_study.json`, produced by `study_tools.py` calling each tool through its own CLI.
- Status: descriptive evidence, not predictive.
## Contents

One flat list. Sections A–H answer a decision question; the reference block below them is read on demand.

| | section | what it answers |
|---|---|---|
| **A** | Pre-peak — the run up | buildup and peak, per phase |
| **B** | Post-peak — the resolution | sell bar, stall, per phase |
| **C** | When each half happens | clock windows, both denominators |
| **E** | Leg structure | legs, medium/large, per phase |
| **G** | Event: the 07:16–07:19 spike | the tag measured on its own perimeter |
| **H** | Average time for unresolved movements | what happens after the tool stops at 07:50 |

**Reference** — read on demand:

| | section |
|---|---|
| **T** | Tool — what this measures |
| **P** | Pre-London scanner — distributions and measurements |
| **S** | Post-peak stall — peak to sell bar |
| **I** | Interpretation limits |
| **M** | What each metric means |
| **L** | How to read `phase` and `conf` |

> **Read H first** for the headline: the tool resolves 8/17 inside its window, but **11/17 resolve after 07:50** — the scan closes before most of the moves finish. **And 1/17 resolved UP, which the tool structurally cannot see.**

---

## Tool · what this measures

| tool | window | what it measures |
|---|---|---|
| `tools/event_french_market_v4.py` | 06:45-07:50 UTC | One named event: buildup -> peak -> 15s resistance tag -> coordinated sell. |

---

## Pre-London scanner — 06:45–07:50 UTC

### Phase distribution

| phase | of 17 | rate |
|---|:---:|---:|
| `BUILDUP` | 2/17 | 11.8% |
| `COORDINATED_SELL` | 7/17 | 41.2% |
| `NEUTRAL` | 3/17 | 17.6% |
| `RESISTANCE_TAG` | 5/17 | 29.4% |

### Confidence distribution

| confidence | of 17 | rate |
|---|:---:|---:|
| HIGH | 4/17 | 23.5% |
| NONE | 3/17 | 17.6% |
| PARTIAL | 3/17 | 17.6% |
| chopped | 7/17 | 41.2% |

### Measurements

| measure (n) | min | median | mean | max |
|---|---:|---:|---:|---:|
| buildup (ticks) (n=17) | 0 | 118.0 | 135.41 | 288.0 |
| sell as % of buildup (n=8) | 38.2 | 100.95 | 145.95 | 400.0 |
| buildup avg vol (n=15) | 360.0 | 4283.0 | 4180.0 | 9386.0 |
| buildup avg range (ticks) (n=15) | 18.7 | 35.8 | 37.07 | 78.5 |
| peak body % (n=17) | 0.0 | 11.0 | 9.0 | 19.0 |

> `sell as % of buildup` is measured on only **8 of 17** sessions. The other **9** emitted `null` because the buildup was under 14 ticks — dividing a reversal by a near-zero buildup is meaningless, so the tool suppresses it. That is a deliberate guard, not missing data, and the suppressed sessions are excluded from the median rather than counted as zero.

### Post-peak stall — peak to sell bar

| measure | n | min | median | mean | max |
|---|---:|---:|---:|---:|---:|
| peak → sell bar (min) | 7 | 1 | 6 | 6.3 | 13 |

- Distribution: [1, 2, 6, 6, 8, 8, 13]
- **8/17** sessions produced both timestamps; **9/17** produced no sell bar.


## Per-phase structure — split at the peak

`phase`/`conf` are the detector's own labels, assigned by the tree in **How to read `phase` and `conf`**. Read them as *how far the detector got*, not a verdict on the session. Every figure below is a distribution over that phase's own sessions; the per-day rows are in `findings/07-09am_tools_study.json` (`tools.pre_london.per_session`) and are not repeated here.

### A · Pre-peak — the run up

Every field here is populated on **17/17** sessions: the buildup and the peak are measured for all of them, including the ones that never produced a qualifying peak.

| phase | conf | stage | sessions | buildup ticks | buildup min | buildup avg vol | buildup avg range | peak vol × | resist hits |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `BUILDUP` | chopped | 2 · ran up, unresolved | 2/17 | 174 | 32.0 | 7,944 | 62.8 | 1.21 | 0.0 |
| `COORDINATED_SELL` | HIGH | 5 · sold + tagged | 4/17 | 140 | 23.0 | 3,248 | 28.7 | 1.54 | 1.8 |
| `COORDINATED_SELL` | PARTIAL | 4 · sold, untagged | 3/17 | 124 | 16.0 | 4,234 | 44.2 | 0.97 | 0.0 |
| `NEUTRAL` | NONE | 1 · nothing qualified | 3/17 | 9 | 1.0 | 2,238 | 29.0 | 0.32 | 1.0 |
| `RESISTANCE_TAG` | chopped | 3 · tagged, unresolved | 5/17 | 199 | 51.8 | 3,776 | 30.9 | 1.08 | 1.6 |

> Means over each phase's own sessions. `chopped` = qualified but unresolved at 07:50.

### B · Post-peak — the resolution

Only **8/17** sessions produced a qualifying sell, so every figure here carries that denominator. The 9 sessions with no sell bar are counted in the `no sell` column rather than dropped — their absence is the finding.

| phase | conf | sessions | sold | peak→sell mean | sell % of buildup | sell vol × | total drop t mean |
|---|---|---:|---:|---:|---:|---:|---:|
| `BUILDUP` | chopped | 2/17 | 0 | — | — | — | — |
| `COORDINATED_SELL` | HIGH | 4/17 | 4 | 4.2 | 112.3 | 2.23 | 98 |
| `COORDINATED_SELL` | PARTIAL | 3/17 | 3 | 9.0 | 106.2 | 1.66 | 37 |
| `NEUTRAL` | NONE | 3/17 | 1 | 11.0 | 400.0 | 1.78 | 53 |
| `RESISTANCE_TAG` | chopped | 5/17 | 0 | — | — | — | — |


### C · When each half happens

| half | clock measured | n | earliest | latest | median | mean | note |
|---|---|---:|---:|---:|---:|---:|---|
| pre-peak | peak_utc | 15/17 | 06:46 | 07:48 | 07:18 | 07:16 | paired: 06:48–07:29 (n=8) |
| post-peak | sell_bar_utc | 8/17 | 06:58 | 07:30 | 07:05 | 07:09 | paired: 06:58–07:30 (n=8) |


## E · Leg structure — how many moves, how big

A leg is the span between consecutive **alternating swing pivots**, measured extreme-to-extreme. Legs come from `shared.smc_events.build_legs`; the size bands come from `shared.measurements` — `medium` at **≥20pt** and `large` at **>40pt**, with everything under 20pt counted as `small` rather than discarded. These are *counts within* the phase, so no movement is censored out.

| phase | sessions | legs avg | small avg | medium avg | large avg | read |
|---|---:|---:|---:|---:|---:|---|
| `NEUTRAL` | 3 | 9.67 | 2.00 | 5.00 | 2.67 | large moves |
| `BUILDUP` | 2 | 11.50 | 2.00 | 7.00 | 2.50 | large moves |
| `RESISTANCE_TAG` | 5 | 10.80 | 7.00 | 3.40 | 0.40 | mixed |
| `COORDINATED_SELL` | 7 | 10.29 | 5.29 | 4.14 | 0.86 | mixed |
> `small` <20pt, `medium` 20–40pt, `large` >40pt — exclusive, and they sum to `legs`.

## G · Event: the 07:16–07:19 spike (baseline 07:11–07:16)

Measured **inside its own perimeter**. Market direction, continuation and aftermath are **deliberately not measured here** — they are separate questions needing their own definitions.

A 15-second bar in **07:16:00-07:19:00** qualifies when all three hold: small body (rejection, not continuation), loud against its own baseline, and a real upper wick. The window holds 12 bars.

**11 of 17** sessions contain at least one qualifying bar. Every figure below is a distribution over that subset; the per-day rows are in `findings/0716_spike_event.json` (`per_session`).

### G1 · Pooled, tagged sessions only

| measure | n | median | range | mean |
|---|---:|---:|---:|---:|
| **event length** (first→last hit) | 11 | 15s | 0–120s | 35.45s |
| hits per tagged session | 11 | 2 | 1–3 | 1.64 |
| event wick (high→close) | 11 | 10t | 4–32t | 10.91t |
| event range (high→low) | 11 | 20t | 11–38t | 21.27t |

**The event is short.** Median **15s**, longest observed **120s** — inside a 12-bar window.

### G2 · Per phase — does the phase predict a tag?

| phase | sessions | tagged | n tag | hits avg | length avg (s) | wick avg (t) |
|---|---:|---:|---:|---:|---:|---:|
| `NEUTRAL` | 3/17 | 2/3 | 2 | 1.00 | 60 | 12.5 |
| `BUILDUP` | 2/17 | 0/2 | 0 | 0.00 | — | — |
| `RESISTANCE_TAG` | 5/17 | 5/5 | 5 | 1.60 | 36 | 8.8 |
| `COORDINATED_SELL` | 7/17 | 4/7 | 4 | 1.00 | 22 | 12.8 |

> `hits avg` is over **all** of a phase's sessions; `length`/`wick` over the **tagged** subset only.

### G3 · Volume baseline — tested, kept

The *yardstick* every hit above is measured against: average volume over 07:11–07:16. It does **not** measure market direction, trend or structure.

| baseline | tagged | spread | verdict |
|---|:---:|---:|---|
| trailing 07:11–07:16 | **11/17** | 129–2,708 = 21× | **kept** |
| cross-day hour-slot (control) | 8/16 | 851–2,239 = 2.6× | rejected |


## H · Average time for unresolved movements

The tool measures **06:45-07:50** and stops. This section extends the same scan to **06:45-08:30** to find out what the unresolved sessions actually did. The tool's own verdicts are carried through untouched — this is a continuation, not a correction.

> The parent tool can only find a DOWN move: it takes the window's high as the peak and scans for lower lows. RESOLVED_UP exists here and is INVISIBLE to it.

### H1 · What happened to every session

| outcome | sessions | of 17 | meaning |
|---|---:|---:|---|
| **`RESOLVED_DOWN`** | 10 | 10/17 | moved down from the peak and held |
| **`RESOLVED_UP`** | 1 | 1/17 | moved up from the peak and held — **invisible to the tool** |
| **`CHOPPED`** | 4 | 4/17 | went back and forth, ended near the peak |
| **`NO_PEAK`** | 2 | 2/17 | buildup under 40 ticks; nothing to extend |

The tool resolves a movement inside its own window on **8/17**. The other **9** are labelled "no sell bar" — which reads like the market refused to move. It often did not.

### H2 · How long until it resolves

| measure | n | earliest | median | latest | mean |
|---|---:|---:|---:|---:|---:|
| **start of movement** | 15 | 06:47 | 07:19 | 07:49 | — |
| **end of movement** | 15 | 07:07 | 08:09 | 08:27 | — |
| **length** (min) | 15 | 1 | 40 | 96 | 44.47 |
| travel (ticks) | 15 | 46.0 | 246.0 | 578.0 | 249.67 |


**A movement takes a median of 40 minutes** to resolve, and **11 of 17** resolve **after 07:50** — after the tool has stopped looking. The scan simply ends before most of these moves do.

**13/17 took more than 10 minutes to resolve at all.** These two counts are not the same thing: a *late resolution* means the market was still deciding after 07:50, while an *extra-long movement* means it was slow to commit **regardless of when** it started. Slow to be noticed is not slow to move.

### H3 · Per phase — how each phase resolves

Every figure is a distribution over that phase's own sessions. The per-day rows are in `findings/event_extension_0830.json` (`per_session`).

| phase | sessions | moved | length avg (min) | travel avg (t) | late | UP |
|---|---:|---:|---:|---:|---:|---:|
| `NEUTRAL` | 3/17 | 1 | 82 | 249 | 1/1 | 0/1 |
| `BUILDUP` | 2/17 | 2 | 48 | 312 | 1/2 | 0/2 |
| `RESISTANCE_TAG` | 5/17 | 5 | 31 | 208 | 4/5 | 1/5 |
| `COORDINATED_SELL` | 7/17 | 7 | 47 | 262 | 5/7 | 1/7 |


## Interpretation limits

- Every rate above carries its denominator, and each tool has its own: the pre-London window is 06:45–07:50. **They are not interchangeable.**
- `null` fields are deliberate tool guards, not gaps. They are excluded from denominators rather than counted as zero.
- n=17 is below the project's 30-session threshold for recurrence claims. These are descriptive distributions.
- Phase and confidence are the pre-London tool's own calibrated outputs. They are not a forecast and have not been scored against outcomes in this report.
- Coverage is constant at `COMPLETE` for every session (1-min and 15-sec bars present, no gaps or duplicates). The guard still exists in code — a non-`COMPLETE` session is excluded rather than graded.
- **Nothing here is a predictive claim.**

## What each metric means

| metric | meaning | unit |
|---|---|:---:|
| `buildup_ticks` | How far price ran before the peak. 0 = no directional run | ticks |
| `buildup_duration_min` | How many minutes that run took | min |
| `buildup_avgvol` / `buildup_avgrange` | Typical volume and bar-range during the run | — |
| `peak_utc` | When the highest point printed | UTC |
| `peak_body_pct` | How solid the peak bar was — a small body = rejection | % |
| `peak_vol_ratio` | Peak volume ÷ the buildup's own average. **Below 1.0 = the peak printed on sub-baseline volume** | × |
| `resistance_base_vol` | Average volume over 07:11–07:16 — the yardstick every `vol ×` in section G is measured against | contracts |
| `loudest_bar_utc` / `loudest_bar_vol_ratio` | Highest-volume 15-sec bar in the tag window. **Volume argmax only** — not a resistance candidate, not a peak | UTC / × |
| `sell_range_ticks` | Size of the drop bar | ticks |
| `sell_vol_ratio` | That drop's volume ÷ buildup average | × |
| `sell_pct_of_buildup` | How big the drop was relative to the run up. The headline number | % |
| `resistance_detected` | Did the 07:16–07:19 tag fire | bool |
| `event_ended` | Did the drop complete its scan | bool |
| `total_drop_ticks` | The scan's net result — 0.0 means the move gave itself entirely back | ticks |
| `coverage_status` | COMPLETE = all bars present | — |

> **`resistance_zone_detected` is deliberately NOT published** (decided 2026-10-02). It is broader than `resist hits` because it counts momentum bars as well as rejections, and the section has no cross-day denominator for that wider definition. Publishing it would put two different tag definitions in one table.

## How to read `phase` and `conf`

Both are assigned by one decision tree over two booleans. They describe **how far the detector got inside the 06:45–07:50 window** — they are not a forecast and not a score.

| `phase` | `conf` | gate that produced it | stage reached |
|---|---|---|---|
| `NEUTRAL` | `NONE` | buildup < 40 ticks | 1 — nothing qualified |
| `BUILDUP` | `chopped` | buildup ≥ 40t, no resistance tag, **no sell bar** | 2 — ran up, unresolved |
| `RESISTANCE_TAG` | `chopped` | buildup ≥ 40t, tag fired, **no sell bar** | 3 — tagged, unresolved |
| `COORDINATED_SELL` | `PARTIAL` | sell bar ≥ 1.5× buildup range **and** ≥ 1.5× buildup volume, **no** resistance tag | 4 — sold, untagged |
| `COORDINATED_SELL` | `HIGH` | same sell gate **and** resistance tag fired | 5 — sold, tagged |

**`chopped` replaces `WATCH`.** The tool can only grade a session once the window closes, so `WATCH` meant "the run qualified and the story never resolved inside 06:45–07:50". *Chopped* says the same thing without pretending to be a confidence level: a cut-off event, not a weak one. Its practical reading is **do not commit until the market names a winner**.

**`HIGH` vs `PARTIAL` is not a strength score.** Both are `COORDINATED_SELL`; `HIGH` merely adds that the 07:16–07:19 tag also fired. It does not mean the move was bigger, longer, or more correct.

#### ⚠️ `BUILDUP` is a fallthrough, not a stage

`BUILDUP` does **not** mean "no consumption", and it does **not** mean "building again after the event ended". It means exactly one thing: a ≥40-tick run qualified, and **neither** the resistance tag **nor** the sell bar fired. The tool fell through to its last branch.

> **The tool is structurally one-directional.** It takes the window's maximum high as the peak, then scans for progressively **lower** lows below it. There is no mirror path for an up-move, so `sell` is a placeholder for "the post-peak move", not a claim about direction — and an up-move can be reported as "no sell bar". Section H measures the up case separately.

---

*Generated by `render_tools_report.py` from `findings/07-09am_tools_study.json`, `findings/0716_spike_event.json` and `findings/event_extension_0830.json`. The JSON is the authority; this Markdown must never be hand-edited.*
