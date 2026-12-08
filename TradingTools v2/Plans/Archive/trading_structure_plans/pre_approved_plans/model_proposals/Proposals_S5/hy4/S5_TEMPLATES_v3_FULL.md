# hy4 S5 Proposal v3 (FULL PICTURE) — TEMPLATES+SCRIPTS

> Author: hy4-flash-free · Date: 2026-12-07 · Section: S5 TEMPLATES+SCRIPTS
> Basis: **FULL Gauntlet** — all 12 files named in `DISPATCH_S5_hy4_FULL.txt`, plus live read-only measurement of `TradingTools/data/replaydata.duckdb`, the 15 Grid CSVs, and `.hermes/skills/miniend/SKILL.md`.
> Rule: **plans only** — no file moved, no DB written, no skill edited. All DB access `read_only=True`.
> Authority note: where the coordinator's in-message corrections conflict with brief §3, **the in-message corrections win** and the conflict is logged in §0.

---

## 0. What changed since my v2 — the assumption break list (C5)

I went line-by-line through my 277-line `S5_TEMPLATES_v2.md`. Every assumption below is now false or incomplete. `F` = brief §3 fact, `K` = in-message coordinator correction.

| # | v2 line(s) | What v2 asserted | Broken by | Correct state |
|---|---|---|---|---|
| A1 | :17, :83, :161-163, :231 | "P3 says 12 columns; **measured 27 columns** — the 12 named in the brief **plus 15** measured extra columns." | K1 + F2 | **26 columns.** The v2 enumeration actually lists **14** extras (12+14=26); "27" and "+15" were arithmetic errors in my own output, not a schema fact. Rebuilt against 26 in §5. |
| A2 | :159, :261 | "root `data/replaydata.duckdb` is the **12 KB stub** — not used" (implying a clean used/unused binary). | K3 (conflicts with F1) | Root `data/` is **not empty**: it contains the 12 KB stub **plus** `features/` and `raw/`. Canonical DB is `TradingTools/data/replaydata.duckdb`, **392 MB measured** (brief says 410 MB). My framing was wrong in both directions. |
| A3 | :30, :165-167, :205 | "leave per-trade fields sourced from **the Grid CSV export**" — assumes one identifiable export covers a session. | C2 + F7 | There are **15 Grid CSVs in 3 folders**. Filename = **export timestamp, not session date**. The 6 in `testing_trading-11_25/` cover **2026-11-25 only** (84 fills), not 07-27..07-29 as the brief states. No resolver existed in v2 → template cannot find the right export. |
| A4 | whole file (no mention) | v2 never quantified CSV-vs-md divergence; its conversion proof used **one** row (`:174`, `:258`). | K2 + F5 | Correct ratio is **2.16× on P&L**, **1.71× on fill count**: 07-27 CSVs = **111 fills / $5,852.24**, md = **65 trades / $2,710.55**, delta **$3,141.69 over 46 fills**. The brief's "2.4×" is wrong. A single-row proof cannot validate a 111-fill corpus. |
| A5 | :83, :85-108 | Field×source matrix built against the **12-column list**, with "+15 measured extra columns" as an untested footnote. | F2 + F3 | Must be rebuilt against **26** columns and the 14 extras **tested**, not assumed. §5 does this; 6 of the 14 are constant-zero and carry no information. |
| A6 | :163 "None of the 27 columns is a fill price, P&L, commission, or order label";implicitly "the extra columns are microstructure" | The 14 extras were treated as genuinely informative microstructure. | live measurement | **6 of 14 are constant-zero** (`spread`, `spread_bps`, `bid_depth_0_5`, `ask_depth_0_5`, `book_imbalance_0_5`, `liquidity_score_0_10` — one distinct value each across 22,984 bars); `weighted_mid` = `(bid+ask)/2` exactly. "Microstructure is available" is false. |
| A7 | :46 "The `bars_1min` read-only source stays in `D-EVIDENCE-DB`"; :30 "sourced from the Grid CSV export" | I never named a node for the 6 broker-sourced UNRECOVERABLE fields; I implicitly assumed `D-EVIDENCE-DB` swallows them. | C4 + S1 tree | S1 `evidence/` contains only `findings/`; there is **no fills node**. A broker-export input needs an S1-owned named node, not a silent assumption. Coordinator decision D4 (seaglass S1 v3, S2 day-container) is still **pending**, so the node must be day-container agnostic. |
| A8 | :112-125 (V3), :207 (D3) | "6 standing rules → 1 verified duplicate delete + 5 mint as `UNMAPPED:<slug>`." | F8 | The disposition is still right but **incomplete**: **5 dead rule IDs / 14 citations** now require tombstones. Any template field citing a rule must tombstone dead IDs; minting new slugs without tombstoning old citations creates two vocabularies. |
| A9 | :127-134 (V4), :208 (D4) | Pattern `PHASE_*` and `R-SESSION-*` are disjoint → use `window_bounds`. | F9 | **Confirmed, not broken** — but F9 adds that the pattern log **cannot join rule violations at all** from `PHASE_*` tokens; the `window_bounds` bridge is now load-bearing, not an enhancement. Also: my v2 decision label **D4 collides with the coordinator's D4** (S2 day-container) — renamed here to `V3-D4`. |
| A10 | :136-140 (V5), :148 | "`TOOL-ISSUES.md` has 9 entries incl. one stale skill path (#6)" — skill breakage is a ledger line. | F4 + F6 + S6 | Skill layer is broken in **3 skills / 12 dead pointers**, including `references/operational.md` that belongs to a **different skill**; `miniend` documents only a small slice of the 26 columns and its own query example crashes (`time_region` → `KeyError: 'win_rate'`). My "one stale path" framing understates it by an order of magnitude. |
| A11 | :15, :26-30 (census) | 4 scripts in `Trading sessons/query-ai-scripts/`. | F7 | The folder holds **4 live scripts + a classifier (+ 2 event scripts)** — live tooling inside the folder S4 archives. My census undercounts the live-tooling set; more importantly, the CSVs that hold the real fills sit in another archive-bound folder (`Old TradingSessons/`). |
| A12 | :105, :110, :216 | "Result block cannot be auto-filled; only the pre-session block can" — correct direction, but I treated md trade tables as a usable fallback source. | F5 + S4 M2b | md is **not a complete record**: 07-27 `_0815.md` claims 52 trades but tables 35; its own phase table shows 17 missing trades / $727.64. Filling from md silently loses both trades and P&L. |
| A13 | :69-75 (V3 field table), :173 | `conversion_proof` from one real row; `commission = 5.16`. | K2 + S4/S2 | CSV has **5 fee columns** (`Commission`, `Clearing Fee`, `Exchange Fee`, `IP Fee`, `NFA Fee`); S2 measured commission constant **87/87**. Proof must be over all rows, not one, and the fee convention must be declared. |
| A14 | :127-134, :208 | `window_bounds` added to pattern events; no cross-check against S2's field names. | S2 §5 + S6 | S2 names `etd_usd` (decimal) while v2 names `etd_s` (seconds) from the same CSV `ETD`. A **unit conflict** is now visible across sections; v2 froze `etd_s` without checking the consumer. |
| A15 | :1-277 (whole basis line) | Basis = P2, P3, raccoon S5, tinsel S5, two local files; "targeted greps only" on other templates. | brief §2 | I wrote S5 seeing **S5 only**. This v3 is the correction pass with all six sections measured — new constraints from S1 (tree/node), S2 (8 sections, `etd_usd`, `capture_ratio`), S4 (CSVs + triple + truncated log), S6 (broken skill pointers). |

**Conflict log (authority):** F1 says root `data/` contains ZERO files; K3 says it holds a 12 KB stub + `features/` + `raw/`. Measured on disk: `features/`, `raw/`, `replaydata.duckdb` (12,288 bytes) — **K3 is correct, F1 is wrong**. F5/brief §3 says 2.4×; K2 says 2.16× and gives the arithmetic — measured 5,852.24/2,710.55 = **2.1591**, so **K2 is correct**. F2 and K1 agree on 26 columns.

---

## 1. The artefact census (all scripts + templates + CSVs, measured)

### Scripts — inherit ban A/B census, no re-proposal
`Trading sessons/query-ai-scripts/`: `_raccoon_query.py` 404, `session_startup.py` 277, `chunk_writer.py` 223, `benchmark_subagent.py` 138 = **1,042 py lines**; `TOOL-ISSUES.md` 164. Plus the classifier + 2 event scripts F7 names inside the same archive-bound folder.

### Templates — 7 artefacts
`temp-2026-08-02` 131/132, `template_11_25_session.md` 60/61, `(-2026-08-03_NQ_template.md` 147/148 (S4-owned triple md5 `4a827785`), `template_NQ_EU_patterns.md` 367/368, `template_NQ_EU_session.md` 166/167 (md5 `dc7778c7` = 08-10 report), `11-24_trading_prep_9_10am.md` 24, `scripts/docs/SECTION_TEMPLATE.md` 178 (section-authoring, not a session template).

### CSVs — the real per-trade record (NEW census, this is what C2 needs)
**15 files across 3 folders**, filename = export timestamp, session date must be parsed from `Entry time`:

| Folder | Files | Fills | Session date(s) measured |
|---|---|---:|---|
| `miniend/scripts/testing_trading-11_25/` | 6 (12-03 06:32; 12-04 01-38, 01-56, 12-15, 12-46, 12-56) | **84** | **all 2026-11-25** (13+16+25+19+4+7) |
| `miniend/TradingWorkflow/Old TradingSessons/` | 6 (08-02 08-04 PM; US 08-04 02-41 AM; 08-06 ×2; 08-07 ×2) | 111 in the two 07-27 files | **2026-07-27** in the 08-02/08-04 exports |
| `miniend/scripts/testing_trading-11_24/` | 3 (12-04 08-01, 09-47, 10-05 AM) | not counted here | 11-24 expected; verify before use |

**The brief's "the 6 on disk only cover 07-27..07-29" is false** for the 6 in `testing_trading-11_25/` (they cover 11-25). The 07-27 fills are in a *different* folder, and that folder is archive-bound under S4 → a CSV carve-out is required (§2, gate G2b).

### Database — measured
`bars_1min` = **26 columns** (§5), NQ **22,984 rows**, `2026-07-30 05:00:00` → `2026-11-27 18:15:00`, PK (`instrument`,`bucket`). Canonical `TradingTools/data/replaydata.duckdb` **392 MB**; root stub 12 KB. `miniend` SKILL.md documents **10 columns by name**, of which exactly **one** (`book_imbalance_0_5`) is from the extension set — and its example value `0.15` never occurs (measured constant `0.0`).

---

## 2. What dies / merges / moves

Ban A (A1–A8) and ban B (T1–T6, S5-G0..G6) are adopted **as-is and not re-proposed**. My disposition deltas, all forced by the full picture:

1. **NEW input class `grid_csv` is not a template and not a destination.** It is a broker export that the template *consumes*. v2's phrase "sourced from the Grid CSV export" stays, but now names the resolver (§5 `fills_session_date`) rather than assuming a file.
2. **Carve the 6 `Old TradingSessons/` CSVs out of any S4 archive sweep** (same class as the 4 live scripts; S5-G0 extended by one path). Without this, the 111 07-27 fills vanish and every later reconciliation passes against the 65-trade md subset. This is the archive collision v2 did not see.
3. **Drop 6 of the 14 "order-book" columns from the field dictionary as `constant_zero`**; demote `weighted_mid` to `derived` (it equals `(bid+ask)/2` on all 22,984 bars). Do not promise a microstructure block in the template.
4. **Do NOT merge `ETD` into `Duration`** (v2 V2, still valid) — but add `etd_unit` to resolve the S2 `etd_usd` vs v2 `etd_s` conflict (§7-D7).
5. **Do not re-propose** the 08-03 triple, `SECTION_TEMPLATE` category, md5 name-deaths, `D-LIVE-TOOLING`, `db_derivable`/`units` fields, overnight semantics, hardcoded literals, TOOL-ISSUES tabulation, pattern schema drift, R-ID mapping, or the gates. All are owned elsewhere.
6. **No field is reclassified DB-derivable by the order-book columns** (§5 C1 test). The 14 columns add **7 optional DB context fields** to the template, but fill **zero** required Result-block cells.

---

## 3. The label vocabulary (locked destinations only)

`D-LIVE-TOOLING` · `D-GUIDANCE` · `D-SESSION-TEMPLATE` · `D-EVIDENCE-DB` · `D-RULES` — all locked; **no new label invented**.

| Artefact | Destination (inherited) |
|---|---|
| 2 live scripts + `TOOL-ISSUES.md` (+ classifier, per F7) | `D-LIVE-TOOLING` |
| Merged session template (8 sections, S2) | `D-SESSION-TEMPLATE` |
| Pattern schema | `D-SESSION-TEMPLATE` / recompute → `D-EVIDENCE-DB` |
| Pre-session prep prose | `D-GUIDANCE` |
| 6 standing rules | `D-RULES` — 1 duplicate delete + 5 `UNMAPPED:<slug>`; **plus tombstones for 5 dead rule IDs / 14 citations** (F8) |
| `bars_1min` read-only source | `D-EVIDENCE-DB` |
| **Grid CSV broker exports** | **NEW NODE REQUEST to S1:** `evidence/fills/` under `D-EVIDENCE-DB`, day-container agnostic pending coordinator D4 |

**C4 answer, explicitly:** my v2 did **not** name a node. It assumed `D-EVIDENCE-DB` swallows them. That is now false: S1's `evidence/` holds only `findings/`. I request S1 add `evidence/fills/` (broker exports, keyed by parsed `fills_session_date`, with `source_path` for provenance). The 6 UNRECOVERABLE fields live there — they are **broker-sourced, not AUTHOR and not DB**. Template cells for them carry `trade_source=grid_csv` and a `fills_node` path; if no export exists for a session, the cell is `UNRECOVERABLE`, **never silently authored from prose**.

---

## 4. Migration order with gates

Inherited **S5-G0..G6**, hard rule **G1 before G2**, and my v2 sub-gates **G4a/G4b/G4c/G5a** — none redefined, none reordered. New sub-gates, each inside an existing gate:

| Sub-gate | Inside | Pass condition |
|---|---|---|
| **G2b** | S5-G2 | **CSV resolver + carve-out**: all 15 CSVs indexed by *parsed* `fills_session_date` (from `Entry time`), overlapping re-exports deduped; the 6 `Old TradingSessons/` CSVs excluded from the S4 archive sweep. Rejected: filename-based lookup (12-04 → 11-25). |
| **G4d** | S5-G4, before template merge | **26-column matrix accepted** (§5): every Result-block field has a declared source class; the 6 `constant_zero` columns are excluded; `weighted_mid` marked derived. |
| **G4e** | S5-G4 | **Reconciliation gate**: for every session, CSV fill count + net P&L are recorded alongside md trade count + net, with `source_layer`. 07-27 must read `111 / $5,852.24 (grid_csv)` vs `65 / $2,710.55 (md_report)`, delta `46 / $3,141.69`. |
| **G4f** | S5-G4 | **Skill-layer dependency declared** (C3): template auto-fill uses a self-contained read-only DuckDB query with the 26-column list embedded; `miniend` is an optional fast path, never a hard dependency. |
| **G1b** | S5-G1 | Rule-citation tombstone check: 5 dead IDs / 14 citations (F8) have tombstone records before any "cite by R-ID" step. |

**C3 dependency + fallback, stated plainly:** the template is filled by tools whose skill docs are partly stale (`miniend` names only 4 extension-style columns in prose at SKILL.md :135 — `vwap`, `delta`, `book_imbalance`, `spread` — and its 10-column table includes just 1 extension column; `references/operational.md` is dead in 2 skills; 12 dead pointers across 3 skills; and a crashing `time_region` example). If the build calls `miniend` to fill cells, it inherits those failures. **Dependency:** none — the template generator must query `bars_1min` directly via read-only DuckDB. **Fallback:** if that query fails, the cell is marked `DB_UNRESOLVED` and left empty (never guessed); broker cells come from the `evidence/fills/` node, authored cells from the trader. Coordinator D4 (S2 day-container) pending: gates are written to be container-agnostic (session key = date + `fills_session_date`, not a particular file layout).

---

## 5. Field dictionary — YOUR DELTAS ONLY

> Not re-proposing ban A8 (`source_lines`/`source_path`, `db_derivable: bool`, `units` enum) or ban B T1/T2/T4/T5 field deltas. v2's `trade_source`, `duration_s`, `etd_s`, `conversion_proof`, `window_bounds` are retained. The following are **new**.

| Field | Type / rule | Why |
|---|---|---|
| `fills_session_date` | date, parsed from CSV `Entry time` (`%m/%d/%Y %I:%M:%S %p`) | **C2:** filename is the export date, not the session. Only a parsed date can find the right export (12-04 export → 11-25 session; 08-02/08-04 export → 07-27 session). |
| `exports_seen` | text[] of source CSV paths; dedup key = all 23 broker columns | S2 measured overlapping re-exports (a 1-row and 4-row export are strict subsets of a 25-row one); `Trade number` restarts at 1 per export. |
| `source_layer` | enum `grid_csv` \| `md_report` | 2.16× P&L gap: a count without a layer is meaningless. |
| `fills_node` | path (S1-owned `evidence/fills/`) | **C4:** names the home for the 6 broker-sourced fields instead of assuming `D-EVIDENCE-DB` swallows them. |
| `ob_column_status` | enum `real` \| `derived` \| `constant_zero`, per one of the 14 columns | Stops the false "14 microstructure signals" claim; 6 are constant-zero, 1 derived. |
| `exit_reason_source` | enum `grid_csv` \| `trader_authored` | Exit reason is broker metadata; bars give zero discrimination (test below). If no export, it may be authored, but must say so. |
| `etd_unit` | enum `seconds` \| `usd` | Resolves v2 `etd_s` vs S2 `etd_usd` from the same CSV `ETD` column. |
| `rule_tombstone` | text[] of dead R-IDs + citation counts | F8: 5 dead IDs / 14 citations; a template rule cell must tombstone, not invent. |

### C1 — MANDATORY field × source matrix, rebuilt against all 26 `bars_1min` columns

**Source classes (unchanged definitions).** `DB` = reconstructable from `bars_1min` (minute proxy where noted); `AUTHOR` = human/forecast/judgment, never in bars by design; `UNRECOVERABLE` = exact value lives only in the broker/order record and bars cannot reconstruct it at the template's precision.

#### Part A — the 12 base columns (v1's basis; unchanged)
`instrument, bucket, open, high, low, close, volume, vwap, buy_volume, sell_volume, delta, cvd`. These support: pre-session OHLC/VWAP, MAE/MFE/ETD **proxies**, signs-missed tape, round-number S/R. None is a fill price, P&L, commission, or order label.

#### Part B — the 14 added columns, measured (live, 22,984 NQ bars)

| # | Column | Distinct values | Status | Template effect |
|---|---|---:|---|---|
| 13 | `trade_count` | 12,787 | `real` | new optional DB context `entry_bar_trade_count` |
| 14 | `large_trade_count` | 74 | `real` | new optional DB context `entry_bar_large_trade_count` |
| 15 | `large_trade_volume` | 802 | `real` | new optional DB context |
| 16 | `max_trade_size` | 199 | `real` | new optional DB context |
| 17 | `bid_price_0` | 12,043 | `real` | `entry_bar_bid`; **bracket test below** |
| 18 | `ask_price_0` | 12,043 | `real` | `entry_bar_ask`; **bracket test below** |
| 19 | `spread` | **1** (`0.0`) | `constant_zero` | **no field** — fails exit-reason inference |
| 20 | `spread_bps` | **1** (`0.0`) | `constant_zero` | no field |
| 21 | `weighted_mid` | 12,043 | `derived` | `= (bid_price_0+ask_price_0)/2` on **22,984/22,984** bars — no new information |
| 22 | `bid_depth_0_5` | **1** (`0`) | `constant_zero` | no field |
| 23 | `ask_depth_0_5` | **1** (`0`) | `constant_zero` | no field |
| 24 | `book_imbalance_0_5` | **1** (`0.0`) | `constant_zero` | **no field** — fails exit-reason inference |
| 25 | `liquidity_score_0_10` | **1** (`0`) | `constant_zero` | no field |
| 26 | `vwap_dev_bps` | 22,931 | `real` | new optional DB context `entry_bar_vwap_dev_bps` |

**Net:** 7 real, 1 derived, 6 constant-zero. The `spread` column is not even `ask − bid`: the real `ask_price_0 − bid_price_0` spans **25.06–30.34 points**, while `spread` is `0.0` on every bar.

#### Part C — the 20 required Result-block fields, re-classified against all 26 columns

Counts are **unchanged: DB-proxy 4 / AUTHOR 10 / UNRECOVERABLE 6**. No field moves. (Full 20-row table is in v2 §5 V1; this section records only the deltas the 26-column test forces.)

| # | Field | v1 class | v3 class | Moved? | Why |
|---|---|---|---|---|---|
| 1 | Entry price + HH:MM:SS | UNRECOVERABLE | **UNRECOVERABLE** | **No** | 84/84 entry fills are inside the entry-minute OHLC; only **74/84 (88.1%)** are inside `[bid_price_0, ask_price_0]`. The bid/ask bracket is narrower (25.76 pts vs OHLC 28.01) but **excludes 10 real fills**, so it cannot be a constraint; mean \|entry − mid\| = **6.47 pts**. Seconds are absent from all 26 columns. |
| 2 | Exit price + HH:MM:SS | UNRECOVERABLE | **UNRECOVERABLE** | **No** | Same minute/seconds limit; no column identifies the fill. |
| 3 | Duration (seconds) | UNRECOVERABLE | **UNRECOVERABLE** | **No** | Bucket diff gives minutes only. |
| 4 | P&L `$` | UNRECOVERABLE | **UNRECOVERABLE** | **No** | No position, qty, side, or 5 fee columns in `bars_1min`. |
| 5 | **Exit reason** | UNRECOVERABLE | **UNRECOVERABLE** | **No** | **Test:** 84 fills grouped by `Exit name` — `Close` 48, `Stop1` 18, `Target1` 17, `Entry` 1. For **every group**, exit-bar `spread` = `0.0`, `book_imbalance_0_5` = `0.0`, and `ask − bid` = 25.60–25.89. **Zero discrimination** — the two columns the brief asked about cannot distinguish a stop from a target. |
| 6 | MAE `$` + ticks | DB (minute proxy) | DB (minute proxy) | No | `MIN(low)`/`MAX(high)` over entry→exit buckets. `trade_count`/`large_trade_*` count trades, not the tick path; no precision gain. |
| 7 | MFE `$` + ticks | DB (minute proxy) | DB (minute proxy) | No | Mirror of MAE. |
| 8 | ETD seconds | DB (minute proxy) | DB (minute proxy) | No | Still bucket-of-extreme only; unit conflict with S2 tracked by `etd_unit`. |
| 9 | What Actually Happened | AUTHOR | AUTHOR | No | No bar column carries narrative. |
| 10 | Violated: [Rule IDs] | AUTHOR | AUTHOR | No | Judgment; joins to `D-RULES`, never to bars. Now needs `rule_tombstone` (F8). |
| 11 | Prediction ≤10 words | AUTHOR | AUTHOR | No | Forecast made before the trade. |
| 12 | Scorecard Type | AUTHOR | AUTHOR | No | Categorical judgment. |
| 13 | Scorecard Outcome ✅/❌/⚠️ | AUTHOR | AUTHOR | No | Judgment vs realized outcome. |
| 14 | Scorecard P&L Impact | UNRECOVERABLE + AUTHOR | UNRECOVERABLE + AUTHOR | No | Needs per-prediction P&L attribution; net P&L itself is broker-only. |
| 15 | Worst? flag | AUTHOR | AUTHOR | No | Ranking judgment. |
| 16 | Trade Group Name/Theme/Grades/Core Error/Lesson | AUTHOR | AUTHOR | No | No bar column. |
| 17 | Trade Group Time HH:MM–HH:MM | DB proxy / AUTHOR | DB proxy / AUTHOR | No | Member buckets give bounds; group boundary is a trader choice. |
| 18 | Trade Group Net P&L | UNRECOVERABLE | UNRECOVERABLE | No | Sum of row 4, each broker-sourced. |
| 19 | Session Summary (Entry/Exit Time+Price, Pts, Net P&L, Duration) | UNRECOVERABLE family | UNRECOVERABLE family | No | `Pts` is arithmetic on prices, but the prices themselves are broker-only. |
| 20 | Full-session review (Prediction/Reality/Verdict/ROAST/Right/Improve/Next Time) | AUTHOR | AUTHOR | No | Prose feedback; no bar column. |

**Class totals (20 required fields):** DB-proxy **4** (rows 6, 7, 8, 17) · AUTHOR **10** (rows 9, 10, 11, 12, 13, 14, 15, 16, 17, 20 — rows 14/17 carry a broker/DB component) · UNRECOVERABLE **6** (rows 1–5 + the P&L-impact/group/summary family at 14/18/19). **Moved: zero.** The 14 added columns create 7 new *optional* DB context fields but do not fill any required cell.

**Verdict for the brief's two explicit questions:**
- **Can `exit reason` be inferred from `spread`/`book_imbalance` at the exit bar?** **No.** Both are constant-zero on every bar in the database, so every exit name maps to the same feature vector. The field stays UNRECOVERABLE and must come from Grid `Exit name`.
- **Can `entry price` be tightened using `bid_price_0`/`ask_price_0`?** **Only as a soft hint, not a recovery.** Bracket coverage 88.1% vs OHLC 100%; 10 real fills fall outside the bracket; mean gap to mid 6.47 pts. It may be stored as optional context (`entry_bar_bid`/`entry_bar_ask`) but **must not** overwrite the broker fill price. The field stays UNRECOVERABLE.

**Decision the build needs (unchanged, now stronger):** the Result block cannot be auto-filled from `bars_1min`. Only the pre-session block can. Grid CSV is mandatory for `:54-105` (via `evidence/fills/`), and no order-book column changes that.

---

## 6. Measurements — each with the exact command

All commands run from `E:/1TradingApp`; Python = `"C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe"`.

**M1 — 26 columns (not 27, not 12).**
`python -c "import duckdb; con=duckdb.connect('TradingTools/data/replaydata.duckdb',read_only=True); print(len(con.execute(\"SELECT column_name FROM information_schema.columns WHERE table_name='bars_1min'\").fetchall()))"`
→ `26`. Full ordered list: `instrument,bucket,open,high,low,close,volume,vwap,buy_volume,sell_volume,delta,cvd,trade_count,large_trade_count,large_trade_volume,max_trade_size,bid_price_0,ask_price_0,spread,spread_bps,weighted_mid,bid_depth_0_5,ask_depth_0_5,book_imbalance_0_5,liquidity_score_0_10,vwap_dev_bps`.

**M2 — coverage.** `SELECT instrument,min(bucket),max(bucket),count(*) FROM bars_1min GROUP BY 1` → `('NQ', 2026-07-30 05:00:00, 2026-11-27 18:15:00, 22984)`.

**M3 — degenerate constants.** `SELECT DISTINCT spread,spread_bps,bid_depth_0_5,ask_depth_0_5,book_imbalance_0_5,liquidity_score_0_10 FROM bars_1min` → single row `(0.0, 0.0, 0, 0, 0.0, 0)`. Distinct counts: `spread=1, spread_bps=1, bid_depth_0_5=1, ask_depth_0_5=1, book_imbalance_0_5=1, liquidity_score_0_10=1`.

**M4 — spread is not ask−bid; weighted_mid is derived.** `SELECT min(spread),max(spread),min(ask_price_0-bid_price_0),max(ask_price_0-bid_price_0) FROM bars_1min WHERE instrument='NQ'` → `(0.0, 0.0, 25.064453125, 30.337890625)`. `SELECT count(*) FROM bars_1min WHERE instrument='NQ' AND abs((bid_price_0+ask_price_0)/2-weighted_mid)<1e-6` → `22984` (all).

**M5 — entry-price bracket test (84 fills, 6 CSVs).** Read all 6 `testing_trading-11_25/*.csv` with `read_csv_auto(...,header=true,all_varchar=true)`, parse `strptime("Entry time",'%m/%d/%Y %I:%M:%S %p')`, left-join `bars_1min` on `bucket=date_trunc('minute',ets)`. Result tuple `(fills, matched_entry_bars, inside_bid_ask, inside_ohlc, avg_abs_gap_to_mid, avg_bid_ask_width, avg_ohlc_width)` = **`(84, 84, 74, 84, 6.47, 25.76, 28.01)`**.

**M6 — exit-reason discrimination test.** Same join on `Exit time`, grouped by `Exit name`: `(Close,48,0.0,0.0,0.0,0.0,25.607,25.889)`, `(Entry,1,0.0,0.0,0.0,0.0,25.764,25.764)`, `(Stop1,18,0.0,0.0,0.0,0.0,25.604,25.893)`, `(Target1,17,0.0,0.0,0.0,0.0,25.666,25.834)`. Columns: name, n, min/max spread, min/max imbalance, min/max ask−bid. **No group differs.**

**M7 — CSV inventory.** `glob **/*.csv` under `TradingTools/` → **15 files**: 6 in `testing_trading-11_25/`, 6 in `TradingWorkflow/Old TradingSessons/`, 3 in `testing_trading-11_24/`. Per-file session dates from `Entry time`: the 6 `testing_trading-11_25/` files → all `2026-11-25` with counts `13,16,25,19,4,7` = **84 fills**; `0` rows dated `2026-07-27` in that folder.

**M8 — 07-27 reconciliation (the 2.16× correction).** Parse `Profit` in Python (`strip $ , ()`; `(x)` → `−x`): `NinjaTrader Grid 2026-08-02 08-04 PM.csv` → **12 fills / $1,588.08**, `US NinjaTrader Grid 2026-08-04 02-41 AM.csv` → **99 fills / $4,264.16**; total **111 / $5,852.24**, both dated `7/27/2026`. Ratios: `5852.24/2710.55 = 2.1591` (**2.16× P&L**), `111/65 = 1.7077` (**1.71× count**); delta `$3,141.69` over `46` fills. The brief's "2.4×" is not reproducible.

**M9 — root vs canonical DB.** `ls -la data/` → `features/`, `raw/`, `replaydata.duckdb` 12,288 bytes. `du -h TradingTools/data/replaydata.duckdb` → **392M** (brief says 410 MB; measured 392 MB).

**M10 — skill layer.** `grep -n "time_region\|book_imbalance\|vwap\|E:\\\\" .hermes/skills/miniend/SKILL.md` → documented column table at :120-131 lists 10 columns, only `book_imbalance_0_5` from the extension set, example `0.15` (never occurs — M3); :135 claims "Same 26-column schema"; :139 hardcodes `E:\1TradingApp\...`. Dead pointers + crash are coordinator-verified (F4/F6) and S6 W1 (12 dead targets); I did **not** re-run the crash locally — see DEFERRED.

**M11 — inherited measurements (v2 §6, not re-run):** C2 Grid header (23 cols), C3 conversion proof (`120 ticks × $5 − $5.16 = $594.84`), V2-C ETD≠Duration (`104 s` vs `30.16 s`), V3 6 standing rules, V4 20 `PHASE_*` vs 3 `R-SESSION-*`, V5 TOOL-ISSUES 9/0/2, V6 prep doc 2 prose headings / 0 fields.

---

## 7. Open decisions + recommendation (+ rejected alternative)

| # | Decision | Recommendation | Rejected alternative |
|---|---|---|---|
| V3-D1 | C1 matrix | Accept **4 DB-proxy / 10 AUTHOR / 6 UNRECOVERABLE unchanged**; store bid/ask as optional context only. | Promote exit reason or entry price to DB-derivable — falsified by M5/M6. |
| V3-D2 | C2 export resolver | Parse `fills_session_date` from `Entry time`; dedup re-exports; carve `Old TradingSessons/` CSVs out of archive (G2b). | Filename-based lookup — the 12-04 export is the 11-25 session; the 08-02 export is the 07-27 session. |
| V3-D3 | C3 skill dependency | Self-contained read-only DuckDB query embedded in the generator; `miniend` optional; `DB_UNRESOLVED` on failure. | Hard dependency on `miniend` — 12 dead pointers + crashing example + only 4 extension-style columns named in prose / 1 in its table. |
| V3-D4 | C4 node ownership | Request S1 add `evidence/fills/` under `D-EVIDENCE-DB`, container-agnostic pending coordinator D4. | v2's silent assumption that `D-EVIDENCE-DB` swallows broker fields — no node exists today. |
| V3-D5 | 2.16× layer | Record `source_layer` on every count/P&L; never quote a trade count without it (raccoon CONCERNS §2). | Quote md's 65 / $2,710.55 as the 07-27 record — understates by 46 fills / $3,141.69. |
| V3-D6 | Degenerate OB columns | `ob_column_status=constant_zero` for 6, `derived` for `weighted_mid`; no microstructure promise. | Treat all 14 as signals — `spread` is not even `ask−bid` (M4). |
| V3-D7 | ETD unit | `etd_unit` enum; keep `etd_s`, map S2 `etd_usd` explicitly. | Silent `etd_s`/`etd_usd` mix across sections. |
| V3-D8 | Coordinator D4 (seaglass S1 v3, S2 day-container) | **Pending** — keep all gates container-agnostic; template keys on date + `fills_session_date`. | Bind the template to a specific day-file layout before D4 resolves. |
| V3-D9 | Rule citations | Tombstone 5 dead IDs / 14 citations before minting 5 `UNMAPPED:<slug>` rules. | Mint without tombstone — two rule vocabularies in one template. |

**Name-collision note:** my v2 decision "D4" was the pattern→rule join; in this document that join is **carried from v2 and not re-decided**, and the label **V3-D4 is node ownership**. The coordinator's D4 is a different question (seaglass S1 v3, S2 day-container) and is **not** mine.

---

## 8. Risks

- **R0 (load-bearing): fill source.** If the build fills per-trade cells from md, it records 65 trades / $2,710.55 for 07-27 instead of 111 / $5,852.24 — a 2.16× P&L undercount with no error raised. Gate G4e is the only check.
- **R1 (load-bearing): false microstructure.** `spread` and `book_imbalance_0_5` are constant-zero, and `miniend` advertises `book_imbalance_0_5 = 0.15`, a value that occurs **zero** times. A template that "infers exit reason from the book" would emit the same answer for every stop, target, and close.
- **R2: archive sweep eats the fills.** The 07-27 CSVs sit in `Old TradingSessons/`, an archive-bound folder; S4's sweep plus S5-G0 must carve them out or the 111 fills are gone.
- **R3: skill-layer false confidence.** 12 dead pointers across 3 skills and a crashing `time_region` example mean a template that calls the skill may never fill its DB cells — and the failure looks like "no data" rather than a crash.
- **R4: node ownership gap.** Until S1 names `evidence/fills/`, broker fields have no home; the template will drift back to prose authoring (the exact failure v2 warned about without fixing the storage).
- **R5: cross-section unit drift.** `etd_s` (v2) vs `etd_usd` (S2) from one CSV column; unflagged, session summaries mix seconds and dollars.
- **R6: pending D4.** If the S2 day-container decision lands differently, the CSV→session resolver must be re-keyed; gates are written container-agnostic to contain this.

---

## 9. What this version does differently vs my v2, P2, P3, raccoon, tinsel AND seaglass — numbered

Ban A (NOT re-proposed): A1 folder collision, A2 skill-ref removal test, A3 dead scripts, A4 EU_session md5=report, A5 08-03 triple S4-owned, A6 SECTION_TEMPLATE category, A7 `D-LIVE-TOOLING`, A8 `source_lines`/`source_path` + `db_derivable`/`units`. Ban B (NOT re-proposed): T1 overnight, T2 ~36 literals, T3 TOOL-ISSUES, T4 schema drift, T5 R-ID 0/6, T6 field union, S5-G0..G6 + G1-before-G2.

1. **vs my v2 — 26-column correction (C1).** v2 claimed "27 columns / +15 extras" while listing 14; this version measures 26, classifies all 14 extras (`real` 7 / `derived` 1 / `constant_zero` 6), and **tests** the two questions v2 left as prose. No field moves class. **Not** A8/T6.
2. **vs my v2 — assumption break list (C5).** 15 numbered assumptions (A1–A15) with v2 line numbers, plus a conflict log where the in-message corrections override brief §3. No prior proposal audited itself against the ten facts. **Not** on any ban item.
3. **vs my v2 — export resolver (C2).** v2 said "the Grid CSV export" with no finder. This version measures 15 CSVs in 3 folders, proves the 6 in `testing_trading-11_25/` are the **11-25** session (brief says 07-27..07-29 — wrong), and defines `fills_session_date`. **Not** A8.
4. **vs my v2 — named node (C4).** v2 assumed `D-EVIDENCE-DB` swallows broker fields; this version requests `evidence/fills/` from S1 and keeps broker-sourced ≠ AUTHOR. **Not** A7 (that was tooling; this is fills storage).
5. **vs my v2 — skill dependency (C3).** v1/v2 treated the stale path as a `TOOL-ISSUES` line; this version declares a no-skill fallback and reclassifies the 6 UNRECOVERABLE cells as `DB_UNRESOLVED` on query failure. **Not** T3.
6. **vs P2/P3 — 2.16× layer (K2).** P2/P3 never reconcile md to CSV; this version records `source_layer` and the exact 111/65, $5,852.24/$2,710.55, 46/$3,141.69 delta. **Not** T6 (that was template field union, not corpus arithmetic).
7. **vs raccoon — carve-out beyond scripts.** Raccoon's R0 protects `_raccoon_query.py` from the folder sweep; this version extends the same protection to the **6 CSVs holding the real fills** and adds gate G2b. **Not** A1/A2 (those are the script census and removal test).
8. **vs tinsel — exit-reason test.** Tinsel's T1/T2/T4/T5/T6 measured script semantics and schema drift; none asked whether order-book columns recover a per-trade field. M6 answers with 84 fills across 4 exit names. **Not** ban B.
9. **vs seaglass — corrected matrix + degenerate columns.** Seaglass's U2 built an F1-F16 matrix against 27 columns and called MAE/MFE "DB-derivable approximations"; this version builds against 26, flags 7 non-informative columns, and keeps MAE/MFE explicitly **proxy**. **Not** A8/U2 re-proposal — this is the correction of U2's column basis.
10. **vs S4 — reconciled ratio.** S4 M2c said "2.4× more P&L"; measured ratio is **2.1591**. This version also records that the 07-27 fills live in `Old TradingSessons/`, not in the 6 files the brief names. **Not** S4's triple/truncation findings (inherited).

**Count: 10 new items; no script, template, folder, md5, gate, or locked destination is re-proposed.**

---

## REVIEW

```
DONE: Full 10-section v3 FULL-PICTURE correction + REVIEW. C1 matrix rebuilt against
      all 26 bars_1min columns and both order-book questions tested (no field moves).
      C5 assumption break list: 15 items with v2 line numbers + conflict log.
      C2/C3/C4 answered with measured evidence. Plans only — no file moved, no DB written.
WORK:
- Read all 12 brief-named files (format, P2, P3, raccoon S5/CONCERNS, tinsel S5,
  seaglass S5, my v2, S1/S2/S4/S6) and re-measured the DB, 15 CSVs and miniend SKILL.md.
- C1: 26 cols confirmed; 6 constant-zero, 1 derived, 7 real. Exit reason: 84 fills /
  4 exit names, spread+imbalance constant 0 -> no discrimination. Entry price:
  74/84 inside bid-ask vs 84/84 inside OHLC, 6.47 pt mean gap -> soft hint only.
- C5: 15 broken assumptions (A1-A15); corrected 27->26, 2.4x->2.16x, root data/ not empty.
- C2: 15 CSVs / 3 folders; session date parsed from Entry time; 6 "11_25" CSVs are
  the 11-25 session (84 fills), 07-27 fills are in Old TradingSessons (111).
- C3/C4: no-skill fallback declared; evidence/fills/ node requested from S1;
  coordinator D4 (S2 day-container) left pending and gates kept container-agnostic.
DEFERRED:
- Did not reproduce the `time_region` -> KeyError:'win_rate' crash locally (coordinator-
  verified F4; the skill's referenced `src/time_region_perf.py` is MISS per S6 W1).
- Did not count fills in the 3 testing_trading-11_24 CSVs or the other 4 Old
  TradingSessons CSVs (outside the two 07-27 exports needed for the reconciliation).
- Did not re-run v2's inherited measurements (v2 §6 M11); they are cited, not claimed fresh.
- Did not resolve coordinator D4 (S2 day-container) — not my decision.
FILES: TradingTools v2/pre_approved_plans/model_proposals/Proposals_S5/hy4/S5_TEMPLATES_v3_FULL.md
VERIFIED:
- 26 bars_1min cols: information_schema.columns count (read_only) -> 26; NQ 22984 rows,
  2026-07-30 05:00 -> 2026-11-27 18:15.
- DISTINCT on 6 OB cols -> one row (0.0,0.0,0,0,0.0,0); spread min=max=0.0 while
  ask-bid spans 25.06-30.34; weighted_mid=(bid+ask)/2 on 22984/22984 bars.
- 84-fill join on Entry time -> (84,84,74,84,6.47,25.76,28.01).
- 84-fill join on Exit time grouped by Exit name -> Close 48 / Stop1 18 / Target1 17 /
  Entry 1, spread=imbalance=0.0 for every group.
- 15 CSVs via glob; 6 in testing_trading-11_25 all dated 2026-11-25 (13/16/25/19/4/7).
- 07-27: 12/$1588.08 + 99/$4264.16 = 111/$5852.24; /2710.55 = 2.1591; delta 46/$3141.69.
- root data/ -> features/, raw/, replaydata.duckdb 12288 bytes; canonical DB 392M.
- miniend SKILL.md :120-131 documents 10 cols (only book_imbalance_0_5 from extensions,
  example 0.15 never occurs); :135 says 26 cols; :139 hardcodes E:\1TradingApp.
UNCERTAIN:
- Brief §3 says root data/ is empty and ratio is 2.4x; measured evidence and the
  in-message corrections say otherwise. I followed the in-message corrections and
  logged the conflict in §0.
- 392M measured vs brief's 410 MB for the canonical DB (filesystem reporting difference).
- Whether the 07-27 PM block's BST clock offset (S4 M2c) is fully resolved; net totals
  reconcile, per-fill join to bars was not attempted for those 111 fills.
- S1 has not yet accepted the evidence/fills/ node request; no node exists today.
NEXT:
- Coordinator: resolve D4 (S2 day-container) and accept the evidence/fills/ node (V3-D4).
- At S5-G2b, implement the CSV resolver + archive carve-out before any S4 sweep.
- At S5-G4d/G4e, accept the 26-column matrix and run the per-session source_layer
  reconciliation gate before the template merge.
```
