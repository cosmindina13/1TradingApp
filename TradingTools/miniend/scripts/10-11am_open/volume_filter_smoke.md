# 1-minute volume filter report

- Instrument: `NQ`
- Source: `E:/1TradingApp/TradingTools/data/replaydata.duckdb`
- Resolution: `1min`
- Baseline window: `09:00-10:00` UTC
- Target window: `10:00-11:00` UTC
- Valid sessions: **2**

## Hour comparison

| Metric | Result |
|---|---:|
| Baseline average volume | 4118.62 |
| Target average volume | 3653.49 |
| Target minus baseline | -465.12 |
| Target versus baseline | -11.29% |
| Target higher / lower sessions | 1 / 1 |

## Recurring local-spike areas

A local spike is current-minute volume divided by the preceding N-minute average. Areas are counted by session, not by minute row.

| Area UTC | Sessions | Observed recurrence | Strongest minute | Avg local ratio | Avg baseline ratio |
|---|---:|---:|---|---:|---:|

## Exact-minute leaders

| Minute | Local-spike sessions | Baseline-spike sessions | Avg local ratio | Avg baseline ratio |
|---|---:|---:|---:|---:|
| 10:00 | 2 | 1 | 1.74x | 1.23x |
| 10:46 | 2 | 1 | 1.79x | 1.35x |
| 10:22 | 1 | 1 | 1.80x | 1.18x |
| 10:23 | 1 | 1 | 3.97x | 2.99x |
| 10:24 | 1 | 1 | 2.59x | 3.11x |
| 10:25 | 1 | 1 | 1.39x | 2.00x |
| 10:27 | 1 | 1 | 1.12x | 1.23x |
| 10:30 | 1 | 1 | 0.99x | 1.23x |
| 10:45 | 1 | 1 | 1.54x | 1.14x |
| 10:50 | 1 | 1 | 2.20x | 1.90x |

## Interpretation

The recurrence percentage is the observed frequency in this limited sample, not a predictive probability. A three-session gate creates an investigation candidate; recurrent-event language still requires at least 30 valid sessions and a separate outcome test.

Local expansions can occur inside a quiet hour. Use the baseline-spike dates to distinguish a local expansion from a move that is large relative to the preceding hour.

## Coverage

- Complete sessions: 2
- Incomplete sessions excluded: 0
