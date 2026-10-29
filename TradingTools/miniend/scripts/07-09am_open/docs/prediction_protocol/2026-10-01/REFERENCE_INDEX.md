# 07–09am REFERENCE INDEX — what exists, and where to read it

**Population:** 17 usable NQ sessions · **Times:** UTC literal · **Prices:** points


> **This is a map, not a verdict.** It tells you which event families are active in a window and which file holds the detail. It does **not** rate them, recommend a side, or decide a trade.


> Every rate in the linked files carries its own denominator. Read the **Limits** section of any report before quoting a number from it.


> **The 15-minute live cards are kept separately** — [`cards/live_cards_15min.md`](cards/live_cards_15min.md). They are the rate/decision layer. This file is the reference layer.


---


## The clock at a glance — 30-minute windows


| window | events active here | detail lives in |
|---|---|---|
| **06:30–07:00** | Pre-London scanner 06:45–07:50 · Opening shape ladder (from 06:55) | §06:30–07:00 |
| **07:00–07:30** | Opening ladder legs · Joint spike+break clusters · Spike recurrence 07:00–07:29 | §07:00–07:30 |
| **07:30–08:00** | Joint clusters 07:31–08:00 · Spike recurrence 07:29–07:31 / 07:58–08:00 · Start-of-hour 08:00 anchor | §07:30–08:00 |
| **08:00–08:30** | Joint clusters 08:01–08:30 · 08:00 high-volume cell (CANDIDATE) · Start-of-hour 08:00 detail | §08:00–08:30 |
| **08:30–09:00** | Joint clusters 08:32–08:59 · Section decay · 08:59 close | §08:30–09:00 |

---


## 06:30–07:00 — pre-event setup

Before the open. Pre-London scanner is the event that owns 06:45–07:00; the opening ladder takes over from 06:55.


| event / information | what it is | where to read it |
|---|---|---|
| **Pre-London scanner** | 06:45–07:50 event, buildup, peak, sell/extension context, per-session | [sections/23…](REMOVED 2026-10-10) |
| Pre-London — what the tool measures | tool scope and definitions | [`24_…Tool_what_this_measures.md`](REMOVED 2026-10-10) |
| Pre-London — metric glossary | what each metric means | [`25_…What_each_metric_means.md`](REMOVED 2026-10-10) |
| **Opening shape ladder** | 06:55–07:15 first-leg direction, leg count median 2, valid sessions 15 | [`07_00am_opening_index.md`](../../../reports/07_00am_opening_index.md) |
| Opening — per-session rows | first-leg direction per day (UP 9/15, DOWN 6/15) | [`findings/07_00am_opening.json`](../../../findings/07_00am_opening.json) |

> **Removed 2026-10-10.** `reports/sections/` was a pure projection of these reports (verified: 0 unique lines across 21 sections); it is gone, along with `render_pending_sections.py`. Promote content into `reports/07-09am.html` directly.

## 07:00–07:30 — opening event

The opening legs. The opening ladder's first-leg direction and the joint clusters overlap here — the ladder covers 06:55–07:15, the clusters are measured from 07:00.


| event / information | what it is | where to read it |
|---|---|---|
| **Joint spike+break clusters** | windows where a volume spike and a structure break co-occur | [`sections/15_detect_changes__Clusters.md`](REMOVED 2026-10-10) |
| · cluster 07:00–07:06 | 16 events / 10/17 days · mean 38.6 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| · cluster 07:06–07:12 | 17 events / 9/17 days · mean 34.5 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| · cluster 07:12–07:18 | 19 events / 12/17 days · mean 31.4 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| · cluster 07:18–07:24 | 12 events / 8/17 days · mean 36.4 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| · cluster 07:24–07:30 | 19 events / 14/17 days · mean 35.9 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| Joint cluster — how to interpret | meaning of joint vs split clusters | [`17_…Interpretation_rules.md`](REMOVED 2026-10-10) |
| Event totals | spikes / breaks / BOTH / split counts | [`16_…Event_totals.md`](REMOVED 2026-10-10) |
| **Spike recurrence (volume)** | how often a spike prints at a minute | [`findings/07-09am_volume_scanner.json`](../../../findings/07-09am_volume_scanner.json) |
| Section report — volume recurrence | recurring spike areas, second method | [`07-09am_spike_measurements.md`](../../../reports/07-09am_spike_measurements.md) |

## 07:30–08:00 — continuation, into the 08:00 anchor


| event / information | what it is | where to read it |
|---|---|---|
| **Joint spike+break clusters 07:30–08:00** | continuation clusters | [`sections/15_detect_changes__Clusters.md`](REMOVED 2026-10-10) |
| · cluster 07:31–07:37 | 12 ev / 10/17 d · mean 28.2 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| · cluster 07:37–07:43 | 12 ev / 7/17 d · mean 33.0 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| · cluster 07:43–07:49 | 14 ev / 6/17 d · mean 38.6 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| · cluster 07:49–07:55 | 14 ev / 7/17 d · mean 57.7 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| · cluster 07:55–08:01 | 17 ev / 13/17 d · mean 48.2 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| **Spike recurrence 07:29–07:58** | including 07:29–07:31 and 07:58–07:59 | [`findings/07-09am_volume_scanner.json`](../../../findings/07-09am_volume_scanner.json) |
| **Start-of-hour anchor (08:00)** | anchor tolerance ladder — the load-bearing result | [`01_…anchor_tolerance_ladder`](REMOVED 2026-10-10) |
| Tolerance ladder, all six anchors | recurrence at each hour | [`10_…Tolerance_ladder_all_six_anchors`](REMOVED 2026-10-10) |
| Pre-anchor padding 04:50 | what happens before the anchor | [`05_…pre_anchor_padding`](REMOVED 2026-10-10) |

## 08:00–08:30 — high-volume hour

The densest hour. Direction here is a CANDIDATE, not a signal — the high-volume contrast (13/15) fails multiplicity correction.


| event / information | what it is | where to read it |
|---|---|---|
| **Joint clusters 08:00–08:30** | the high-volume hour | [`sections/15_detect_changes__Clusters.md`](REMOVED 2026-10-10) |
| · cluster 08:01–08:07 | 17 ev / 10/17 d · mean 51.1 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| · cluster 08:08–08:14 | 18 ev / 11/17 d · mean 49.1 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| · cluster 08:14–08:20 | 20 ev / 9/17 d · mean 48.1 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| · cluster 08:20–08:26 | 21 ev / 13/17 d · mean 37.0 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| · cluster 08:26–08:32 | 14 ev / 7/17 d · mean 51.0 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| **08:00 volume ↔ direction link** | the surviving form of the coin flip | [`02_…Linking_the_coin_flip`](REMOVED 2026-10-10) |
| The one contrast that is real | high vs low volume at the anchor | [`12_…The_one_contrast_that_is_real`](REMOVED 2026-10-10) |
| Do the hours relate? | hour-to-hour agreement vs shuffled null | [`11_…Do_the_hours_relate`](REMOVED 2026-10-10) |
| Leg count expectation | how many legs a move produces | [`04_…Leg_count_the_user_s_2_5`](REMOVED 2026-10-10) |
| 07:16–07:19 spike event | a specific measured spike event | [`19_…Event_the_07_16_07_19_spike`](REMOVED 2026-10-10) |

## 08:30–09:00 — decay

Clusters thin and moves shrink here. Check the day's published rates before treating anything in this window as enterable.


| event / information | what it is | where to read it |
|---|---|---|
| **Joint clusters 08:30–08:59** | late clusters, including the decay window | [`sections/15_detect_changes__Clusters.md`](REMOVED 2026-10-10) |
| · cluster 08:32–08:37 | 17 ev / 10/17 d · mean 49.8 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| · cluster 08:38–08:44 | 14 ev / 8/17 d · mean 35.5 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| · cluster 08:44–08:50 | 11 ev / 8/17 d · mean 35.0 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| · cluster 08:50–08:56 | 19 ev / 8/17 d · mean 31.9 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| · cluster 08:56–08:59 | 5 ev / 5/17 d · mean 15.6 pt | [`07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| What happens after the event | post-anchor behaviour | [`03_…What_happens_after_the_event`](REMOVED 2026-10-10) |
| Per-anchor detail | each hour broken out | [`13_…Per_anchor_detail`](REMOVED 2026-10-10) |
| Unresolved-movement timing | how long a movement stays unresolved | [`26_…H_Average_time_for_unresolved`](REMOVED 2026-10-10) |

---


## Cross-cutting — applies to every window


| what | where to read it |
|---|---|
| Consumption / give-back (how much of a move survives) | [`07-09am_spike_measurements.md`](../../../reports/07-09am_spike_measurements.md) · Consumption · [`findings/07-09am_scan.json`](../../../findings/07-09am_scan.json) |
| Bull/bear structure changes | [`07-09am_spike_measurements.md`](../../../reports/07-09am_spike_measurements.md) · §3 |
| Spike + structure alignment (P-values, significance) | [`07-09am_spike_measurements.md`](../../../reports/07-09am_spike_measurements.md) · §1 |
| Limits — read before quoting any start-of-hour number | [`07_…Limits_read_before_quoting`](REMOVED 2026-10-10) |
| Start-of-hour limits | [`14_…Limits`](REMOVED 2026-10-10) |
| Per-session raw rows (start-of-hour) | [`06_…Per_day_raw_rows`](REMOVED 2026-10-10) |
| Pre-London interpretation limits | [`21_…Interpretation_limits`](REMOVED 2026-10-10) |
| Pre-London phase/confidence readout | [`20_…How_to_read_phase_and_conf`](REMOVED 2026-10-10) |
| Six negative results — do not rebuild | [`07_00am_opening_index.md`](../../../reports/07_00am_opening_index.md) · §8 |
| Event inventory / what is tracked vs NOT-TRACKED | [`docs/INVENTORY.md`](../../INVENTORY.md) · §2 |
| Tool capability matrix | [`docs/FEATURE_MATRIX.md`](../../FEATURE_MATRIX.md) |
| The compact HTML (what I read most) | [`07-09am.html`](../../../reports/07-09am.html) |

---


## Not in the 30-min index (check before you expect it)


| asked-for item | status |
|---|---|
| **30-min filter → next-section conditional** ("if 08:00 was +2, what then?") | ⬜ **not built.** The section has recurrence and direction data, but no verified table conditioning the next window on the previous window's *measurement value*. |
| Per-value conditional direction (pre-drift → leg direction) | ⚪ tested 2026-10-08, **failed** — sign flips across window definitions, fails Bonferroni. |
| Exact NQ price levels for a window | ⬜ the reports publish pt ranges and medians, not price coordinates. Ground levels against bars when needed. |
| A side recommendation | ⬜ **deliberately absent.** This index and the cards point at information; the decision stays with the protocol's VERDICT block. |