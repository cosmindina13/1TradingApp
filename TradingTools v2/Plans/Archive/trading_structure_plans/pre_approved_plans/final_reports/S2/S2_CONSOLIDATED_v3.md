# S2 CONSOLIDATED — NEW REPORT (iteration 3: buildable reduction)

> Author: iteration-3 consolidator (deepseek-v4.1-flash, opencode) · Date: 2026-12-07 · Section: S2 NEW REPORT (the 8-section session report)
> Basis: S2_CONSOLIDATED_v1/v2, P2_S2_FINAL, P3_S2_DATA, and the four proposals (raccoon v2, tinsel v2, seaglass v2, hy4 v2). All four are v2 — no `v3_FULL` exists (checked).
> Rule: **plans only** — no file moved, no DB written, no source edited. One output file (this one).
> **This is a REDUCTION, not a union.** Every retained number names its command; every drop names why.
> **Iteration-3 deltas over v2:** 4 factual corrections (§7 M13a/M13b split, M17 window endpoints, M18 line denominator, §6 status row); 5 new improvements **N4–N8**; 4 new gates (14–16, and a re-scoped 7); a MEASURE-FIRST ledger (§11) so no number is invented to fill a hole.

---

## 0. One-line finding

**The problem is not the section list — it is the container (block-per-file vs the trader's day), six lossy single-slot fields, a feedback loop with no return edge, a process whose moments have no slots, and an import layer that cannot see markdown emphasis.** The consolidated design: **one instrument-day file** (`session/reports/YYYY-MM-DD_NQ.md`, 5 prototypes → 2), block as an append-only fragment rendered into it, the 8 sections in **loss-first** order, a field dictionary that makes every number re-derivable, and a tokenizer rule that makes the census reproducible instead of 2 rows off.

---

## 1. Build order this section sits in (HANDOVER §3)

| Constraint | Owner | S2's action |
|---|---|---|
| **O4** S1's tree implements S2's grain | S1↔S2 | day file + `journal/` fragments (A8) |
| **O2** Fills before reports; CSVs are the record | S4→S1 | `net_usd` derived from broker prices, never typed |
| S3 labels before S2 template | S3→S2 | `ref` table imported from S3, never hand-edited |

S2 owes S5 one artifact (the field dictionary) and owes S1 one classification (spine\|annotation\|reference). Nothing else in this plan blocks another section.

---

## 2. The report unit — day file, block fragments (the container)

**One report file = the instrument-day: `session/reports/YYYY-MM-DD_NQ.md`.** The 5 prototype files become **2** day files (11-24, 11-25; `wc -l` per file = 130/253/182/222/167, M1). A block is a section inside that file, published as an append-only fragment (`session/journal/<date>/<block_id>.md`) while live, rendered one-way at block close.

| Grain | Stored | Derived | Written by |
|---|---|---|---|
| **day** = (instrument, session_date) | day header, carried lesson set (L-ID), `day_headline` (≤12 w) | day trades/wins/net/PF/peak/give-back | header+rollup+headline seed: script; lessons: human |
| **block** = block_id + `seq` | measured facts, predictions, trade rows, review, signs missed | block net/W-L/PF → `session_ledger` | facts/trades/ledger: script; facts-read/pred/review/signs: human |
| **trade** | prices, times, exit reason | `ticks`/`net_usd`/`capture_ratio` | script (grid CSV) |

**Aggregation chain (3 links, each a zero-row gate):** `trade.net_usd` → `session_ledger.net` (block) → `day_rollup.net` (day). Header and footer both render from `day_rollup` — one source, two renderings.

**Order key is `seq`, never a timestamp (N8).** 4 coincident trade ranges, 3 pre-window entries and 2 fictional header windows mean no time-ordered rollup is correct; the day's prefix sum must be `sum(ledger.net where block.seq < this block.seq)` — the corpus already means exactly that (`Day so far` = 2432.92+1231.96 = 3,664.88, M16).

**Section order is loss-first, derived from the 30-second read** ("What did the day net? Which rows cost the money? What is the one change for tomorrow?"):
`Header → Trades → Trade Review → Signs Missed → Predictions → Measured Facts → Active Lessons → Lessons`.
Predictions move to §5 (readable only against the trade it produced; 480/954 newline-lines = 50.3% of file mass, M7). **Drop first: Signs Missed** (0/5 in corpus) — but its *re-derivability* is MEASURE-FIRST (§11), because no proposal confirmed a per-bar OBV/MFI series and that is what S7's rows need. Second: Measured Facts (optional-by-block).

**Render budget (N8):** the day net, the per-block net table and the headline must all sit inside the **first 25 lines**. Today the only day total in the corpus sits at **line 223** of the 223-line 11-25_0900 file (M19) — the 30-second read currently costs 223 lines.

**N1 — append-only fragments + one-way idempotent render (E2).** The live write lives in `session/journal/<date>/<block_id>.md` (append-only, never edited); the day file is *generated* at block close. A human cell is an `annotation` row (`created_utc` + `render_hash`), so a render that would drop a human cell fails instead of succeeding. Editing the day file live is rejected — two writers on one mutable document during an open position would overwrite the 09:05 prediction with a 15:00 render, silently.

---

## 3. The 8 sections (names adopted; grain, moment, proof obligation)

| # | Section | Grain | Moment (producer) | Proof obligation / key field |
|---|---|---|---|---|
| 1 | Header | day | pre-session (script) | prior/day-so-far = ledger, not prose (`block_id`, `prior_block_ref`, `day_to_date_net` = strict prefix sum) |
| 2 | Active Lessons | day | pre-session (script selects) | each lesson resolves to one L-ID row (`ref_ns`+`ref_id`) |
| 3 | Measured Facts | block | prep read, before first entry | `as_of_utc` + `bars_through_bucket` + `n_num/n_den` + `source_ref`; `fact_status` |
| 4 | Predictions | block | pre-entry, decision live | `premise`→`premise_fact_ref`, `premise_refuted`; `recorded_at`/`resolved_at`; `awaiting_on` |
| 5 | Trades | block rows / day render | block close (script) | net re-derivable from two prices; prices authoritative |
| 6 | Trade Review | block | block close (human) | `stop_kind` (protective vs trailing vs breakeven); `capture_ratio` |
| 7 | Signs Missed | block | post-close (script candidates + human read) | `as_of_utc` + `source` per missed bar, `source` must resolve to a stored series |
| 8 | Lessons | block authored / day selected | post-close / next pre-session | `cluster`→`trade_ref[]`; `recurrence_count`/`escalation_state` |

Moment column is hy4 §1 adopted: it is what makes N2's four slots assignable per section instead of per file.

---

## 4. What dies / merges / moves

1. **Block-per-file naming** (`2026-11-25_NQ_0900-1000.md`) → fragments; day file is the report (5→2).
2. **4-doc-per-session split** + "follow the 11_24 structure" template instruction → one file (0 such files exist today; the instruction is the cause).
3. **Doctrine master table + standing-rule reprints** → cite by R-ID (`reference/`); 4/5 files, ~100 redundant lines.
4. **Session summary table as a stored block** → derived `day_rollup`; **but** the 07:00 block's `+$2,432.92` lives *only* in a summary cell (`11-25_EU:146`) → `session_ledger` must exist first.
5. **Stored `Ticks`** → derived `4×(exit−entry)` (1/13 stored values wrong: #6 says 188, prices and net say 187).
6. **`Status` as single slot** → two immutable timestamps + derived status; corpus has 5 values, 3/13 keep a write time (M4).
7. **30 unscored A/B/C scenario rows** → cut (0/10 outcomes name a branch, M8).
8. **`template_NQ_EU_session.md`** (166 l) → MINE its `notes`/MFE column before retiring (only free-text exit commentary in corpus; prior art for `exit_note`).
9. **`template_NQ_EU_patterns.md`** (367 l) → `reference/pattern-log.md` (cross-session data, not a template).
10. **Blank `___` scaffolds + "pause playback" footers** → NULL + reason; 61 occurrences over 42 lines (M18) and 4/5 last lines.
11. **Hand-typed day arithmetic** (`on the day` = +$2,432.92 at `11-25_EU:157` vs day total +$5,335.88 at `11-25_0900:223` — 2.19× apart, same phrase) → `day_to_date_net` field.

---

## 5. Migration order with gates (each gate returns 0 rows / an exact count)

| # | Step | Gate |
|---|---|---|
| 1 | **Emphasis-normalized tokenizer freeze (N4)** | exit enum classifies **87/87** cells; 0 unmatched (a bare `^Stop1` anchor today leaves 2 exit cells unmatched, M13a) |
| 2 | Freeze 8 sections + trade schema | 87 rows parse; no 9th section |
| 3 | Field dictionary (raccoon 25 + tinsel 12 + seaglass 9 + hy4 6 field-rows) | every field has a source or `NOT-RECOVERABLE` |
| 4 | Prediction→trade link (many-to-many) + ref namespace + `session_ledger` + cutoff pair | 13:87 recorded; 83 refs resolve; adopted gates 0 |
| 5 | `day_id`; map blocks→days | 5 files → 2 day ids, 0 orphan |
| 6 | `day_rollup = sum(session_ledger.net)`; header+footer+prefix render from it | 11-25 `2432.92+1231.96+1671.00=5335.88`; 11-24 `5513.40−563.20=4950.20`; prefix `2432.92+1231.96=3664.88`; 2nd render empty diff |
| 7 | **spine\|annotation\|reference classification of all 959 numbered lines (N7)** | unclassified list empty; 47 repeated texts → reference |
| 8 | Fact-provenance gate | `n_den`/`sample_start`/`source_ref` null → 0 or `fact_status='unverified'` |
| 9 | `launch_session.py` 4 moment slots | `touched`⇒`body` non-null; 4/5 blocks 4 moments, 1/5 has 2 |
| 10 | Yield budget | `lines_per_decision > 40` → 0 (today Predictions 480/10 = 48 fails) |
| 11 | Scenario branch + recurrence escalation | `scenario_selected` null on scored → 0; `recurrence>=3 & open` → 0 |
| 12 | Instrument identity + single source DB | `identity_key`/`source_db_path` null → 0; 0-table DB → 0 |
| 13 | Close-out capture | `stop_reason` null → 0 (today 5) |
| 14 | **Cutoff watermark (N5)** | `bars_through_bucket` null → 0; `bars_through_bucket > min(entry_time)` for its block → 0 |
| 15 | **`awaiting_on` split (N6)** | status `pending` whose body names an actor + a clock and has `awaiting_on` null → 0 (today 1) |
| 16 | **Reading surface (N8)** | `head -25` of the render contains day net + per-block table + headline → 0 missing (today: day net at line 223) |

**Ordering:** step **1 before 2** (a census taken before normalization is 85/87 and becomes the enum's spec); step **7 BEFORE template generation** (a generator built first eats the prediction prose); **5 before 6**; **9 before 10** (yield only means something once every moment has a slot); **14 before** any premise-linking (a premise pointing at a fact read after the entry is hindsight with a citation).

---

## 6. Field dictionary — deltas only (full 25+12+9+6 in proposals)

| Field | Type / rule | Why |
|---|---|---|
| `record_class` / `record_authority` | enum; `md_report` never authority | net derived from prices, never typed |
| `day_id` / `day_rollup` / `block.seq` | day grain, one writable day total, integer order key | above `session_ledger`; time cannot order the day (N8) |
| `block_id` | the **named event**, not the clock | 3/3 hourly files open with a pre-window trade; 2/5 headers contradict own trades |
| `as_of_utc` + **`claimed_cutoff` / `bars_through_bucket`** | tstamp pair: what the author wrote + the DB max bucket actually visible | 11/13 blocks already carry a typed cutoff — the field is not missing, it is unverifiable without the watermark (N5) |
| `recorded_at`/`resolved_at` + derived `status` | 2 immutable timestamps; enum `pending\|observing\|committed\|recorded\|resolved` | 3 RESOLVED blocks lost write time. **Correction: corpus 5 values ≠ enum 5 values** — `AWAITING` occurs and `observing` does not (N6) |
| **`awaiting_on` / `await_due_utc`** | actor + deadline, status stays `pending` | one status line reads `⏳ AWAITING YOUR 8:45 READ (no position committed)` — a question with an addressee; the enum has no home for it (M4) |
| `premise`/`premise_fact_ref`/`premise_refuted` | checkable claim + fact link | 2/3 predictions in 11-25_0900 traded a premise their own block refuted |
| `ref_ns`+`ref_id` | 3 namespaces (R-*/#NNN/L#), import-time expansion | bare R-ID array drops 69% of 83 refs; `X-01/02` expands to 2 |
| enum token rule | strip `**`, `_`, trailing ` (qualifier)` before matching | 2 rows (`**Stop1**`, 11-24_EU #3/#7) escape a bare anchor — this is the whole 19-vs-21 disagreement (N4) |
| `qty`/`entry_kind`/`flip_ref`/`stop_kind` | grid-sourced | Qty=1 on 115/115 → "add-on" is co-exit; `Entry`=flip not scratch; 23 stop-prefixed exits, 3 wins |
| `ticks`/`net_usd` | **derived only** (`4×pts`, `20×pts−5.16`) | 1/13 stored ticks wrong; 23/23 spot-checked rows close to $0.00 (M15) |
| `capture_ratio` | `net_usd/mfe_usd` | replaces exit_quality (1/87 computable) |
| `n_num/n_den`, `sample_start/end`, `source_ref`, `fact_status` | fact provenance | 0/15 facts carry a date range or a source; one table mixes n=17/16/21/10/5 (M9) |
| `lifecycle_slot` (prep/pre_entry/close/post) | touched⇒body non-null, skip has a reason | a template cannot observe a skip |
| `recurrence_count`/`escalation_state` | unresolved sightings only | 6 first-stop lines / 5 files, 0 resolution states (M14) |
| `identity_key`/`source_db_path`/`source_db_sha` | asserted identity + rollover edge | DB instrument is bare `NQ`; 2 same-named DB copies (0 vs 18 tables) |
| `stop_reason`/`flat_start`/`flat_end`/`state_note` | 3-line close-out, `not_applicable` allowed | 0/5 files record why trading stopped |
| `day_headline` seeder | script seeds from `day_rollup` at close; human may overwrite, ≤12 words | the corpus's only headline is a footer after a winning day; the +4,950.20 day has none (M16) |

---

## 7. Measurements — each with its command (all read_only)

- **M1 87 trades / 13 preds / line count:** `grep -cE '^\| [0-9]+ \|'` + `grep -c '^### Prediction'` + `wc -l` over the 5 prototypes → 87 / 13 / **954 newlines**; per file 20/10/19/25/13 rows, 130/253/182/222/167 lines; nets `5513.40/−563.20/2432.92/1231.96/1671.00`; day sums `4950.20 / 5335.88`.
- **M2 price→net closure:** `net == 20×pts − 5.16` → **0 mismatches / 87**; `ticks == 4×pts` (1 stored value wrong, #6 188 vs 187).
- **M3 stop/target filled at entry:** stop **1/13**, target **1/13**, current price 5/13, key levels with numbers 1/13.
- **M4 status census:** 13 lines — PENDING 4 · RESOLVED 3 · RECORDED 3 · COMMITTED 2 · **AWAITING 1**; `RECORDED <time>` on 3; the AWAITING value is `AWAITING YOUR 8:45 READ (no position committed)`.
- **M5 refs:** `R-*` 26 · `#NNN` 33 · `L#` 24 = 83; shorthand `R-ENTRY-01/02` ×3.
- **M6 dedup:** 47 texts / 234 lines / **187 redundant copies** of 719 non-blank (26%).
- **M7 section mass:** Predictions 480 (50.3%), Trades 130, Summary 92, Facts 33; `954/10 = 95.4` lines per scored outcome, `954/13 = 73.4` per prediction, `480/10 = 48`.
- **M8 scenario:** 30 A/B/C rows, **0** outcome references, 2 rows with a firing word.
- **M9 facts provenance:** 15 rows (9 + 6), 12 with a denominator, **0** with a date range, **0** with a source; `p=` on 3, test unnamed; the 09:00 table mixes n=17/16/21/10/5.
- **M10 handoffs:** 4/5 headers claim a predecessor; 2 verify exactly (PF 1.3578→1.36); 2 cite a non-existent window.
- **M11 DB copies:** `data/replaydata.duckdb` = 0 user tables; `TradingTools/data/replaydata.duckdb` = 18 objects, `bars_1min` 22,984 rows, max bucket 2026-11-27 18:15.
- **M12 close-out:** 0/5 files contain a stop reason / flat interval / trader state.
- **M13a exit census, REPORT (87 rows) — corrected, source named:** Close 46 · Stop1 **21** (20L/1W) · Stop1(dragged) 2 (2W) · Target1 16 · Entry 2 = 87. `awk -F'\|' '/^\| *[0-9]+ *\|/ {… gsub(/\*/,"") … if(c ~ /^(Close|Stop1|Target1|Entry)/)}'` → the same census **without** the `gsub` matches only **85/87**: the two misses are `**Stop1**` at `11-24_EU` rows 3 and 7. Raccoon's M6 (=19) is that tokenizer artifact; tinsel's 21 is the truth. 23 stop-prefixed exits, **3 wins**: +439.84 (`11-25_0900` #16, Stop1) and +119.84 / +274.84 (`11-25_EU` #4/#7, dragged).
- **M13b exit census, GRID (115 rows) — must not be quoted as the report census:** `tail -n +2 *.csv | awk -F, '{print $12}' | sort | uniq -c` → Close 62 · Stop1 29 · Target1 22 · Entry 2; `$11` → Entry 113 / Close 2; `$6` → Qty 1 ×115.
- **M14 lifecycle:** 13 `**Time:**` stamps (1/3/2/3/4 per file); outcomes 1/3/2/3/1; "rules to drill" 1/1/1/1/0; 4/5 blocks touched all 4 moments, 11-25_EU touched 2.
- **M15 closure spot-check (new, independent):** re-derived net from prices on the two most divergent schemas — 11-24_EU (separate entry/exit columns, integer prices, duplicate `exit` column) **10/10** rows and 11-25_EU (single `entry→exit` cell, decimals) **13/13** = **23/23 with $0.00 diff**, incl. #6 `20×46.75−5.16 = 929.84` (which confirms the net, not the stored 188 ticks).
- **M16 day arithmetic:** `grep -n 'on the day\|day total\|Day so far\|Prior block'` → `Day so far` 1 line (`11-25_0900:6` = 3,664.88, exact prefix sum); `day total` 1 line (`:223` = 5,335.88); `on the day` 1 line (`11-25_EU:157` = 2,432.92, a block); `Prior block` 2 files, both numbers verify.
- **M17 window endpoints (corrected):** 11-25_EU first entry **06:50:29**, last **exit 07:46:29** (`:140`/`:141`) against a header claiming 07:00–11:30 → v2/tinsel's "…→07:39" is a last *entry* (`:141` entry 07:39:28), not the last exit. 11-24_EU 08:00:45→08:55:59 against a header claiming 07:49–10:00. Consequence: the 0800 header's `last close 07:46:29` is **correct** — one handoff number the ledger would render for free.
- **M18 line denominator (corrected):** every one of the 5 files has an unterminated last line (`awk 'END{print NR}'` = wc + 1 in all five; 11-24_0900 ends mid-italic on `*`), so the corpus is **959 numbered lines**, not 954 newline-lines. 480/954 = 50.3%; 480/959 = 50.1%. The classification gate (step 7) must scope to 959 or it drops the last line of every file.
- **M19 reading depth:** the day total is at line 223 of a file `wc -l` calls 222 — i.e. the last line, ~217 lines below the header's `Day so far` at line 6.
- **M20 blank scaffold:** `grep -c '___'` per file → 7/19/6/10/0 = **42 lines carrying 61 occurrences** (raccoon M9 counted occurrences: 24/10/0/9/18). Occurrences ≠ lines; both are true.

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
| S2-D7 | read cutoff | `as_of_utc` **+ `bars_through_bucket`** (N5) | typed cutoff alone — 11/13 exist and none is checkable |
| S2-D8 | block attribution | `block_id` = named event + `seq`; window is metadata | assign by entry time — wrong 3/3 |
| S2-D9 | add-ons | `coexit_group` + `qty` (Qty=1 always) | `trade_group` add-on — no add-ons exist |
| S2-D10 | flip | keep 2 rows + `flip_ref`, score as one decision | merge — destroys the flip cost |
| S2-D11 | section order | loss-first | chronological — buries the money under 480 pred lines |
| S2-D12 | facts | `fact_status='unverified'`, rendered flagged, not premise-linkable | backfill source (hindsight) or delete (loses the finding) |
| S2-D13 | lifecycle | script-launched 4 slots, skip has a reason | better template — cannot observe a skip |
| S2-D14 | yield | cut `lines_per_decision>40`; first cut 30 scenario rows | add fields — raises numerator not denominator |
| S2-D15 | recurrence | `recurrence>=3 & open` ⇒ blocking, must resolve | rewrite text — hides recurrence |
| S2-D16 | identity | `identity_key`+contract+source_db_path+sha, rollover edge | bare `NQ` — rollover invisible |
| S2-D17 | close-out | add 3-line stop_reason/flat/state | omit — 0/5 record it |
| S2-D18 | entry enum | `Entry` exit = close-by-reversal (flip), not scratch | scratch-at-entry — grid shows same-second `Entry name=Close` pair |
| S2-D19 | render | append-only fragments + one-way idempotent render; human cells are `annotation` rows with `render_hash` | live-edit day file — two writers, silent overwrite of live predictions (N1) |
| **S2-D20** | `AWAITING` | `status='pending'` + `awaiting_on` + `await_due_utc` (N6) | fold into `pending` — deletes "who owes it" and "by when" |
| **S2-D21** | day order | `block.seq` (event order), prefix sum = strict `<` | order by `min(entry_time)` — 4 coincident ranges, 3 pre-window entries |
| **S2-D22** | tokenizer | normalize `**`/`_`/`(qualifier)` before enum match (N4) | anchor on raw cells — census is 85/87 and two people report different truths |
| **S2-D23** | reading surface | day net + block table + headline in the first 25 rendered lines (N8) | read the footer — today that is line 223 |

---

## 9. Rejected because (explicit)

| Dropped | Because |
|---|---|
| Block-per-file naming (5 files) | the day is the trader's unit; 5→2 (M1) |
| Stored `Ticks` | 1/13 disagree with own prices (M2) |
| `Status` single slot | 3 RESOLVED blocks lost write time (M4) |
| Session summary as stored block | derived; but the 07:00 net lives only there → ledger first |
| 30 A/B/C scenario rows | 0/10 outcomes name a branch (M8) |
| exit_quality per-trade | computable 1/87 |
| bare R-ID `text[]` | drops 69% of 83 refs (M5) |
| typed `as_of_utc` alone | 11/13 already typed, 0 checkable against the bars read (M4/M11, N5) |
| `AWAITING` as a `pending` alias | the value carries an addressee and a clock; folding deletes both (M4, N6) |
| `trade_group` add-on | Qty=1 on 115/115 — co-exit, not add-on (M13b) |
| chronological section order | buries money under 50.3% predictions (M7) |
| order the day by timestamp | 4 coincident ranges + 3 pre-window entries + 2 fictional windows (M17) |
| a day file read from its footer | the only day total sits at line 223 (M19) |
| backfill a fact's source | invents a query never run — hindsight |
| 4-doc split + "follow 11_24" | source of the split habit; 0 such files exist |
| Retire `template_NQ_EU_session` un-mined | loses the only `notes`/MFE-in-row column |
| `Entry` as scratch exit | grid shows same-second `Entry name=Close` pair — it is a flip (M13b) |
| Live-edit day file | two writers on a mutable doc during an open position overwrites live predictions (N1) |
| Quoting the grid census as the report census | 115 grid rows ≠ 87 report rows: Stop1 29 vs 21, Close 62 vs 46 (M13a/M13b) |

---

## 10. New improvements (N4–N8; N1–N3 are v2's and stand)

**N4 — The enum tokenizer is the diff between two people's exit census; normalize emphasis first.** A bare `^Stop1` anchor classifies **85 of 87** report exit cells. The 2 misses are `**Stop1**` at `11-24_EU` rows 3 and 7. That is the entire raccoon-M6 (Stop1 19) vs tinsel-C1 (Stop1 21) disagreement — not a data conflict, a regex bug, and it would have been frozen into the enum spec. Rule: strip `**`/`_`/trailing `(qualifier)` *and* keep the qualifier as `exit_note` before matching. Measured truth after normalization: 87=87, 23 stop-prefixed exits, 3 wins. *Gate:* step 1, 0 unmatched. *Order:* before the section/schema freeze — a census taken too early becomes the schema.

**N5 — The cutoff is a pair, because the honest field is the watermark.** 11/13 blocks already carry an explicit "as of 09:05"-style cutoff, so `as_of_utc` solves nothing by itself: a typed clock is self-attestation and two clocks in one block already disagree (rationale "MFI still high" vs the same block's `MFI 09:07 = 37.2 — NOT high`). The checkable fact is **what the read could see**: `bars_through_bucket`, written by the tool from `select max(bucket) from bars_1min` at read time (the DB answers: one instrument `NQ`, max bucket 2026-11-27 18:15, M11). *Gate:* step 14 — `bars_through_bucket > min(entry_time)` of its block → 0 rows; NULL means `cutoff_unknown`, never a guess.

**N6 — `AWAITING` is a message wearing a status enum's clothes.** Corpus statuses: PENDING 4 · RESOLVED 3 · RECORDED 3 · COMMITTED 2 · **AWAITING 1**, where that one value is literally `AWAITING YOUR 8:45 READ (no position committed)`. The derived enum is `pending|observing|committed|recorded|resolved` — `observing` never appears in the corpus, `awaiting` has no slot, and a naive mapper silently converts a question with a deadline into "not yet". Fix: `status='pending'` + `awaiting_on` (actor) + `await_due_utc`. This is also the cheapest behavioural datapoint in the corpus: it proves the author was waiting on a *human read*, not on the market. *Gate:* step 15, 0 rows.

**N7 — The corpus is 959 numbered lines, not 954; one file ends mid-italic.** `wc -l` counts newlines, and **all five** files have an unterminated last line (`awk 'END{print NR}'` = `wc -l` + 1, five for five; `11-24_0900` ends on `*`). So v2's "all 954 lines classify" under-scopes the gate by 5 lines and 50.3% is really 50.1% of 959. Fix: the classification gate and every line-keyed census use numbered lines; a `wc -l`-keyed classifier silently drops the last line of every file — which is where the footer day total lives (`:223`). *Gate:* step 7 over 959 with an empty unclassified list.

**N8 — `seq` orders the day, and the render has a 25-line reading surface.** Because block windows are fiction (2/5), trades cross window boundaries (3/3 hourly files open pre-window) and ranges coincide (4 pairs), the only correct order key is the block's declared `seq`; the prefix sum is then strict-`<` and reproduces the one declared `Day so far` to $0.00 (3,664.88). And the container only works if the reader's three questions are answered above the fold: today the answer sits at line 223 of 223. *Gates:* steps 6 and 16.

---

## 11. MEASURE-FIRST (numbers deliberately not invented here)

| Question | Why it is open | What would settle it |
|---|---|---|
| MAE/MFE coverage across all 87 report rows | grid has MFE/MAE on 115 rows; report-row↔grid-row mapping proven only for #6 | join on entry price+second; count unmatched |
| `ETD` semantics | `10.16` on #6 looks like a cost, not a price distance | one export's column definitions |
| `capture_ratio` viability | depends on the row above | same join |
| Per-bar OBV/MFI series for Signs Missed | P2 asked, no proposal answered; S7's "re-derivable" is an assumption | `select count(*) from obv_mfi…` |
| Whether `#NNN` refs resolve in the rulebook | 33 of 83 refs are `#NNN`; outside every proposal's file budget | rulebook grep |
| The 40-line yield cap | judgment midpoint between today's 48 and a bare trade table | two rendered weeks |
| Renderer feasibility for the day file | no generator exists in the repo | one prototype on the 11-25 corpus |
| Day-file readability at 959 lines | asserted, not proven | a timed read of the ≤25-line surface |
| Rollover boundary `DEC26→MAR27` | 3 dates have 300-bar days; not read | `session_metadata` / contract column |

---

## REVIEW
```
DONE: Iteration-3 consolidated plan for S2 NEW REPORT. 12 parts (§0-§11), 23 decisions, 20 measurements,
      16 gates, 5 new improvements (N4-N8), explicit rejected-because (19 rows), MEASURE-FIRST ledger.
WORK: Read v2/v1 + P2 + P3 + raccoon/tinsel/seaglass/hy4 v2; re-ran the census commands instead of
      trusting them. Corrected 4 v2 facts: M13 split into report 87 / grid 115 (Stop1 21 not 19/29);
      window end 07:46:29 not 07:39 (07:39 is a last entry); line count 959 not 954; status enum
      "5 values" is not the corpus's 5 (AWAITING has no home). Added N4-N8 + gates 14-16.
FILES: E:/1TradingApp/TradingTools v2/pre_approved_plans/final_reports/S2/S2_CONSOLIDATED_v3.md
VERIFIED: 954 newlines / 87 trades / 13 preds (M1) · block sums -563.20/5513.40/1231.96/1671.00/2432.92
      · 23/23 price->net closure $0.00 (M15) · report 87=46/21/16/2/2 unmatched 2=`**Stop1**` (M13a)
      · grid 115: 62/29/22/2, Entry 113/2, Qty 1x115 (M13b) · status 13 lines 4/3/3/2/1 (M4)
      · Day so far 3664.88 / day total 5335.88 / "on the day" 2432.92 (M16) · awk NR = wc+1 in 5/5 (M18)
      · recurrence 5f/6l, 3f/6l, 4f/14l (M14) · templates 60/166/367 · blanks 42 lines / 61 occ (M20).
UNCERTAIN: OBV/MFI per-bar coverage unmeasured (S7 re-derivability assumed); report-row<->grid-row
      mapping proven only for #6, so capture_ratio coverage is unknown; the 40-line cap is a judgment.
NEXT: hand gate 1 (tokenizer) + gate 7 (959-line classification) to S1/S5; hand gate 14 (watermark) to
      the DB owner; measure MFE mapping + OBV/MFI before the template is generated.
```
