# Sessions — Daily Summaries

Source: `perf.db` (`sessions` table, authoritative per-session totals) · queried 2026-10-16

Per **trading session** (EU/MID/US are kept as separate sessions — never merged). Only sessions present in perf.db are listed.

| Date | Session | # Trades | W/L | Win rate | Net P&L ($) |
|------|---------|---------:|:---:|:--------:|------------:|
| 2026-07-27 | NQ | 13 | 9/4 | 69.2% | +1647.92 |
| 2026-07-27 | NQ-0815 | 52 | 38/14 | 73.1% | +956.68 |
| 2026-07-28 | NQ | 10 | 5/5 | 50.0% | -876.60 |
| 2026-07-29 | NQ | 4 | 4/0 | 100.0% | +1349.36 |
| 2026-08-03 | NQ-EU | 5 | 5/0 | 100.0% | +1289.20 |
| 2026-08-03 | NQ-MID | 6 | 5/1 | 83.3% | +1434.04 |
| 2026-08-03 | NQ-US | 54 | 41/13 | 75.9% | +5026.36 |
| 2026-08-07 | NQ | 4 | 4/0 | 100.0% | +1349.36 |
| 2026-08-10 | NQ-EU | 17 | 16/1 | 94.1% | +2192.28 |
| **TOTAL** | — | **165** | **127/38** | **77.0%** | **+14368.60** |

> ⚠️ **Data-range warning:** this is the FULL contents of `perf.db`.
> Last session is **2026-08-10**; there are **no sessions Aug 11 → Oct 16** (≈2-month gap) in the database.
> No stored session for a date = no session in perf.db.