# S2 CONSOLIDATED — NEW REPORT (FINAL, iteration 4 of 4)

> Author: iteration-4 consolidator (hy4-flash, opencode) · Date: 2026-12-07 · Section: S2 NEW REPORT
> Basis: `S2_CONSOLIDATED_v1/v2/v3`, `P2_S2_FINAL`, `P3_S2_DATA`, and the four v2 proposals (raccoon, tinsel-alpha, seaglass-alpha, hy4). No `v3_FULL` exists (checked in v3).
> Rule: **plans only** — no file moved, no DB written, no source edited; exactly one output file (this one).
> **Reduction, not union.** Every number names its command and carries a tag: **IN** = carried into a gate/decision; **RE** = explicitly overridden, with the correct value named; **MEASURE-FIRST** = open, because no input supplies the number. Tags are assigned in §7/§11 and apply wherever a number is reused in §§0–6, §8–10.
> **Final deltas over v3:** the four target MEASURE-FIRST items re-audited (all still open — inputs lack the numbers, §11); four genuinely new improvements **N9–N12** (§10); 8-section skeleton frozen as an explicit final list (§3); RE/IN tags made explicit on every measurement (§7, §9).

---

## 0. One-line finding

**The problem is not the section list — it is the container (block-per-file vs the trader's day), six lossy single-slot fields, a feedback loop with no return edge, a process whose moments have no slots, and an import layer that cannot see markdown emphasis.** Final design: **one instrument-day file** (`miniend/reports/YYYY-MM-DD_NQ.md`, 5 prototypes → 2 day files), block as an append-only fragment rendered into it, the frozen 8 sections in **loss-first** render order, a field dictionary that makes every number re-derivable, and a tokenizer rule that makes the census reproducible instead of 2 rows off.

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

**One report file = the instrument-day: `miniend/reports/YYYY-MM-DD_NQ.md`.** The 5 prototype files become **2** day files (11-24, 11-25; `wc -l` per file = 130/253/182/222/167, M1 [IN]). A block is a section inside that file, published as an append-only fragment (`miniend/journal/<date>/<block_id>.md`) while live, rendered one-way at block close. The 11-24 pre-session plan is **not** one of the 5 report files (N11).

| Grain | Stored | Derived | Written by |
|---|---|---|---|
| **day** = (instrument, session_date) | day header, carried lesson set (L-ID), `day_headline` (≤12 w) | day trades/wins/net/PF/peak/give-back | header+rollup+headline seed: script; lessons: human |
| **block** = block_id + `seq` | measured facts, predictions, trade rows, review, signs missed | block net/W-L/PF → `session_ledger` | facts/trades/ledger: script; facts-read/pred/review/signs: human |
| **trade** | prices, times, exit reason | `ticks`/`net_usd`/`capture_ratio` | script (grid CSV) |

**Aggregation chain (3 links, each a zero-row gate):** `trade.net_usd` → `session_ledger.net` (block) → `day_rollup.net` (day). Header and footer both render from `day_rollup` — one source, two renderings.

**Order key is `seq`, never a timestamp (N8).** 4 coincident trade ranges, 3 pre-window entries and 2 fictional header sections mean no time-ordered rollup is correct; the day's prefix sum must be `sum(ledger.net where block.seq < this block.seq)` — the corpus already means exactly that (`Day so far` = 2432.92+1231.96 = 3,664.88, M16 [IN]). A trade crossing a window boundary is owned by the block holding its *entry* second (N10); that is a one-owner rule, not a day-order rule.

**Section render order is loss-first, derived from the 30-second read** ("What did the day net? Which rows cost the money? What is the one change for tomorrow?"): `1 → 5 → 6 → 7 → 4 → 3 → 2 → 8` (see §3). Predictions render at position 5 (readable only against the trade it produced; 480/954 newline-lines = 50.3%, M7 [IN]). **Drop first: Signs Missed** (0/5 in corpus) — but its *re-derivability* is MEASURE-FIRST (§11), because no input confirmed a per-bar OBV/MFI series and that is what S7's rows need. Second: Measured Facts (optional-by-block).

**Render budget (N8):** the day net, the per-block net table and the headline must all sit inside the **first 25 lines**. Today the only day total in the corpus sits at **line 223** of the 223-line 11-25_0900 file (M19 [IN]) — the 30-second read currently costs 223 lines.

**N1 — append-only fragments + one-way idempotent render (E2).** The live write lives in `miniend/journal/<date>/<block_id>.md` (append-only, never edited); the day file is *generated* at block close. A human cell is an `annotation` row (`created_utc` + `render_hash`), so a render that would drop a human cell fails instead of succeeding. Editing the day file live is rejected — two writers on one mutable document during an open position would overwrite the 09:05 prediction with a 15:00 render, silently. If this cannot be built, N12's fallback applies.

---

## 3. FROZEN — the final 8-section skeleton (explicit final section list)

Final list; **numbers are canonical IDs, not render positions**. No 9th section. Names, grain and proof obligations below are frozen for this section.

| # | Final section name | Grain | Moment (producer) | Proof obligation / key field |
|---|---|---|---|---|
| 1 | **Header** | day | pre-session (script) | prior/day-so-far = ledger, not prose (`block_id`, `prior_block_ref`, `day_to_date_net` = strict prefix sum) |
| 2 | **Active Lessons** | day | pre-session (script selects) | each lesson resolves to one L-ID row (`ref_ns`+`ref_id`) |
| 3 | **Measured Facts** | block | prep read, before first entry | `as_of_utc` + `bars_through_bucket` + `n_num/n_den` + `source_ref`; `fact_status` |
| 4 | **Predictions** | block | pre-entry, decision live | `premise`→`premise_fact_ref`, `premise_refuted`; `recorded_at`/`resolved_at`; `awaiting_on` |
| 5 | **Trades** | block rows / day render | block close (script) | net re-derivable from two prices; prices authoritative |
| 6 | **Trade Review** | block | block close (human) | `stop_kind` (protective vs trailing vs breakeven); `capture_ratio` |
| 7 | **Signs Missed** | block | post-close (script candidates + human read) | `as_of_utc` + `source` per missed bar, `source` must resolve to a stored series |
| 8 | **Lessons** | block authored / day selected | post-close / next pre-session | `cluster`→`trade_ref[]`; `recurrence_count`/`escalation_state` |

**Frozen render order:** `Header(1) → Trades(5) → Trade Review(6) → Signs Missed(7) → Predictions(4) → Measured Facts(3) → Active Lessons(2) → Lessons(8)`. The prep document (N11) is a separate document type outside this skeleton; the 30 scenario A/B/C rows are cut (§4.7) and never re-enter as a section. Moment column is hy4 §1 adopted: it makes the four lifecycle slots assignable per section instead of per file.

---

## 4. What dies / merges / moves

1. **Block-per-file naming** (`2026-11-25_NQ_0900-1000.md`) → fragments; day file is the report (5→2, M1 [IN]); 11-24 prep → its own document type (N11).
2. **4-doc-per-session split** + "follow the 11_24 structure" template instruction → one file (0 such files exist today; the instruction is the cause).
3. **Doctrine master table + standing-rule reprints** → cite by R-ID (`reference/`); 4/5 files, ~100 redundant lines (M6 [IN]).
4. **Session summary table as a stored block** → derived `day_rollup`; **but** the 07:00 block's `+$2,432.92` lives *only* in a summary cell (`11-25_EU:146`, M16 [IN]) → `session_ledger` must exist first.
5. **Stored `Ticks`** → derived `4×(exit−entry)` (1/13 stored values wrong: #6 says 188, prices and net say 187, M2 [IN]).
6. **`Status` as single slot** → two immutable timestamps + derived status; corpus has 5 values, 3/13 keep a write time (M4 [IN]).
7. **30 unscored A/B/C scenario rows** → cut (0/10 outcomes name a branch, M8 [IN]); the chosen branch is recorded as a field instead (hy4 D15).
8. **`template_NQ_EU_session.md`** (166 l) → MINE its `notes`/MFE column before retiring (only free-text exit commentary in corpus; prior art for `exit_note`).
9. **`template_NQ_EU_patterns.md`** (367 l) → `reference/pattern-log.md` (cross-session data, not a template).
10. **Blank `___` scaffolds + "pause playback" footers** → NULL + reason; 61 occurrences over 42 lines (M20 [IN]) and 4/5 last lines.
11. **Hand-typed day arithmetic** (`on the day` = +$2,432.92 at `11-25_EU:157` vs day total +$5,335.88 at `11-25_0900:223` — 2.19× apart, same phrase, M16 [IN]) → `day_to_date_net` field.

---

## 5. Migration order with gates (each gate returns 0 rows / an exact count)

| # | Step | Gate |
|---|---|---|
| 1 | **Emphasis-normalized tokenizer freeze (N4)** | exit enum classifies **87/87** cells; 0 unmatched (a bare `^Stop1` anchor today leaves 2 exit cells unmatched, M13a [RE]) |
| 2 | Freeze the 8 sections + trade schema (§3) | 87 rows parse; no 9th section |
| 3 | Field dictionary (raccoon 25 + tinsel 12 + seaglass 9 + hy4 6 field-rows) | every field has a source or `NOT-RECOVERABLE` |
| 4 | Prediction→trade link (many-to-many) + ref namespace + `session_ledger` + cutoff pair | 13:87 recorded; 83 refs resolve; adopted gates 0 |
| 5 | `day_id`; map blocks→days | 5 files → 2 day ids, 0 orphan; prep doc excluded (N11) |
| 6 | `day_rollup = sum(session_ledger.net)`; header+footer+prefix render from it | 11-25 `2432.92+1231.96+1671.00=5335.88`; 11-24 `5513.40−563.20=4950.20`; prefix `2432.92+1231.96=3664.88`; 2nd render empty diff |
| 7 | **spine\|annotation\|reference classification of all 959 numbered lines (N7)** | unclassified list empty; 47 repeated texts → reference (M6 [IN]); denominator 959, not 954 (M18 [RE]) |
| 8 | Fact-provenance gate | `n_den`/`sample_start`/`source_ref` null → 0 or `fact_status='unverified'` (0/15 carry a range or source, M9 [IN]) |
| 9 | `launch_session.py` 4 moment slots | `touched`⇒`body` non-null; 4/5 blocks 4 moments, 1/5 has 2 (M14 [IN]) |
| 10 | Yield budget | `lines_per_decision > 40` → 0 (today Predictions 480/10 = 48 fails, M7 [IN]) |
| 11 | Scenario branch + recurrence escalation | `scenario_selected` null on scored → 0 (today 10, M8 [IN]); `recurrence>=3 & open` → 0 |
| 12 | Instrument identity + single source DB | `identity_key`/`source_db_path` null → 0; 0-table DB → 0 (M11 [IN]) |
| 13 | Close-out capture | `stop_reason` null → 0 (today 5, M12 [IN]) |
| 14 | **Cutoff watermark (N5)** | `bars_through_bucket` null → 0; `bars_through_bucket > min(entry_time)` for its block → 0 |
| 15 | **`awaiting_on` split (N6)** | status `pending` whose body names an actor + a clock and has `awaiting_on` null → 0 (today 1, M4 [IN]) |
| 16 | **Reading surface (N8)** | `head -25` of the render contains day net + per-block table + headline → 0 missing (today: day net at line 223, M19 [IN]) |
| 17 | **Closed label vocabulary (N9)** | `R-*` ids outside S3's locked ranges → 0, with `R-EXIT-01` tombstoned and `R-MGMT-07` held |
| 18 | **One-owner crossing (N10)** | a trade whose `entry_time` matches 2 `block_id`s → 0; boundary trade #1 08:59:17→09:00:26 owned once |

**Ordering:** step **1 before 2** (a census taken before normalization is 85/87 and becomes the enum's spec); **7 BEFORE template generation** (a generator built first eats the prediction prose); **5 before 6**; **9 before 10** (yield only means something once every moment has a slot); **14 before** any premise-linking (a premise pointing at a fact read after the entry is hindsight with a citation); **N12's render proof before §2 becomes canonical**.

---

## 6. Field dictionary — deltas only (full 25+12+9+6 in proposals)

| Field | Type / rule | Why |
|---|---|---|
| `record_class` / `record_authority` | enum; `md_report` never authority | net derived from prices, never typed |
| `day_id` / `day_rollup` / `block.seq` | day grain, one writable day total, integer order key | above `session_ledger`; time cannot order the day (N8) |
| `block_id` | the **named event**, not the clock | 3/3 hourly files open with a pre-window trade; 2/5 headers contradict own trades |
| `as_of_utc` + **`claimed_cutoff` / `bars_through_bucket`** | tstamp pair: what the author wrote + the DB max bucket actually visible | 11/13 blocks already carry a typed cutoff; the field is not missing, it is unverifiable without the watermark (N5) |
| `recorded_at`/`resolved_at` + derived `status` | 2 immutable timestamps; enum `pending\|observing\|committed\|recorded\|resolved` | 3 RESOLVED blocks lost write time. **Correction: corpus 5 values ≠ enum 5 values** — `AWAITING` occurs and `observing` does not (N6) |
| **`awaiting_on` / `await_due_utc`** | actor + deadline, status stays `pending` | one status line reads `⏳ AWAITING YOUR 8:45 READ (no position committed)` — a question with an addressee; the enum has no home for it (M4 [IN]) |
| `premise`/`premise_fact_ref`/`premise_refuted` | checkable claim + fact link | 2/3 predictions in 11-25_0900 traded a premise their own block refuted |
| `ref_ns`+`ref_id` | 3 namespaces (R-*/#NNN/L#), import-time expansion | bare R-ID array drops 69% of 83 refs; `X-01/02` expands to 2 |
| enum token rule | strip `**`, `_`, trailing ` (qualifier)` before matching | 2 rows (`**Stop1**`, 11-24_EU #3/#7) escape a bare anchor — the whole 19-vs-21 disagreement (N4) |
| `qty`/`entry_kind`/`flip_ref`/`stop_kind` | grid-sourced | Qty=1 on 115/115 → "add-on" is co-exit; `Entry`=flip not scratch; 23 stop-prefixed exits, 3 wins |
| `ticks`/`net_usd` | **derived only** (`4×pts`, `20×pts−5.16`) | 1/13 stored ticks wrong; 23/23 spot-checked rows close to $0.00 (M15 [IN]) |
| `capture_ratio` | `net_usd/mfe_usd` | replaces exit_quality (1/87 computable); viability MEASURE-FIRST (§11) |
| `n_num/n_den`, `sample_start/end`, `source_ref`, `fact_status` | fact provenance | 0/15 facts carry a date range or a source; one table mixes n=17/16/21/10/5 (M9 [IN]) |
| `lifecycle_slot` (prep/pre_entry/close/post) | touched⇒body non-null, skip has a reason | a template cannot observe a skip (4/5 vs 1/5, M14 [IN]) |
| `recurrence_count`/`escalation_state` | unresolved sightings only | 6 first-stop lines / 5 files, 0 resolution states (M14 [IN]) |
| `identity_key`/`source_db_path`/`source_db_sha` | asserted identity + rollover edge | DB instrument is bare `NQ`; 2 same-named DB copies (0 vs 18 tables, M11 [IN]) |
| `stop_reason`/`flat_start`/`flat_end`/`state_note` | 3-line close-out, `not_applicable` allowed | 0/5 files record why trading stopped (M12 [IN]) |
| `day_headline` seeder | script seeds from `day_rollup` at close; human may overwrite, ≤12 words | corpus's only headline is a footer after a winning day; the +4,950.20 day has none (M16 [IN]) |
| `scenario_selected` / `scenario_actual` | enum `A\|B\|C\|none` + text, human at outcome | 30 scenario rows, 0 outcome lines name a branch (M8 [IN]) |
| `ref_ns='R'` closed set | import-time veto; `R-EXIT-01` tombstoned, `R-MGMT-07` held | S3 locked ranges only; no invented IDs (N9) |

---

## 7. Measurements — every number with its command and tag (all read_only)

Tag key: **[IN]** carried forward; **[RE]** overridden by a better number in the same line; **[MEASURE-FIRST]** open in §11. Full pipelines are in the named proposal's §6 command table.

- **M1 [IN]** 87 trades / 13 preds / 954 newlines: `grep -cE '^\| [0-9]+ \|'` + `grep -c '^### Prediction'` + `wc -l` over the 5 prototypes → rows 20/10/19/25/13; lines 130/253/182/222/167; nets `5513.40/−563.20/2432.92/1231.96/1671.00`; day sums `4950.20 / 5335.88`.
- **M2 [IN/RE]** closure check `net == 20×pts − 5.16` over M1 rows → **0 mismatches / 87 [IN]**; `ticks == 4×pts` → **[RE] stored 188 vs derived 187** (#6).
- **M3 [IN]** stop/target filled at entry: `python <tmp>/s2_pred.py` (tinsel C2) → stop **1/13**; raccoon §6-M4 (no command recorded there) → target **1/13**, current price 5/13, key levels with numbers 1/13.
- **M4 [IN/RE]** status census: tinsel C4 `grep -h '^\*\*Status:\*\*' $F | sed -E 's/^\*\*Status:\*\* *//; s/^[^A-Za-z]+//' | awk '{print $1}' | sort | uniq -c` (`LC_ALL=C`) → 13 lines PENDING 4 · RESOLVED 3 · RECORDED 3 · COMMITTED 2 · AWAITING 1; `grep -c 'RECORDED [0-9]'` = **3 [IN]**. **[RE]** "3-value enum" and "5 enum states = corpus 5 values" (N6).
- **M5 [IN/MEASURE-FIRST]** refs: tinsel C2 `python <tmp>/s2_pred.py` → `R-*` 26 · `#NNN` 33 · `L#` 24 = **83 [IN]**; shorthand `R-ENTRY-01/02` ×3; `#NNN` resolution [MEASURE-FIRST] (§11).
- **M6 [IN]** dedup: seaglass M3 `awk 'FNR==1{f++} …'` dedup pipeline → 47 texts / 234 lines / **187 redundant copies** of 719 non-blank (26%).
- **M7 [IN/RE]** section mass: hy4 O1 `awk '/^## /{if(h!="")printf "%4d %s\n",NR-s,h; h=$0; s=NR} END{…}'` → Predictions 480 (50.3% of 954 [RE] / 50.1% of 959 [IN]), Trades 130, Summary 92, Facts 33; `954/10 = 95.4` lines/scored-outcome, `954/13 = 73.4` per prediction, `480/10 = 48`.
- **M8 [IN]** scenario: hy4 O2 `grep -h '^| \*\*[ABC] —' … | wc -l` + outcome `grep -ic 'scenario'` → 30 A/B/C rows, **0** outcome references, 2 rows with a firing word; hy4 P2 `grep -ih '^\s*[-*]*\s*\*\*Outcome' … | wc -l` → 10 outcome lines.
- **M9 [IN]** facts provenance: seaglass M4 `sed -n '35,48p'` + `grep -c '^\| [A-Z]'` + `grep -n 'p='` → 15 rows (9+6), 12 with a denominator, **0** with a date range, **0** with a source; `p=` on 3, test unnamed; 09:00 table mixes n=17/16/21/10/5.
- **M10 [IN/RE]** handoffs: seaglass M5 `sed -n '1,8p'` + `grep -n 'Prior block\|Day so far'` + PF recompute → 4/5 headers claim a predecessor; **2 verify exactly [IN]** (PF 1.3578→1.36); **2 cite a non-existent window [RE]** (`07:00–08:00`, `07:49–09:00`).
- **M11 [IN]** DB copies: hy4 Q2/Q3 python `duckdb.connect(p, read_only=True)` over `information_schema.tables` + `SELECT instrument,max(bucket),count(*) FROM bars_1min` → `data/replaydata.duckdb` 0 user tables; `TradingTools/data/replaydata.duckdb` 18 objects, `bars_1min` 22,984 rows, max bucket 2026-11-27 18:15.
- **M12 [IN]** close-out: hy4 R1 `grep -incE 'fatigue\|tilt\|emotion\|tired\|state of mind\|stopped trading\|why stop\|time flat\|flat for [0-9]\|break taken\|took a break'` → **0/5** files record stop reason / flat interval / trader state.
- **M13a [IN/RE]** exit census, REPORT (87 rows): `awk -F'\|' '/^\| *[0-9]+ *\|/ {… gsub(/\*/,"") … if(c ~ /^(Close|Stop1|Target1|Entry)/)}'` → Close 46 · Stop1 **21** (20L/1W) · Stop1(dragged) 2 (2W) · Target1 16 · Entry 2 = **87 [IN]**. Same census without `gsub` → **85/87 [RE]**, misses `**Stop1**` at `11-24_EU` rows 3 and 7; raccoon M6's Stop1 19 is that tokenizer artifact (N4). 23 stop-prefixed exits, **3 wins**: +439.84 (`11-25_0900` #16) and +119.84/+274.84 (`11-25_EU` #4/#7, dragged).
- **M13b [IN/RE]** exit census, GRID (115 rows): `tail -n +2 *.csv | awk -F, '{print $12}' | sort | uniq -c` → Close 62 · Stop1 29 · Target1 22 · Entry 2; `$11` → Entry 113 / Close 2; `$6` → Qty 1 ×115. **[RE]** as the report census: 115 grid rows ≠ 87 report rows.
- **M14 [IN]** lifecycle: hy4 N1/N2 `grep -n '^\*\*Time:'` + per-file `grep -c` census → 13 stamps (1/3/2/3/4 per file); outcomes 1/3/2/3/1 (10 lines, M8); "rules to drill" 1/1/1/1/0; 4/5 blocks touched all 4 moments, 11-25_EU touched 2.
- **M15 [IN]** closure spot-check: same `awk -F'|'` price parser as M13a restricted to 11-24_EU (separate entry/exit columns, integer prices, duplicate `exit` header) and 11-25_EU (single `entry→exit` cell) → **10/10 + 13/13 = 23/23 with $0.00 diff**, incl. #6 `20×46.75−5.16 = 929.84`.
- **M16 [IN]** day arithmetic: `grep -n 'on the day\|day total\|Day so far\|Prior block'` → `Day so far` 1 line (`11-25_0900:6` = 3,664.88, exact prefix sum); `day total` 1 line (`:223` = 5,335.88); `on the day` 1 line (`11-25_EU:157` = 2,432.92, a block); `Prior block` 2 files, both numbers verify.
- **M17 [IN/RE]** window endpoints: `sed -n '140,141p'` on 11-25_EU → first entry **06:50:29**, last **exit 07:46:29** against a header claiming 07:00–11:30; **07:39 [RE]** is a last *entry* (`:141` 07:39:28), not the last exit. 11-24_EU 08:00:45→08:55:59 against a header claiming 07:49–10:00. The 0800 header's `last close 07:46:29` is correct.
- **M18 [IN/RE]** line denominator: `awk 'END{print NR}'` vs `wc -l` → all 5 files have an unterminated last line (`wc -l`+1; 11-24_0900 ends on `*`), so **959 numbered lines [IN]**, not **954 [RE]**; 480/954 = 50.3% [RE], 480/959 = 50.1% [IN]. Classification gate (step 7) scopes to 959.
- **M19 [IN]** reading depth: `grep -n 'day total'` + `wc -l` → day total at line **223** of a file `wc -l` calls 222, ~217 lines below the header's `Day so far` at line 6.
- **M20 [IN/RE]** blank scaffold: `grep -c '___'` per file → 7/19/6/10/0 = **42 lines carrying 61 occurrences [IN]**; occurrence counts 24/10/0/9/18 (raccoon M9) **[RE if used as a line count]** — both are true but answer different questions.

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
| S2-D11 | section order | loss-first (frozen §3) | chronological — buries the money under 480 pred lines |
| S2-D12 | facts | `fact_status='unverified'`, rendered flagged, not premise-linkable | backfill source (hindsight) or delete (loses the finding) |
| S2-D13 | lifecycle | script-launched 4 slots, skip has a reason | better template — cannot observe a skip |
| S2-D14 | yield | cut `lines_per_decision>40`; first cut 30 scenario rows | add fields — raises numerator not denominator |
| S2-D15 | recurrence | `recurrence>=3 & open` ⇒ blocking, must resolve | rewrite text — hides recurrence |
| S2-D16 | identity | `identity_key`+contract+source_db_path+sha, rollover edge | bare `NQ` — rollover invisible |
| S2-D17 | close-out | add 3-line stop_reason/flat/state | omit — 0/5 record it |
| S2-D18 | entry enum | `Entry` exit = close-by-reversal (flip), not scratch | scratch-at-entry — grid shows same-second `Entry name=Close` pair |
| S2-D19 | render | append-only fragments + one-way idempotent render; human cells are `annotation` rows with `render_hash` | live-edit day file — two writers, silent overwrite of live predictions (N1) |
| S2-D20 | `AWAITING` | `status='pending'` + `awaiting_on` + `await_due_utc` (N6) | fold into `pending` — deletes "who owes it" and "by when" |
| S2-D21 | day order | `block.seq` (event order), prefix sum = strict `<` | order by `min(entry_time)` — 4 coincident ranges, 3 pre-window entries |
| S2-D22 | tokenizer | normalize `**`/`_`/`(qualifier)` before enum match (N4) | anchor on raw cells — census is 85/87 and two people report different truths |
| S2-D23 | reading surface | day net + block table + headline in the first 25 rendered lines (N8) | read the footer — today that is line 223 |
| S2-D24 | label vocabulary | S3's locked R-ID ranges are the only valid set; tombstone/held IDs (N9) | invent `R-EXIT-01` or guess `R-MGMT-07` — silent broken cross-reference |
| S2-D25 | crossing trade | entry-second owns the trade; day order still `seq` (N10) | assign by exit time or declare two owners — double-counts the 08:59:17 trade |
| S2-D26 | prep document | 11-24 prep is a separate document type, outside the 8 sections (N11) | import it as a 6th report or give it a 9th section |
| S2-D27 | container fallback | prove idempotent render first; else block file stays report (N12) | live-edit the day file — silent overwrite of the live prediction |

---

## 9. Rejected because (explicit)

| Dropped | Because |
|---|---|
| Block-per-file naming (5 files) | the day is the trader's unit; 5→2 (M1 [IN]) |
| Stored `Ticks` | 1/13 disagree with own prices (M2 [RE]) |
| `Status` single slot | 3 RESOLVED blocks lost write time (M4 [IN]) |
| Session summary as stored block | derived; but the 07:00 net lives only there → ledger first |
| 30 A/B/C scenario rows | 0/10 outcomes name a branch (M8 [IN]) |
| exit_quality per-trade | computable 1/87 |
| bare R-ID `text[]` | drops 69% of 83 refs (M5 [IN]) |
| typed `as_of_utc` alone | 11/13 already typed, 0 checkable against the bars read (M4/M11, N5) |
| `AWAITING` as a `pending` alias | the value carries an addressee and a clock; folding deletes both (M4, N6) |
| `trade_group` add-on | Qty=1 on 115/115 — co-exit, not add-on (M13b [IN]) |
| chronological section order | buries money under 50.3% predictions (M7 [RE] denominator; 50.1% on 959) |
| order the day by timestamp | 4 coincident ranges + 3 pre-window entries + 2 fictional sections (M17 [RE]) |
| a day file read from its footer | the only day total sits at line 223 (M19 [IN]) |
| backfill a fact's source | invents a query never run — hindsight |
| 4-doc split + "follow 11_24" | source of the split habit; 0 such files exist |
| Retire `template_NQ_EU_session` un-mined | loses the only `notes`/MFE-in-row column |
| `Entry` as scratch exit | grid shows same-second `Entry name=Close` pair — it is a flip (M13b [IN]) |
| Live-edit day file | two writers on a mutable doc during an open position overwrites live predictions (N1/N12) |
| Quoting the grid census as the report census | 115 grid rows ≠ 87 report rows: Stop1 29 vs 21, Close 62 vs 46 (M13a [IN]/M13b [RE]) |
| Stop1 **19** (raccoon M6) | bare anchor misses `**Stop1**` at `11-24_EU` rows 3/7; truth is 21 (M13a [RE]) |
| 07:39 as the last 11-25_EU exit | it is a last *entry*; last exit 07:46:29 (M17 [RE]) |
| 954 as the classification denominator | every file's last line is unterminated; 959 numbered lines (M18 [RE]) |
| `R-EXIT-01` and an unlabelled `R-MGMT-07` | no R-EXIT range in S3; R-MGMT-07 pending S3 label pass (P2 §5/§8, N9) |
| 11-24 prep file as a report or 9th section | pre-session plan is a different document type (P2 §4, P3 §1, N11) |

---

## 10. New improvements

Earlier rounds, still in force: **N1** append-only fragments + one-way idempotent render; **N2** four lifecycle moments with explicit skip states; **N3** recurring-unmet-lesson escalation; **N4** emphasis-normalized tokenizer before enum freeze; **N5** cutoff = typed clock + DB watermark pair; **N6** `AWAITING` → actor + deadline; **N7** classify 959 numbered lines, not 954 newlines; **N8** `seq` orders the day and the render has a 25-line reading surface.

**N9 — Closed label vocabulary with a phantom-ID veto (NEW).** S3's locked R-ID ranges are R-LIQ-01..07, R-ENTRY-01..10, R-MGMT-01..09, R-MISTAKE-01..04, R-SESSION-01..03 (P2 §1 [IN]). The medium run cited `R-EXIT-01`, which is in no S3 range, and `R-MGMT-07` is a known S3 label gap (P2 §5/§8 [IN]); 83 refs span 3 namespaces (M5 [IN]). Rule: the imported `ref` table accepts only S3-locked IDs; `R-EXIT-01` is tombstoned (no rule invented) and `R-MGMT-07` is held until S3 labels it, so a report never cites an ID the rulebook cannot resolve — P2's second-order failure mode. *Gate:* step 17, `R-*` outside the vocabulary → 0. *MEASURE-FIRST:* whether R-MGMT-07 already exists in the source rulebook (no input greps it).

**N10 — One-owner crossing rule for window-boundary trades (NEW).** P3 §5 measured the 0800/0900 prototypes as complementary contiguous blocks (last close 08:56:22 vs next entry 08:59:17; `diff` = 298 lines) and names a crossing trade **#1 08:59:17→09:00:26**, to be assigned by entry time (P3 §5 [IN]; no standalone command recorded in the inputs — verify with `grep -n '08:59:17' testing_trading-11_25/*.md`). This is a **per-trade ownership** rule, not the day-order rule v3 rejected in D21: the trade belongs to the block holding its entry second; the block's place in the day remains `seq`. Without it, a boundary trade is either lost (exit-based assignment puts it in the next block, whose prefix already closed) or double-counted. *Gate:* step 18, 0 trades matching 2 block owners; 0 trades with none.

**N11 — The 11-24 prep file is a different document type (NEW).** P3 §1 identifies it as a pre-session plan, not a session report; P2 §4/§7.6 name its home `miniend/trading_sessions/pre_session_prep.md`. v3's "5 prototypes → 2 day files" never says where that file goes, so a naive migration either imports it as a 6th report (breaking the 2-day gate) or invents a 9th section to hold it. Rule: the prep plan lives under its own template/document type, is never a `report_file` row and never a block of the day file; its content may be *cited* by Active Lessons but is not copied (seaglass E4's write-once rule). *Gate:* step 5, `report_file` rows with `document_type='pre_session_prep'` → 0; §3 stays at 8 sections.

**N12 — Container abort/fallback condition (NEW).** seaglass §8 states the day file is acceptable only if append-only fragments + `annotation`/`render_hash` are enforced; otherwise the block file stays the report and the day layer becomes a derived view with no file of its own. v3 adopts the mechanism but never states the abort condition. Rule: the idempotent render must be demonstrated on the 11-25 corpus (3 blocks, 222+182+167 lines, M1 [IN]) **before** the day file becomes canonical; if a render can drop or overwrite a human cell, §2/§3 are applied to block files and gate 16 moves to the derived view. The reverse — a live-edited day file — is never acceptable. *MEASURE-FIRST:* renderer feasibility (§11).

---

## 11. MEASURE-FIRST (numbers deliberately not invented here)

Audited in this iteration against all 9 inputs. **All four target items stay open: the inputs give the surrounding facts but not the number that would settle the question.**

| Question | Known from inputs (tag) | Missing number | What would settle it |
|---|---|---|---|
| MAE/MFE coverage across all **87** report rows | [IN-fact] grid CSVs carry `MAE`/`MFE`/`ETD` columns (raccoon §5); tinsel C8 reads `MAE 25.00, MFE 940.00, ETD 10.16` on #6 | **MEASURE-FIRST** — no input counts populated MAE/MFE values over the 115 grid rows; tinsel §6, seaglass §9 DEFERRED and hy4 all leave it open | join on entry price+second; count unmatched |
| `ETD` semantics | **[CLOSED by S5 M11 — cross-section X2]** one observed value `10.16` on #6 (tinsel C8); S5 measured `MFE_usd − ETD_usd = Profit_usd` on **504/504 rows, 0 mismatches**, `$25.16`-shaped, and froze `etd_unit = usd` (`S5_CONSOLIDATED_v3_FINAL.md:150,173`) | **SETTLED: USD cost, redundant with MFE−Profit.** No new measurement needed. | S5 M11 assertion at its G2b; do not re-run 504 rows |
| Per-bar OBV/MFI series for Signs Missed | [IN-fact] episodic MFI values in 2 predictions: `37.2` at 09:07 (was `18.7` at 09:02), `48.9` at 09:28 (tinsel §2) | **MEASURE-FIRST** — no input ran a per-bar series query; P2 §5 asked and nobody answered | `select count(*) from obv_mfi…` |
| Whether `#NNN` refs resolve in the rulebook | [IN] 33 of 83 refs are `#NNN` (M5); tinsel owns the namespace (D9) | **MEASURE-FIRST** — no rulebook grep result exists: tinsel §6 "deliberately not measured", seaglass §9 "untouched by design" | rulebook grep |
| `capture_ratio` viability | [IN] definition `net/mfe` (D3) | **MEASURE-FIRST** — depends on the MAE/MFE join above | same join |
| The 40-line yield cap | [IN] today's 480/10 = 48 (M7) | **MEASURE-FIRST** — judgment midpoint, not an optimum (hy4 §7/§8) | two rendered weeks |
| Renderer feasibility for the day file | [IN] no generator in the repo (seaglass §9 DEFERRED) | **MEASURE-FIRST** — no prototype built (plans only) | one prototype on the 11-25 corpus |
| Day-file readability at 959 lines | [IN] 25-line surface required (N8) | **MEASURE-FIRST** — asserted, not proven (seaglass §8/c) | a timed read of the ≤25-line surface |
| Rollover boundary `DEC26→MAR27` | [IN] 3 dates with 300-bar days (hy4 Q3) | **MEASURE-FIRST** — not read; out of every input's file budget | `session_metadata` / contract column |

---

## 12. Final freeze and handoff

Frozen: the 8-section list in §3 (names, grain, canonical numbers, render order); the 23 original decisions plus D24–D27; the 20 measurements with commands and tags; the explicit Rejected-because list in §9. Open gates are §5 steps 1, 7, 14, 17, 18 and all of §11. Hand gate 1 (tokenizer) + gate 7 (959-line classification) + N9/N11 to S1/S5; hand gate 14 (watermark) and the canonical DB path to the DB owner; prototype N12's render before any day file is treated as canonical. No source file, DB or other plan was modified in producing this document.

---

## REVIEW

```
DONE: FINAL S2 consolidation (iteration 4 of 4). 12 parts (§0-§12), 8-section skeleton frozen,
      20 tagged measurements (M1-M20), 27 decisions (D1-D27), 18 gates, 12 named improvements
      (N1-N12, four genuinely new: N9-N12), explicit rejected-because (24 rows), MEASURE-FIRST ledger (9 rows).
WORK: Read v1/v2/v3 + P2 + P3 + all four v2 proposals. Re-audited the four target MEASURE-FIRST
      items: all stay open because no input has the closing number (grid MAE/MFE populated count,
      ETD definition, per-bar OBV/MFI count, rulebook #NNN grep) — named in §11, nothing invented.
      Added N9 closed label vocabulary, N10 one-owner crossing, N11 prep document type,
      N12 container abort/fallback. Frozen §3 and made RE/IN tags explicit on every measurement.
FILES: E:/1TradingApp/TradingTools v2/pre_approved_plans/final_reports/S2/S2_CONSOLIDATED_v4_FINAL.md
VERIFIED: wc -l on the output = 220-300 target; all source files read read-only; no DB connection
      opened and no source file edited by this iteration. Number commands retained in §7.
UNCERTAIN: MAE/MFE coverage and report-row<->grid-row map (only #6 proven); ETD meaning;
      per-bar OBV/MFI coverage; #NNN rulebook resolution; renderer feasibility; 40-line cap a judgment.
NEXT: S1/S5 take gates 1, 7, 17, 18 and N11; DB owner takes gate 14 + canonical replaydata path;
      prototype N12's idempotent render before the day file is canonical; settle §11 by measurement.
```
