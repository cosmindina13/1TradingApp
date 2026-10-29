# List of stuff that happened

## Large event from 6:45–8:00am

`E:\1TradingApp\TradingTools\miniend\scripts\07-09am_open\reports\07-09am_large_event_french_market_v4.md`

### Components

#### A · Pre-peak — the run up
#### B · Post-peak — the resolution
#### G · Event: the 07:16–07:19 spike (baseline 07:11–07:16) [short Event; median 15s, longest 120s, mean 35.5s]

### General info about the event

#### H1 · What happened to every session - did it end up Higher or lower then it started ? — direction per session.
#### H2 · How long until it resolves - How long did it take to conclude — time from peak to resolution.
#### H4 · Per session - has all the important info — the full per-session row set.

### Phase distribution Categories: how the 17 sessions split across the four phases.

| phase | of 17 | rate |
|---|:---:|---:|
| `BUILDUP` | 2/17 | 11.8% |
| `COORDINATED_SELL` | 7/17 | 41.2% |
| `NEUTRAL` | 3/17 | 17.6% |
| `RESISTANCE_TAG` | 5/17 | 29.4% |

## 07–09am — persistent pattern report

`07-09am_spike_measurements.md`

### 1. Where both happen — spike and structure break together

which minutes carry both a volume spike and a price break.

- measure most popular spikes — recurrent windows, count of distinct days.
- measure largest spikes — the biggest expansion per window.

## Measurs the 7:00am opening

`07_00am_opening_index.md`

shape ladder + every known figure about the opening.

## About the 7:00 and 8:00 opening

`report_start_of_hour.md` · `report_start_of_hour_all_sections.md`

### [01] 1. The anchor-tolerance ladder — the load-bearing result — Chanse to decalate and % to be UP/DOWN — tolerance ladder, late arrivals 2-4min.

### [02] 2. Linking the coin flip to volume — Usless, it measures if it happens, Yes it does happen. — confirms it happens, adds no direction.

### [03] 3. What happens after the event — chanse to get consumed 7:00 are 69.2% and 8:00am 73.7% — HELD/PARTIAL/FULL per anchor.

### [04] 5. The pre-anchor padding (:45 → :00) — Does ±15min goes with the event? — padding agrees with event direction.

| anchor | padding AGREES with event direction |
|---|---:|
| 07:00 | 11/17 (64.7%) |
| 08:00 | 10/17 (58.8%) |

### [07] 1. Coverage — First bar Up/Down — coverage and first-bar direction across all six anchors.

| anchor | complete | no event | first bar UP | p vs 50% | HELD | PARTIAL | FULL |
|---|---:|---:|---:|---:|---:|---:|---:|
| **07:00** | 17/17 | 0 | 7/17 (41.2%) | 0.629 | 5 | 8 | 4 |
| **08:00** | 17/17 | 0 | 13/17 (76.5%) | 0.049 | 5 | 7 | 5 |

### Section index

- **01** Anchor tolerance ladder — the load-bearing result → `report_start_of_hour.md` §1
- **02** Linking the coin flip to volume → `report_start_of_hour.md` §2
- **03** What happens after the event (consumed %) → `report_start_of_hour.md` §3
- **05** Pre-anchor padding :45 → :00 → `report_start_of_hour.md` §5
- **10** Tolerance ladder, all six anchors → `report_start_of_hour_all_sections.md` §2
- **13** Per-anchor detail → `report_start_of_hour_all_sections.md` §5

## Where the reports live

- `report_start_of_hour.md` — the 07:00 + 08:00 measurement, per anchor
- `report_start_of_hour_all_sections.md` — the same engine across all six anchors
- `section_overlay_2026-09-15_avgvol.html` — the chart of that measurement
- `07-09am_spike_measurements.md` — spikes, breaks and consumption across the section
