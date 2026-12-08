# Trade-Fill Census (S4 fills gate)

Measured directly from the CSV files on disk. Read-only: no CSV was modified.

- Method: Python stdlib `csv` (no pandas). `Profit` normalised by stripping `$` and `,`;
  parentheses `( ... )` mean negative. Session date taken from the `Entry time` column
  (format actually present: `MM/DD/YYYY h:mm:ss AM/PM` — NOT the `YYYY-MM-DD` assumed in
  the task brief; the first 10 chars are e.g. `11/24/2026`). `Trade number` restarts at 1
  per export and was not used as a key.
- All 18 files parse cleanly: 0 unparseable Profit rows, 0 blank rows, 0 repeated
  mid-file headers.

## STEP 1 — CSVs found (18, not 15)

```
TradingTools/miniend/TradingWorkflow/Old TradingSessons/NinjaTrader Grid 2026-08-02 08-04 PM.csv
TradingTools/miniend/TradingWorkflow/Old TradingSessons/NinjaTrader Grid 2026-08-06 04-29 PM.csv
TradingTools/miniend/TradingWorkflow/Old TradingSessons/NinjaTrader Grid 2026-08-07 03-09 AM.csv
TradingTools/miniend/TradingWorkflow/Old TradingSessons/US NinjaTrader Grid 2026-08-04 02-41 AM.csv
TradingTools/miniend/TradingWorkflow/Old TradingSessons/US NinjaTrader Grid 2026-08-06 07-15 PM.csv
TradingTools/miniend/TradingWorkflow/Old TradingSessons/US NinjaTrader Grid 2026-08-07 03-09 AM.csv
TradingTools/miniend/scripts/testing_trading-11_24/NinjaTrader Grid 2026-12-04 08-01 AM.csv
TradingTools/miniend/scripts/testing_trading-11_24/NinjaTrader Grid 2026-12-04 09-47 AM.csv
TradingTools/miniend/scripts/testing_trading-11_24/NinjaTrader Grid 2026-12-04 10-05 AM.csv
TradingTools/miniend/scripts/testing_trading-11_25/NinjaTrader Grid 2026-12-03 06-32 AM.csv
TradingTools/miniend/scripts/testing_trading-11_25/NinjaTrader Grid 2026-12-04 01-38 PM.csv
TradingTools/miniend/scripts/testing_trading-11_25/NinjaTrader Grid 2026-12-04 01-56 PM.csv
TradingTools/miniend/scripts/testing_trading-11_25/NinjaTrader Grid 2026-12-04 12-15 PM.csv
TradingTools/miniend/scripts/testing_trading-11_25/NinjaTrader Grid 2026-12-04 12-46 PM.csv
TradingTools/miniend/scripts/testing_trading-11_25/NinjaTrader Grid 2026-12-04 12-56 PM.csv
TradingTools/miniend/scripts/testing_trading-11_26/NinjaTrader Grid 2026-12-07 08-16 PM.csv
TradingTools/miniend/scripts/testing_trading-11_26/NinjaTrader Grid 2026-12-08 02-38 AM.csv
TradingTools/miniend/scripts/testing_trading-11_26/NinjaTrader Grid 2026-12-08 03-47 AM.csv
```

## Per-CSV table (path | rows | profit sum | earliest date | latest date)

| Path (relative to TradingTools) | Rows | Profit sum | Earliest date | Latest date |
|---|---:|---:|---|---|
| miniend/TradingWorkflow/Old TradingSessons/NinjaTrader Grid 2026-08-02 08-04 PM.csv | 12 | $1,588.08 | 2026-07-27 | 2026-07-27 |
| miniend/TradingWorkflow/Old TradingSessons/NinjaTrader Grid 2026-08-06 04-29 PM.csv | 10 | -$876.60 | 2026-07-28 | 2026-07-28 |
| miniend/TradingWorkflow/Old TradingSessons/NinjaTrader Grid 2026-08-07 03-09 AM.csv | 110 | $2,912.40 | 2026-07-29 | 2026-07-29 |
| miniend/TradingWorkflow/Old TradingSessons/US NinjaTrader Grid 2026-08-04 02-41 AM.csv | 99 | $4,264.16 | 2026-07-27 | 2026-07-27 |
| miniend/TradingWorkflow/Old TradingSessons/US NinjaTrader Grid 2026-08-06 07-15 PM.csv | 137 | -$416.92 | 2026-07-28 | 2026-07-28 |
| miniend/TradingWorkflow/Old TradingSessons/US NinjaTrader Grid 2026-08-07 03-09 AM.csv | 21 | $2,661.64 | 2026-07-29 | 2026-07-29 |
| miniend/scripts/testing_trading-11_24/NinjaTrader Grid 2026-12-04 08-01 AM.csv | 10 | $5,513.40 | 2026-11-24 | 2026-11-24 |
| miniend/scripts/testing_trading-11_24/NinjaTrader Grid 2026-12-04 09-47 AM.csv | 1 | -$625.16 | 2026-11-24 | 2026-11-24 |
| miniend/scripts/testing_trading-11_24/NinjaTrader Grid 2026-12-04 10-05 AM.csv | 20 | -$563.20 | 2026-11-24 | 2026-11-24 |
| miniend/scripts/testing_trading-11_25/NinjaTrader Grid 2026-12-03 06-32 AM.csv | 13 | $2,432.92 | 2026-11-25 | 2026-11-25 |
| miniend/scripts/testing_trading-11_25/NinjaTrader Grid 2026-12-04 01-38 PM.csv | 16 | $1,702.44 | 2026-11-25 | 2026-11-25 |
| miniend/scripts/testing_trading-11_25/NinjaTrader Grid 2026-12-04 01-56 PM.csv | 25 | $1,671.00 | 2026-11-25 | 2026-11-25 |
| miniend/scripts/testing_trading-11_25/NinjaTrader Grid 2026-12-04 12-15 PM.csv | 19 | $1,231.96 | 2026-11-25 | 2026-11-25 |
| miniend/scripts/testing_trading-11_25/NinjaTrader Grid 2026-12-04 12-46 PM.csv | 4 | $539.36 | 2026-11-25 | 2026-11-25 |
| miniend/scripts/testing_trading-11_25/NinjaTrader Grid 2026-12-04 12-56 PM.csv | 7 | $338.88 | 2026-11-25 | 2026-11-25 |
| miniend/scripts/testing_trading-11_26/NinjaTrader Grid 2026-12-07 08-16 PM.csv | 6 | $544.04 | 2026-11-26 | 2026-11-26 |
| miniend/scripts/testing_trading-11_26/NinjaTrader Grid 2026-12-08 02-38 AM.csv | 20 | $956.80 | 2026-11-26 | 2026-11-26 |
| miniend/scripts/testing_trading-11_26/NinjaTrader Grid 2026-12-08 03-47 AM.csv | 14 | $2,017.76 | 2026-11-26 | 2026-11-26 |

## Per-session-date totals (from Entry time)

| Session date | Rows | Profit sum |
|---|---:|---:|
| 2026-07-27 | 111 | $5,852.24 |
| 2026-07-28 | 147 | -$1,293.52 |
| 2026-07-29 | 131 | $5,574.04 |
| 2026-11-24 | 31 | $4,325.04 |
| 2026-11-25 | 84 | $7,916.56 |
| 2026-11-26 | 40 | $3,518.60 |

**TOTAL: 544 rows, $25,892.96**

## VERDICT vs PLAN

- Plan claims: **504 fills / $22,374.36** across 15 CSVs and 5 session dates.
- Full census of all 18 CSVs: **544 rows / $25,892.96**.
  - Delta: **40 rows and $3,518.60 more than the plan** — the plan's numbers do NOT
    reproduce against the complete file set.
- The plan's numbers DO reproduce **exactly** when the three files in
  `TradingTools/miniend/scripts/testing_trading-11_26/` are excluded:
  - 504 rows, $22,374.36, and the per-date counts 111 / 147 / 131 / 31 / 84 all match
    the plan to the cent.
- Most likely cause: **the plan's scope (15 CSVs / 5 dates) omitted the entire
  2026-11-26 session** — the 3 CSVs in the `testing_trading-11_26` folder
  (40 fills, +$3,518.60). This is not a parse error, duplicate, or data problem:
  every row in every file parses cleanly and no rows were dropped. The plan simply
  did not include that session. If the gate is meant to cover all fills on disk,
  the correct numbers are 544 / $25,892.96; if the gate is meant to cover only the
  original 15 files, 504 / $22,374.36 is correct as stated but the "5 session dates"
  claim should be updated to reflect the uncounted 11-26 session.

## ANOMALIES

1. **File count mismatch**: 18 CSVs exist on disk; the plan assumes 15. The 3
   uncounted files are the 2026-11-26 session (see verdict).
2. **Duplicate (Entry time, Exit time, Entry price, Exit price) rows** — these
   are counted in the totals above (the plan's counts include them):
   - `US NinjaTrader Grid 2026-08-04 02-41 AM.csv` (2026-07-27 session): 10 duplicate
     groups, 27 extra rows. Examples:
     - (7/27/2026 2:56:27 PM, 2:57:18 PM, 28419.50, 28405.75) x6
     - (7/27/2026 2:47:54 PM, 2:48:02 PM, 28456.25, 28426.00) x6
     - (7/27/2026 2:57:59 PM, 3:02:28 PM, 28386.25, 28322.50) x4
     - (7/27/2026 2:49:47 PM, 2:50:03 PM, 28481.75, 28451.75) x4
     - (7/27/2026 2:48:34 PM, 2:49:04 PM, 28445.75, 28458.75) x4
     - (7/27/2026 2:56:31 PM, 2:57:18 PM, 28415.75, 28405.75) x3
     - (7/27/2026 2:56:02 PM, 2:56:22 PM, 28435.50, 28423.00) x2
     - (7/27/2026 2:54:06 PM, 2:55:06 PM, 28484.25, 28453.75) x2
     - (7/27/2026 2:51:15 PM, 2:53:46 PM, 28473.50, 28458.00) x2
     - (7/27/2026 2:05:32 PM, 2:06:44 PM, 28666.75, 28657.25) x4
   - `US NinjaTrader Grid 2026-08-06 07-15 PM.csv` (2026-07-28 session): 4 duplicate
     groups, 4 extra rows:
     - (7/28/2026 3:19:18 PM, 3:19:26 PM, 27637.50, 27631.50) x2
     - (7/28/2026 3:19:08 PM, 3:19:15 PM, 27622.00, 27640.00) x2
     - (7/28/2026 3:04:58 PM, 3:05:07 PM, 27717.25, 27728.25) x2
     - (7/28/2026 2:57:10 PM, 2:58:10 PM, 27693.00, 27667.50) x2
   - All other 16 files: 0 duplicates.
3. **Entry time format is `MM/DD/YYYY h:mm:ss AM/PM`**, not `YYYY-MM-DD` as the task
   brief stated. Dates were therefore parsed with the actual format; the "first 10
   characters" rule from the brief would yield e.g. `11/24/2026` and would not be a
   usable date key.
4. **Filenames carry export timestamps, not session dates** — expected per the brief,
   but notable: the 6 "Old TradingSessons" files (exported Aug 2-7, 2026) contain
   July 27-29 sessions, and all `testing_trading-11_2x` files were exported in early
   December 2026 for November 24-26 sessions. No file is in a folder that contradicts
   its Entry time dates (all `testing_trading-11_24/25/26` folders match their session
   dates; "Old TradingSessons" matches the July dates).
5. **No other anomalies**: 0 unparseable Profit rows, 0 blank rows, 0 repeated
   mid-file headers in any of the 18 files.
