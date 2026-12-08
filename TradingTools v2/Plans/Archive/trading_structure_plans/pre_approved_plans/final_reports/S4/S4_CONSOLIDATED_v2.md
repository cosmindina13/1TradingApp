# S4 CONSOLIDATED — OLD MODEL (iteration 2: coordinator reduction)

> Author: Raccoon (coordinator) · Date: 2026-12-07 · Section: S4 OLD MODEL (disposition of the old corpus)
> Basis: S4_CONSOLIDATED_v1.md (iteration-1 reduction), P2_S4_FINAL, P3_S4_DATA, and the four v2
> proposals (raccoon, tinsel-alpha, seaglass-alpha, hy4). For S4 all four are v2 (no v3_FULL exists).
> Rule: **plans only** — no file moved, no DB written.
> **This is a REDUCTION, not a union.** Every retained number names its command; every drop names why.
> **Iteration-2 changes:** the trade-block count is corrected from 48 to 44 (coordinator-verified: the corpus
> has 44 `### Trade` headers); the 48-vs-44 discrepancy is marked MEASURE-FIRST; three genuinely new
> improvements (N1, N2, N3) are added on top of v1's findings.

---

## 0. One-line finding

**S4 is not a migration problem — it is a conflict-resolution problem, and the conflicts are in the corpus, not the plans.** The 20-file corpus (4,468 lines) hides a 3-name byte-identical triple, a 07-27 day that is two non-overlapping windows, a trade log truncated at 35 of 52 trades, and a validation oracle (79) that no file supports. The consolidated design: **collapse the triple, split 07-27 into two windows, gate the truncated log (reported vs extracted), replace the oracle with 44, extract live tooling to `D-LIVE-TOOLING`, and load evidence to DB before any archive (O1).**

---

## 1. Build order this section sits in (HANDOVER §3)

| Constraint | Owner | S4's action |
|---|---|---|
| **O1** Evidence to DB BEFORE archive (8 dated rules + all trade/scorecard evidence live in the 07-27/28 + 08-03 blocks) | S3→S4 | G5 evidence load before G7 archive |
| S3 labels before S4 dispositions | S3→S4 | cite only locked destinations + `D-LIVE-TOOLING` |
| S2 day-container = instrument-day | S2→S4 | one day file per date, `session_window` per window |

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
| **F1** | The "08-03 vs 08-10" trio is **ONE file wearing three names** — `4a827785` ×3 (`(-2026-08-03_NQ_template.md`, `2026-08-010_NQ_US.md`, `2026-08-10_NQ_MID.md`), 148 l / 4,958 b each. The other two 08-10 hashes (`dc7778c7` EU 167 l, `d659ac7f` EU_patterns 368 l) are **real and different**. S1's "two pairs" is a mis-read. | `md5sum` the 3 paths → `4a827785` ×3 |
| **F2** | 07-27 is **two sessions, not a subset** — `Session_Live` (07:04:47→08:03:23, 13 trades, +$1,728.51) vs `_0815` (08:28:10→11:28:37, 35 trades, +$21.75); **0 of 48 (time,price) overlap**. Treating `_0815` as a newer copy loses 13 trades / +$1,728.51. | regex `^\|\s*(\d+)\s*\|\s*(\d\d:\d\d:\d\d)` on both, set-intersect |
| **F3** | `_0815` trade log is **truncated at #35** — claims 52 trades / $982.04 (phase table reconciles 14+21+3+2+12=52, $142.76+111.64+99.52−290.32+918.44=$982.04) but the table holds 35 / $254.40. **17 trades / $727.64 exist only as prose.** A naive extractor returns 35 and looks successful. | phase-table sum vs table-row count |
| **F4** | P3_S4 §6's **79-row oracle is fictional** — 07-27=52 (no file), 07-28 S1=5 (8 blocks/5 rows), S2=5 (11), 07-29=12 (**no 07-29 file exists**), 08-03 EU=5. **The corpus holds 44 `### Trade` headers**, not 79 and not 48 (see F13). | `grep -cE '^#{2,4}\s*Trade\b'` summed over 20 files |
| **F5** | **Dual encoding** — 44 `### Trade` headers but blockless/row-heavy files (`_0815` 0 blocks/35 rows; `07-28_Summary` 0/16; `08-07` 10/26). The richest file has **zero** blocks; any single-extractor count is fiction. | manifest `trd` vs `tab` per file |
| **F6** | `Trading sessons/` (misspelled) holds **11 of 20 files**; any `sessions/` glob drops 55% of the section. It also parks **live tooling** (`event-list.md`, `event_phase_classifier_{plan,status}.md`, `measure_0900_event.py`, `measure_event_bars.py`) — running code an archive sweep would kill. | `ls "Trading sessons"` → 13 entries |
| **F7** | The 6 NinjaTrader CSVs (`Old TradingSessons/`) = **389 fill rows, dates 07-27→07-29 only**; **0 rows** in the `_0815` 08:28–11:36 window → the 17 missing trades are **unrecoverable from this CSV inventory**. The CSVs also hold **111 fills / $5,852.24 for 07-27** vs the md's 65 / $2,710.55 — the old reports are not a complete record. | per-CSV `csv.DictReader` row count + window filter |
| **F8** | **08-03 US scope contradiction** — Session Summary says 7 committed trades / 8 rows / +$2,358.88, but the TEMPO narrative claims trades 9–54 / 54 total / net negative. Two scopes, neither fully tabled. | `grep -n 'TEMPO\|Session Summary' 2026-08-03_NQ_US.md` |
| **F9** | **Dead rule citations** — corpus cites 30 R-IDs; 5 do not exist in the rulebook (`R-EXIT-01`, `R-MGMT-07`, `R-TEMP-01/02/03`) = **14 dead citations**; 8 rulebook IDs never cited; **0 `L-NN`**. | `comm -23/-13` corpus IDs vs `TradingRuleBook.md` |
| **F10** | **No canonical session key** — all 20 filenames are date+state-word (`EU/MID/US/Live/Session1/0815/Summary/patterns`); 12 resolve mechanically, **8 need a human call**, 0 carry an `instrument-day-window` key. | `ls` + date-parse per filename |
| **F11** | **Closure holes** — only 5 of 15 dates have sessions; **08-07 has Session1 but no Session2**, **08-10 has no US report**, 08-02 is template-only. A scripted migration records half-logged days as complete. | per-date `ls` |
| **F12** | **Pattern log drifted** — declares 27 fields, uses **32**; only 2 event entries (`#001` 08-10, `#003` **08-12**) + a 14-session table through 08-19 — all **after** the 08-10 corpus end. "Already DB-shaped" is unsafe as written. | `grep -oE '^\|\s*\*[A-Z][A-Z_0-9]+\*'` → 32 vs 27 |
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
| 6 | `08-03_NQ_{EU,MID,US}.md` | **MERGE** into one 08-03 day file, 3 windows + US scope note | disjoint windows; US dual-scope (F8) |
| 7 | `08-07_NQ_Session1.md` | **MIGRATE**, flag pts-sign errors, `closure_state=partial` | widest scorecard; no Session2 (F11) |
| 8 | `08-10_*` (2 real files) | **MIGRATE** + keep pattern schema (quarantined) | only DB-shaped artifact (F12) |
| 9 | 6 NinjaTrader CSVs | **`fills_raw`** table, join key + per-file clock tag | fill-fact authority, not 1:1 with md (F7) |
| 10 | `OpeningUS.md` | **`D-GUIDANCE`** | study doc: timing library + entry rules |
| 11 | `Trading_Index.md` | **`D-GUIDANCE`** after R-EXIT-01 audit, or retire | index of retired corpus |
| 12 | `event-list.md`, classifier docs, `measure_*.py` | **`D-LIVE-TOOLING`** before any archive sweep | running code (F6) |
| 13 | 2 template files | **MERGE** → one canonical in `D-SESSION-TEMPLATE` | 1 identical to triple; other 132 l |
| 14 | Prose blocks J (raccoon/lessons/coaching) | **EXTRACT** rule/lesson IDs to DB, then drop prose | 1,037 l / 41,616 chars; contains rule evidence, not decoration |

**Net: 20 files → 6 day files + 1 pattern schema + 1 guidance doc + 4 live-tooling files + 2 templates + `fills_raw`.**

---

## 5. Migration order with gates (each returns exact count / 0 rows)

| Gate | Step | Pass condition |
|---|---|---|
| **G0** | Freeze manifest + CSV inventory | 20 files / 4,468 l; 6 CSV / 389 rows; **44 `### Trade` headers** (re-derive per file, F13) |
| **G1** | Collapse the triple | 1 canonical name; 2 retired; md5 `4a827785` ×3 |
| **G1b** | Build filename→day_key table (F10) | 20 rows; 12 mechanical, 8 human-signed; 0 null day_key |
| **G1c** | Closure register (F11) | 08-07=`partial`, 08-10=`no_us_window`, 08-02=`template_only` |
| **G2** | Resolve 07-27 windows (F2) | both migrated; 13+35=48 preserved; 0 overlap asserted |
| **G3** | Fix row-count oracle (F4/F5/F13) | measured 44 (not 79, not 48) replaces 79; one extractor proven across 20 files; 48-vs-44 discrepancy resolved or documented |
| **G4** | Extract live tooling (F6) | 4 files → `D-LIVE-TOOLING`; classifier still runs |
| **G5** | **DB-first evidence load** (O1) | trades/fills_raw/predictions/rule_violations/rule_candidates + lesson rows with `source_path,source_line,session_window,clock_basis` |
| **G5b** | Truncated-log gate (F3) | `reported=52`/`extracted=35`/gap 36–52 recorded; never silently 35 |
| **G5c** | Lesson extraction (N2) | every `For Next Time`/`Lessons Learned` sentence has `source_line` + `resolution_state`; semantic duplicates flagged, not text-deduped |
| **G5d** | Pattern-schema snapshot (N3) | 27 declared vs 32 used fields reconciled into one version; `#003` + post-08-10 rows quarantined; 14-day aggregates recomputed from `bars_1min` or marked unverified |
| **G6** | Migrate day files | 6 day containers; every trade row traceable; 07-28 outlier's 4 totals persisted as `reported_total_variant` (N1) |
| **G6b** | Reconcile the outlier's four totals (N1) | four `reported_total_variant` rows with provenance lines (L750/L760/L782/L800/L801); no single net row written |
| **G7** | Archive remainder | only after G5 reconciles |

**Hard rules: G5 before G7 (O1); G4 before any folder archive; G1b before any day container; G3 before any row-count assertion.**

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
| `day_key` / `window_id` / `region` | from G1b table, not filename | 0/20 canonical keys (F10) |
| `closure_state` | `complete`\|`partial`\|`template_only`\|`no_window` | half-logged days (F11) |
| `source_kind` | includes `derived_summary` | 07-28 Summary is not trade evidence |
| `scope_note` / `reported_trade_count_in_summary` / `_in_narrative` | dual counts | 08-03 US 7-vs-54 (F8) |
| `schema_version` / `cutoff_date` / `post_corpus_entry` | pin pattern schema at 08-10 | 27-vs-32 drift (F12) |
| `cited_rule_id` + `rule_exists` + `tombstone_ref` | dead IDs `exists=false` | 14 dead citations (F9) |
| `fills_raw` | all 24 CSV cols + `source_file,row_num` | CSV is fill export, not 1:1 (F7) |
| `reported_total_variant` (N1) | JSON array of `{value_usd, points, wins, losses, source_line}` | 07-28 S2 carries four mutually exclusive totals ($622.44 / $973.88 / $154.68 / −$196.76); no single net row |
| `lesson_text` / `source_trade_seq` / `resolution_state` (N2) | `resolution_state` enum `open`\|`adopted`\|`superseded`, defaults `open` | old-model lessons recur semantically, verbatim unique; text-dedupe misses them (Z3) |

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
| keep pattern log unchanged | 27-vs-32 drift + post-corpus rows (F12) |
| fix only R-EXIT-01 | 4 more dead IDs / 12 more cites (F9) |
| infer day keys from filenames | 8/20 corrupt or dateless (F10) |
| merge the 07-28 outlier into one net row | four mutually exclusive totals in one file; any single total loses the others (N1) |
| text-dedupe of lesson sentences | verbatim sentences are unique; recurrence is semantic (N2) |

---

## 9. Open / MEASURE-FIRST

- **M1** 07-27 clock offset (BST-labelled md vs CSV export clock) — needs the one unambiguous 07:00–08:00 anchor join before the PM block can be attributed.
- **M2** `_0815` $25.36 reported-vs-sum delta — row-by-row reconciliation against `fills_raw`.
- **M3** the 8 human-judgment filename→day_key rows (G1b) — no on-disk evidence for their true day/window.
- **M4** pattern-log 14-day aggregates — recomputable from `bars_1min` (coverage exists) but not yet checked.
- **M5** whether 07-29 (P3's phantom 12 trades) refers to a file deleted before the snapshot — nothing on disk corroborates it.
- **M6** **the 48-vs-44 trade-block discrepancy (F13)** — re-run `grep -cE '^#{2,4}\s*Trade\b'` per file at G0; explain whether the 48 count includes template-file blocks. Resolve before G3.

---

## 9b. New improvements in this iteration (not in v1)

- **N1 — Persist the 07-28 outlier's four mutually exclusive totals.** `2026-07-28_NQ_Session2.md` (801 lines, 17.9% of the corpus) carries `+$622.44` / 16 trades / 11W-5L (L760), `+$973.88` / 6W-1L / +50.5 pts (L782/L793/L801), `+$154.68` / +8.25 pts / 1W-1L (L800), and `−$196.76` / −0.50 pts / 6W-5L (L750). No single net row is correct. Store four `reported_total_variant` rows with provenance; gate G6b. (Source: hy4 Z5.)
- **N2 — Extract lesson evidence with `resolution_state` before dropping prose.** The old model's per-trade lessons recur *semantically* (`Trail 1-bar` 9 hits / 2 files, `time stop` 8 / 2, `first pushback` 37 / 3, `dead market` 20 / 2) while verbatim sentences are almost all unique — text-dedupe reports "no repetition" and discards the real signal. Extract sentence + source trade seq + `resolution_state` (defaults `open`); group by semantic theme, not verbatim text. (Source: hy4 Z3.)
- **N3 — Version-snapshot the pattern log at 08-10; quarantine post-corpus rows.** The pattern log declares 27 fields but uses 32 (6 new: `PHASE_C_PCT_OF_BUILDUP`, `PHASE_D_NOTES`, `RESISTANCE_MOMENTUM_BARS`, `RESISTANCE_REJECTION_HITS`, `RESISTANCE_ZONE`, `RESOLUTION`; `CORRELATION_NOTES` declared but never used). Only 2 event entries exist (`#001` 08-10, `#003` **08-12**) plus a 14-session table through 08-19 — all *after* the 08-10 corpus end. Pin `schema_version` + `cutoff_date` at 08-10; quarantine `#003` and post-corpus rows; recompute the 14-day aggregates from `bars_1min` (coverage exists: ~1,000+ rows per date 08-10/12/13/14/17/19) or mark unverified. (Source: hy4 Z4.)

---

## REVIEW
```
DONE: S4 consolidated reduction (iteration 2). 9 sections + explicit rejected-because.
      F1-F13 load-bearing findings (F13 = new 48-vs-44 discrepancy, MEASURE-FIRST);
      14 dispositions; 14 gates; 16 field deltas (incl. N1-N3); 13 decisions.
WORK: Read S4_CONSOLIDATED_v1.md, P2_S4_FINAL, P3_S4_DATA, and the four v2 proposals
      (raccoon, tinsel-alpha, seaglass-alpha, hy4). Corrected the trade-block count
      from 48 to 44 (coordinator-verified); marked the discrepancy MEASURE-FIRST.
      Added N1 (four-total variant rows), N2 (lesson resolution_state), N3 (pattern
      schema snapshot) — none present in v1.
VERIFIED: numbers carried from the four proposals' command-backed measurements (F1-F13).
UNCERTAIN: M1-M6 (clock offset, $25.36 delta, 8 human day-keys, pattern aggregates,
      07-29 phantom, 48-vs-44 trade-block discrepancy).
NEXT: hand to Bonsai for iteration 3 / human sign-off on M3 + M6.
```
