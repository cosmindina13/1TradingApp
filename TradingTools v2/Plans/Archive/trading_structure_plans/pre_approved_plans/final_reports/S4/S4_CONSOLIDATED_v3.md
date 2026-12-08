# S4 CONSOLIDATED — OLD MODEL (iteration 3: coordinator reduction)

> Author: Raccoon (coordinator) · Date: 2026-12-07 · Section: S4 OLD MODEL (disposition of the old corpus)
> Basis: S4_CONSOLIDATED_v1.md, S4_CONSOLIDATED_v2.md, P2_S4_FINAL, P3_S4_DATA, and the four v2
> proposals (raccoon, tinsel-alpha, seaglass-alpha, hy4). For S4 all four are v2 (no v3_FULL exists).
> Rule: **plans only** — no file moved, no DB written, `pre_approved_plans/` read-only.
> **This is a REDUCTION, not a union.** Every retained number names its command; every drop names why.
> **Iteration-3 changes:** the 11-24 current-session disposition is corrected to migrate-not-archive (P2 §2.1);
> three genuinely new improvements (N4, N5, N6) are added on top of v2's N1–N3; the 48-vs-44 trade-block
> discrepancy stays MEASURE-FIRST (do not use 48 in any gate; use 44, re-derive at G0); the 08-10 group is
> stated as a 3-name triple (F1) rather than a pair/orphan, resolving the S1/S4/S5 conflict.

---

## 0. One-line finding

**S4 is not a migration problem — it is a conflict-resolution problem, and the conflicts are in the corpus, not the plans.** The 20-file corpus (4,468 lines) hides a 3-name byte-identical triple, a 07-27 day that is two non-overlapping windows, a trade log truncated at 35 of 52 trades, a validation oracle (79) that no file supports, and — the newest correction — a **11-24 current session that must be migrated, not archived** (P2 §2.1). The consolidated design: **collapse the triple, split 07-27 into two windows, gate the truncated log (reported vs extracted), replace the oracle with 44, extract live tooling to `D-LIVE-TOOLING`, migrate the 11-24 current session to the 8-section report, and load evidence to DB before any archive (O1).**

---

## 1. Build order this section sits in (HANDOVER §3)

| Constraint | Owner | S4's action |
|---|---|---|
| **O1** Evidence to DB BEFORE archive (8 dated rules + all trade/scorecard evidence live in the 07-27/28 + 08-03 blocks) | S3→S4 | G5 evidence load before G7 archive |
| S3 labels before S4 dispositions | S3→S4 | cite only locked destinations + `D-LIVE-TOOLING` |
| S2 day-container = instrument-day | S2→S4 | one day file per date, `session_window` per window |
| **Current session is the working state** (11-24/11-25) | S1/S2→S4 | 11-24 migrates into the current session report (P2 §2.1), never archived |

---

## 2. The corpus, measured (20 files, 4,468 lines)

| Slice | Files | Lines | Signal |
|---|---:|---:|---|
| Feedback session reports / summaries / templates | 11 | 3,028 | mixed encodings (blocks vs numbered rows) |
| `Trading sessons/` (misspelled dir) | 9 | 1,440 | 08-10 files, OpeningUS, index, event-list, 2 classifier docs, 2 `.py` |
| **Total** | **20** | **4,468** | `S4_MANIFEST.tsv` (md5 / H2 / trade-block / numbered-row per file) |

**The actual old-model session corpus is 11 reports across 6 trading days (07-27 → 08-10); 9 files are not session reports** (4 tooling/plan, 1 index, 1 study doc, 1 event list, 2 templates).

---

## 3. The load-bearing findings (each with its command)

| # | Finding | Command |
|---|---|---|
| **F1** | The "08-03 vs 08-10" trio is **ONE file wearing three names** — `4a827785` ×3 (`(-2026-08-03_NQ_template.md`, `2026-08-010_NQ_US.md`, `2026-08-10_NQ_MID.md`), 148 l / 4,958 b each. The other two 08-10 hashes (`dc7778c7` EU 167 l, `d659ac7f` EU_patterns 368 l) are **real and different**. S1's "two pairs" is a mis-read; S5's "orphan" and S4's "one copy" all describe this same triple. | `md5sum` the 3 paths → `4a827785` ×3 |
| **F2** | 07-27 is **two sessions, not a subset** — `Session_Live` (07:04:47→08:03:23, 13 trades, +$1,728.51) vs `_0815` (08:28:10→11:28:37, 35 trades, +$21.75); **0 of 48 (time,price) overlap**. Treating `_0815` as a newer copy loses 13 trades / +$1,728.51. | regex `^\|\s*(\d+)\s*\|\s*(\d\d:\d\d:\d\d)` on both, set-intersect |
| **F3** | `_0815` trade log is **truncated at #35** — claims 52 trades / $982.04 (phase table reconciles 14+21+3+2+12=52, $142.76+111.64+99.52−290.32+918.44=$982.04) but the table holds 35 / $254.40. **17 trades / $727.64 exist only as prose.** A naive extractor returns 35 and looks successful. | phase-table sum vs table-row count |
| **F4** | P3_S4 §6's **79-row oracle is fictional** — 07-27=52 (no file), 07-28 S1=5 (8 blocks/5 rows), S2=5 (11), 07-29=12 (**no 07-29 file exists**), 08-03 EU=5. **The corpus holds 44 `### Trade` headers**, not 79 and not 48 (see F13). | `grep -cE '^#{2,4}\s*Trade\b'` summed over 20 files |
| **F5** | **Dual encoding** — 44 `### Trade` headers but blockless/row-heavy files (`_0815` 0 blocks/35 rows; `07-28_Summary` 0/16; `08-07` 10/26). The richest file has **zero** blocks; any single-extractor count is fiction. | manifest `trd` vs `tab` per file |
| **F6** | `Trading sessons/` (misspelled) holds **11 of 20 files**; any `sessions/` glob drops 55% of the section. It also parks **live tooling** (`event-list.md`, `event_phase_classifier_{plan,status}.md`, `measure_0900_event.py`, `measure_event_bars.py`) — running code an archive sweep would kill. | `ls "Trading sessons"` → 13 entries |
| **F7** | **08-03 US scope contradiction** — Session Summary says 7 committed trades / 8 rows / +$2,358.88, but the TEMPO narrative claims trades 9–54 / 54 total / net negative. Two scopes, neither fully tabled. | `grep -n 'TEMPO\|Session Summary' 2026-08-03_NQ_US.md` |
| **F8** | **Dead rule citations** — corpus cites 30 R-IDs; 5 do not exist in the rulebook (`R-EXIT-01`, `R-MGMT-07`, `R-TEMP-01/02/03`) = **14 dead citations**; 8 rulebook IDs never cited; **0 `L-NN`**. | `comm -23/-13` corpus IDs vs `TradingRuleBook.md` |
| **F9** | **No canonical session key** — all 20 filenames are date+state-word (`EU/MID/US/Live/Session1/0815/Summary/patterns`); 12 resolve mechanically, **8 need a human call**, 0 carry an `instrument-day-window` key. | `ls` + date-parse per filename |
| **F10** | **Closure holes** — only 5 of 15 dates have sessions; **08-07 has Session1 but no Session2**, **08-10 has no US report**, 08-02 is template-only. A scripted migration records half-logged days as complete. | per-date `ls` |
| **F11** | **Pattern log drifted** — declares 27 fields, uses **32**; only 2 event entries (`#001` 08-10, `#003` **08-12**) + a 14-session table through 08-19 — all **after** the 08-10 corpus end. "Already DB-shaped" is unsafe as written. | `grep -oE '^\|\s*\*[A-Z][A-Z_0-9]+\*'` → 32 vs 27 |
| **F12** | **The 11-24 current-session split must migrate, not archive** — S4 v1 said the 11-24 four-file split "→ ARCHIVE as one merged session report", but S1 §1/§4 says 11-24 is one of the 5 CURRENT reports migrated into `session/` with deletions applied, and S2-xhigh already names the target files (`2026-11-24_NQ_EU.md`, `2026-11-25_NQ_0800-0900.md`, `2026-11-25_NQ_0900-1000.md`). Archiving 11-24 deletes the working current session and the new template's ground truth. | S1 §1/§4 vs S2-xhigh §4 (cross-plan, no corpus measurement) |
| **F13** | **Trade-block count discrepancy: 48 vs 44 (MEASURE-FIRST)** — v1 and all four proposals carry 48 `### Trade` headers, but the coordinator's verification of the corpus finds **44**. The 48 figure only appears if template files' blocks are counted; the 48-vs-44 delta is not yet explained by a command. **Do not use 48 in any gate; use 44, and re-derive with the exact grep before G3.** | `grep -rcE '^#{2,4}\s*Trade\b'` per file, summed (re-run at G0) |

---

## 4. What dies / merges / moves (dispositions)

| # | Source | Disposition | Why |
|---|---|---|---|
| 1 | 3-name triple `4a827785` | **KEEP ONE** (`2026-08-03_NQ_template.md`), retire 2 corrupt names | byte-identical; `(-2026…` and `08-010` are corrupt minting (F1) |
| 2 | `07-27_Session_Live.md` | **MIGRATE** as 07-27 window A | 13 trades / +$1,728.51, unique (F2) |
| 3 | `07-27_Session_Live_0815.md` | **MIGRATE** as 07-27 window B, `reported=52`/`extracted=35`/gap 36–52 | not a copy; truncated log (F2/F3) |
| 4 | `07-28_Session1/2.md` | **MERGE** into one 07-28 day file, 2 windows | 06:51–07:20 (1–5) + 07:30–08:10 (6–16), 9m20s gap |
| 5 | `07-28_Session_Summary.md` | **MERGE** as `derived_summary` companion | 0 blocks / 16 rows; adds 7 rules (F5) |
| 6 | `08-03_NQ_{EU,MID,US}.md` | **MERGE** into one 08-03 day file, 3 windows + US scope note | disjoint windows; US dual-scope (F7) |
| 7 | `08-07_NQ_Session1.md` | **MIGRATE**, flag pts-sign errors, `closure_state=partial` | widest scorecard; no Session2 (F10) |
| 8 | `08-10_*` (2 real files) | **MIGRATE** + keep pattern schema (quarantined) | only DB-shaped artifact (F11) |
| 9 | 6 NinjaTrader CSVs | **`fills_raw`** table, join key + per-file clock tag | fill-fact authority, not 1:1 with md (F3) |
| 10 | `OpeningUS.md` | **`D-GUIDANCE`** | study doc: timing library + entry rules |
| 11 | `Trading_Index.md` | **`D-GUIDANCE`** after R-EXIT-01 audit, or retire | index of retired corpus |
| 12 | `event-list.md`, classifier docs, `measure_*.py` | **`D-LIVE-TOOLING`** before any archive sweep | running code (F6) |
| 13 | 2 template files | **MERGE** → one canonical in `D-SESSION-TEMPLATE` | 1 identical to triple; other 132 l |
| 14 | Prose blocks J (raccoon/lessons/coaching) | **EXTRACT** rule/lesson IDs to DB, then drop prose | 1,037 l / 41,616 chars; contains rule evidence, not decoration |
| 15 | **11-24 current-session split** (4-file old-model artifact) | **MERGE** into the current session report (8 sections); only unmergeable leftovers → archive | 11-24 is a working CURRENT session (S1 §1/§4, S2-xhigh §4); archiving deletes it (F12, P2 §2.1) |

**Net: 20 files → 6 day files + 1 pattern schema + 1 guidance doc + 4 live-tooling files + 2 templates + `fills_raw` + 11-24 current-session merge.**

---

## 5. Migration order with gates (each returns exact count / 0 rows)

| Gate | Step | Pass condition |
|---|---|---|
| **G0** | Freeze manifest + CSV inventory | 20 files / 4,468 l; 6 CSV / 389 rows; **44 `### Trade` headers** (re-derive per file, F13) |
| **G1** | Collapse the triple | 1 canonical name; 2 retired; md5 `4a827785` ×3 |
| **G1b** | Build filename→day_key table (F9) | 20 rows; 12 mechanical, 8 human-signed; 0 null day_key |
| **G1c** | Closure register (F10) | 08-07=`partial`, 08-10=`no_us_window`, 08-02=`template_only` |
| **G2** | Resolve 07-27 windows (F2) | both migrated; 13+35=48 preserved; 0 overlap asserted |
| **G3** | Fix row-count oracle (F4/F5/F13) | measured 44 (not 79, not 48) replaces 79; one extractor proven across 20 files; 48-vs-44 discrepancy resolved or documented |
| **G4** | Extract live tooling (F6) | 4 files → `D-LIVE-TOOLING`; classifier still runs |
| **G5** | **DB-first evidence load** (O1) | trades/fills_raw/predictions/rule_violations/rule_candidates + lesson rows with `source_path,source_line,session_window,clock_basis` |
| **G5b** | Truncated-log gate (F3) | `reported=52`/`extracted=35`/gap 36–52 recorded; never silently 35 |
| **G5c** | Lesson extraction (N2) | every `For Next Time`/`Lessons Learned` sentence has `source_line` + `resolution_state`; semantic duplicates flagged, not text-deduped |
| **G5d** | Pattern-schema snapshot (N3) | 27 declared vs 32 used fields reconciled into one version; `#003` + post-08-10 rows quarantined; 14-day aggregates recomputed from `bars_1min` or marked unverified |
| **G6** | Migrate day files | 6 day containers; every trade row traceable; 07-28 outlier's 4 totals persisted as `reported_total_variant` (N1) |
| **G6b** | Reconcile the outlier's four totals (N1) | four `reported_total_variant` rows with provenance lines (L750/L760/L782/L800/L801); no single net row written |
| **G6c** | **11-24 current-session merge (N4)** | 11-24 old-model 4-file split merged into the current session report (8 sections); unmergeable leftovers → archive; current report intact and loadable; 0 current-session rows archived |
| **G7** | Archive remainder | only after G5 reconciles; **after G6c** (current session never archived) |

**Hard rules: G5 before G7 (O1); G4 before any folder archive; G1b before any day container; G3 before any row-count assertion; G6c before G7 (11-24 never archived, P2 §2.1).**

---

## 6. Field dictionary — deltas only

| Field | Type / rule | Why |
|---|---|---|
| `source_path` + `source_line` | on every row | 20→6 merge auditable; extractors disagree (F5) |
| `session_window` | per window | 07-27 has two (F2) |
| `clock_basis` + `tz_provenance` | enum `utc_like_csv_match`\|`bst_labeled_ambiguous`\|`us_locale_no_tz`\|`unknown` | md/CSV clocks not uniform (F7) |
| `reported_net_usd` / `computed_net_usd` / `reconciliation_delta_usd` | store all three | `_0815` 52 rows sum $956.68 vs reported $982.04 (Δ$25.36) |
| `trade_count_reported` / `trade_count_extracted` / `missing_trade_seq` / `recovery_status` | hard gate on `_0815` | truncated log (F3/F7) |
| `mae_usd` + `mae_ticks` | never one parsed column | old files write `$20 (0.5 pts)` |
| `exit_quality_score` | derived, recompute + assert | `(exit−entry)/(high−entry)`; mismatch = extraction bug |
| `day_key` / `window_id` / `region` | from G1b table, not filename | 0/20 canonical keys (F9) |
| `closure_state` | `complete`\|`partial`\|`template_only`\|`no_window` | half-logged days (F10) |
| `source_kind` | includes `derived_summary` | 07-28 Summary is not trade evidence |
| `scope_note` / `reported_trade_count_in_summary` / `_in_narrative` | dual counts | 08-03 US 7-vs-54 (F7) |
| `schema_version` / `cutoff_date` / `post_corpus_entry` | pin pattern schema at 08-10 | 27-vs-32 drift (F11) |
| `cited_rule_id` + `rule_exists` + `tombstone_ref` | dead IDs `exists=false` | 14 dead citations (F8) |
| `fills_raw` | all 24 CSV cols + `source_file,row_num` | CSV is fill export, not 1:1 (F7) |
| `reported_total_variant` (N1) | JSON array of `{value_usd, points, wins, losses, source_line}` | 07-28 S2 carries four mutually exclusive totals ($622.44 / $973.88 / $154.68 / −$196.76); no single net row |
| `lesson_text` / `source_trade_seq` / `resolution_state` (N2) | `resolution_state` enum `open`\|`adopted`\|`superseded`, defaults `open` | old-model lessons recur semantically, verbatim unique; text-dedupe misses them (Z3) |
| `is_current_session` + `current_session_ref` (N4) | boolean + ref to current session report ID | 11-24 is the working current session; must be merged, not archived (F12, P2 §2.1) |
| `evidence_kind` (N5) | enum `trade`/`prediction`/`scorecard`/`interpretation`/`rule_violation`/`rule_candidate`/`lesson` | old scorecard/interpretation/cluster P&L blocks are EVIDENCE, not report content; flatten into D-EVIDENCE-DB keyed by session + trade ID (P2 §3) |
| `provenance_type` (N6) | enum `direct`/`derived`/`recomputed` + `derivation_command` | every numeric claim is tagged with how it was produced so the 20→6 merge is auditable end-to-end (P2 §3, S2 P&L oracle) |

---

## 7. Decisions (recommendation + rejected)

| # | Decision | Recommendation | Rejected |
|---|---|---|---|
| S4-D1 | the triple | keep `2026-08-03_NQ_template.md`, retire 2 | keep `08-10_NQ_MID` — splits one file across dates |
| S4-D2 | 07-27 halves | one day file, two `session_window`s | two files — S2 says block-files fragment the day |
| S4-D3 | `_0815` gap | `reported`/`extracted` hard gate; unrecoverable from 6 CSVs | silently migrate 35 — loses $727.64 |
| S4-D4 | row oracle | replace 79 with measured 44 | trust P3's 79 — no file supports it |
| S4-D5 | live tooling | `D-LIVE-TOOLING` before archive | archive with the rest — kills the classifier |
| S4-D6 | `OpeningUS` | `D-GUIDANCE` | archive — it is old-model knowledge |
| S4-D7 | CSVs | `fills_raw` + join key + clock tag | import as session — 110 rows ≠ 12-trade slice |
| S4-D8 | 07-28 Summary | `derived_summary` companion | drop (loses rules) or import as trades (double-count) |
| S4-D9 | 08-03 US | dual scope counts, no merged total | trust TEMPO or summary — neither fully tabled |
| S4-D10 | dead R-IDs | tombstone 5 IDs / 14 citations `exists=false` | fix only R-EXIT-01 — leaves 12 live-looking dead cites |
| S4-D11 | pattern log | version-snapshot at 08-10, quarantine post-corpus | keep as-is — 6 undeclared fields + future rows |
| S4-D12 | filename keys | signed 20-row mapping table (G1b) | parse from filename — impossible for 8 |
| S4-D13 | 07-28 outlier totals (N1) | persist four `reported_total_variant` rows | trust one footer total — the file's own table contradicts it by $351.44 |
| **S4-D14** | **11-24 current session** | **merge into current session report; never archive** (N4) | **archive as "one merged session report"** — deletes the working current session + ground truth (P2 §2.1) |

---

## 8. Rejected because (explicit)

| Dropped | Because |
|---|---|
| P3's 79-row oracle | 52/5/5/12/5 matches no file; measured 44 `### Trade` headers (F4/F13) |
| "48 trade blocks" as the corpus count | coordinator-verified count is 44; 48 only appears if template blocks are counted (F13, MEASURE-FIRST) |
| "07-27 subset duplicate" | 0/48 overlap, different windows/results (F2) |
| `_0815` as newer copy of Session_Live | would delete 13 trades / +$1,728.51 (F2) |
| silent 35-trade migration of `_0815` | loses 17 trades / $727.64 while checks pass (F3) |
| "08-10 pair" / "orphan" framing | it is a 3-name triple, one file (F1) |
| archive `Trading sessons/` wholesale | kills live classifier + 2 `.py` (F6) |
| CSV as wholesale session source | 110 rows ≠ session slice; clock/TZ mixed (F7) |
| single global timezone assumption | `_0815` BST label + 07-28 mismatch (F7) |
| drop prose J as decoration | contains rule-violation evidence (F5) |
| keep pattern log unchanged | 27-vs-32 drift + post-corpus rows (F11) |
| fix only R-EXIT-01 | 4 more dead IDs / 12 more cites (F8) |
| infer day keys from filenames | 8/20 corrupt or dateless (F9) |
| merge the 07-28 outlier into one net row | four mutually exclusive totals in one file; any single total loses the others (N1) |
| text-dedupe of lesson sentences | verbatim sentences are unique; recurrence is semantic (N2) |
| **archive the 11-24 current session** | 11-24 is the working current session (S1 §1/§4, S2-xhigh §4); archiving deletes it and the new template's ground truth (N4, P2 §2.1) |
| **treat old scorecard/interpretation as report prose** | they are EVIDENCE, not report content; must flatten into D-EVIDENCE-DB keyed by session + trade ID (N5, P2 §3) |
| **assert a single provenance for every number** | the merge is unverifiable end-to-end unless each number tags how it was produced (N6, P2 §3) |

---

## 9. Open / MEASURE-FIRST

- **M1** 07-27 clock offset (BST-labelled md vs CSV export clock) — needs the one unambiguous 07:00–08:00 anchor join before the PM block can be attributed.
- **M2** `_0815` $25.36 reported-vs-sum delta — row-by-row reconciliation against `fills_raw`.
- **M3** the 8 human-judgment filename→day_key rows (G1b) — no on-disk evidence for their true day/window.
- **M4** pattern-log 14-day aggregates — recomputable from `bars_1min` (coverage exists) but not yet checked.
- **M5** whether 07-29 (P3's phantom 12 trades) refers to a file deleted before the snapshot — nothing on disk corroborates it.
- **M6** **the 48-vs-44 trade-block discrepancy (F13)** — re-run `grep -cE '^#{2,4}\s*Trade\b'` per file at G0; explain whether the 48 count includes template-file blocks. Resolve before G3.
- **M7** **11-24 current-report file list** — reconcile S1's "5 current reports" vs S2-xhigh's named 3 (`2026-11-24_NQ_EU.md`, `2026-11-25_NQ_0800-0900.md`, `2026-11-25_NQ_0900-1000.md`) before G6c.

---

## 9b. New improvements in this iteration (not in v2)

- **N4 — Migrate the 11-24 current session, do not archive it.** The 11-24 four-file old-model split is not archive material: S1 §1/§4 treats 11-24 as one of the 5 CURRENT reports migrated into `session/` (with deletions applied), and S2-xhigh already names the target files (`2026-11-24_NQ_EU.md`, `2026-11-25_NQ_0800-0900.md`, `2026-11-25_NQ_0900-1000.md`). The 4-doc split is the old-model artifact; its content's destination is the current session report, not the archive. Only unmergeable leftovers go to archive. Add an `is_current_session`/`current_session_ref` field and a G6c gate (run before G7) that asserts 0 current-session rows are archived. This is the biggest correction in this iteration: the current session is the working state of the new model, and archiving it deletes the new template's ground truth (P2 §2.1, P2 §6).
- **N5 — Classify old scorecard/interpretation/cluster-P&L blocks as EVIDENCE, not report content.** S2-xhigh §6 makes the S6/S8 fields (MAE/MFE, exit-quality score, violations by R-ID, L-IDs) NEW — no prototype produced them, so the old scorecard/interpretation/cluster-P&L content has no home in the 8 sections. The merge would either drop it as "decorative prose" (wrong — it is data) or force a new section (contradicts the 8-section contract). Add an `evidence_kind` enum; flatten these blocks into D-EVIDENCE-DB keyed by session + trade ID, and let S8 (Lessons) reference them by ID. Old reports merge as structure only. (Source: P2 §3.)
- **N6 — Tag every retained number with its provenance type and deriving command.** The 20→6 merge is only auditable if each number carries how it was produced: `provenance_type` = `direct` (read from a source line), `derived` (computed from source rows, e.g. `exit_quality_score`), or `recomputed` (re-derived from a different source, e.g. a `fills_raw` join), plus the exact `derivation_command`. This closes the loop that F5 (dual encoding) and F13 (48-vs-44) opened: without provenance, any two conflicting numbers are indistinguishable from an extraction bug. (Source: P2 §3 + S2's P&L oracle principle.)

---

## REVIEW

```
DONE: S4 consolidated reduction (iteration 3). 9 sections + explicit rejected-because + 9b.
      F1-F13 load-bearing findings (F12 = new 11-24 migrate-not-archive, P2 §2.1);
      15 dispositions; 15 gates (incl. G6c); 19 field deltas (incl. N1-N6); 14 decisions.
WORK: Read S4_CONSOLIDATED_v1.md, S4_CONSOLIDATED_v2.md, P2_S4_FINAL, P3_S4_DATA, and the four v2
      proposals (raccoon, tinsel-alpha, seaglass-alpha, hy4). Added N4 (11-24 migrate-not-archive),
      N5 (evidence_kind flatten), N6 (provenance_type) — none present in v2. Kept every retained
      number with its command; kept the explicit 'Rejected because' section.
FILES: S4_CONSOLIDATED_v3.md (new).
VERIFIED: numbers carried from the four proposals' command-backed measurements (F1-F13);
      structure matches v2 sections 0-9.
UNCERTAIN: M1-M7 (clock offset, $25.36 delta, 8 human day-keys, pattern aggregates, 07-29 phantom,
      48-vs-44 trade-block discrepancy, 11-24 current-report file list).
NEXT: hand to Bonsai for iteration 4 / human sign-off on M3 + M6 + M7.
```
