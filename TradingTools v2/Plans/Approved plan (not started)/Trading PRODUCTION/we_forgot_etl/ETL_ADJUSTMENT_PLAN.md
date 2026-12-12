# ETL ADJUSTMENT PLAN — how the 8 keeper scripts change for the new architecture

**Written:** 2026-12-08 · **Parent:** `ETL_DISPOSITION_PLAN.md` (8 KEEP / 19 EXCL)
**Build slot:** S5-G0 (scripts extract) — these adjustments happen *during* scripts extraction.

**Rule:** we ADAPT, we do not rebuild. Each change below is bounded, testable, and keeps the
script's proven math (money cleaning, fingerprint dedupe, MAE/MFE; **timestamps UTC as-is — erratum 2026-12-10: the -1h 'BST->UTC' shift in `parse_grid_csv.py` is REJECTED, Grid CSV is already UTC**). The new architecture's
only real demand is: **writes go to fragments/day file, not to one mutable doc; one CSV authority;
one DB path; no Streamlit, no tick-store.**

---

## The architecture forces (from S2/S3/S4/S5) these 6 constraints

| ID | Constraint | Source |
|---|---|---|
| C1 | Live writes are **append-only fragments** `journal/<date>/<block>.md`, day file generated | S2 N1 |
| C2 | **One CSV parser**; row shape = 21-col `format_trade_row` output | S4/§0b auto_grid |
| C3 | **One DB write path for the trading record**: md → `migrate_index_md` → `commit_trades` → perf.db. (`import_session.py` / `create_perf_db.py` are **root reporting scripts, out of scope** — this plan does not retire them; it simply does not write through them.) | S3, LIMITATIONS §4 |
| C4 | `record_class` + `source_layer` on every trade row | S1/S3 field dict |
| C5 | UTC literal, never converted at read time | prod rule |
| C6 | No Streamlit, no tick-store/Parquet in the live path | disposition plan |

---

## Script-by-script adjustments

### 1. `parse_grid_csv.py` (277) — CSV → enriched trades (**legacy reference only — `csv_to_index_md.py` is the ONE parser per P0.2; erratum 2026-12-10**)
| Change | Detail | Constraint |
|---|---|---|
| A1.1 | Add `--session-id` / `--date` override so output is keyed to the **session date**, not the CSV export stamp (exports are 12-07/08 for an 11-26 session) | C2, matching S5 §2.3 "filename = export timestamp" |
| A1.2 | Emit **one canonical row dict** matching S2's trade field dictionary (session_id, trade_num, entry/exit, dir, prices, ticks, pnl, exit_type, duration, mae, mfe, potential_*, exit_quality) — it largely already does | C2 |
| A1.3 | **REMOVE timestamp conversion entirely** (`UTC_OFFSET_HOURS=-1` 'BST' is a rejected legacy bug — Grid CSV timestamps are already UTC, `csv_to_index_md.py:103,229`). Do NOT add `--utc-offset`. Assert parsed times are UTC as-is; assert no future bars **(erratum 2026-12-10, owner ruling)** | C5 |
| A1.4 | Output to stdout/`--out` for a caller; stop hardcoding `SCRIPT_DIR/enriched_trades.json` in the module folder | C6 (no debris) |
| **Keep** | `clean_money` (handles `($615.16)`), `parse_csv`, bar-context fetch | — |
| ⚠️ **Caveat (R6)** | fingerprint dedupe is **time-of-day only** (`csv_to_index_md.py:390` — `(HH:MM:SS, entry, exit, dir)`, deliberately cross-date). Once A1.1 adds `--date`/multi-day, two sessions can collide. **Must become `(session_id, HH:MM:SS, entry, exit, dir)`.** | C2 |
| ⚠️ **Gate (R9)** | A1.1 (session-date override) gates the 11-26 +40-fill census addition — must land **before** those fills join, or they arrive dated 12-07/08. *(Was A1.3/--utc-offset; superseded by erratum 2026-12-10 — no offset exists.)* | S4 |
| **Test** | `parse_grid_csv.py <csv> --date 20261126 --out /tmp/t.json` → row count = CSV fills, no 12-07 dates | |

### 2. `csv_to_index_md.py` (935) — CSV → Markdown (the big one)
| Change | Detail | Constraint |
|---|---|---|
| A2.1 | Add `--session-md <path>` sink: write the trade block to the **S2 day file or a fragment**. **RESOLVED (R5): the day file/fragment is the ONLY md sink; `Trading_Index.md` is demoted to read-only legacy input.** No second writable sink — two sinks reintroduce the 4-sign-format drift (INTEGRATION Q4 item 4). | C1 |
| A2.2 | When target is a fragment dir, emit a `kind=trade` fragment (same 21-col table), never patch a live doc | C1 |
| A2.3 | Keep `--dry-run` as the pre-dispatch inspect (already exists) | — |
| A2.4 | Normalize **P&L sign format** to one convention (`+$X.XX` / `-$X.XX`) — 11-26 had 4 styles | C2 |
| A2.5 | Stamp `source_layer=grid_csv` and `record_class` on each row | C4 |
| **Keep** | fingerprint dedupe `(entry_time, entry_price, exit_price, direction)`, manual-edit preservation | — |
| **Test** | `csv_to_index_md.py <csv> --session-md <day.md> --dry-run` prints a fragment-shaped block; `--commit` unchanged | |

### 3. `migrate_index_md.py` (445) — Markdown → perf.db (governed import)
| Change | Detail | Constraint |
|---|---|---|
| A3.1 | Accept the **day file / fragments** as input, not only `Trading_Index.md` (parse the same 21-col table from any path) | C3 |
| A3.2 | Keep `--commit` as the ONLY DB write; no other script writes perf.db | C3 |
| A3.3 | Carry `source_layer` + `record_class` into the DB row | C4 |
| **Keep** | JSON intermediate → `commit_trades` handoff | — |
| **Test** | `migrate_index_md.py --input <day.md>` parses N rows; `--commit` inserts N; re-run is idempotent | |

### 4. `commit_trades.py` (247) — reviewed JSON → perf.db
| Change | Detail | Constraint |
|---|---|---|
| A4.1 | Add `--replace` idempotency already implied; ensure re-run on same fingerprints updates not duplicates | C3 |
| A4.2 | Accept `record_class`/`source_layer` fields in the JSON and persist them | C4 |
| **Keep** | sqlite connection, insert logic | — |
| **Test** | commit same file twice → row count stable | |

### 5. `create_trades_schema.py` (190) — perf.db schema
| Change | Detail | Constraint |
|---|---|---|
| A5.1 | Add columns `record_class TEXT`, `source_layer TEXT` to `trades` (migration-safe `ALTER TABLE ADD COLUMN` guarded) | C4 |
| A5.2 | Keep `CREATE TABLE IF NOT EXISTS` idempotency + `UNIQUE(session_id, trade_num)` | — |
| **Keep** | miniend/rules/patterns/sessions tables | — |
| **Test** | run twice → schema unchanged, new cols present | |

### 6. `session_aggregator.py` (326) — perf.db → session metrics
| Change | Detail | Constraint |
|---|---|---|
| A6.1 | Compute `session_ledger` (block net/W-L/PF) and `day_rollup` (day net/peak/give-back) — the S2 aggregation chain | C1/S2 |
| A6.2 | Expose a function `session_metrics(day_id) -> dict` the S2 renderer calls; keep CLI | — |
| **Keep** | grouping by session_id, metric math | — |
| **Test** | `session_aggregator.py --session <id>` → net equals sum of trade.net_usd | |

### 7. `session_queries.py` (479) — perf.db queries
| Change | Detail | Constraint |
|---|---|---|
| A7.1 | **Drop any Streamlit imports** — **NO-OP, verified 2026-12-08:** `grep -i streamlit` = 0 hits in `session_queries.py`, `session_aggregator.py`, and all 5 other trades_report keepers. Streamlit lives only in excluded `session_display.py`. | C6 (already met) |
| A7.2 | Add the queries S2's render needs (day rollup, lesson set, prior-block prefix) | C1 |
| **Keep** | all existing query functions | — |
| **Test** | `python -c "import session_queries"` with no Streamlit installed → succeeds | |

### 8. `build_obv_mfi.py` (145) — OBV/MFI from bars_1min
| Change | Detail | Constraint |
|---|---|---|
| A8.1 | **None needed** — reads `bars_1min` directly, writes `obv_mfi_1min` additively, idempotent | ✅ |
| A8.2 | (optional) add `obv_mfi_15sec` if S2's `signs_missed` wants 15-sec (11-26 used a 15-sec script locally) | S2 §11 |
| **Test** | `build_obv_mfi.py --date 20261126` → row count matches, re-run idempotent | |

---

## Shared / cross-cutting changes (do once)

| Change | Where | Note |
|---|---|---|
| X1. **`config.py`** — single path source; add `miniend/reports`, `miniend/journal`, `miniend/.scribe` roots | config.py | All 8 import it |
| X2. **One `--date`/session-id resolution helper** shared by 1,2,3 so date comes from the session, never the CSV stamp | shared util | kills 11-26-style date confusion |
| X3. **One P&L formatter** used by 2 and any md emitter | shared util | kills the 4-sign-style drift |
| X4. **Remove module-dir output defaults** (`enriched_trades.json`, `reviewed_trades.json` beside code) → write to session `.scribe/` or `--out` | scripts 1,4 | LIMITATIONS §3 equivalent |

---

## Order of work inside S5-G0

```
1. X1 config.py roots          (no behaviour change, safe first)
2. A5 schema cols              (DB can absorb record_class before writers emit it)
3. A1 parse_grid_csv          (the CSV authority — settle row shape first)
4. A2 csv_to_index_md         (consumes A1's shape; add --session-md sink)
5. A3 migrate_index_md        (consumes A2's md)
6. A4 commit_trades           (consumes A3's JSON)
7. A6 session_aggregator      (consumes perf.db; adds rollup chain)
8. A7 session_queries         (drop Streamlit; add render queries)
9. A8 build_obv_mfi           (unchanged; verify only)
```

> ⚠️ **S2-coupling caveat (R7):** steps 5–6 (`migrate_index_md` A3.1, `session_aggregator` A6.1) expect
> a **day file** that S2's fragment renderer produces — and that renderer **does not exist yet**
> (S2 step 8 of the gate order). **A3.1/A6.1 acceptance is therefore S2-coupled:** stub them against a
> frozen 21-col table fixture at S5-G0, and close their acceptance at S2. Do NOT claim S5-G0 completes
> them. (SCRIBE_FRAGMENT_PATCH's "met with slack" is true for the *producer* only, not the *renderer*.)

Why this order: schema before writers (so they have columns to write); parser before consumer
(so the row shape is fixed once); DB path last-but-deep; aggregator after DB is correct.

---

## Acceptance for the whole set

One command per script above; plus the end-to-end gate:

```
Grid CSV → parse_grid_csv → csv_to_index_md --session-md <day> → migrate_index_md --commit
        → session_aggregator --session <id>
assert: fills == CSV rows; net == sum(Profit); re-run produces ZERO diff (idempotent);
        no file written outside miniend/reports, miniend/journal, miniend/.scribe, perf.db
```

---

## What is NOT changed (deliberately)
- No rebuild of dedupe, money parsing, MAE/MFE — proven code stays.
- No tick-store work (19 excluded scripts stay archived).
- No Streamlit (retired).
- `build_obv_mfi` is touched only if S2 wants 15-sec; otherwise it is a no-op keeper.

---

## Open questions for the second pass (orca-hy4 review)

### ✅ D1 CLOSED — 1-min leg is a REPORTING artifact, OUT of trading scope (owner ruling 2026-12-08)

**Owner ruling:** the `bars_1min` build chain (`build_l1_1sec` → `rollup_l1_mtf` → `add_null_safe_views`,
driven by `run_replay_pipeline`) **builds reports, not active trading.** It stays excluded. `bars_1min`
is a **frozen external artifact**: `build_obv_mfi` (KEEP #8) **reads** it; nothing in the trading census
**rebuilds** it, and that is by design.

For the record (measured, so the question is never re-opened blind):
```
build_l1_1sec.py → bars_1sec → rollup_l1_mtf.py → bars_1min_raw
→ add_null_safe_views.py:119  ALTER TABLE bars_1min_raw RENAME TO bars_1min
```
`bars_1min` is a VIEW over `bars_1min_raw` (22,984 rows, max 2026-11-27 18:15). Rebuilding bars is a
**reporting** job; it belongs with the report scripts, not here.

**Consequence:** nothing in the trading keep-set changes. The earlier "genuine hole" framing was a
mis-scoped question, not a defect. The count stays **9 KEEP / 18 EXCLUDE**.

### Other questions
1. Do S2's `signs_missed` rows need `obv_mfi_15sec` (A8.2) or is 1-min enough?
2. `review_trades.py` — keep for manual grading (D2)?
3. **A7.1 note:** `session_queries.py` and `session_aggregator.py` are **already clean** (no Streamlit
   import — measured). The Streamlit binding lives only in `session_display.py` (excluded). So A7.1
   is a no-op verification, not a code change.
4. **Q2 (two sinks) is ANSWERED above (A2.1, R5): day file is the only sink; Trading_Index.md is
   read-only legacy input.** Removed from open items.
