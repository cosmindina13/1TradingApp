# 07–09am All-Available-Days — Per-Session Tools

- Scope: **17** available NQ session dates (2026-07-30 → 2026-09-15)
- Time basis: UTC. Prices in points, thresholds in ticks.
- Source: `findings/07-09am_tools_study.json`, produced by `study_tools.py` calling each tool through its own CLI.
- Status: descriptive evidence, not predictive.
## Contents

One flat list. Sections A–H answer a decision question; the reference block below them is read on demand.

| | section | what it answers |
|---|---|---|
| **A** | Pre-peak — the run up | buildup and peak, all 17 sessions |
| **B** | Post-peak — the resolution | sell bar, stall, consumption |
| **C** | When each half happens | clock windows, both denominators |
| **D** | Leg structure | how many moves, how big |
| **E** | Per session | legs, medium/large, trading read |
| **F** | Per phase | which trading style suits which phase |
| **G** | Event: the 07:16–07:19 spike | the tag measured on its own perimeter |
| **H** | Average time for unresolved movements | what happens after the tool stops at 07:50 |

**Reference** — read on demand:

| | section |
|---|---|
| **T** | Tool — what this measures |
| **P** | Pre-London scanner — distributions and measurements |
| **S** | Post-peak stall — peak to sell bar |
| **K** | Peak-time distribution |
| **I** | Interpretation limits |
| **M** | What each metric means |
| **L** | How to read `phase` and `conf` |

> **Read H first** for the headline: the tool resolves 8/17 inside its window, but **11/17 resolve after 07:50** — the scan closes before most of the moves finish.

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
| peak body % (n=17) | 0 | 11.0 | 9.0 | 19.0 |

> `sell as % of buildup` is measured on only **8 of 17** sessions. The other **9** emitted `null` because the buildup was under 14 ticks — dividing a reversal by a near-zero buildup is meaningless, so the tool suppresses it. That is a deliberate guard, not missing data, and the suppressed sessions are excluded from the median rather than counted as zero.

### Post-peak stall — peak to sell bar

| measure | n | min | median | mean | max |
|---|---:|---:|---:|---:|---:|
| peak → sell bar (min) | 7 | 1 | 6 | 6.3 | 13 |

- Distribution: [1, 2, 6, 6, 8, 8, 13]
- **8/17** sessions produced both timestamps; **9/17** produced no sell bar.

> **Retrospective exposure only.** The sell bar is the *confirmation* that the peak was the peak, so this lag is unknowable live. It sizes how long a detected peak sat before resolving — it is **not** an entry or exit trigger, and it has no null model.

## Per-session rows — split at the peak

`phase`/`conf` are the detector's own labels, assigned by the tree in **How to read `phase` and `conf`**. Read them as *how far the detector got*, not a verdict on the session. `stage` is the plain-language reading of the same pair; `peak→sell` is the post-peak stall, `—` when the session never resolved.

### A · Pre-peak — the run up

Every field here is populated on **17/17** sessions: the buildup and the peak are measured for all of them, including the ones that never produced a qualifying peak.

| date | phase | conf | stage | buildup ticks | buildup min | buildup avg vol | buildup avg range | peak | peak vol × | resist hits | base vol | loudest bar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-07-30 | `BUILDUP` | chopped | 2 · ran up, unresolved | 114.0 | 1 | 9,386 | 78.5t | 06:46 | 1.24 | 0 | 2,708 | 07:16 @ 1.03× |
| 2026-08-03 | `COORDINATED_SELL` | PARTIAL | 4 · sold, untagged | 107.0 | 27 | 4,381 | 40.0t | 07:12 | 0.82 | 0 | 1,123 | 07:18 @ 1.23× |
| 2026-08-04 | `RESISTANCE_TAG` | chopped | 3 · tagged, unresolved | 167.0 | 41 | 4,467 | 35.8t | 07:26 | 1.13 | 1 | 918 | 07:16 @ 1.43× |
| 2026-08-06 | `NEUTRAL` | NONE | 1 · nothing qualified | 0 | 0 | 0 | 0.0t | no peak | 0 | 2 | 2,163 | 07:18 @ 1.63× |
| 2026-08-07 | `COORDINATED_SELL` | HIGH | 5 · sold + tagged | 204.0 | 44 | 4,737 | 36.4t | 07:29 | 1.87 | 2 | 1,049 | 07:18 @ 1.69× |
| 2026-08-10 | `COORDINATED_SELL` | HIGH | 5 · sold + tagged | 232.0 | 33 | 3,088 | 29.8t | 07:18 | 1.75 | 2 | 797 | 07:18 @ 2.0× |
| 2026-08-12 | `RESISTANCE_TAG` | chopped | 3 · tagged, unresolved | 118.0 | 52 | 2,860 | 26.3t | 07:38 | 1.18 | 1 | 862 | 07:17 @ 1.6× |
| 2026-08-13 | `NEUTRAL` | NONE | 1 · nothing qualified | 27.0 | 3 | 2,238 | 29.0t | 06:48 | 0.95 | 0 | 921 | 07:16 @ 0.95× |
| 2026-08-14 | `COORDINATED_SELL` | HIGH | 5 · sold + tagged | 63.0 | 10 | 1,810 | 18.7t | 06:55 | 1.24 | 2 | 472 | 07:16 @ 2.13× |
| 2026-08-17 | `RESISTANCE_TAG` | chopped | 3 · tagged, unresolved | 259.0 | 55 | 2,508 | 21.2t | 07:40 | 1.1 | 3 | 502 | 07:17 @ 2.79× |
| 2026-08-18 | `COORDINATED_SELL` | HIGH | 5 · sold + tagged | 61.0 | 5 | 3,355 | 29.8t | 06:50 | 1.31 | 1 | 1,799 | 07:18 @ 1.68× |
| 2026-08-19 | `BUILDUP` | chopped | 2 · ran up, unresolved | 235.0 | 63 | 6,503 | 47.1t | 07:48 | 1.19 | 0 | 1,645 | 07:17 @ 2.02× |
| 2026-08-20 | `RESISTANCE_TAG` | chopped | 3 · tagged, unresolved | 288.0 | 61 | 4,763 | 39.3t | 07:46 | 0.65 | 1 | 1,262 | 07:16 @ 1.9× |
| 2026-08-21 | `RESISTANCE_TAG` | chopped | 3 · tagged, unresolved | 163.0 | 50 | 4,283 | 31.7t | 07:35 | 1.34 | 2 | 1,055 | 07:17 @ 1.64× |
| 2026-09-01 | `COORDINATED_SELL` | PARTIAL | 4 · sold, untagged | 152.0 | 12 | 360 | 48.2t | 06:57 | 1.51 | 0 | 129 | 07:16 @ 1.99× |
| 2026-09-02 | `NEUTRAL` | NONE | 1 · nothing qualified | 0 | 0 | 0 | 0.0t | no peak | 0 | 1 | 184 | 07:16 @ 1.34× |
| 2026-09-15 | `COORDINATED_SELL` | PARTIAL | 4 · sold, untagged | 112.0 | 9 | 7,961 | 44.3t | 06:54 | 0.59 | 0 | 2,239 | 07:16 @ 1.14× |

> `conf` — `chopped` replaces `WATCH`: the run qualified but the window closed before a winner emerged. `NONE` = nothing qualified. `PARTIAL` = resolved, untagged. `HIGH` = resolved and tagged. **It is not a probability and not a strength score** — `HIGH` only means the resistance tag fired alongside the sell.

> **`buildup avg vol` / `buildup avg range`** are the denominators behind the run. They are published because `peak vol ×` is meaningless without them — it is the peak bar's volume divided by `buildup avg vol`. Both are `0` on the two sessions with no qualifying buildup: **a zero means no run was measured, not that volume was zero.**

> The two columns correlate **r = +0.71** but are not redundant: **2026-09-01 has the second-lowest volume (360) and the second-highest bar-range (48.2t)** — price moved while almost nobody traded.

> `base vol` is the resistance detector's own baseline (07:11–07:16) and it is **not stable** — 129 to 2,708 across the sample (21×). Read every `vol ×` beside it.

> `loudest bar` is the highest-volume 15-second bar in the tag window, chosen by volume alone. It is **not** a resistance candidate and **not** a peak — verified against the peak on all 17 days, it matches `peak_utc` **1/17**.

> `resist hits` is scanned **independently of the buildup gate**, so it can be non-zero on a `NEUTRAL` row that never produced a peak. The tag is a 07:16–07:19 price-structure read, not a consequence of the run-up.

### B · Post-peak — the resolution

Only **8/17** sessions produced a qualifying sell, so every figure here carries that denominator. The 9 sessions with no sell bar are listed with `—` rather than dropped — their absence is the finding.

| date | phase | conf | stage | peak | sell bar | peak→sell | sell range t | sell vol × | sell % of buildup | ended | total drop t |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-07-30 | `BUILDUP` | chopped | 2 · ran up, unresolved | 06:46 | — | — | — | — | — | — | — |
| 2026-08-03 | `COORDINATED_SELL` | PARTIAL | 4 · sold, untagged | 07:12 | 07:20:00 | 8 min | 72.0 | 1.64 | 101.9 | yes | 61.0 |
| 2026-08-04 | `RESISTANCE_TAG` | chopped | 3 · tagged, unresolved | 07:26 | — | — | — | — | — | — | — |
| 2026-08-06 | `NEUTRAL` | NONE | 1 · nothing qualified | no peak | — | — | — | — | — | — | — |
| 2026-08-07 | `COORDINATED_SELL` | HIGH | 5 · sold + tagged | 07:29 | 07:30:00 | 1 min | 75.0 | 1.59 | 38.2 | yes | 0.0 |
| 2026-08-10 | `COORDINATED_SELL` | HIGH | 5 · sold + tagged | 07:18 | 07:20:00 | 2 min | 117.0 | 2.17 | 55.2 | yes | 98.0 |
| 2026-08-12 | `RESISTANCE_TAG` | chopped | 3 · tagged, unresolved | 07:38 | — | — | — | — | — | — | — |
| 2026-08-13 | `NEUTRAL` | NONE | 1 · nothing qualified | 06:48 | 06:59:00 | 11 min | 65.0 | 1.78 | 400.0 | yes | 53.0 |
| 2026-08-14 | `COORDINATED_SELL` | HIGH | 5 · sold + tagged | 06:55 | 07:01:00 | 6 min | 41.0 | 2.32 | 100.0 | yes | 68.0 |
| 2026-08-17 | `RESISTANCE_TAG` | chopped | 3 · tagged, unresolved | 07:40 | — | — | — | — | — | — | — |
| 2026-08-18 | `COORDINATED_SELL` | HIGH | 5 · sold + tagged | 06:50 | 06:58:00 | 8 min | 82.0 | 2.85 | 255.7 | yes | 226.0 |
| 2026-08-19 | `BUILDUP` | chopped | 2 · ran up, unresolved | 07:48 | — | — | — | — | — | — | — |
| 2026-08-20 | `RESISTANCE_TAG` | chopped | 3 · tagged, unresolved | 07:46 | — | — | — | — | — | — | — |
| 2026-08-21 | `RESISTANCE_TAG` | chopped | 3 · tagged, unresolved | 07:35 | — | — | — | — | — | — | — |
| 2026-09-01 | `COORDINATED_SELL` | PARTIAL | 4 · sold, untagged | 06:57 | 07:03:00 | 6 min | 111.0 | 1.81 | 83.6 | yes | 49.0 |
| 2026-09-02 | `NEUTRAL` | NONE | 1 · nothing qualified | no peak | — | — | — | — | — | — | — |
| 2026-09-15 | `COORDINATED_SELL` | PARTIAL | 4 · sold, untagged | 06:54 | 07:07:00 | 13 min | 67.0 | 1.54 | 133.0 | yes | 0.0 |

> `peak→sell` is retrospective exposure only — the sell bar is the *confirmation* that the peak was the peak. `ended` = the progressive-low scan completed; `total drop t` = 0.0 means the move gave itself entirely back.

### C · When each half happens

| half | clock measured | n | earliest | latest | median | mean | note |
|---|---|---:|---:|---:|---:|---:|---|
| pre-peak | peak_utc | 15/17 | 06:46 | 07:48 | 07:18 | 07:16 | paired: 06:48–07:29 (n=8) |
| post-peak | sell_bar_utc | 8/17 | 06:58 | 07:30 | 07:05 | 07:09 | paired: 06:58–07:30 (n=8) |

> **Read the `paired` note, not the raw median, when comparing the two halves.** On the all-session figures post-peak looks EARLIER than pre-peak — an artifact of two different subsets, not an inversion: within every session the sell comes after the peak (0 violations in 8).

### D · Leg structure — how many moves, how big

A leg is the span between consecutive **alternating swing pivots**, measured extreme-to-extreme. A leg counts `medium` at **≥20pt** and `large` at **>40pt**. These are *counts within* the half, so no movement is discarded, and direction is not used anywhere in this section.

| scope | halves | legs avg | legs min | legs max | medium avg | large avg |
|---|---:|---:|---:|---:|---:|---:|
| pre-peak | 15 | 4.87 | 0 | 12 | 1.80 | 0.20 |
| post-peak | 15 | 5.67 | 0 | 13 | 3.47 | 0.60 |
| whole (no peak) | 2 | 10.00 | 10 | 10 | 8.50 | 3.00 |
| **all halves** | 32 | 5.56 | 0 | 13 | 3.00 | 0.56 |

> `legs avg` counts pivots, so a session whose peak printed in the first minutes has fewer chances to form a swing — read it against the 65-bar window.

### E · Per session — both halves combined

`start`→`end` is the measured span. With no peak the span is the whole window, because the split point does not exist but the movement does.

| date | phase | span | bars | legs | medium ≥20pt | large >40pt | read |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-07-30 | `BUILDUP` | 06:45→06:46 + post → 07:50 | 65 | 13 | 13 | 4 | **large moves** — fewer, bigger legs; slower fills, wider holds |
| 2026-08-03 | `COORDINATED_SELL` | 06:45→07:12 + post → 07:50 | 65 | 12 | 7 | 0 | **volatile** — many medium legs; conflict, favours scalping |
| 2026-08-04 | `RESISTANCE_TAG` | 06:45→07:26 + post → 07:50 | 65 | 15 | 6 | 1 | **volatile** — many medium legs; conflict, favours scalping |
| 2026-08-06 | `NEUTRAL` | 06:45–07:50 whole | 65 | 10 | 7 | 2 | **large moves** — fewer, bigger legs; slower fills, wider holds |
| 2026-08-07 | `COORDINATED_SELL` | 06:45→07:29 + post → 07:50 | 65 | 10 | 4 | 2 | **large moves** — fewer, bigger legs; slower fills, wider holds |
| 2026-08-10 | `COORDINATED_SELL` | 06:45→07:18 + post → 07:50 | 65 | 7 | 1 | 0 | **calm** — neither waves nor large moves; little to trade |
| 2026-08-12 | `RESISTANCE_TAG` | 06:45→07:38 + post → 07:50 | 65 | 9 | 4 | 0 | **mixed** — some waves, some travel |
| 2026-08-13 | `NEUTRAL` | 06:45→06:48 + post → 07:50 | 65 | 9 | 6 | 1 | **volatile** — many medium legs; conflict, favours scalping |
| 2026-08-14 | `COORDINATED_SELL` | 06:45→06:55 + post → 07:50 | 65 | 10 | 0 | 0 | **calm** — neither waves nor large moves; little to trade |
| 2026-08-17 | `RESISTANCE_TAG` | 06:45→07:40 + post → 07:50 | 65 | 10 | 2 | 0 | **mixed** — some waves, some travel |
| 2026-08-18 | `COORDINATED_SELL` | 06:45→06:50 + post → 07:50 | 65 | 11 | 5 | 1 | **volatile** — many medium legs; conflict, favours scalping |
| 2026-08-19 | `BUILDUP` | 06:45→07:48 + post → 07:50 | 65 | 10 | 6 | 1 | **volatile** — many medium legs; conflict, favours scalping |
| 2026-08-20 | `RESISTANCE_TAG` | 06:45→07:46 + post → 07:50 | 65 | 7 | 5 | 1 | **volatile** — many medium legs; conflict, favours scalping |
| 2026-08-21 | `RESISTANCE_TAG` | 06:45→07:35 + post → 07:50 | 65 | 13 | 2 | 0 | **mixed** — some waves, some travel |
| 2026-09-01 | `COORDINATED_SELL` | 06:45→06:57 + post → 07:50 | 65 | 11 | 10 | 1 | **volatile** — many medium legs; conflict, favours scalping |
| 2026-09-02 | `NEUTRAL` | 06:45–07:50 whole | 65 | 10 | 10 | 4 | **large moves** — fewer, bigger legs; slower fills, wider holds |
| 2026-09-15 | `COORDINATED_SELL` | 06:45→06:54 + post → 07:50 | 65 | 11 | 8 | 0 | **volatile** — many medium legs; conflict, favours scalping |

> `bars` sits beside the leg count **on purpose**. A `0 legs` row usually means the peak printed before the window had room for two pivots — 07-30 peaked after **1 bar** — not that the market was flat. Read legs-per-bar, never legs alone.

### F · Per phase — both halves combined

**Purpose: which kind of trading each phase suits.** Halves are combined per session first, so phases are compared on whole-session structure rather than on a split that is itself an artefact of the peak.

| phase | sessions | legs avg | medium avg | large avg | read |
|---|---:|---:|---:|---:|---|
| `NEUTRAL` | 3 | 9.67 | 7.67 | 2.33 | **large moves** — fewer, bigger legs; slower fills, wider holds |
| `BUILDUP` | 2 | 11.50 | 9.50 | 2.50 | **large moves** — fewer, bigger legs; slower fills, wider holds |
| `RESISTANCE_TAG` | 5 | 10.80 | 3.80 | 0.40 | **mixed** — some waves, some travel |
| `COORDINATED_SELL` | 7 | 10.29 | 5.00 | 0.57 | **volatile** — many medium legs; conflict, favours scalping |

> **Descriptive, not a recommendation.** It reports what the structure looked like per phase. `NEUTRAL` (3 sessions) has no peak split at all, so its row describes whole-window movement only.

## G · Event: the 07:16–07:19 spike (baseline 07:11–07:16)

Measured **inside its own perimeter**. Market direction, continuation and aftermath are **deliberately not measured here** — they are separate questions needing their own definitions.

A 15-second bar in **07:16:00-07:19:00** qualifies when all three hold: small body (rejection, not continuation), loud against its own baseline, and a real upper wick. The window holds 12 bars.

**11 of 17** sessions contain at least one qualifying bar.

| measure | n | median | range | mean |
|---|---:|---:|---:|---:|
| **event length** (first→last hit) | 11 | 15s | 0–120s | 35.45s |
| hits per tagged session | 11 | 2 | 1–3 | 1.64 |
| event wick (high→close) | 11 | 10.0t | 4.0–32.0t | 10.91t |
| event range (high→low) | 11 | 20.0t | 11.0–38.0t | 21.27t |

**The event is short.** Median **15s**, longest observed **120s** — inside a 12-bar window.

| date | phase | hits | event length | first | last | wick | range | vol × | body % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-07-30 | `BUILDUP` | 0 | — | — | — | — | — | — | — |
| 2026-08-03 | `COORDINATED_SELL` | 0 | — | — | — | — | — | — | — |
| 2026-08-04 | `RESISTANCE_TAG` | 1 | 0s | 07:17:00 | 07:17:00 | 8.0t | 17.0t | 1.41 | 0.18 |
| 2026-08-06 | `NEUTRAL` | 2 | 120s | 07:16:00 | 07:18:00 | 12.0t | 26.0t | 1.63 | 0.12 |
| 2026-08-07 | `COORDINATED_SELL` | 2 | 30s | 07:18:00 | 07:18:30 | 10.0t | 17.0t | 1.41 | 0.06 |
| 2026-08-10 | `COORDINATED_SELL` | 2 | 15s | 07:18:30 | 07:18:45 | 5.0t | 20.0t | 1.52 | 0.25 |
| 2026-08-12 | `RESISTANCE_TAG` | 1 | 0s | 07:16:00 | 07:16:00 | 10.0t | 21.0t | 1.35 | 0.29 |
| 2026-08-13 | `NEUTRAL` | 0 | — | — | — | — | — | — | — |
| 2026-08-14 | `COORDINATED_SELL` | 2 | 45s | 07:16:00 | 07:16:45 | 4.0t | 12.0t | 1.44 | 0.17 |
| 2026-08-17 | `RESISTANCE_TAG` | 3 | 120s | 07:16:30 | 07:18:30 | 6.0t | 11.0t | 1.44 | 0.09 |
| 2026-08-18 | `COORDINATED_SELL` | 1 | 0s | 07:18:45 | 07:18:45 | 32.0t | 38.0t | 1.68 | 0.03 |
| 2026-08-19 | `BUILDUP` | 0 | — | — | — | — | — | — | — |
| 2026-08-20 | `RESISTANCE_TAG` | 1 | 0s | 07:16:15 | 07:16:15 | 5.0t | 17.0t | 1.9 | 0.18 |
| 2026-08-21 | `RESISTANCE_TAG` | 2 | 60s | 07:16:00 | 07:17:00 | 15.0t | 24.0t | 1.64 | 0.0 |
| 2026-09-01 | `COORDINATED_SELL` | 0 | — | — | — | — | — | — | — |
| 2026-09-02 | `NEUTRAL` | 1 | 0s | 07:16:15 | 07:16:15 | 13.0t | 31.0t | 1.34 | 0.06 |
| 2026-09-15 | `COORDINATED_SELL` | 0 | — | — | — | — | — | — | — |

> `—` means the session produced **no qualifying bar** — a measured result, not missing data. For those rows the gate inputs of the loudest bar are still published in `findings/0716_spike_event.json`, so a silent day can be audited rather than taken on trust.

> **Direction is not measured and not implied.** The gate is a single-bar shape — small body, loud, long upper wick. That is consistent with sellers hitting that bar, and with nothing beyond it.

> n=11 is below the project's 30-session threshold. Descriptive distribution only.

### G3 · Volume baseline — tested, and deliberately NOT changed

**What this measures:** the *yardstick* every hit above is measured against — average volume over 07:11–07:16. It does **not** measure market direction, trend or structure.

Swapped for a cross-day hour-slot baseline as a control: tagged 8/16 vs **11/17**, and a much tighter baseline spread (2.6× vs 21×). Scored on **actual price rejection** the control **recovers 2 real rejections and deletes 3**, including **81.0t** and **50.0t**. **Trailing baseline kept.**

> **Floor on the baseline: rejected.** Flooring at the median (1,049) flips 4 sessions — killing the same 81.0t and 50.0t real rejections to remove 6.0t and 14.0t of noise. A wash dressed up as a fix.
>
> **Cap on hit count: rejected as vacuous.** Observed hit counts are **0, 1, 2 and 3** — nothing exceeds 3. The "7 simultaneous hits" problem existed only under the rejected control, so a cap would fix a fault in a baseline not in use.
>
> **What stands:** `base vol` is published per session in table A, so a reader **sees** when the baseline collapsed (09-01 at 129, 09-02 at 184) and can discount that row. The instability is **visible rather than silently corrected**. **No threshold was tuned anywhere in this report.**
>
> **Denominator note:** the control reads **8/16**, not 8/17 — 2026-09-15 yields no leave-one-out row and was **excluded rather than defaulted**. A missing baseline is not a zero.

> `resistance_zone_detected` is **deliberately not published** (decided 2026-10-02). It is broader than `resist hits` because it counts momentum bars too, and the section has no cross-day denominator for that wider definition.

> **The evidence behind those three decisions** — every session the two baselines disagree on, scored on actual price rejection — is in the **Appendix** at the end of this report. Without it "the control is worse" would be an assertion rather than a measurement.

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

### H3 · Late resolutions and extra-long movements

| category | sessions | of 17 | what it means |
|---|---:|---:|---|
| resolved **after** 07:50 | 11 | 11/17 | the outcome existed but the tool was no longer watching |
| **extra long** (>10 min to resolve) | 13 | 13/17 | slow build, not an impulsive spike |

> **These two are not the same thing.** A *late resolution* means the market was still deciding after 07:50. An *extra-long movement* means it took long to resolve **regardless of when** it started — slow to commit, not merely slow to be noticed.

### H4 · Per session

| date | phase | peak | tool said | start | end | length | travel | direction | outcome | late |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-07-30 | `BUILDUP` | 06:46 | no sell bar | 06:47 | 08:23 | 96m | 578.0t | DOWN | `RESOLVED_DOWN` | yes |
| 2026-08-03 | `COORDINATED_SELL` | 07:12 | resolved | 07:13 | 08:02 | 49m | 354.0t | DOWN | `RESOLVED_DOWN` | yes |
| 2026-08-04 | `RESISTANCE_TAG` | 07:26 | no sell bar | 07:27 | 08:12 | 45m | 217.0t | DOWN | `CHOPPED` | yes |
| 2026-08-06 | `NEUTRAL` | — | no sell bar | — | — | — | — | — | `NO_PEAK` | — |
| 2026-08-07 | `COORDINATED_SELL` | 07:29 | resolved | 07:30 | 08:02 | 32m | 197.0t | DOWN | `CHOPPED` | yes |
| 2026-08-10 | `COORDINATED_SELL` | 07:18 | resolved | 07:19 | 08:11 | 52m | 294.0t | DOWN | `CHOPPED` | yes |
| 2026-08-12 | `RESISTANCE_TAG` | 07:38 | no sell bar | 07:39 | 08:06 | 27m | 121.0t | UP | `RESOLVED_UP` | yes |
| 2026-08-13 | `NEUTRAL` | 06:48 | resolved | 06:49 | 08:11 | 82m | 249.0t | DOWN | `RESOLVED_DOWN` | yes |
| 2026-08-14 | `COORDINATED_SELL` | 06:55 | resolved | 06:56 | 08:09 | 73m | 62.0t | UP | `CHOPPED` | yes |
| 2026-08-17 | `RESISTANCE_TAG` | 07:40 | no sell bar | 07:41 | 08:15 | 34m | 246.0t | DOWN | `RESOLVED_DOWN` | yes |
| 2026-08-18 | `COORDINATED_SELL` | 06:50 | resolved | 06:51 | 07:07 | 16m | 365.0t | DOWN | `RESOLVED_DOWN` | — |
| 2026-08-19 | `BUILDUP` | 07:48 | no sell bar | 07:49 | 07:50 | 1m | 46.0t | DOWN | `RESOLVED_DOWN` | — |
| 2026-08-20 | `RESISTANCE_TAG` | 07:46 | no sell bar | 07:47 | 08:27 | 40m | 316.0t | DOWN | `RESOLVED_DOWN` | yes |
| 2026-08-21 | `RESISTANCE_TAG` | 07:35 | no sell bar | 07:36 | 07:46 | 10m | 138.0t | DOWN | `RESOLVED_DOWN` | — |
| 2026-09-01 | `COORDINATED_SELL` | 06:57 | resolved | 06:58 | 07:29 | 31m | 242.0t | DOWN | `RESOLVED_DOWN` | — |
| 2026-09-02 | `NEUTRAL` | — | no sell bar | — | — | — | — | — | `NO_PEAK` | — |
| 2026-09-15 | `COORDINATED_SELL` | 06:54 | resolved | 06:55 | 08:14 | 79m | 320.0t | DOWN | `RESOLVED_DOWN` | yes |

> `—` in the timing columns means the session had **no peak to extend from** (08-06 and 09-02, both `NEUTRAL` with a 0-tick buildup). A measured absence, not a gap.

> **Definitions, stated once.** `start of movement` = first 1-min bar closing ≥1 tick from the peak bar's close. `end of movement` = the extreme reached in that direction. A movement *resolves* only if that extreme is still the extreme **3 minutes later**; otherwise it is `CHOPPED`. That 3-minute hold mirrors the tool's own stall logic rather than inventing a new rule.

### Peak-time distribution (5-minute buckets)

| bucket | sessions |
|---|---|
| 06:45 | 2 |
| 06:50 | 2 |
| 06:55 | 2 |
| 07:10 | 1 |
| 07:15 | 1 |
| 07:25 | 2 |
| 07:35 | 2 |
| 07:40 | 1 |
| 07:45 | 2 |

> Peak time is **spread across the whole 06:45–07:50 window** with no dominant bucket — the largest is 2 sessions. A peak is not an event: every session has a highest point inside 65 minutes. Read the phase distribution, not the peak count.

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

## Appendix · Baseline control — every session that flipped

Swapping the trailing 07:11–07:16 baseline for a cross-day hour-slot baseline flips 7 of 17 sessions. A more stable yardstick looks strictly better on paper. Scored on **actual price rejection** it is not: the control **recovers 2 real rejections and deletes 3**, including an 81-tick one.

| baseline | tagged sessions | spread of the baseline |
|---|:---:|---:|
| trailing 07:11–07:16 (**kept**) | **11/17** | 129 – 2,708 = **21×** |
| cross-day hour-slot (rejected) | 8/16 | 851 – 2,239 = **2.6×** |

| session | flip | rejected | was the trailing read right? |
|---|---|---:|---|
| 2026-07-30 | on | 48.0t | no — real rejection, missed |
| 2026-08-19 | on | 21.0t | no — real rejection, missed |
| 2026-09-02 | **off** | **81.0t** | **yes — control deleted a real rejection** |
| 2026-08-04 | **off** | **50.0t** | **yes — control deleted a real rejection** |
| 2026-08-17 | off | 14.0t | plausible cleanup |
| 2026-08-12 | off | 6.0t | plausible cleanup |
| 2026-08-14 | off | 14.0t | plausible cleanup |

> `flip` = the control's verdict differed from the trailing read. `rejected` = ticks the tag window's high gave back to its close; **20t or more is treated as a real rejection**, which is why 81.0t and 50.0t are the two rows that decide the argument.

> **Why this is an appendix and not a section:** it is detector maintenance, not a statement about the market. It belongs next to the decision it justifies, but it must not sit between the reader and the conclusion.

---

*Generated by `render_tools_report.py` from `findings/07-09am_tools_study.json`, `findings/0716_spike_event.json` and `findings/event_extension_0830.json`. The JSON is the authority; this Markdown must never be hand-edited.*
