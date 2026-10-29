---
name: daily-events
description: "Detect daily NQ event patterns using hybrid bar resolution. Three components: resistance signal at peak, buildup length, and sell-off. Covers Pre-London (06:45-07:50 UTC) and extends to other session events as they are added."
whenToUse: Load when the user asks to detect or measure recurring intraday market-event patterns such as the Pre-London open.
trigger_keywords:
  - "pre-london"
  - "pre-london scanner"
  - "liquidity trap"
  - "resistance tag"
  - "coordinated sell"
  - "pre-london pattern"
  - "NQ pre-london"
  - "buildup"
  - "sell-off"
  - "pre-london NQ"
  - "event scan"
  - "pattern scan"
  - "06:45"
  - "07:17"
  - "07:18"
  - "07:20"
  - "raccoon scanner"
  - "miniend scanner"
  - "06:50"
  - "07:30"
  - "event checklist"
  - "quick check"
  - "daily events"
  - "event pattern"
# nav metadata (navigation engagement — keep)
section: daily-events
contract: .hermes/skills/daily-events/SKILL.md
focus_roots:
  - TradingTools/miniend/scripts
seed_hints:
  - TradingTools/miniend/scripts/event_measurer.py
  - TradingTools/miniend/scripts/09-10am_open/event_london_open_v1.py
seed_protocol: architecture/contracts/SEED_PROTOCOL.md
---

# daily-events

# daily-events

`daily-events` owns repeatable market-event measurement, phase classification,
and durable research findings. It answers what happened and how often; it does
not make live trading decisions.

## Navigation

- This section's entry points:
  `TradingTools/miniend/scripts/event_measurer.py` (measurement),
  `TradingTools/miniend/scripts/09-10am_open/event_london_open_v1.py` (event spec).
- For any path or data-source route, use the `project-structure` skill and
  `architecture/tools/nav.py`. Authority: `architecture/ARCHITECTURE.md`; the embedded
  **Contract** below is this section's authority. Load `references/operational.md`
  only for scanner behavior, output fields, and known pitfalls.

## Contract

### Purpose and ownership

- Owns event windows and phase definitions, measurement engines, normalized
  timelines, aggregate statistics, and durable findings with assumptions and
  limitations.
- Does not own live coaching, market-data ingestion, bar construction,
  `perf.db`, vision, or claims that one session proves a recurring pattern.
- Current scripts: `TradingTools/miniend/scripts/`.
- Current findings: `TradingTools/miniend/TradingWorkflow/Trading sessons/findings/`.

### Data authority

| Input | Authority | Use |
|---|---|---|
| Replay bars | `TradingTools/data/replaydata.duckdb` | Primary market-data source. |
| Historical bars | `TradingTools/data/historicaldata.duckdb` | Historical comparison. |
| Event definitions | `TradingTools/miniend/scripts/event_measurer.py` | Script-owned `EVENT_SPECS`; no repository contract folder. |
| Findings | `TradingTools/miniend/TradingWorkflow/Trading sessons/findings/` | Durable research notes. |

### Entry points

- Measurement engine: `TradingTools/miniend/scripts/event_measurer.py`
- 09:00 engine: `TradingTools/miniend/scripts/09-10am_open/event_london_open_v1.py`
- Event schedule: `TradingTools/miniend/TradingWorkflow/Daily_Events_UTC.md`
- Event checklist: `TradingTools/miniend/TradingWorkflow/Trading sessons/event-list.md`

### Relationships

- `db-data-pipeline` supplies canonical bars.
- `miniend` provides query entry points and research orchestration.
- `raccoon-coach` may consume a verified event result as context, not as a
  coaching decision.
- `project-structure` routes architecture questions here.

### Verification

Use UTC dates and explicit bar resolutions. A result is complete only when the
command, date range, source database, output counts, and classification rules
are recorded. Preserve raw measurements separately from interpretation.

## Detailed Reference

`references/operational.md` retains the scanner timeline, three-component
model, output schema, command examples, and percentage/unit pitfalls. Load it
only when those details change the work.

# daily-events

## ⏰ Time Window — Auto-Activate

**This skill auto-activates when the current UTC time is between 06:00 and 07:30.**
No trigger phrase needed — if it's pre-london hours, the scanner is live.

| UTC Time | What's happening | Action |
|---|---|---|
| 06:00–06:45 | Pre-market drift begins | Monitor buildup start |
| 06:45–07:17 | Buildup phase | Track ticks, vol, range |
| 07:17–07:19 | Resistance zone window | **Peak detection** — run scanner |
| 07:19–07:30 | Sell-off / trough | Check if sell confirmed, recovery |

**Outside 06:00–07:30 UTC:** the scanner still works (pass `--date` explicitly), but the skill doesn't auto-load. Use it for post-session review or historical analysis.

## Overview

Detects daily NQ event patterns. Currently covers the **Pre-London (06:45–07:50 UTC) liquidity-trap** using a **hybrid bar resolution**: 1-min bars for trend/sell detection, 15-sec bars for the resistance zone.

The embedded `## Contract` below defines ownership, data authority, section relationships, and verification; use this skill for event behavior and run procedures.

## Future Events (beyond Pre-London)

**London Open (09:00 UTC)** — added 2026-09-10, 14 sessions scanned. Fires every session (100%), always has a volume surge (avg 6.2×), 64% first-move-DOWN. See the standalone scripts below for full pattern profile and bar-size recommendation.

**Standalone scripts (measurement engine):**
- `E:/1TradingApp/TradingTools/miniend/scripts/event_london_open_v1.py` — **Primary**. Runs the 09:00 event across 5-sec, 15-sec, and 1-min bars. Usage: `python event_london_open_v1.py --date 2026-08-12` or `--all-dates --bars 5sec,15sec,1min --aggregate`. Skips missing days, handles errors per-resolution. **Multi-resolution engine** — does NOT produce normalized output (use `event_london_open_normalized.py` for that).
- `E:/1TradingApp/TradingTools/miniend/scripts/event_london_open_normalized.py` — Normalized timeline: 0% = 08:58 baseline, peak=100%, then drop/recovery %. Usage: `python event_london_open_normalized.py`. **Hard rules:** ≥14 tick noise floor (skips noise events), index-based baseline filtering (`bars[idx_0858:]` — find idx by checking `b[0].hour == 8 and b[0].minute >= 58` or `b[0].hour >= 9`, NOT datetime string comparison). See `event-pattern-detection` pitfall #15.
- `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/2026-08-10_NQ_EU_patterns.md` — Event log + full pattern profile including normalized per-day data table.

The 3-component structure (resistance signal → buildup length → sell-off) is the template — each new event gets its own spec in `EVENT_SPECS` within `event_measurer.py`.

**Script:** `E:/1TradingApp/TradingTools/miniend/scripts/pre_london_scanner_v4.py`
**Quick checklist:** `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/event-list.md`
**Event log:** `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/<date>_NQ_EU_pre-london_patterns.md`

## Three Components (checked in order)

| # | Component | What it detects | Bar source |
|---|---|---|---|
| 1 | **Resistance Signal** | Body ≤40% of range + wick ≥4t + vol ≥1.3× trailing avg | 15-sec (07:16–07:19) |
| 2 | **Buildup Length** | Duration (min), ticks gained, avg vol/range per bar | 1-min (06:45 → peak) |
| 3 | **Sell-Off** | Sell bar range, vol ratio, % of buildup erased, recovery by 07:30 | 1-min (peak → trough) |

## Two-Pass Resistance Detection (15-sec bars)

The resistance zone uses **two detection layers**:

1. **Rejection hits** — body ≤40% AND vol ≥1.3× AND wick ≥4t (classic resistance signature)
2. **Momentum bars** — vol ≥1.3× AND range ≥20t (trending bars that bookend the zone)

Both layers merge into a single `zone` object with start/end/bar_count/range. A zone is flagged if EITHER layer fires.

## Usage

```bash
# Single day
/e/1TradingApp/.venv/Scripts/python.exe scripts/pre_london_scanner_v4.py --date 2026-08-10 --to 07:50

# Multi-day aggregate
/e/1TradingApp/.venv/Scripts/python.exe scripts/pre_london_scanner_v4.py --aggregate "2026-07-30,2026-08-03,..."

# Live mode (lock clock)
/e/1TradingApp/.venv/Scripts/python.exe scripts/pre_london_scanner_v4.py --date 2026-08-10 --now 07:45
```

## Output Structure

```
phase: COORDINATED_SELL | BUILDUP | RESISTANCE_TAG | NEUTRAL
confidence: HIGH | PARTIAL | WATCH | NONE
  sell: { bar_utc, sell_range_ticks, sell_vol_ratio, sell_low,
           sell_pct_of_buildup, total_scan_min, event_ended,
           scan_windows[{window, low, drop_ticks, continued}],
           final_low, final_pct_of_buildup, total_drop_ticks }
  resistance_07_17_18: {
    hits: [{ts, body_pct, vol_ratio, wick_up_ticks, range_ticks, is_resistance}],
    momentum_bars: [{ts, body_pct, vol_ratio, wick_up_ticks, range_ticks, is_momentum}],
    zone: { detected, start_utc, end_utc, bar_count, high, low,
            range_ticks, best_vol_ratio, best_body_pct,
            rejection_hits, momentum_bars_count }
  }
```

## ⚠️ Pitfall: Unit Conversion in Percentage Calculations

**Never divide price units by tick units.** When computing `% of buildup erased`:

```python
# WRONG — divides price by ticks, gives meaningless number
final_pct = (peak_high - final_low) / ((peak_high - first_open) / 0.25) * 100

# CORRECT — both numerator and denominator in price units
final_pct = (peak_high - final_low) / (peak_high - first_open) * 100
```

The 0.25 cancels out. If `peak_high` and `first_open` are both prices, the ratio is price/price. The `/ 0.25` converts to ticks but then you're dividing price by ticks — that's the bug that produced 24.4% instead of 97.4% on 2026-08-10.

## ⚠️ Pitfall: `buildup_ticks` scope

`buildup_ticks` is computed in `analyze_day()`, NOT inside `find_peak_and_sell()`. If you add percentage fields to the sell metrics dict inside `find_peak_and_sell()`, compute the denominator inline:

```python
# Inside find_peak_and_sell():
denom = max(peak_high - bars_1m[0][1], 0.25)  # price units, not ticks
sell_pct = (peak_high - sell_low) / denom * 100
```

## Baseline (2026-08-10)

| Component | Value |
|---|---|
| Buildup | 28 min, +236 ticks, avg vol 3,088, avg range ~30t |
| Resistance zone | 07:17:15 → 07:18:45 (8 bars, 64t span) |
| Rejection hits | 2 (07:18:30: body 4%, wick 19t, vol 2.00×; 07:18:45: body 25%, wick 5t, vol 1.52×) |
| Momentum bars | 6 (vol ≥1.3× AND range ≥20t) |
| Sell bar | 07:20, 117t range, 2.17× vol, 55.2% of buildup erased |
| Trough | 07:33, 97.4% total erased, ~0% recovery by 07:30 |

## Event Infrastructure

- **Quick checklist** (`event-list.md`): 3-component at-a-glance status. Read this when something feels off — 30 seconds, 3 checks.
- **Detailed event log** (`<date>_NQ_EU_pre-london_patterns.md`): Full field schema with all phases (A/B/C/D), per-session values, and multi-day aggregates. Read this only when the event is close or you need precision.

## Related Skills

- **miniend** — data analysis command center, DB queries, bar data
- **raccoon-coach** — live trading co-pilot, session startup, playbook references
- **db-data-pipeline** — ETL, DuckDB schema, bar data architecture
