# Trade format filter — nothing uploaded, this is the sign-off

**Status:** DRY RUN ONLY. Nothing has been written to any database.
**Date:** 2026-12-08 UTC · **Tool:** `etl/trades_report/trade_format_filter.py`

## Why this exists

You asked for every trade to pass a filter before entering the DB, so there are never two
variants of the same trade shape. Measured: **there already are two**, and they are cleanly
separated by session.

## What the filter found

```
rows scanned          : 484
format families       : {'A_iso': 419, 'B_bare': 65}
rows clean after fix  : 484
rows with problems    : 0
total repairs queued  : 493
VERDICT: CLEAN — safe to stage
```

**Two source families, not a parsing bug:**

| | Family A | Family B |
|---|---|---|
| Sessions | all except 2026-08-03 | **2026-08-03** (EU + MID + US) |
| Rows | 419 | **65** |
| `entry_time` | `2026-07-27T14:08:20` (ISO) | `07:24:08` (bare) |
| `exit_type` | `Stop1` / `Target1` / `Close` | `Entry` / `Exit` |
| `grade` empty marker | `''` | `'—'` |

This is the answer to the 481/484/504 mystery. One session is a different schema — not a
duplicate-detection bug, not a parser bug.

## The 493 repairs, by column

| Column | Count | What happens |
|---|---|---|
| `exit_type` | 305 | `Stop1→Stop`, `Target1→Target`, `Exit→Close`, `Close→Close` |
| `entry_time` | 65 | bare `HH:MM:SS` → `YYYY-MM-DDTHH:MM:SS`, date taken from `session_id` |
| `exit_time` | 65 | same |
| `grade` | 58 | a whole paragraph sat in a categorical column → moved to `notes`, grade blanked |

**Nothing is lost.** The 58 paragraphs are preserved verbatim in `notes`. The time repair anchors
to the session date and **never converts timezone** — the value is taken literally as UTC.

## Canonical shape after the filter

```
session_id    YYYY-MM-DD_NQ_<BLOCK>
trade_num     int >= 1
entry_time    ISO 8601 'YYYY-MM-DDTHH:MM:SS'
exit_time     ISO 8601, >= entry_time
direction     exactly 'Long' | 'Short'
entry_price   > 0
exit_price    > 0
qty           int >= 1
exit_type     exactly 'Stop' | 'Target' | 'Close' | 'Unknown'
grade         '' | A+ A A- B+ B B- C+ C C- D F
notes         free prose
```

## 3 rows flagged for your eyes (not errors — judgement calls)

| id | session | detail | why flagged |
|---|---|---|---|
| **224** | 2026-07-27_NQ_EU #2 | 28719.50 → 28719.50, pnl −$5.16 | entry price == exit price |
| **457** | 2026-07-29_NQ_EU #8 | 27908.50 → 27908.50, pnl −$5.16 | entry price == exit price |
| **179** | 2026-08-03_NQ_US #45 | 16:54:17 → 16:54:17, pnl −$15.16 | zero duration |

Both −$5.16 pairs look like **commission-only scratches** — entered and exited at the same price.
That is plausible real trading (a flat exit), not corruption. id 179 is the only one where entry
and exit times are identical to the second, which is physically unlikely for a fill pair.

**My read: 224 and 457 are legitimate scratches, 179 needs a ruling.** But it's your data — say
keep, drop, or correct each.

## How to re-run

```bash
cd "E:/1TradingApp/TradingTools v2"
C:/Python314/python.exe etl/trades_report/trade_format_filter.py --json report.json
# nothing is written to any DB — it opens perf.db read-only
```

## What is blocked until you sign off

- **P3.1** fills census (504 / $22,374.36 reconciliation)
- **P3.2** evidence → DB (`read_only=False`) — the only gate allowed to write
- **P2.3** corpus migration consumes the normalised fills

None of them run until you approve the shape above and rule on rows 224 / 457 / 179.
