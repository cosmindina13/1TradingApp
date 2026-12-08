# S2 CONSOLIDATED — NEW REPORT (iteration 1: coordinator reduction)

> Author: Raccoon (coordinator) · Date: 2026-12-07 · Section: S2 NEW REPORT (the 8-section session report)
> Basis: HANDOVER_PHASE6 §3/§4/§6, P2_S2_FINAL, P3_S2_DATA, and the four proposals
> (raccoon v2, tinsel v2, seaglass v2, hy4 v2). For S2 all four are v2 (no v3_FULL exists).
> Rule: **plans only** — no file moved, no DB written.
> **This is a REDUCTION, not a union.** Every retained number names its command; every drop names why.

---

## 0. One-line finding

**The report's problem is not the section list — it is the container (block-per-file vs the trader's day unit), six lossy single-slot fields, and a feedback loop with no return edge.** The consolidated design: **one instrument-day file** (`session/reports/YYYY-MM-DD_NQ.md`, 5 prototypes → 2), block as an append-only fragment rendered into it, the 8 sections in **loss-first** order, and a field dictionary that makes every number re-derivable and every gap explicit.

---

## 1. Build order this section sits in (HANDOVER §3)

| Constraint | Owner | S2's action |
|---|---|---|
| **O4** S1's tree implements S2's grain | S1↔S2 | day file + `journal/` fragments (A8) |
| **O2** Fills before reports; CSVs are the record | S4→S1 | `net_usd` derived from broker prices, never typed |
| S3 labels before S2 template | S3→S2 | `ref` table imported from S3, never hand-edited |

---

## 2. The report unit — day file, block fragments (the container)

**One report file = the instrument-day: `session/reports/YYYY-MM-DD_NQ.md`.** The 5 prototype files become **2** day files (11-24, 11-25). A block is a section inside it, published as an append-only fragment (`session/journal/<date>/<block_id>.md`) while live, rendered one-way into the day file at block close.

| Grain | Stored | Derived | Written by |
|---|---|---|---|
| **day** = (instrument, session_date) | day header, carried lesson set (L-ID), `day_headline` (≤12 w) | day trades/wins/net/PF/peak/give-back | header+rollup: script; headline+lessons: human |
| **block** = block_id | measured facts, predictions, trade rows, review, signs missed | block net/W-L/PF → `session_ledger` | facts/trades/ledger: script; facts-read/pred/review/signs: human |
| **trade** | prices, times, exit reason | `ticks`/`net_usd`/capture_ratio | script (grid CSV) |

**Aggregation chain (3 links, each a zero-row gate):** `trade.net_usd` → `session_ledger.net` (block) → `day_rollup.net` (day). Header and footer both render from `day_rollup` — one source, two renderings.

**Section order is loss-first, derived from the 30-second read** ("What did the day net? Which rows cost the money? What is the one change for tomorrow?"):
`Header → Trades → Trade Review → Signs Missed → Predictions → Measured Facts → Active Lessons → Lessons`.
Predictions move to §5 (readable only against the trade it produced; 50.3% of file mass). **Drop first: Signs Missed** (0/5 in corpus, re-derivable). Second: Measured Facts (optional-by-block).

---

## 3. The 8 sections (names adopted; grain + proof obligation)

| # | Section | Grain | Proof obligation / key field |
|---|---|---|---|
| 1 | Header | day | prior/day-so-far = ledger, not prose (`block_id`, `day_to_date_net` derived) |
| 2 | Active Lessons | day | each lesson resolves to one L-ID row (`ref_ns`+`ref_id`) |
| 3 | Measured Facts | block | every fact states `as_of_utc` + `n_num/n_den` + `source_ref`; `fact_status` |
| 4 | Predictions | block | `premise`→`premise_fact_ref`, `premise_refuted`; `recorded_at`/`resolved_at` |
| 5 | Trades | block rows / day render | net re-derivable from two prices; prices authoritative |
| 6 | Trade Review | block | `stop_kind` (protective vs trailing); `capture_ratio` |
| 7 | Signs Missed | block | `as_of_utc` + `source` per missed bar |
| 8 | Lessons | block authored / day selected | `cluster`→`trade_ref[]`; `recurrence_count`/`escalation_state` |

---

## 4. What dies / merges / moves

1. **Block-per-file naming** (`2026-11-25_NQ_0900-1000.md`) → fragments; day file is the report (5→2).
2. **4-doc-per-session split** + "follow the 11_24 structure" template instruction → one file.
3. **Doctrine master table + standing-rule reprints** → cite by R-ID (`reference/`).
4. **Session summary table as a stored block** → derived `day_rollup`; **but** the 07:00 block's `+$2,432.92` lives *only* in a summary cell → `session_ledger` must exist first.
5. **Stored `Ticks`** → derived `4×(exit−entry)` (1/13 stored values wrong); **prices are the only truth**.
6. **`Status` as single slot** → two immutable timestamps + derived status (5 values, not 3; 3/13 keep write time).
7. **30 unscored A/B/C scenario rows** → cut (0/10 outcomes name a branch).
8. **`template_NQ_EU_session.md`** → MINE its `notes`/MFE column before retiring (only free-text exit commentary in corpus).
9. **`template_NQ_EU_patterns.md`** (367 l) → `reference/pattern-log.md` (cross-session data, not a template).

---

## 5. Migration order with gates (each gate returns 0 rows / exact count)

| # | Step | Gate |
|---|---|---|
| 1 | Freeze 8 sections + trade schema | 87 rows parse; no 9th section |
| 2 | Field dictionary (raccoon 25 + tinsel 12 + seaglass 9 + hy4 6) | every field has source or `NOT-RECOVERABLE` |
| 3 | Prediction→trade link (many-to-many) + ref namespace + `session_ledger` + `as_of_utc` | 13:87 recorded; 83 refs resolve; 4 adopted gates 0 |
| 4 | `day_id`; map blocks→days | 5 files → 2 day ids, 0 orphan |
| 5 | `day_rollup = sum(session_ledger.net)`; header+footer render from it | 11-25 `2432.92+1231.96+1671.00=5335.88`; 11-24 `5513.40−563.20=4950.20`; 2nd render empty diff |
| 6 | **Spine\|annotation\|reference classification** of all 954 lines | unclassified list empty; 47 repeated texts → reference |
| 7 | Fact-provenance gate | `n_den`/`sample_start`/`source_ref` null → 0 or `fact_status='unverified'` |
| 8 | `launch_session.py` 4 moment slots | `touched`⇒`body` non-null; 4/5 blocks 4 moments, 1/5 has 2 |
| 9 | Yield budget | `lines_per_decision > 40` → 0 (today Predictions 480/10=48 fails) |
| 10 | Scenario branch + recurrence escalation | `scenario_selected` null on scored → 0; `recurrence>=3 & open` → 0 |
| 11 | Instrument identity + single source DB | `identity_key`/`source_db_path` null → 0; 0-table DB → 0 |
| 12 | Close-out capture | `stop_reason` null → 0 (today 5) |

**Ordering: step 6 BEFORE template generation** (a generator built first eats the prediction prose). **Step 4 before 5.**

---

## 6. Field dictionary — deltas only (full 25+12+9+6 in proposals)

| Field | Type / rule | Why |
|---|---|---|
| `record_class` / `record_authority` | enum; `md_report` never authority | net derived from prices, never typed |
| `day_id` / `day_rollup` | day grain, one writable day total | above `session_ledger` (block grain) |
| `block_id` | the **named event**, not the clock | 3/3 hourly files open with a pre-window trade; 2/5 headers contradict own trades |
| `as_of_utc` | per fact, from DB max bucket read | anti-hindsight; a typed cutoff is self-attestation |
| `recorded_at`/`resolved_at` + derived `status` | 2 immutable timestamps | 3 RESOLVED blocks lost write time |
| `premise`/`premise_fact_ref`/`premise_refuted` | checkable claim + fact link | 2/3 preds traded a premise own block refuted |
| `ref_ns`+`ref_id` | 3 namespaces (R-*/#NNN/L#) | bare R-ID array drops 69% of 83 refs; `X-01/02` expands |
| `qty`/`entry_kind`/`flip_ref`/`stop_kind` | grid-sourced | Qty=1 on 115/115 → "add-on" is co-exit; `Entry`=flip not scratch |
| `ticks`/`net_usd` | **derived only** (`4×pts`, `20×pts−5.16`) | 1/13 stored ticks wrong; 0/87 price→net mismatch |
| `capture_ratio` | `net_usd/mfe_usd` | replaces exit_quality (1/87 computable) |
| `n_num/n_den`, `sample_start/end`, `source_ref`, `fact_status` | fact provenance | 0/15 facts carry date range or source |
| `lifecycle_slot` (prep/pre_entry/close/post) | touched⇒body non-null | a template cannot observe a skip |
| `recurrence_count`/`escalation_state` | unresolved sightings | 6 first-stop lines / 5 files, 0 resolution states |
| `identity_key`/`source_db_path`/`source_db_sha` | asserted identity + rollover | DB instrument is bare `NQ`; 2 same-named DB copies (0 vs 18 tables) |
| `stop_reason`/`flat_start`/`flat_end`/`state_note` | 3-line close-out | 0/5 files record why trading stopped |

---

## 7. Measurements — each with its command (all read_only)

- **M1 87 trades / 13 preds / 954 lines:** `grep -cE '^\| [0-9]+ \|'` + `grep -c '^### Prediction'` + `wc -l` over the 5 prototypes → 87 / 13 / 954; nets `5513.40/−563.20/2432.92/1231.96/1671.00`; day sums `4950.20 / 5335.88`.
- **M2 price→net closure:** `net == 20×pts − 5.16` → **0 mismatches / 87**; `ticks == 4×pts` (1 stored value wrong, #6 188 vs 187).
- **M3 stop/target filled at entry:** stop **1/13**, target **1/13**, current price 5/13.
- **M4 status census:** PENDING 4 · RESOLVED 3 · RECORDED 3 · COMMITTED 2 · AWAITING 1; `RECORDED <time>` on 3.
- **M5 refs:** `R-*` 26 · `#NNN` 33 · `L#` 24 = 83; shorthand `R-ENTRY-01/02` ×3.
- **M6 dedup:** 47 texts / 234 lines / **187 redundant copies** of 719 non-blank (26%).
- **M7 section mass:** Predictions 480 (50.3%), Trades 130, Summary 92, Facts 33; `954/10 = 95.4` lines/scored-outcome; `480/10 = 48`.
- **M8 scenario:** 30 A/B/C rows, **0** outcome references, 2 with a firing word.
- **M9 facts provenance:** 15 rows, 12 with denominator, **0** with date range, **0** with source; p= on 3, test unnamed.
- **M10 handoffs:** 4/5 headers claim a predecessor; 2 verify exactly (PF 1.3578→1.36); 2 cite a non-existent window.
- **M11 DB copies:** `data/replaydata.duckdb` = 0 user tables; `TradingTools/data/replaydata.duckdb` = 18 objects, `bars_1min` 22,984 rows, max bucket 2026-11-27 18:15.
- **M12 close-out:** 0/5 files contain a stop reason / flat interval / trader state.

---

## 8. Decisions (recommendation + rejected)

| # | Decision | Recommendation | Rejected |
|---|---|---|---|
| S2-D1 | Container | day file + block fragments (5→2) | block-per-file + generated index — re-creates the split |
| S2-D2 | Prediction→trade | many-to-many (13:87), `prediction_ref` nullable not-recoverable | 1:1 — measurably false |
| S2-D3 | exit_quality | deprecate; `capture_ratio = net/mfe` | keep a 1%-full column |
| S2-D4 | ticks/net | derived from prices, never stored | store — 1/13 already wrong |
| S2-D5 | Status | 2 timestamps + derived (5 values) | 3-value enum — stops the lie, not the loss |
| S2-D6 | refs | one `ref` table, 3 namespaces, import-time expansion | bare R-ID array — drops 69% |
| S2-D7 | read cutoff | `as_of_utc` per fact from DB max bucket | typed cutoff — self-attestation |
| S2-D8 | block attribution | `block_id` = named event; window is metadata | assign by entry time — wrong 3/3 |
| S2-D9 | add-ons | `coexit_group` + `qty` (Qty=1 always) | `trade_group` add-on — no add-ons exist |
| S2-D10 | flip | keep 2 rows + `flip_ref`, score as one decision | merge — destroys the flip cost |
| S2-D11 | section order | loss-first | chronological — buries the money under 480 pred lines |
| S2-D12 | facts | `fact_status='unverified'`, rendered flagged, not premise-linkable | backfill source (hindsight) or delete (loses the finding) |
| S2-D13 | lifecycle | script-launched 4 slots, skip has a reason | better template — cannot observe a skip |
| S2-D14 | yield | cut `lines_per_decision>40`; first cut 30 scenario rows | add fields — raises numerator not denominator |
| S2-D15 | recurrence | `recurrence>=3 & open` ⇒ blocking, must resolve | rewrite text — hides recurrence |
| S2-D16 | identity | `identity_key`+contract+source_db_path+sha, rollover edge | bare `NQ` — rollover invisible |
| S2-D17 | close-out | add 3-line stop_reason/flat/state | omit — 0/5 record it |

---

## 9. Rejected because (explicit)

| Dropped | Because |
|---|---|
| Block-per-file naming (5 files) | the day is the trader's unit; 5→2 (M1) |
| Stored `Ticks` | 1/13 disagree with own prices (M2) |
| `Status` single slot | 3 RESOLVED blocks lost write time (M4) |
| Session summary as stored block | derived; but 07:00 net lives only there → ledger first |
| 30 A/B/C scenario rows | 0/10 outcomes name a branch (M8) |
| exit_quality per-trade | computable 1/87 |
| bare R-ID `text[]` | drops 69% of 83 refs (M5) |
| typed `as_of_utc` | self-attestation; future-data contamination |
| `trade_group` add-on | Qty=1 on 115/115 — co-exit, not add-on (M5) |
| chronological section order | buries money under 50.3% predictions (M7) |
| backfill a fact's source | invents a query never run — hindsight |
| 4-doc split + "follow 11_24" | source of the split habit; 0 such files exist |
| Retire `template_NQ_EU_session` un-mined | loses the only `notes`/MFE-in-row column |

---

## REVIEW
```
DONE: S2 consolidated reduction (iteration 1). 9 sections + explicit rejected-because.
      Container = day file (5→2); loss-first order; full field-dictionary deltas; 17 decisions.
WORK: Read P2/P3 + raccoon/tinsel/seaglass/hy4 v2. Applied O2/O4 + S3-labels-first. 12 measurements.
VERIFIED: numbers carried from the four proposals' command-backed measurements (M1-M12).
UNCERTAIN: MAE/MFE coverage across all 87 rows unproven; 40-line yield cap a judgment; day-file readability unproven.
NEXT: hand to Bonsai (xhigh) for iteration 2.
```