# 7–8am Pre-London Baseline

**Recorded:** 2026-09-24 UTC  
**Purpose:** Freeze the current active 7–8am behavior before defining the 8–9am event.  
**Source scanner:** `E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open/event_french_market_v4.py`

## Reproduction command

```bash
E:/1TradingApp/.venv/Scripts/python.exe E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open/event_french_market_v4.py --date 2026-08-10 --to 07:50
```

The command was run twice. The two JSON outputs were byte-independent but structurally identical after parsing (`identical = True`).

Local outputs:

- `findings/pre_london_2026-08-10_run1.json`
- `findings/pre_london_2026-08-10_run2.json`

These are local reproducible outputs and remain ignored by Git.

## Input and windows

- Instrument: NQ
- Date: 2026-08-10 UTC
- Main scanner window: 06:45–07:50 UTC
- Resistance sub-window: 07:16–07:19 UTC
- 1-minute rows returned: 66  (lock path; 65 on the half-open default)
- 15-second rows returned: 261  (lock path; 260 on the half-open default)
- Database: `E:/1TradingApp/TradingTools/data/replaydata.duckdb`
- Time basis: UTC

**Boundary behavior — CHANGED 2026-10-01, parity preserved.** At freeze time the SQL used
inclusive end timestamps (`<=`) for BOTH paths. The unlocked path is now half-open
(`<`), matching the project standard `[start, end)`; the `--now`/`--to` lock path stays
inclusive, because the cut minute is genuinely still observable.

This did **not** alter the frozen result: the reproduction command above passes `--to 07:50`,
which takes the lock path, so the inclusive bound is unchanged. Verified 2026-10-01 —
66 one-minute / 261 fifteen-second rows and every recorded field (phase, confidence,
peak, buildup, sell, resistance) are byte-identical to the frozen baseline. The unlocked
default reads 65/260, which is the correct half-open count.

## Observed result

- Phase: `COORDINATED_SELL`
- Confidence: `HIGH`
- Peak timestamp: 07:18 UTC
- Buildup: 232.0 ticks
- Buildup duration: 33 minutes
- Peak body percentage: 56% (reported field is `peak_body_pct`)
- Peak volume ratio: 1.88
- Sell bar: 07:20 UTC
- Sell range: 117.0 ticks
- Sell volume ratio: 2.17
- Initial sell percentage of buildup: 55.2%
- Final sell percentage of buildup: 97.4%
- Event ended: `true`
- Total post-peak scan: 19 minutes

The resistance result includes the existing keys `resistance_detected`, `hits`, `momentum_bars`, `zone`, `best_ts`, `best_vol_ratio`, `trailing_avgvol`, and `window_bars_count`.

## Acceptance decision

- [x] Exact command recorded.
- [x] Known-good session selected from existing scanner evidence.
- [x] Same command run twice.
- [x] Outputs compared and identical.
- [x] Main and resistance windows recorded.
- [x] Resolutions and returned bar counts recorded.
- [x] Key phase, confidence, buildup, peak, resistance, and sell fields recorded.
- [x] Existing inclusive SQL boundary behavior documented.
- [x] Scanner source and thresholds unchanged.

## Limitations

This is a descriptive single-session baseline, not proof of a recurring pattern and not a trading recommendation. It does not implement the missing 8–9am `early_london` event. The result also remains in the legacy scanner schema until an explicit contract adapter is written.
