# Trading Index — Session Trade Log

> **Purpose:** Simple index of all trades across sessions for pattern tracking until DuckDB schema is finalized.
> **Format:** One row per trade. Append new sessions at bottom.
> **Source:** NinjaTrader Grid exports + rule-based grading.

---

## 📊 Index Schema

| Field | Description |
|-------|-------------|
| `session_id` | YYYY-MM-DD_INSTRUMENT |
| `trade_num` | Sequential within session |
| `entry_time` | UTC entry timestamp |
| `exit_time` | UTC exit timestamp |
| `direction` | Long / Short |
| `entry_price` | Entry price |
| `exit_price` | Exit price |
| `ticks` | Net ticks (positive = profit) |
| `pnl_usd` | Net P&L including commission |
| `exit_type` | Target1 / Stop1 / Close / Stop |
| `duration_min` | Hold time in minutes |
| `mae_usd` | Max Adverse Excursion |
| `mfe_usd` | Max Favorable Excursion |
| `potential_ticks_2min` | Max favorable ticks in 2 min post-exit |
| `potential_pnl_2min` | Max favorable P&L in 2 min post-exit |
| `max_adverse_2min` | Max adverse P&L in 2 min post-exit |
| `exit_timing_quality` | early / just_right / late / neutral |
| `grade` | A+ / A / B+ / B / B- / C+ / C / C- / D / F |
| `rules_followed` | Comma-separated rule IDs |
| `rules_violated` | Comma-separated rule IDs |
| `notes` | Key observation |

---

## 📈 2026-11-26_NQ

| session_id | trade_num | entry_time | exit_time | direction | entry_price | exit_price | ticks | pnl_usd | exit_type | duration_min | mae_usd | mfe_usd | potential_ticks_2min | potential_pnl_2min | max_adverse_2min | exit_timing_quality | grade | rules_followed | rules_violated | notes |
|------------|-----------|------------|-----------|-----------|-------------|------------|-------|---------|-----------|--------------|---------|---------|----------------------|--------------------|------------------|---------------------|-------|----------------|----------------|-------|
| 2026-11-26_NQ | 1 | 06:57:18 | 06:59:38 | Short | 26220.00 | 26209.25 | +43.0 | +209.84 | Close | 0.5 | 25 | 240 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 2 | 06:59:48 | 07:03:38 | Long | 26214.25 | 26229.25 | +60.0 | +294.84 | Close | 2.3 | 180 | 435 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 3 | 07:03:48 | 07:07:08 | Long | 26234.25 | 26208.75 | -102.0 | -515.16 | Close | 8.8 | 560 | 15 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 4 | 07:07:12 | 07:08:08 | Short | 26209.75 | 26209.50 | +1.0 | -0.16 | Close | 5.2 | 90 | 310 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 5 | 07:08:59 | 07:09:48 | Short | 26194.50 | 26180.00 | +58.0 | +284.84 | Close | 1.1 | 120 | 350 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 6 | 07:12:18 | 07:13:58 | Long | 26178.00 | 26191.75 | +55.0 | +269.84 | Close | 1.4 | 35 | 355 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 7 | 07:58:48 | 08:02:28 | Long | 26222.00 | 26205.75 | -65.0 | -330.16 | Close | 11.4 | 440 | 355 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 8 | 08:02:55 | 08:09:56 | Long | 26211.00 | 26227.75 | +67.0 | +329.84 | Close | 1.9 | 320 | 445 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 9 | 08:10:47 | 08:12:26 | Short | 26211.00 | 26189.00 | +88.0 | +434.84 | Close | 0.8 | 140 | 485 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 10 | 08:15:37 | 08:16:06 | Short | 26158.75 | 26170.75 | -48.0 | -245.16 | Entry | 4.3 | 270 | 15 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 11 | 08:16:06 | 08:17:46 | Long | 26171.50 | 26180.50 | +36.0 | +174.84 | Close | 0.1 | 180 | 180 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 12 | 08:17:47 | 08:18:36 | Short | 26182.25 | 26181.00 | +5.0 | +19.84 | Close | 3.3 | 10 | 220 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 13 | 08:19:46 | 08:20:56 | Long | 26196.00 | 26189.50 | -26.0 | -135.16 | Close | 2.3 | 220 | 5 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 14 | 08:21:36 | 08:23:26 | Long | 26194.00 | 26193.25 | -3.0 | -20.16 | Close | 3.8 | 305 | 210 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 15 | 08:23:56 | 08:27:46 | Long | 26190.50 | 26169.00 | -86.0 | -435.16 | Close | 10.1 | 570 | 170 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 16 | 08:29:06 | 08:29:56 | Long | 26172.50 | 26181.00 | +34.0 | +164.84 | Close | 1.6 | 40 | 260 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 17 | 08:31:08 | 08:33:16 | Short | 26180.50 | 26192.75 | -49.0 | -250.16 | Close | 4.2 | 370 | 0 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 18 | 08:33:26 | 08:35:26 | Long | 26188.75 | 26213.00 | +97.0 | +479.84 | Close | 0.8 | 35 | 525 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 19 | 08:36:16 | 08:37:26 | Long | 26212.00 | 26225.25 | +53.0 | +259.84 | Close | 1.4 | 15 | 345 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 20 | 08:38:47 | 08:40:26 | Short | 26239.25 | 26234.50 | +19.0 | +89.84 | Close | 1.2 | 265 | 165 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 21 | 08:41:56 | 08:43:36 | Long | 26222.75 | 26238.25 | +62.0 | +304.84 | Close | 2.0 | 5 | 425 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 22 | 08:45:07 | 08:46:57 | Short | 26233.50 | 26262.50 | -116.0 | -585.16 | Close | 9.8 | 580 | 0 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 23 | 08:49:41 | 08:54:57 | Short | 26296.50 | 26302.50 | -24.0 | -125.16 | Close | 6.2 | 350 | 245 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 24 | 08:55:47 | 08:57:17 | Long | 26308.75 | 26290.75 | -72.0 | -365.16 | Close | 8.8 | 390 | 165 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 25 | 08:57:19 | 09:00:44 | Short | 26294.00 | 26264.00 | +120.0 | +594.84 | Target1 | 0.1 | 420 | 600 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 26 | 09:04:47 | 09:05:49 | Long | 26246.50 | 26276.50 | +120.0 | +594.84 | Target1 | 0.1 | 50 | 600 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 27 | 09:11:02 | 09:14:32 | Long | 26240.00 | 26253.00 | +52.0 | +254.84 | Close | 2.7 | 60 | 415 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 28 | 09:19:02 | 09:20:32 | Long | 26215.00 | 26223.25 | +33.0 | +159.84 | Close | 0.5 | 170 | 190 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 29 | 09:21:32 | 09:22:25 | Short | 26205.00 | 26188.75 | +65.0 | +319.84 | Stop1 | 2.7 | 50 | 480 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 30 | 09:23:32 | 09:26:22 | Long | 26185.50 | 26192.25 | +27.0 | +129.84 | Close | 3.9 | 75 | 365 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 31 | 09:27:40 | 09:29:52 | Short | 26200.25 | 26213.25 | -52.0 | -265.16 | Entry | 5.8 | 305 | 85 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 32 | 09:29:52 | 09:30:42 | Long | 26213.25 | 26204.75 | -34.0 | -175.16 | Close | 5.8 | 170 | 170 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 33 | 09:30:43 | 09:32:02 | Short | 26204.75 | 26200.50 | +17.0 | +79.84 | Close | 2.3 | 5 | 220 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 34 | 09:32:42 | 09:36:02 | Long | 26205.50 | 26214.25 | +35.0 | +169.84 | Close | 0.7 | 320 | 210 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 35 | 09:36:32 | 09:37:52 | Long | 26220.25 | 26233.25 | +52.0 | +254.84 | Close | 1.3 | 35 | 335 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 36 | 09:38:36 | 09:41:12 | Short | 26231.75 | 26214.25 | +70.0 | +344.84 | Close | 1.2 | 45 | 420 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 37 | 09:41:42 | 09:44:42 | Long | 26225.50 | 26224.75 | -3.0 | -20.16 | Close | 0.9 | 185 | 35 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 38 | 09:47:43 | 10:17:52 | Short | 26216.25 | 26218.00 | -7.0 | -40.16 | Close | 1.2 | 915 | 35 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 39 | 09:48:59 | 10:17:52 | Short | 26225.75 | 26217.75 | +32.0 | +154.84 | Close | 1.2 | 725 | 225 |  |  |  | None |  | — | — |  |
| 2026-11-26_NQ | 40 | 09:55:16 | 10:17:52 | Short | 26250.50 | 26217.75 | +131.0 | +649.84 | Close | 1.2 | 230 | 720 |  |  |  | None |  | — | — |  |

---

## 📝 Template for New Sessions

Copy this template when adding a new session:

```markdown
## 📈 YYYY-MM-DD_INSTRUMENT (Session N — Description)

| session_id | trade_num | entry_time | exit_time | direction | entry_price | exit_price | ticks | pnl_usd | exit_type | duration_min | mae_usd | mfe_usd | potential_ticks_2min | potential_pnl_2min | max_adverse_2min | exit_timing_quality | grade | rules_followed | rules_violated | notes |
|------------|-----------|------------|-----------|-----------|-------------|------------|-------|---------|-----------|--------------|---------|---------|----------------------|--------------------|------------------|---------------------|-------|----------------|----------------|-------|
| YYYY-MM-DD_INSTRUMENT | 1 | HH:MM:SS | HH:MM:SS | Long/Short | XXXXX.XX | XXXXX.XX | +X.XX | +XXX.XX | Target1/Stop1/Close | X.X | XXX | XXX | XX.X | XX.XX | XX.XX | early/just_right/late | A | R-ENTRY-XX, R-MGMT-XX | — / R-ENTRY-XX | Description |
```

**Rules:**
- `session_id` format: `YYYY-MM-DD_INSTRUMENT` (e.g., `2026-07-29_NQ`) or `YYYY-MM-DD_INSTRUMENT_HHMM` for multiple sessions same day
- `trade_num` sequential within session starting at 1
- Times in **UTC** (HH:MM:SS)
- `rules_violated`: use `—` for none, comma-separated for multiple
- `notes`: keep concise, one line

---

*Index updated: 2026-12-12*
*Source: NinjaTrader Grid exports + rule-based grading* ✨