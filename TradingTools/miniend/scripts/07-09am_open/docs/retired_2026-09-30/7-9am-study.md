> ⚠️ **HISTORICAL — SUPERSEDED 2026-09-30. NOT PRODUCTION.**
> Everything below documents tooling that was **retired**, not the section's
> current pipeline. The scripts it names no longer exist, and its commands
> **will not run**. Do not follow it. For the live pipeline read
> `../README.md`; for the live tool inventory read `../INVENTORY.md`.
> Kept only as the record of *why* the early-London module was retired.

# 07–09am 8–9am Study

**Status:** Step 8 descriptive study  
**Source:** `early_london_measurement.py`  
**Database:** `E:/1TradingApp/TradingTools/data/replaydata.duckdb`

## Population

- Candidate dates inspected: 20
- Complete 08:00–09:00 core sessions: 17
- Incomplete/missing core sessions: 3
- Incomplete dates remain in the output and are excluded from the core denominator.
- Resolution: 1 minute
- Time basis: UTC
- Core window: `[08:00, 09:00)`

The three incomplete dates are 2026-07-31, 2026-08-05, and 2026-08-11. They contain overnight data rather than a complete 08:00–09:00 NQ session.

## Complete-session core observations

| Date | Net points | Direction | Strength |
|---|---:|---|---|
| 2026-07-30 | -42.25 | DOWN | WEAK |
| 2026-08-03 | -5.75 | DOWN | WEAK |
| 2026-08-04 | -1.00 | DOWN | WEAK |
| 2026-08-06 | -14.50 | DOWN | WEAK |
| 2026-08-07 | 31.25 | UP | MODERATE |
| 2026-08-10 | 44.25 | UP | MODERATE |
| 2026-08-12 | 15.25 | UP | MODERATE |
| 2026-08-13 | -28.00 | DOWN | MODERATE |
| 2026-08-14 | 21.25 | UP | STRONG |
| 2026-08-17 | -12.25 | DOWN | WEAK |
| 2026-08-18 | -83.00 | DOWN | STRONG |
| 2026-08-19 | 40.50 | UP | MODERATE |
| 2026-08-20 | -78.25 | DOWN | STRONG |
| 2026-08-21 | 59.75 | UP | STRONG |
| 2026-09-01 | -81.25 | DOWN | STRONG |
| 2026-09-02 | -18.00 | DOWN | WEAK |
| 2026-09-15 | -38.00 | DOWN | MODERATE |

Descriptive counts among the 17 complete sessions:

- UP: 6/17
- DOWN: 11/17
- WEAK: 6/17
- MODERATE: 7/17
- STRONG: 4/17

These are observed session descriptions, not predictive claims or trading recommendations.

## Output

The local study result is:

`findings/early_london_all.json`

It is ignored by Git and remains reproducible from the database and source module.
