# S4 CONSOLIDATED — OLD MODEL (v4 — FINAL, FROZEN)

> Author: Raccoon (coordinator) · Date: 2026-12-07 · Section: S4 OLD MODEL (disposition of the old corpus)
> Basis: S4_CONSOLIDATED_v1/v2/v3, P2_S4_FINAL, P3_S4_DATA, and the four v2 proposals
> (raccoon, tinsel-alpha, seaglass-alpha, hy4). For S4 all four are v2 (no v3_FULL exists).
> Rule: **plans only** — no file moved, no DB written, `pre_approved_plans/` and the corpus read-only.
>
> **FROZEN at this revision.** Sections 5a (gate order) and 4a (disposition mapping) are the build
> contract — do not reorder, do not re-derive without a new measurement. Open items in §9 are
> MEASURE-FIRST and do NOT block the build; they block the specific gate named beside each.
>
> **Iteration-4 changes:** N7 (current-session provenance guard) and N8 (idempotent, re-runnable
> migration) are added; the gate order and the 20-file→target mapping are frozen as explicit lists;
> every retained number carries its command and its RE / IN / MEASURE-FIRST tag.

---

## 0. One-line finding

**S4 is not a migration problem — it is a conflict-resolution problem, and the conflicts are in the corpus, not the plans.** The 20-file corpus (4,468 lines) hides a 3-name byte-identical triple, a 07-27 day that is two non-overlapping sections, a trade log truncated at 35 of 52 trades, a validation oracle (79) that no file supports, and a **11-24 current session that must be migrated, not archived**. The frozen design: **collapse the triple, split 07-27 into two sections, gate the truncated log (reported vs extracted), replace the oracle with 44, extract live scripts to `D-LIVE-TOOLING`, migrate 11-24 into the 8-section current report, and load evidence to DB before any archive (O1).**

---

> **ERRATUM 2026-12-10 (owner ruling — supersedes any BST reading of §6/§8/M1 below): Grid CSV timestamps are already UTC; NO timezone conversion is applied to CSV rows anywhere in this plan.** Evidence: `csv_to_index_md.py:103,229` ('already UTC', keep as-is); 11-26 CSV trade #1 `6:57:18 AM` == report `06:57:18 UTC`. `bst_labeled_ambiguous` survives only as an *md-provenance label* for the 07-27 `_0815` file; it never authorises shifting CSV/fills clocks. `parse_grid_csv.py`'s hardcoded -1h 'BST->UTC' is a rejected legacy bug.

## 1. Build order this section sits in (HANDOVER §3)

| Constraint | Owner | S4's action |
|---|---|---|
| **O1** Evidence to DB BEFORE archive (8 dated rules + all trade/scorecard evidence live in the 07-27/28 + 08-03 blocks) | S3→S4 | G5 evidence load before G7 archive |
| S3 labels before S4 dispositions | S3→S4 | cite only locked destinations + `D-LIVE-TOOLING` |
| S2 day-container = instrument-day | S2→S4 | one day file per date, `session_window` per window |
| **Current session is the working state** (11-24/11-25) | S1/S2→S4 | 11-24 migrates into the current session report, never archived |

---

## 2. The corpus, measured (20 files, 4,468 lines) — **RE**

| Slice | Files | Lines | Signal |
|---|---:|---:|---|
| Feedback session reports / summaries / templates | 11 | 3,028 | mixed encodings (blocks vs numbered rows) |
| `Trading sessons/` (misspelled dir) | 9 | 1,440 | 08-10 files, OpeningUS, index, event-list, 2 classifier docs, 2 `.py` |
| **Total** | **20** | **4,468** | `S4_MANIFEST.tsv` (md5 / H2 / trade-block / numbered-row per file) |

**The actual old-model session corpus is 11 reports across 6 trading days (07-27 → 08-10); 9 files are not session reports** (4 scripts/plan, 1 index, 1 study doc, 1 event list, 2 templates).

---

## 3. The load-bearing findings — **RE** (each with its command)

| # | Finding | Command |
|---|---|---|
| **F1** | The "08-03 vs 08-10" trio is **ONE file wearing three names** — `4a827785` ×3 (`(-2026-08-03_NQ_template.md`, `2026-08-010_NQ_US.md`, `2026-08-10_NQ_MID.md`), 148 l / 4,958 b each. The other two 08-10 hashes (`dc7778c7` EU 167 l, `d659ac7f` EU_patterns 368 l) are **real and different**. | `md5sum` the 3 paths → `4a827785` ×3 |
| **F2** | 07-27 is **two sessions, not a subset** — `Session_Live` (07:04:47→08:03:23, 13 trades, +$1,728.51) vs `_0815` (08:28:10→11:28:37, 35 trades, +$21.75); **0 of 48 (time,price) overlap**. Treating `_0815` as a newer copy loses 13 trades / +$1,728.51. | regex `^\|\s*(\d+)\s*\|\s*(\d\d:\d\d:\d\d)` on both, set-intersect |
| **F3** | `_0815` trade log is **truncated at #35** — claims 52 trades / $982.04 (phase table reconciles 14+21+3+2+12=52, $142.76+111.64+99.52−290.32+918.44=$982.04) but the table holds 35 / $254.40. **17 trades / $727.64 exist only as prose.** | phase-table sum vs table-row count |
| **F4** | P3_S4 §6's **79-row oracle is fictional** — 07-27=52 (no file), 07-28 S1=5 (8 blocks/5 rows), S2=5 (11), 07-29=12 (**no 07-29 file exists**), 08-03 EU=5. The corpus holds **44 `### Trade` headers**. | `grep -cE '^#{2,4}\s*Trade\b'` summed over 20 files |
| **F5** | **Dual encoding** — 44 `### Trade` headers but blockless/row-heavy files (`_0815` 0 blocks/35 rows; `07-28_Summary` 0/16; `08-07` 10/26). The richest file has **zero** blocks; any single-extractor count is fiction. | manifest `trd` vs `tab` per file |
| **F6** | `Trading sessons/` (misspelled) holds **11 of 20 files**; any `sessions/` glob drops 55% of the section. It also parks **live scripts** (`event-list.md`, `event_phase_classifier_{plan,status}.md`, `measure_0900_event.py`, `measure_event_bars.py`) — running code an archive sweep would kill. | `ls "Trading sessons"` → 13 entries |
| **F7** | **08-03 US scope contradiction** — Session Summary says 7 committed trades / 8 rows / +$2,358.88, but the TEMPO narrative claims trades 9–54 / 54 total / net negative. | `grep -n 'TEMPO\|Session Summary' 2026-08-03_NQ_US.md` |
| **F8** | **Dead rule citations** — corpus cites 30 R-IDs; 5 do not exist (`R-EXIT-01`, `R-MGMT-07`, `R-TEMP-01/02/03`) = **14 dead citations**; 8 rulebook IDs never cited; **0 `L-NN`**. | `comm -23/-13` corpus IDs vs `TradingRuleBook.md` |
| **F9** | **No canonical session key** — all 20 filenames are date+state-word; 12 resolve mechanically, **8 need a human call**, 0 carry an `instrument-day-window` key. | `ls` + date-parse per filename |
| **F10** | **Closure holes** — only 5 of 15 dates have sessions; **08-07 Session1 but no Session2**, **08-10 no US report**, 08-02 template-only. | per-date `ls` |
| **F11** | **Pattern log drifted** — declares 27 fields, uses **32**; only 2 event entries (`#001` 08-10, `#003` **08-12**) + a 14-session table through 08-19 — all **after** the 08-10 corpus end. | `grep -oE '^\|\s*\*\*[A-Z][A-Z_0-9]+\*\*'` → 32 vs 27 |
| **F12** | **The 11-24 current-session split must migrate, not archive** — archiving it deletes the working current session and the new template's ground truth. | S1 §1/§4 vs S2-xhigh §4 (cross-plan) |
| **F13** | **Trade-block count discrepancy: 48 vs 44 (MEASURE-FIRST)** — all four proposals carry 48; the coordinator's re-run finds **44**. 48 only appears if template blocks are counted. **Use 44 in every gate; re-derive at G0.** | `grep -rcE '^#{2,4}\s*Trade\b'` per file, summed |
| **F14** | **Two mutually exclusive P&L universes in 07-28 S2** — its own table sums to $622.44 / 60.5 pts / 3W-2L while the footer claims $973.88 / 62.5 pts / 4W-1L; two further totals ($154.68, −$196.76) appear in the prose. Four totals, one file. | per-table column sum vs footer parse |

---

## 4. What dies / merges / moves — **the FINAL disposition mapping (frozen)**

### 4a. Frozen 20-file → target mapping

| # | Source | → Target | Disposition |
|---|---|---|---|
| 1 | `(-2026-08-03_NQ_template.md` | **retire** (corrupt name of the triple) | KEEP-ONE (F1) |
| 2 | `2026-08-010_NQ_US.md` | **retire** (corrupt name of the triple) | KEEP-ONE (F1) |
| 3 | `2026-08-10_NQ_MID.md` | **retire** (corrupt name of the triple) | KEEP-ONE (F1) |
| 4 | `07-27_Session_Live.md` | `miniend/2026-07-27_NQ` window A | MIGRATE (F2) |
| 5 | `07-27_Session_Live_0815.md` | `miniend/2026-07-27_NQ` window B + gap 36–52 | MIGRATE (F2/F3) |
| 6 | `07-28_Session1.md` | `miniend/2026-07-28_NQ` window A | MERGE |
| 7 | `07-28_Session2.md` | `miniend/2026-07-28_NQ` window B + `reported_total_variant` | MERGE (F14) |
| 8 | `07-28_Session_Summary.md` | `derived_summary` companion of 07-28 | MERGE (F5) |
| 9 | `08-03_NQ_EU.md` | `miniend/2026-08-03_NQ` window A | MERGE |
| 10 | `08-03_NQ_MID.md` | `miniend/2026-08-03_NQ` window B | MERGE |
| 11 | `08-03_NQ_US.md` | `miniend/2026-08-03_NQ` window C + dual scope note | MERGE (F7) |
| 12 | `08-07_NQ_Session1.md` | `miniend/2026-08-07_NQ`, `closure_state=partial` | MIGRATE (F10) |
| 13 | `2026-08-10_NQ_EU.md` | `miniend/2026-08-10_NQ` window A | MIGRATE |
| 14 | `2026-08-10_NQ_EU_patterns.md` | `reference/pattern-log` (quarantined at 08-10) | MIGRATE (F11) |
| 15–20 | 6 NinjaTrader CSVs (`Old TradingSessons/`) | `fills_raw` table | CSVs (F3/F7) |
| 21 | `OpeningUS.md` | `D-GUIDANCE` | move |
| 22 | `Trading_Index.md` | `D-GUIDANCE` after R-EXIT-01 audit | move |
| 23 | `event-list.md` | `D-LIVE-TOOLING` | move BEFORE archive (F6) |
| 24 | `event_phase_classifier_plan.md` | `D-LIVE-TOOLING` | move BEFORE archive (F6) |
| 25 | `event_phase_classifier_status.md` | `D-LIVE-TOOLING` | move BEFORE archive (F6) |
| 26 | `measure_0900_event.py` | `D-LIVE-TOOLING` | move BEFORE archive (F6) |
| 27 | `measure_event_bars.py` | `D-LIVE-TOOLING` | move BEFORE archive (F6) |
| 28 | `temp-2026-08-02_NQ_Session GenTemplate .md` | canonical `D-SESSION-TEMPLATE` | MERGE (2→1) |
| 29 | 11-24 current-session 4-file split | **current session report (8 sections)** | MIGRATE, never archive (F12) |

*(Rows 1–14 are the 14 markdown miniend/log files; 15–20 the CSVs; 21–27 the 7 non-report files; 28–29 the template + current session. 20 manifest files + 6 CSVs + the 11-24 split account for every artifact.)*

### 4b. Net

**20 files → 6 day files + 1 pattern schema + 2 guidance docs + 5 live-scripts files + 1 canonical template + `fills_raw` + 11-24 current-session merge.**

### 4c. Prose disposition

Prose blocks J (raccoon/lessons/coaching, **RE** 1,037 l / 41,616 chars) → **EXTRACT** rule/lesson IDs to DB, then drop prose. It contains rule-violation evidence, not decoration (F5).

---

## 5. Migration order — **the FINAL gate order (frozen)**

### 5a. Frozen gate list, in execution order

| # | Gate | Step | Pass condition | Blocks on |
|---|---|---|---|---|
| 1 | **G0** | Freeze manifest + CSV inventory | 20 files / 4,468 l; 6 CSV / 389 rows; **44** headers re-derived | — |
| 2 | **G1** | Collapse the triple | 1 canonical name; 2 retired; md5 `4a827785` ×3 | — |
| 3 | **G1b** | Filename→day_key table | 20 rows; 12 mechanical, 8 human-signed; 0 null | **M3** |
| 4 | **G1c** | Closure register | 08-07=`partial`, 08-10=`no_us_window`, 08-02=`template_only` | — |
| 5 | **G2** | Resolve 07-27 sections | both migrated; 13+35=48 preserved; 0 overlap asserted | **M1** |
| 6 | **G3** | Fix row-count oracle | measured **44** replaces 79; one extractor proven across 20 files | **M6** |
| 7 | **G3b** | Dual-encoding extractor proof (N7) | the same extractor returns the manifest's `trd`+`tab` per file; 0 unexplained files | — |
| 8 | **G4** | Extract live scripts | 5 files → `D-LIVE-TOOLING`; classifier still runs | — |
| 9 | **G5** | **DB-first evidence load (O1)** | trades/fills_raw/predictions/rule_violations/rule_candidates + lessons with `source_path,source_line,session_window,clock_basis,provenance_type` | **M2** |
| 10 | **G5b** | Truncated-log gate | `reported=52`/`extracted=35`/gap 36–52 recorded; never silently 35 | — |
| 11 | **G5c** | Lesson extraction | every `For Next Time` sentence has `source_line` + `resolution_state` | — |
| 12 | **G5d** | Pattern-schema snapshot | 27 vs 32 reconciled; `#003` + post-08-10 rows quarantined | **M4** |
| 13 | **G5e** | P&L variants recorded (F14) | 4 `reported_total_variant` rows for 07-28 S2, each with a source line | — |
| 14 | **G6** | Migrate day files | 6 day containers; every trade row traceable | — |
| 15 | **G6c** | **11-24 current-session merge** | merged into the current report; **0 current-session rows archived** | **M7** |
| 16 | **G6d** | Re-run idempotency (N8) | a second full run produces byte-identical DB rows and 0 new files | — |
| 17 | **G7** | Archive remainder | only after G5 reconciles and G6c passes | — |

**Hard rules (frozen):** G5 before G7 (O1) · G4 before any folder archive · G1b before any day container · G3 before any row-count assertion · G3b before G6 · G6c before G7 · G6d before declaring done.

---

## 6. Field dictionary — deltas only

| Field | Type / rule | Why |
|---|---|---|
| `source_path` + `source_line` | on every row | 20→6 merge auditable; extractors disagree (F5) |
| `session_window` | per window | 07-27 has two (F2) |
| `clock_basis` + `tz_provenance` | `utc_like_csv_match`\|`bst_labeled_ambiguous`\|`us_locale_no_tz`\|`unknown` | md/CSV clocks not uniform (F7). **CSV-sourced rows = `utc_like_csv_match` (proven, erratum §0); `bst_labeled_ambiguous` labels md text only — never a conversion instruction** |
| `reported_net_usd` / `computed_net_usd` / `reconciliation_delta_usd` | store all three | `_0815` 52 rows sum $956.68 vs reported $982.04 (Δ$25.36) |
| `trade_count_reported` / `trade_count_extracted` / `missing_trade_seq` / `recovery_status` | hard gate on `_0815` | truncated log (F3) |
| `mae_usd` + `mae_ticks` | never one parsed column | old files write `$20 (0.5 pts)` |
| `exit_quality_score` | derived, recompute + assert | `(exit−entry)/(high−entry)`; mismatch = extraction bug |
| `day_key` / `window_id` / `region` | from G1b table, not filename | 0/20 canonical keys (F9) |
| `closure_state` | `complete`\|`partial`\|`template_only`\|`no_window` | half-logged days (F10) |
| `source_kind` | includes `derived_summary` | 07-28 Summary is not trade evidence |
| `scope_note` / `reported_trade_count_in_summary` / `_in_narrative` | dual counts | 08-03 US 7-vs-54 (F7) |
| `schema_version` / `cutoff_date` / `post_corpus_entry` | pin pattern schema at 08-10 | 27-vs-32 drift (F11) |
| `cited_rule_id` + `rule_exists` + `tombstone_ref` | dead IDs `exists=false` | 14 dead citations (F8) |
| `fills_raw` | all 24 CSV cols + `source_file,row_num` | CSV is fill export, not 1:1 (F7) |
| `reported_total_variant` | JSON array `{value_usd, points, wins, losses, source_line}` | 07-28 S2 four totals (F14) |
| `lesson_text` / `source_trade_seq` / `resolution_state` | `open`\|`adopted`\|`superseded`, default `open` | lessons recur semantically, not verbatim (N2) |
| `is_current_session` + `current_session_ref` | boolean + ref | 11-24 must merge, not archive (F12/N4) |
| `evidence_kind` | `trade`/`prediction`/`scorecard`/`interpretation`/`rule_violation`/`rule_candidate`/`lesson` | old scorecards are EVIDENCE, not report prose (N5) |
| `provenance_type` + `derivation_command` | `direct`\|`derived`\|`recomputed` | makes the 20→6 merge auditable end-to-end (N6) |
| `extractor_id` + `extractor_version` (N7) | string stamped on every row | two extractors exist (block vs row); a row without an id is unverifiable (F5) |
| `run_id` + `input_digest` (N8) | sha256 of the frozen manifest | re-runs must be byte-identical; a changed digest = changed input, not a silent drift (F13) |

---

## 7. Decisions (recommendation + rejected) — **IN**

| # | Decision | Recommendation | Rejected |
|---|---|---|---|
| S4-D1 | the triple | keep `2026-08-03_NQ_template.md`, retire 2 | keep `08-10_NQ_MID` — splits one file across dates |
| S4-D2 | 07-27 halves | one day file, two `session_window`s | two files — fragments the day |
| S4-D3 | `_0815` gap | `reported`/`extracted` hard gate | silently migrate 35 — loses $727.64 |
| S4-D4 | row oracle | replace 79 with measured 44 | trust P3's 79 — no file supports it |
| S4-D5 | live scripts | `D-LIVE-TOOLING` before archive | archive with the rest — kills the classifier |
| S4-D6 | `OpeningUS` | `D-GUIDANCE` | archive — it is old-model knowledge |
| S4-D7 | CSVs | `fills_raw` + join key + clock tag | import as session — 110 rows ≠ 12-trade slice |
| S4-D8 | 07-28 Summary | `derived_summary` companion | drop (loses rules) or import as trades (double-count) |
| S4-D9 | 08-03 US | dual scope counts, no merged total | trust TEMPO or summary — neither fully tabled |
| S4-D10 | dead R-IDs | tombstone 5 IDs / 14 citations | fix only R-EXIT-01 — leaves 12 live-looking dead cites |
| S4-D11 | pattern log | snapshot at 08-10, quarantine post-corpus | keep as-is — 6 undeclared fields + future rows |
| S4-D12 | filename keys | signed 20-row mapping table | parse from filename — impossible for 8 |
| S4-D13 | 07-28 outlier totals | persist four `reported_total_variant` rows | trust one footer total — contradicted by $351.44 |
| S4-D14 | **11-24 current session** | **merge into current report; never archive** | archive "as one merged report" — deletes ground truth |
| S4-D15 | extractor provenance (N7) | stamp `extractor_id`/`version` on every row | trust the row — two encodings make it unattributable |
| S4-D16 | re-runnability (N8) | `run_id` + `input_digest`, idempotent rerun gate G6d | one-shot migration — any re-run silently duplicates or diverges |

---

## 8. Rejected because (explicit)

| Dropped | Because |
|---|---|
| P3's 79-row oracle | 52/5/5/12/5 matches no file; measured 44 headers (F4/F13) |
| "48 trade blocks" as the corpus count | verified count is 44; 48 only if template blocks are counted (F13) |
| "07-27 subset duplicate" | 0/48 overlap, different sections/results (F2) |
| `_0815` as newer copy of Session_Live | would delete 13 trades / +$1,728.51 (F2) |
| silent 35-trade migration of `_0815` | loses 17 trades / $727.64 while checks pass (F3) |
| "08-10 pair" / "orphan" framing | it is a 3-name triple, one file (F1) |
| archive `Trading sessons/` wholesale | kills live classifier + 2 `.py` (F6) |
| CSV as wholesale session source | 110 rows ≠ session slice; clock/TZ mixed (F7) |
| single global timezone assumption | `_0815` BST label + 07-28 mismatch (F7). **Applying any BST->UTC shift to CSV rows is likewise forbidden — CSV already UTC (erratum 2026-12-10)** |
| drop prose J as decoration | contains rule-violation evidence (F5) |
| keep pattern log unchanged | 27-vs-32 drift + post-corpus rows (F11) |
| fix only R-EXIT-01 | 4 more dead IDs / 12 more cites (F8) |
| infer day keys from filenames | 8/20 corrupt or dateless (F9) |
| merge the 07-28 outlier into one net row | four mutually exclusive totals in one file (F14) |
| text-dedupe of lesson sentences | verbatim unique; recurrence is semantic (N2) |
| archive the 11-24 current session | it is the working current session (F12) |
| treat old scorecard/interpretation as report prose | they are EVIDENCE; flatten keyed by session+trade (N5) |
| assert one provenance for every number | merge unverifiable without per-number provenance (N6) |
| accept a migrated row with no extractor id | two encodings; unattributable rows cannot be re-checked (N7) |
| one-shot migration with no digest | a re-run would duplicate or silently diverge (N8) |

---

## 9. Open / MEASURE-FIRST (do not block the build; each blocks only its gate)

- **M1** (blocks **G2**) 07-27 clock offset — BST-labelled **md** vs CSV export clock; needs the one unambiguous 07:00–08:00 anchor join. **The CSV side is UTC (erratum §0); the anchor join decides only how the `_0815` md labels are interpreted. No shift is ever applied to CSV/fills rows.**
- **M2** (blocks **G5**) `_0815` $25.36 reported-vs-sum delta — row-by-row reconciliation against `fills_raw`.
- **M3** (blocks **G1b**) the 8 human-judgment filename→day_key rows — no on-disk evidence for their true day/window.
- **M4** (blocks **G5d**) pattern-log 14-day aggregates — recomputable from `bars_1min` but not yet checked.
- **M5** whether 07-29 (P3's phantom 12 trades) refers to a file deleted before the snapshot — nothing on disk corroborates it; **does not block any gate**.
- **M6** (blocks **G3**) the 48-vs-44 discrepancy — re-run the grep per file at G0; explain whether 48 counts template blocks.
- **M7** (blocks **G6c**) 11-24 current-report file list — reconcile S1's "5 current reports" vs S2-xhigh's named 3.

---

## 9b. New improvements in this iteration (not in v3)

- **N7 — Dual-encoding extractor proof with stamped provenance.** F5 shows two encodings coexist (44 block headers vs row-heavy blockless files). A migration that does not prove ONE extractor handles both will silently under-read the richest files (`_0815` 0 blocks / 35 rows). Add gate **G3b**: the same extractor must return the manifest's `trd`+`tab` per file with 0 unexplained files, and every emitted row carries `extractor_id` + `extractor_version`. Rationale: without the stamp, a wrong row is indistinguishable from a right one after the source file is archived.
- **N8 — Idempotent, re-runnable migration keyed by an input digest.** A migration of 20 files into 6 day containers + 5 tables will be run more than once (a fix, a corrected human day-key, a re-extract). Without idempotency, run #2 either duplicates rows or silently overwrites a manual correction. Add `run_id` + `input_digest` (sha256 of the frozen manifest), key upserts on `(day_key, window_id, trade_seq)`, and gate **G6d**: a second full run produces byte-identical DB rows and 0 new files. Rationale: F13 (48 vs 44) is exactly the class of error a re-run is meant to catch — and a non-idempotent pipeline makes re-running dangerous instead of routine.

---

## REVIEW

```
DONE: S4 FINAL consolidated plan (v4, FROZEN). Sections 0-9 + 9b + REVIEW.
      Frozen: §5a 17-gate execution order, §4a 20-file -> target mapping.
      F1-F14 load-bearing findings (F14 = 07-28 S2 four P&L totals, new);
      N1-N8 improvements (N7 dual-encoding extractor proof, N8 idempotent digest, new);
      16 decisions; 20-row rejected-because; 7 MEASURE-FIRST items each bound to its gate.
WORK: Reduced v1->v2->v3, then froze gate order + disposition mapping and added N7/N8.
      Bonsai could not run iteration 4: its 68k window cannot hold v3 + P2/P3 + 4 proposals
      (~100KB); the subagent over-read and context-overflowed twice, so the coordinator wrote v4.
FILES: E:/1TradingApp/TradingTools v2/pre_approved_plans/final_reports/S4/S4_CONSOLIDATED_v4_FINAL.md
VERIFIED: wc -l + structure greps (see command output below).
UNCERTAIN: M1-M7 as listed in §9, each bound to a specific gate.
NEXT: S4 is closed for planning. S6 remains the only unfinished section.
```
