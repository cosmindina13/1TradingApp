# Plan: Event Phase Classifier

## Goal
Classify NQ EU sessions by event structure — is the 09:00 event a clean single surge, a multi-phase build, or already happened pre-bell?

## Status

### Completed
- **`event_phase_classifier.py`** — working script at `E:/1TradingApp/TradingTools/miniend/scripts/event_phase_classifier.py`
  - Uses 1-min bars over 08:45-10:00 UTC window
  - Classifies into: `CLEAR_0900`, `BUILDING`, `PRE_EVENT`, `LATE_BUILD`, `MIXED`
  - Supports `--date`, `--all-dates`, `--aggregate` flags
  - Verified on all 12 sessions (Jul 30 - Aug 21, 2026)
  - `--aggregate` shows pattern distribution with dates

### Results (12 sessions, 1-min bars)
| Pattern | Count | Dates |
|---------|-------|-------|
| BUILDING | 6 (50%) | Jul30, Aug4, Aug7, Aug12, Aug14, Aug21 |
| PRE_EVENT | 4 (33%) | Aug6, Aug10, Aug13, Aug20 |
| CLEAR_0900 | 2 (17%) | Aug17, Aug19 |

Key finding: Only 2/12 sessions have the classic textbook 09:00 surge. 50% BUILD (multi-phase), 33% peak BEFORE the bell.

### Also completed
- **`event_london_open_v1.py`** updated with `--normalized` and `--min-range` flags
- **`event_phase_classifier.py`** replaces the earlier buggy version
- **`2026-08-10_NQ_EU_patterns.md`** updated with normalized timeline data (119.4t avg, 144.3% drop, 29.5% recovery)

## Next Steps
1. **Next session**: Test the classifier on future/newer dates as they become available
2. **Refine classification**: Add volume confirmation to distinguish BUILD from PRE_EVENT more robustly
3. **Add 5-sec resolution**: Check if finer bars reveal more phases within BUILD sessions
4. **Correlate with price action**: Does BUILD class = larger overall range? Does PRE_EVENT = reversal day?

## Files
- `E:/1TradingApp/TradingTools/miniend/scripts/event_phase_classifier.py` — main classifier
- `E:/1TradingApp/TradingTools/miniend/scripts/event_london_open_v1.py` — normalized event measurement
- `E:/1TradingApp/TradingTools/miniend/scripts/event_london_open_normalized.py` — general-purpose normalized analyzer
- `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/2026-08-10_NQ_EU_patterns.md` — patterns file
