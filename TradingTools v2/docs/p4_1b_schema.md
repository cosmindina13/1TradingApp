# P4.1b — bars_1min schema documentation + constant-column census

Source: `data/duckdb/replaydata.duckdb` → table `bars_1min`, read-only connection.
Measured 2026-12-09 (gate P4.1b). Total rows: **22,984**.

## 1. Table inventory

| # | Column | Type | Nullable | Primary key part |
|---|--------|------|----------|------------------|
| 1 | instrument | VARCHAR | NO | yes |
| 2 | bucket | TIMESTAMP_NS | NO | yes |
| 3 | open | FLOAT | yes | |
| 4 | high | FLOAT | yes | |
| 5 | low | FLOAT | yes | |
| 6 | close | FLOAT | yes | |
| 7 | volume | INTEGER | yes | |
| 8 | vwap | FLOAT | yes | |
| 9 | buy_volume | INTEGER | yes | |
| 10 | sell_volume | INTEGER | yes | |
| 11 | delta | INTEGER | yes | |
| 12 | cvd | BIGINT | yes | |
| 13 | trade_count | INTEGER | yes | |
| 14 | large_trade_count | INTEGER | yes | |
| 15 | large_trade_volume | INTEGER | yes | |
| 16 | max_trade_size | INTEGER | yes | |
| 17 | bid_price_0 | FLOAT | yes | |
| 18 | ask_price_0 | FLOAT | yes | |
| 19 | spread | FLOAT | yes | |
| 20 | spread_bps | FLOAT | yes | |
| 21 | weighted_mid | FLOAT | yes | |
| 22 | bid_depth_0_5 | INTEGER | yes | |
| 23 | ask_depth_0_5 | INTEGER | yes | |
| 24 | book_imbalance_0_5 | FLOAT | yes | |
| 25 | liquidity_score_0_10 | INTEGER | yes | |
| 26 | vwap_dev_bps | FLOAT | yes | |

**Column count: 26** (matches the plan's expectation).

## 2. Constant-column census

All columns with `COUNT(DISTINCT <col>) = 1` across the whole table (22,984 rows):

| Column | Single value | NULLs | Plan predicted it? |
|--------|-------------|-------|--------------------|
| instrument | `NQ` | 0 | yes |
| spread | `0.0` | 0 | yes |
| spread_bps | `0.0` | 0 | yes |
| bid_depth_0_5 | `0` | 0 | yes |
| ask_depth_0_5 | `0` | 0 | yes |
| book_imbalance_0_5 | `0.0` | 0 | yes |
| liquidity_score_0_10 | `0` | 0 | yes |

**Measured constant columns: 7 — matches the plan exactly.** `instrument` is constant (NQ only, as expected).

No other column is constant. The nearest non-constant columns are `large_trade_count` (74 distinct) and `max_trade_size` (199 distinct); **no column has 2–3 distinct values** (no near-constant columns exist).

Full distinct-value census for reference:

| Column | Distinct values |
|--------|-----------------|
| instrument | 1 |
| bucket | 22,984 |
| open | 8,556 |
| high | 8,385 |
| low | 8,417 |
| close | 8,523 |
| volume | 16,133 |
| vwap | 22,621 |
| buy_volume | 12,776 |
| sell_volume | 12,735 |
| delta | 6,812 |
| cvd | 845 |
| trade_count | 12,787 |
| large_trade_count | 74 |
| large_trade_volume | 802 |
| max_trade_size | 199 |
| bid_price_0 | 12,043 |
| ask_price_0 | 12,043 |
| spread | 1 |
| spread_bps | 1 |
| weighted_mid | 12,043 |
| bid_depth_0_5 | 1 |
| ask_depth_0_5 | 1 |
| book_imbalance_0_5 | 1 |
| liquidity_score_0_10 | 1 |
| vwap_dev_bps | 22,931 |

## 3. spread verdict

- **Exists:** yes (column 19, FLOAT).
- **Distinct values:** 1 (always `0.0`)
- **NULLs:** 0
- **Non-zero values:** 0

**Verdict: dead.** The column exists and is fully populated (no NULLs), but it is uniformly 0.0 — exactly as the plan's "named but dead" prediction states. Confirmed by numbers. `spread_bps` is equally dead (uniformly 0.0, no NULLs).

## 4. What you should know

- **No NULLs anywhere.** Every one of the 26 columns is fully populated across all 22,984 rows (verified with a SUM-based null scan). NULL-handling code can assume non-null data on this table.
- **Type oddity: price/level columns are FLOAT, not DECIMAL.** `open`, `high`, `low`, `close`, `vwap`, `bid_price_0`, `ask_price_0`, `spread`, `spread_bps`, `weighted_mid`, `book_imbalance_0_5`, `vwap_dev_bps` are all `FLOAT` (binary float32). Fine for analysis, but do not expect exact decimal round-trips in display code.
- **Type oddity: `cvd` is BIGINT while `delta` is INTEGER.** Slightly inconsistent for a closely related pair of cumulative-flow columns.
- **`bucket` is TIMESTAMP_NS** — nanosecond precision; the primary key is `(instrument, bucket)`.
- **All order-book/depth features are dead constants (0 / 0.0):** `bid_depth_0_5`, `ask_depth_0_5`, `book_imbalance_0_5`, `liquidity_score_0_10`. The replay feed did not populate any level-2 depth or liquidity data for this instrument.
- **No near-constant columns (distinct 2–3)** exist, so no threshold-adjacent columns to worry about in downstream filtering.
- **`instrument` is a single value (`NQ`)** — this table is NQ-only; any code that branches on instrument can treat it as a fixed constant for this dataset.

## 2b. CONTRADICTION FOUND — L1 quotes are live, but `spread` is dead

Bonsai's report said "no L2 data in this replay", which is true for the depth columns but
**overstated for the quote columns.** Measured independently:

| Column | Distinct | NULLs | Verdict |
|---|---:|---:|---|
| `bid_price_0` | **12,043** | 0 | **LIVE** — real L1 quotes |
| `ask_price_0` | **12,043** | 0 | **LIVE** — real L1 quotes |
| `weighted_mid` | (populated) | 0 | **LIVE** |
| `vwap_dev_bps` | 22,931 | 0 | **LIVE** |
| `spread` | **1** (0.0) | 0 | **DEAD** |
| `spread_bps` | 1 (0.0) | 0 | **DEAD** |

**This is the defect.** If `bid_price_0` and `ask_price_0` carry 12,043 distinct real quotes,
then `spread = ask - bid` cannot be uniformly zero unless the computation never ran.

So `spread` is not "dead because there is no data" — it is **dead because the derivation is
broken or was never wired**, while its own inputs are fully present. That is a fixable bug, not a
schema limitation.

**Consequence for any spread-based rule:** `R-*` rules reading `spread` or `spread_bps` currently
see 0 everywhere and would silently pass any "spread < N" gate. Any such rule must be flagged
until this is repaired.

The four DEPTH columns (`bid_depth_0_5`, `ask_depth_0_5`, `book_imbalance_0_5`,
`liquidity_score_0_10`) ARE genuinely absent-data constants — no L2 book in this replay. Those are
legitimately dead and are a different case from `spread`.
