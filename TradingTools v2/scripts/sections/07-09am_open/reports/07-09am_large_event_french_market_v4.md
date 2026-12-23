# 07–09am All-Available-Days — Per-Session Tools

- Scope: **21** available NQ session dates (2026-07-30 → 2026-11-27)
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
| **G** | ~~Event: the 07:16–07:19 spike~~ — snapshot missing |
| **H** | ~~Average time for unresolved movements~~ — snapshot missing |

> **Read H first** for the headline: the tool resolves 8/17 inside its window, but **11/17 resolve after 07:50** — the scan closes before most of the moves finish. **And 1/17 resolved UP, which the tool structurally cannot see.**

---

## Tool · what this measures

| tool | window | what it measures |
|---|---|---|
| `tools/event_french_market_v4.py` | 06:45-07:50 UTC | One named event: buildup -> peak -> 15s resistance tag -> coordinated sell. |

---

## Pre-London scanner — 06:45–07:50 UTC

### Phase distribution

| phase | of 21 | rate |
|---|:---:|---:|
| `BUILDUP` | 2/21 | 9.5% |
| `COORDINATED_SELL` | 8/21 | 38.1% |
| `NEUTRAL` | 4/21 | 19.0% |
| `RESISTANCE_TAG` | 7/21 | 33.3% |

### Confidence distribution

| confidence | of 21 | rate |
|---|:---:|---:|
| HIGH | 5/21 | 23.8% |
| NONE | 4/21 | 19.0% |
| PARTIAL | 3/21 | 14.3% |
| chopped | 9/21 | 42.9% |

### Measurements

| measure (n) | min | median | mean | max |
|---|---:|---:|---:|---:|
| buildup (ticks) (n=21) | 0 | 118.0 | 131.38 | 288.0 |
| sell as % of buildup (n=9) | 38.2 | 101.9 | 165.13 | 400.0 |
| buildup avg vol (n=18) | 360.0 | 4424.0 | 5702.72 | 16570.0 |
| buildup avg range (ticks) (n=18) | 18.7 | 37.85 | 42.67 | 78.5 |
| peak body % (n=21) | 0.0 | 10.0 | 7.9 | 19.0 |

> `sell as % of buildup` is measured on only **9 of 21** sessions. The other **12** emitted `null` because the buildup was under 14 ticks — dividing a reversal by a near-zero buildup is meaningless, so the tool suppresses it. That is a deliberate guard, not missing data, and the suppressed sessions are excluded from the median rather than counted as zero.

### Post-peak stall — peak to sell bar

| measure | n | min | median | mean | max |
|---|---:|---:|---:|---:|---:|
| peak → sell bar (min) | 8 | 1 | 7 | 6.9 | 13 |

- Distribution: [1, 2, 6, 6, 8, 8, 11, 13]
- **9/21** sessions produced both timestamps; **12/21** produced no sell bar.


## Per-phase structure — split at the peak

`phase`/`conf` are the detector's own labels, assigned by the tree in **How to read `phase` and `conf`**. Read them as *how far the detector got*, not a verdict on the session. Every figure below is a distribution over that phase's own sessions; the per-day rows are in `findings/07-09am_tools_study.json` (`tools.pre_london.per_session`) and are not repeated here.

### A · Pre-peak — the run up

Every field here is populated on **21/21** sessions: the buildup and the peak are measured for all of them, including the ones that never produced a qualifying peak.

| phase | conf | stage | sessions | buildup ticks | buildup min | buildup avg vol | buildup avg range | peak vol × | resist hits |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `BUILDUP` | chopped | 2 · ran up, unresolved | 2/21 | 174 | 32.0 | 7,944 | 62.8 | 1.21 | 0.0 |
| `COORDINATED_SELL` | HIGH | 5 · sold + tagged | 5/21 | 135 | 19.2 | 5,912 | 37.5 | 1.36 | 1.6 |
| `COORDINATED_SELL` | PARTIAL | 4 · sold, untagged | 3/21 | 124 | 16.0 | 4,234 | 44.2 | 0.97 | 0.0 |
| `NEUTRAL` | NONE | 1 · nothing qualified | 4/21 | 7 | 0.8 | 2,238 | 29.0 | 0.24 | 0.8 |
| `RESISTANCE_TAG` | chopped | 3 · tagged, unresolved | 7/21 | 191 | 47.1 | 6,037 | 41.9 | 1.15 | 1.9 |

> Means over each phase's own sessions. `chopped` = qualified but unresolved at 07:50.

### B · Post-peak — the resolution

Only **9/21** sessions produced a qualifying sell, so every figure here carries that denominator. The 12 sessions with no sell bar are counted in the `no sell` column rather than dropped — their absence is the finding.

| phase | conf | sessions | sold | peak→sell mean | sell % of buildup | sell vol × | total drop t mean |
|---|---|---:|---:|---:|---:|---:|---:|
| `BUILDUP` | chopped | 2/21 | 0 | — | — | — | — |
| `COORDINATED_SELL` | HIGH | 5/21 | 5 | 5.6 | 153.5 | 2.15 | 78 |
| `COORDINATED_SELL` | PARTIAL | 3/21 | 3 | 9.0 | 106.2 | 1.66 | 37 |
| `NEUTRAL` | NONE | 4/21 | 1 | 11.0 | 400.0 | 1.78 | 53 |
| `RESISTANCE_TAG` | chopped | 7/21 | 0 | — | — | — | — |


### C · When each half happens

| half | clock measured | n | earliest | latest | median | mean | note |
|---|---|---:|---:|---:|---:|---:|---|
| pre-peak | peak_utc | 18/21 | 06:46 | 07:48 | 07:15 | 07:15 | paired: 06:48–07:29 (n=9) |
| post-peak | sell_bar_utc | 9/21 | 06:58 | 07:30 | 07:03 | 07:08 | paired: 06:58–07:30 (n=9) |


## E · Leg structure — how many moves, how big

A leg is the span between consecutive **alternating swing pivots**, measured extreme-to-extreme. Legs come from `shared.smc_events.build_legs`; the size bands come from `shared.measurements` — `medium` at **≥20pt** and `large` at **>40pt**, with everything under 20pt counted as `small` rather than discarded. These are *counts within* the phase, so no movement is censored out.

| phase | sessions | legs avg | small avg | medium avg | large avg | read |
|---|---:|---:|---:|---:|---:|---|
| `NEUTRAL` | 4 | 10.25 | 1.75 | 5.75 | 2.75 | large moves |
| `BUILDUP` | 2 | 11.50 | 2.00 | 7.00 | 2.50 | large moves |
| `RESISTANCE_TAG` | 7 | 10.71 | 5.00 | 4.29 | 1.43 | mixed |
| `COORDINATED_SELL` | 8 | 10.62 | 4.75 | 4.12 | 1.75 | mixed |
> `small` <20pt, `medium` 20–40pt, `large` >40pt — exclusive, and they sum to `legs`.

### G3 · Volume baseline — tested, kept

The *yardstick* every hit above is measured against: average volume over 07:11–07:16. It does **not** measure market direction, trend or structure.

| baseline | tagged | spread | verdict |
|---|:---:|---:|---|
| trailing 07:11–07:16 | **11/17** | 129–2,708 = 21× | **kept** |
| cross-day hour-slot (control) | 8/16 | 851–2,239 = 2.6× | rejected |


## Interpretation limits

- Every rate above carries its denominator, and each tool has its own: the pre-London window is 06:45–07:50. **They are not interchangeable.**
- `null` fields are deliberate tool guards, not gaps. They are excluded from denominators rather than counted as zero.
- n=21 is below the project's 30-session threshold for recurrence claims. These are descriptive distributions.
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
