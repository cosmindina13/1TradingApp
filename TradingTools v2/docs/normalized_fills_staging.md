# Normalized fills staging — NOT CANON

**Status:** STAGING PROPOSAL ONLY. Awaiting the user's formal trade format.
**Date:** 2026-12-08 UTC · **Tool:** `etl/trades_report/export_normalized_fills.py`
**Nothing was written to any database.** `perf.db` was opened `mode=ro` throughout.

> This output is **not** the canonical trade standard. The user has explicitly deferred the
> formal trade format. Do not treat these files as final, do not build downstream consumers
> on them as if they were, and do not rename them to imply finality.

## Files

All under `TradingTools v2/data/staging/normalized_fills/`:

| File | Rows | What it is |
|---|---|---|
| `fills_B_bare.csv` / `.json` | 65 | Family B only (session 2026-08-03) — verified, see below |
| `fills_all.csv` / `.json` | 484 | **All** trades, both families, canonical shape |
| `MANIFEST_B_bare.json` / `MANIFEST_all.json` | — | counts, source db sha256, timestamp, `NOT_CANON` marker |

Columns (fixed order): `session_id, trade_num, entry_time, exit_time, direction,
entry_price, exit_price, qty, pnl_usd, exit_type, grade, notes`.

The `.json` carries per-row provenance: source row id, source family, the list of fixes
applied, and the pre-fix values — so every change is auditable.

## How it was produced

Every row was passed through `trade_format_filter.filter_row()`, which repairs the two
measured source families into one shape:

| | Family A (`A_iso`) | Family B (`B_bare`) |
|---|---|---|
| Rows | 419 | 65 |
| Sessions | all except 2026-08-03 | 2026-08-03 (EU + MID + US) |
| `entry_time` | `2026-07-27T14:08:20` | `07:24:08` → anchored to session date |
| `exit_type` | `Stop1`/`Target1`/`Close` → `Stop`/`Target`/`Close` | `Entry`/`Exit` → `Close` |
| `grade` empty marker | `''` | `'—'` → `''` |

493 repairs total (`exit_type` 305, `entry_time` 65, `exit_time` 65, `grade` 58). The 58
prose paragraphs that sat in `grade` were moved verbatim into `notes`, not discarded.

## Verification — measured independently

Checked with a fresh script reading the CSV and validating each rule directly (no reliance
on the exporter's own report).

### Family B (`fills_B_bare.csv`)

| Check | Result | Verdict |
|---|---|---|
| 65 rows present | 65 | **PASS** |
| `entry_time` matches ISO `^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$` | 65/65 | **PASS** |
| `exit_time` matches same ISO pattern | 65/65 | **PASS** |
| `exit_type` ∈ {Stop, Target, Close, Unknown} | 65/65 (Stop 38, Target 14, Close 13) | **PASS** |
| `direction` ∈ {Long, Short} | 65/65 | **PASS** |
| `grade` ∈ {'', A+…F} | 65/65 | **PASS** |
| pnl sum == 7749.60 | **7749.6** (exact float) | **PASS** |

The DB-side control agrees: 65 bare-time rows in `perf.db` sum to `7749.6`.

### Full set (`fills_all.csv`)

| Check | Result |
|---|---|
| Rows | **484** (exported 484, rejected 0, scanned 484) |
| Format violations | **0** |
| `exit_type` distribution | Stop 207, Close 190, Target 87 |
| `direction` distribution | Long 205, Short 279 |
| Duplicate `(session_id, trade_num)` keys | 0 |

## Total P&L cross-check — the headline number

Computed independently, two ways:

| Source | Rows | pnl sum |
|---|---|---|
| `fills_all.csv` (staging) | 484 | **$22,497.56** |
| `perf.db` `trades` (read-only) | 484 | **$22,497.56** |

**Delta = 0.0. No discrepancy.** A per-row diff on `(session_id, trade_num)` found
**0 mismatched rows and 0 missing rows** — the staging export reconciles exactly to the
source. Nothing was lost or altered in value.

(Note: $22,497.56 vs the $22,374.36 in `trade_format_filter.md`'s P3.1 note is a separate
pre-existing reconciliation question about a *504*-row plan figure — not an artifact of this
export, which reproduces all 484 db rows exactly.)

## The 3 review-flag rows

Flagged by the filter, exported anyway (they are format-clean, just worth a human look):

| id | session | detail | why flagged |
|---|---|---|---|
| **224** | 2026-07-27_NQ_EU #2 | 28719.50 → 28719.50, pnl −$5.16 | entry price == exit price |
| **457** | 2026-07-29_NQ_EU #8 | 27908.50 → 27908.50, pnl −$5.16 | entry price == exit price |
| **179** | 2026-08-03_NQ_US #45 | 16:54:17 → 16:54:17, pnl −$15.16 | entry time == exit time (zero duration) |

224 and 457 look like commission-only scratches — flat exits, plausible real trading.
179 is the only row where entry and exit are identical to the second, which is physically
unlikely for a fill pair. **Awaiting the user's ruling: keep, drop, or correct each.**

## Regenerate

```bash
cd "E:/1TradingApp/TradingTools v2"
C:/Python314/python.exe etl/trades_report/export_normalized_fills.py --family all
# Family B only:
C:/Python314/python.exe etl/trades_report/export_normalized_fills.py --family B_bare
```

Writes CSV + JSON + MANIFEST into `data/staging/normalized_fills/`. Read-only on the DB.

## What this unblocks — and what it doesn't

Nothing downstream until the user signs off the shape and rules on 224 / 457 / 179.
Blocked: P3.1 fills census, P3.2 evidence → DB write, P2.3 corpus migration.
