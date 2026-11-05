# BOX / FLAG variants — CENSUS SKELETON

> **Status: census only. Nothing here is repaired, deleted, retuned or promoted.**
> This file records *every* BOX/FLAG implementation the repository currently holds so a
> later decision does not have to re-discover them. No threshold VALUE is changed by
> writing it, and no detector reads it.

- Path basis: `TradingTools/miniend/scripts/`
- Searched: every `*.py` under `TradingTools/` (plus `architecture/`) for
  `box`, `BOX_`, `FLAG_`, `detect_box*`, `boxes.append`, `BoxConfig`, `box_pct`.
- Found: **4 implementations** in 3 different senses of the word — plus 1 retired copy
  and 2 non-detector UI references (listed at the end so they are not re-censused).

## The two different meanings (read this first)

| sense | meaning | who owns it |
|---|---|---|
| **BAND BOX** (a.k.a. FLAG) | drop → tight horizontal shelf → recovery, detected from 1-min OHLC bars and a band height | 09–10am |
| **RETRACE BOX** | a structure is called a BOX when its retrace reaches `box_pct` of the initiating leg; below that it is a `V` | `shared/smc_events.py` (+ 11–12am) |

These are **not** the same measurement and their counts are never comparable. A
"BOX" in the 11–12am ladder is a leg-retrace class; a "BOX" in 09–10am is a bar-range
rectangle.

## Census

### 1. `09-10am_open/tools/event_box_pattern_scanner.py` — BAND BOX, live, **PARKED**

| field | value |
|---|---|
| window (UTC) | 09:15–10:00 |
| kind | band box (3 phases: drop → shelf → recover) |
| thresholds | `DROP_TICKS=-20`, `BOX_BAND_PT=15.0`, `CHOP_MIN_BARS=3`, `RECOVER_TICKS=20`, `RECOVER_WINDOW=5`, `BOX_MAX_BARS=15` |
| population | `shared/population.py::usable_sessions` (17 of 20) |
| writes | `event_data/normalized/box_flag/<date>.json` |
| report home | chapter 7a (Parked / Low-confidence) |
| known defect | **band tracking.** The band is rebuilt from wicks and the "rollback" on a band break is a self-assignment (`bbox_max, bbox_min = max(bbox_max, hi), min(bbox_min, lo)`), i.e. it never narrows. On trend days the band absorbs the trend instead of terminating the box, so box counts on C/D sessions are unreliable. |
| status | **PARKED** — kept, not repaired, not deleted. Numbers published only to keep the defect visible. |

### 2. `09-10am_open/.retired/20260930_153617_event_box_pattern_scanner.py` — BAND BOX, retired

| field | value |
|---|---|
| window (UTC) | 09:15–10:00 |
| kind | band box (same grammar, same constants) |
| thresholds | identical to #1 (`-20 / 15.0 / 3 / 20 / 5 / 15`) |
| differences vs #1 | hardcoded population `2026-07-30 .. 2026-08-22` (silently dropped the three September sessions and kept three rollover days with zero bars); `OUTPUT_DIR` pointed at a deleted workflow folder |
| status | **RETIRED** (timestamped copy under `.retired/`). Not imported by anything. |

### 3. `shared/structure.py::detect_boxes(rows, BoxConfig)` — BAND BOX, correct termination, **no consumer**

| field | value |
|---|---|
| window (UTC) | caller-supplied rows (no baked window) |
| kind | band box (drop → shelf → recover) |
| thresholds | `BoxConfig`: `drop_ticks=-20.0`, `box_band_pt=15.0`, `chop_min_bars=3`, `recover_ticks=20.0`, `recover_window=5`, `max_body_bars=15`, `max_drop_bars=3` |
| termination | **correct**: "the box ends at the first bar that breaks the band, not at the cap" |
| consumers | **none** — no module imports `detect_boxes` / `BoxConfig` (verified by repo-wide grep) |
| status | **UNWIRED**. Same numeric grammar as #1 but with the band-break termination #1 lacks. Candidate replacement for #1; **not wired here** (that is a repair decision, out of scope). |

### 4. `shared/smc_events.py` — RETRACE BOX (a classification label, not a bar pattern)

| field | value |
|---|---|
| window (UTC) | derived from the leg sequence, caller-supplied rows |
| kind | retrace box: `retrace >= box_pct%` of the initiating leg → `BOX`, else `V` |
| thresholds | `BOX_PCT_LADDER = (33, 50, 67, 80)`; consumer default `box_pct=50.0` |
| consumers | `11-12am_open/event_1100_structures/run_structures.py` (ladder, `WINDOWS=(2,3,5)`) |
| known defect | none recorded. Note it is a **different meaning** of BOX, so it must never be merged with #1/#3. |
| status | **LIVE** (11–12am section's own definition). Not touched by this census. |

## Non-implementations found by the same grep (do not re-census)

- `09-10am_open/pipelines/build_event_data.py` — **consumer** (`"box_flag": "event_box_pattern_scanner"`), plus the `box_flag` module key and the `SCANNERS` map.
- `09-10am_open/render_parts/report_parts_v2/{common.py,c7_parked.py}` and `renderers/compose_report.py` — **report words/numbers** for chapter 7a.
- `09-10am_open/tests/test_build_event_data.py`, `shared/tests/test_population.py` — tests over the module key / consumer list.
- `07-09am_open/chart/build_section1_marks.py`, `07-09am_open/renderers/render_report.py`, `07-09am_open/tools/nt/nt_live_read.py` — the word "box" as **UI/chart chrome** (hover box, price box, CSS `box-sizing`). No detector.
- `10-11am_open/`, `07-09am_open/` — no BOX/FLAG detector at all.

## Open questions (deliberately unanswered here)

1. Is #3 (`shared/structure.py::detect_boxes`) the intended replacement for #1? Its
   termination rule differs, so wiring it would **change every published box count**.
2. Should the 09–10am chapter 7a keep publishing parked numbers, or drop to a prose note?
3. Do we want the retrace-box (#4) and the band-box (#1/#3) to share the name "BOX" in
   any report? Currently they never appear in the same document.
4. `.retired/` copy: safe to delete on request, but it is evidence of the population bug.

**Nothing above may be actioned without a separate, explicit decision.**
