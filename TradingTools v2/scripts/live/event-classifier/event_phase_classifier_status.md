# STATUS: Event Phase Classifier

## Session: 2026-09-10

## What's Done

### 1. event_phase_classifier.py (DONE, WORKING)
- **Path**: `E:/1TradingApp/TradingTools/miniend/scripts/event_phase_classifier.py`
- **Method**: 1-min bars, 08:45-10:00 UTC window, 3-phase comparison
- **Logic**: Find absolute high → check which phase (08:45-09:00 / 09:00-09:15 / 09:15-10:00) it falls in → classify
- **Patterns**: CLEAR_0900, BUILDING, PRE_EVENT, LATE_BUILD, MIXED
- **Results**: 50% BUILDING, 33% PRE_EVENT, 17% CLEAR_0900 (12 sessions)
- **Flags**: `--date YYYY-MM-DD`, `--all-dates`, `--aggregate`

### 2. event_london_open_v1.py (DONE, WORKING)
- Updated with `--normalized` flag and `--min-range 14` default
- Measures normalized timeline: 08:58 close = 0%, peak = 100%
- Caps percentages at ±200% for events <50 ticks, floors peak at 40 ticks
- Also has `--bars 5sec,15sec,1min` support

### 3. event_london_open_normalized.py (STILL EXISTS)
- General-purpose normalized analyzer
- Can be repurposed for the next event when parameters change

### 4. Patterns file updated
- `2026-08-10_NQ_EU_patterns.md` — normalized timeline section updated with latest results

## What's NOT Done
- [ ] Volume confirmation for phase classification (distinguish BUILD from PRE_EVENT more robustly)
- [ ] 5-sec resolution phase detection (check if finer bars reveal sub-phases within BUILD)
- [ ] Correlation analysis (BUILD = larger range? PRE_EVENT = reversal?)
- [ ] Test on newer dates beyond Aug 21
- [ ] Add phase classifier results to patterns markdown file

## Key Insight
Only 17% of sessions are textbook "09:00 surge". 50% are BUILDING (multi-phase), 33% PEAK BEFORE THE BELL. This fundamentally changes how to measure the event — a single 09:00 measurement misses most of the action.

## Next Session Agenda
1. Run classifier on any new dates that become available
2. Add volume confirmation logic
3. Add 5-sec sub-phase detection for BUILD sessions
4. Correlate pattern type with overall range / outcome
