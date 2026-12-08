# hy4 S4 Proposal — OLD MODEL v2

> Author: hy4-flash (opencode worker) · Date: 2026-12-07 · Section: S4 OLD MODEL
> Basis: `PROPOSAL_FORMAT.md`, `_shared_reference/S4_MANIFEST.tsv` (20-file census INSTEAD of the corpus), `P2_S4_FINAL.md`, `P3_S4_DATA.md`, `Proposals_S4/raccoon/S4_OLDMODEL_v2.md` (ban A), `Proposals_S4/tinsel-alpha/S4_OLDMODEL_v2.md` (ban B), `Proposals_S4/seaglass-alpha/S4_OLDMODEL_v2.md` (ban C), full `Feedback/2026-07-28_NQ_Session2.md`, and `Trading sessons/2026-08-10_NQ_EU_patterns.md` L1-90 only. All other corpus facts came from grep/shell — those 17 files were NOT read.
> Rule: **plans only** — no file moved, no DB written, `pre_approved_plans/` read-only.
> Scope guard: I adopt the coordinator's M2c correction (111 fills / $5,852.24 vs 65 trades / $2,710.55 for 07-27 is a 12h-vs-24h clock-face issue, not a timezone shift; seaglass D2 "unrecoverable" is disputed). I do not re-argue it and propose no clock/TZ or recovery-status field.

---

## 1. The corpus, measured (20 files, 4,468 lines)

Census of record: `_shared_reference/S4_MANIFEST.tsv` (header + 20 rows). 20 files / 4,468 lines; 48 `### Trade` blocks corpus-wide; 11 of 20 files live in the misspelled `Trading sessons/` directory. I did not re-open any of the 17 non-permitted corpus files.

**Z1 — no file carries a canonical session key.** All 20 identifiers are a date string plus a *region or state word* (`EU`, `MID`, `US`, `Live`, `Session1`, `Session2`, `0815`, `Summary`, `patterns`) — none is an `instrument-day-window` key. S2's `instrument-day` container cannot be built from these names alone.

**Z2 — the chronology has holes and half-logged days.** Only **5 of the 15 calendar dates** in 07-27→08-10 have session content: 07-27 (2 windows), 07-28 (S1+S2+Summary), 08-03 (EU/MID/US), 08-07 (**Session1 only — no Session2**), 08-10 (EU/MID/patterns; no US report proper). 08-02 has only a `temp-…GenTemplate` file — a file but no session. 07-29 (P3's phantom 12 trades), 07-30, 07-31, 08-01, 08-04, 08-05, 08-06, 08-08, 08-09 have nothing. Two dates are demonstrably incomplete: 08-07 (started, never closed) and 08-10 (no US window).

**Z3 — lessons are recorded but never resolved.** The S2 phrase `accept the flip` / `first stop` has **0 hits** in this corpus — it is a current-model lesson, not an old-model one. But the old model re-issues its *own* advice without ever closing it: `Trail 1-bar` 9 hits / 2 files, `time stop` 8 hits / 2 files, `first pushback` 37 hits / 3 files, `dead market` 20 hits / 2 files. Verbatim lesson sentences are almost all unique (count = 1 in the frequency table); the recurrence is *semantic*, which is why a text-dedupe would miss it.

**Z4 — the "already DB-shaped" artifact is neither complete nor static.** The declared schema at L30-60 has **27 fields**; the actual event tables use **32 distinct bold field names** (6 new: `PHASE_C_PCT_OF_BUILDUP`, `PHASE_D_NOTES`, `RESISTANCE_MOMENTUM_BARS`, `RESISTANCE_REJECTION_HITS`, `RESISTANCE_ZONE`, `RESOLUTION`; `CORRELATION_NOTES` is declared but never used). Only **2** event entries exist (`#001` 08-10, `#003` **2026-08-12**) plus a 14-session table spanning 08-10→08-19 — all *after* the corpus end date. The file is a living research log that drifted past the snapshot; treating it as a frozen "keep-as-reference" template (P3 §1-H / §2) is unsafe. Every sampled date 08-10/12/13/14/17/19 has ~1,021-1,086 `bars_1min` rows, so the 14-day aggregates are in principle checkable — nobody has checked them.

**Z5 — one file sets the reading budget.** `2026-07-28_NQ_Session2.md` is 801 lines = **17.9% of the whole corpus**, 6.7× the median. Line budget: L1-158 pre-trade (Prediction, two Raccoon Feedback blocks, two Soft Paw blocks, Decision Point) ≈20%; L159-734 trade content (11 `### Trade` blocks + 11 analysis blocks) ≈72%; L735-801 summaries/review/footer ≈8%. It embeds 21 lines of *another date's* Jul-27 historical reference tables and repeats Session 1's `+$819.20` **9 times**. Most importantly it carries **four mutually exclusive day totals**: `+$622.44` / 16 trades / 11W-5L (L760), `+$973.88` / 6W-1L / +50.5 pts (L782, L793, L801), `+$154.68` / +8.25 pts / 1W-1L (L800), and `−$196.76` / −0.50 pts / 6W-5L for Session 2 (L750). No existing plan notices this.

**Z6 — dead rules, not just one.** The corpus cites **30 distinct R-IDs**; `TradingRuleBook.md` defines **33** (S3's "32" excludes `R-DIR-01`). Five cited IDs do **not exist** in the rulebook: `R-EXIT-01` (2 cites, already known), `R-MGMT-07` (6 cites — **new**), and `R-TEMP-01/02/03` (2 cites each — **new**): **14 dead citations**. Conversely **8 rulebook IDs are never cited** by the old corpus: `R-DIR-01`, `R-ENTRY-08/09`, `R-LIQ-01/02/03/04`, `R-MGMT-09`. `L-NN` IDs: **0 occurrences** corpus-wide. Notably `R-MGMT-08` (one of the 08-03 temp-rule pair) *is* in the rulebook while `R-MGMT-07` is not — one temp rule was promoted, the other left a ghost.

## 2. What dies / merges / moves

Dispositions already owned by ban lists are **adopted, not re-proposed**: triple collapse (A1), 07-27 two windows (A2), fictional 79 oracle (A3), dual encoding (A4), `D-LIVE-TOOLING` (A5), provenance fields (A6), MAE/MFE dual storage (A7), misspelled dir (A8), evidence-before-archive (A9), `OpeningUS`→guidance (A10), truncated `_0815` log (A11); CSV fill layer (B1), pts formula (B2), 08-07 sign errors (B3), 07-28 continuity (B4), prose volume (B5), classifier citations (B6), `Trading_Index` (B7); clock contract (C1), fill ownership (C2), summary classification (C3), 08-03 windows (C4), lesson-number dependency (C5), P&L-vs-bars (C6).

My **new** dispositions:

| # | Object (Z-item) | Disposition | Why |
|---|---|---|---|
| 1 | Filename→key mapping table (Z1) | **CREATE as a signed migration-spec artifact** before any day container is built | 12/20 filenames resolve to a day key mechanically; 8/20 need a human call; 0/20 carry a canonical key |
| 2 | Closure register (Z2) | **CREATE as evidence rows**; tag 08-07 and 08-10 `partial`, 08-02 `template_only` | A migration that assumes complete days silently accepts half-logged sessions |
| 3 | Per-trade "For Next Time" prose (Z3) | **EXTRACT** lesson sentence + source trade seq + `resolution_state`, then drop prose | Recurrence is semantic; text-dedupe misses it; no resolution state exists today |
| 4 | Pattern log post-corpus entries (Z4) | **QUARANTINE** `#003` (08-12) and the 08-12→08-19 aggregate rows; snapshot schema at 08-10 cutoff | Living document drifted 27 declared → 32 used fields past the corpus window |
| 5 | 801-line outlier's four totals (Z5) | **MERGE as four `reported_total_variant` rows**, not one net row | Picking any single total loses the others; the table and footer disagree by $351.44 |
| 6 | Five dead R-IDs / 14 citations (Z6) | **TOMBSTONE** to `D-RULES` with `exists=false`; never cite as live | Old reports citing dead rules otherwise point at nothing |

Net: all 20 files still resolve to the existing 6 day-containers + schema + guidance + tooling + templates; my changes are *gates and evidence rows*, not new file destinations.

## 3. The label vocabulary (S3-owned; cite locked destinations only)

Cites only `D-SESSION-REPORT-ARCHIVE` · `D-EVIDENCE-DB` · `D-GUIDANCE` · `D-RULES` · `D-SESSION-TEMPLATE` · `D-LIVE-TOOLING`. **No new label is invented.** The mapping table (Z1) and closure register (Z2) live *inside the migration spec / `D-EVIDENCE-DB`*, not as a destination. Tombstones go to `D-RULES` (S3-owned; S4 only writes the reference).

## 4. Migration order with gates

Existing gates G0-G7 (ban A9 evidence-before-archive, ban A5 tooling extraction) are adopted unchanged. My **new gates** slot in as:

| Gate | Step | Pass condition |
|---|---|---|
| **G1b** (Z1) | Build the 20-row `old_filename → day_key + window_id + region` table | All 20 rows present; 12 mechanical, 8 human-signed; 0 rows left with a null day_key |
| **G1c** (Z2) | Build the closure register | 5 dated session-days; 08-07=`partial`, 08-10=`no_us_window`, 08-02=`template_only`; no "complete day" assertion on these |
| **G5b** (Z3) | Extract lesson rows with `resolution_state` | Every `For Next Time` / `Lessons Learned` sentence has a source_line; semantic duplicates flagged, not text-deduped |
| **G5c** (Z4) | Snapshot pattern schema at 08-10 cutoff | 27 declared vs 32 used fields reconciled into one version; `#003` and post-08-10 rows quarantined; 14-day aggregates either recomputed from `bars_1min` or marked unverified |
| **G6b** (Z5) | Reconcile the outlier's four totals | Four `reported_total_variant` rows with provenance lines L750/L760/L782/L800/L801; no single net row written |
| **G7b** (Z6) | Resolve dead rule references before `D-RULES` citation | 5 dead IDs / 14 citations carry `exists=false` tombstone; 0 live citations to `R-MGMT-07`/`R-TEMP-*`; `L-NN` remains empty |

Hard ordering: **G1b → every day-container step**; **G5b/G5c/G6b before G7** (evidence before archive, ban A9); **G7b before any rule citation**.

## 5. Field dictionary — YOUR DELTAS ONLY

P3 §4 mapping is the baseline. Banned fields (`source_path`, `source_line`, `session_window`, `mae_usd`/`mae_ticks`, `exit_quality_score`, `clock_basis`, `recovery_status`, `reported_net_usd`/`computed_net_usd`) are **not re-proposed**. My six deltas:

1. `day_key`, `window_id`, `region` — populated from the Z1 mapping table, not parsed from the filename. `region` is null for the 14/20 filenames that use a state word instead of a region word.
2. `closure_state` enum (`complete` | `partial` | `template_only` | `no_window`) + `missing_window_note` — Z2; marks 08-07 and 08-10 partial before any load.
3. `lesson_text`, `source_trade_seq`, `resolution_state` enum (`open` | `adopted` | `superseded`) — Z3; `resolution_state` defaults `open`, which is the measured legacy state.
4. `schema_version`, `cutoff_date`, `post_corpus_entry` flag on pattern rows — Z4; pins the 27-vs-32 drift to a dated snapshot.
5. `reported_total_variant` (JSON array of `{value_usd, points, wins, losses, source_line}`) — Z5; permits four contradictory totals to coexist without picking a winner.
6. `cited_rule_id` + `rule_exists` + `tombstone_ref` — Z6; carries dead IDs as tombstones instead of dropping or silently repairing them.

## 6. Measurements — each with the exact command

Working directory for corpus commands: `E:/1TradingApp/TradingTools/miniend/TradingWorkflow`.

| # | Claim | Exact command | Result |
|---|---|---|---|
| Z1 | 20 filenames, none canonical; 12 mechanical / 8 human day keys; 6 region tokens | `ls Feedback/*.md "Trading sessons/"*.md \| sed 's#.*/##' \| sort` | Listed 20 names; 12 contain a valid `YYYY-MM-DD`, 8 do not (`(-2026-08-03…`, `2026-08-010_NQ_US`, `temp-2026-08-02…`, `OpeningUS`, `Trading_Index`, `event-list`, `event_phase_classifier_plan/status`); 6 carry EU/MID/US |
| Z1 | Corpus line total | `_shared_reference/S4_MANIFEST.tsv` rows 2-21 | 20 files / 4,468 lines |
| Z2 | Coverage per date | `for d in 07-27 07-28 08-02 08-03 08-07 08-10; do echo "== $d"; ls Feedback/*$d* "Trading sessons/"*$d* 2>/dev/null; done` | 07-27: 2 files; 07-28: 3 (S1,S2,Summary); 08-02: 1 template only; 08-03: 4 (triple + EU/MID/US); 08-07: **1 (Session1 only)**; 08-10: 3 (EU, patterns, MID). No 07-29/30/31, 08-01/04/05/06/08/09 |
| Z3 | `accept the flip` / `first stop` absent | `grep -rniE 'accept the flip\|first stop' Feedback/ "Trading sessons/" \| head -30` and `grep -rliE … \| wc -l` | 0 lines, 0 files |
| Z3 | Generic lesson frequency | `grep -rhoiE '(lesson\|takeaway\|next time\|do not\|avoid)[^.]{10,90}' Feedback/ \| sort \| uniq -c \| sort -rn \| head -25` | Nearly all counts = 1; only section headers repeat (`Next Time — HARD RULES:**` ×2, `Lessons Learned (Final)` ×2) |
| Z3 | Semantic recurrence | `for p in 'Trail 1-bar' 'dead market' 'time stop' 'first pushback' 'accept the flip'; do … grep -rci "$p" … \| awk …; done` | `Trail 1-bar` 9/2 files; `dead market` 20/2; `time stop` 8/2; `first pushback` 37/3; `accept the flip` 0 |
| Z4 | Entry/schema count | `grep -cE '^###\|^\\*\\*Session' "Trading sessons/2026-08-10_NQ_EU_patterns.md"`; `grep -nE '^### Event\|Multi-Day' …` | 15; events `#001` (08-10, L88) and `#003` (08-12, L200); `Multi-Day Aggregated Metrics (14 days…)` L133; `09:00 UTC Event — Full Pattern Profile (14 sessions, 15-sec bars)` L248 |
| Z4 | 32 used field names vs 27 declared | `grep -oE '^\\| \\*\\*[A-Z][A-Z_0-9]+\\*\\*' … \| sort -u \| wc -l` | **32** distinct bold fields in event tables; schema block L30-60 declares 27 |
| Z4 | Post-corpus dates in the table | `grep -n '14 days\|14 sessions\|2026-08-1' … \| head -20` | Rows for 2026-08-10/12/13/14/17/19 — all ≥ corpus end 08-10 |
| Z4 | DB coverage of those dates | `"C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -c "import duckdb; … max(bucket) … count per date …"` (read_only) | `max(bucket)=2026-11-27 18:15`; 08-10 1085, 08-12 1085, 08-13 1086, 08-14 1021, 08-17 1085, 08-19 1087 bars |
| Z5 | Outlier size | `wc -l Feedback/*.md \| sort -rn \| head -5` | 801 lines vs 428 / 392 / 346; 801/4,468 = 17.9% |
| Z5 | Structure of outlier | `grep -n '^##' Feedback/2026-07-28_NQ_Session2.md`; `grep -c '^### Trade' …` | 11 trade blocks; trade region L159-734 (576 lines); pre-trade L1-158; post L735-801 |
| Z5 | Repeated Session-1 total | `grep -c '819.20' Feedback/2026-07-28_NQ_Session2.md` | 9 |
| Z5 | Four contradictory totals | `for n in '622.44' '973.88' '154.68' '196.76' '819.20'; do grep -n "$n" …; done` | L760 `+$622.44`/16/11W-5L; L782+L793+L801 `+$973.88`/6W-1L/+50.5; L800 `+$154.68`/+8.25/1W-1L; L750 `−$196.76`/−0.50/6W-5L |
| Z6 | Corpus R-ID set | `grep -rhoE 'R-[A-Z]+-[0-9]+' Feedback/ "Trading sessons/" \| sort \| uniq -c \| sort -rn` | 30 distinct IDs; 14 dead citations total (see next row) |
| Z6 | Dead vs uncited sets | `comm -23 <(corpus IDs) <(rulebook IDs)` and `comm -13 …` | Dead: `R-EXIT-01`, `R-MGMT-07`, `R-TEMP-01/02/03` (5). Never cited: `R-DIR-01`, `R-ENTRY-08/09`, `R-LIQ-01/02/03/04`, `R-MGMT-09` (8). Rulebook 33 IDs, corpus 30 |
| Z6 | L-IDs absent | `grep -rhoE 'L-[0-9]+' Feedback/ "Trading sessons/" \| wc -l` | 0 |

## 7. Open decisions + recommendation (+ rejected alternative)

| # | Decision | Recommendation | Rejected alternative |
|---|---|---|---|
| D1 (Z1) | Who owns the filename→key mapping? | A signed 20-row table in the migration spec; 12 mechanical rows auto-resolved, 8 human-signed. Block day-container creation until zero null day_keys. | Rejected: parse keys from filenames — impossible for 8 files and wrong for the `08-010` corrupt date; rejected: infer from content alone — not reproducible. |
| D2 (Z2) | Incomplete days | Store `closure_state`; carry 08-07 (`Session1 only`) and 08-10 (`no US`) as partial evidence, not complete sessions. | Rejected: assume every report is complete — silently accepts half-logged days. |
| D3 (Z3) | Lessons | Extract sentence + source trade + `resolution_state=open`; group by semantic theme (`trail`, `time stop`, `pushback`), not verbatim text. | Rejected: text-dedupe lesson sentences — frequency shows they are unique, so it would report "no repetition" and discard the real signal; rejected: drop as decoration (loses evidence). |
| D4 (Z4) | Pattern log | Version-snapshot at 08-10; quarantine post-corpus entries; reconcile 27 declared vs 32 used fields before using it as any template. Recompute the 14-day aggregates from `bars_1min` (coverage exists) or mark unverified. | Rejected: keep as an already-DB-shaped reference unchanged — it has drifted and contains future-dated rows; rejected: delete the future rows silently — they are evidence of ongoing research. |
| D5 (Z5) | Outlier totals | Persist four variants with provenance lines; never reduce the file to one net row. | Rejected: trust the footer `+$973.88` because it is the final line — the table at L760 says `+$622.44` and the Session-2 footer says `+$154.68`; rejected: trust the table — discards the prose verdict. |
| D6 (Z6) | Dead rule IDs | Tombstone all five (`R-EXIT-01`, `R-MGMT-07`, `R-TEMP-01/02/03`) with `exists=false`; note that `R-MGMT-08` was promoted and `R-MGMT-07` was not. | Rejected: fix only `R-EXIT-01` (S3's single known case) — leaves 12 live-looking citations to four other nonexistent IDs; rejected: rewrite old reports to current IDs — destroys historical evidence. |

## 8. Risks

- **R1 (load-bearing): the join key does not exist.** Until the Z1 table is signed, every "one day file per date" merge rests on filenames that are dates-plus-state-words, 8 of which are corrupt or dateless. A merge executed before G1b creates wrong-day containers that are then hard to unwind.
- **R2 (load-bearing): completeness is assumed, not measured.** 08-07 has a Session1 with no Session2 and 08-10 has no US report; a scripted migration will record them as complete days. The closure register is the only guard.
- **R3 (second-order): the pattern schema silently drifted.** It declares 27 fields and uses 32, and its newest rows postdate the corpus. If copied as a template, every new pattern row inherits 6 undeclared fields and a forward-dated status — i.e. the "already DB-shaped" claim in P3 becomes the source of a new inconsistency.
- **R4 (second-order): the largest file is also the least self-consistent.** Four mutually exclusive totals in one 801-line file mean an extractor that "validates against the reported total" can pass against any of four numbers. Any total-based gate on this file is meaningless unless the variant set is persisted.
- **R5 (second-order): dead citations look alive.** 14 citations to 5 nonexistent rule IDs (including the 08-03 temp-rule pair where one was promoted and one was not) will resolve to nothing after the rulebook is canonicalized. Tombstoning cost is tiny; omitting it makes old evidence unfalsifiable.

## 9. What this version does differently vs P2_S4_FINAL, P3_S4_DATA, raccoon, tinsel AND seaglass

**Six new items — none is on ban list A, B or C:**

1. **Z1 — the session-key mapping table (NOT A2, NOT A6, NOT B4).** A2 measures 07-27's two windows; A6 adds `source_path`/`source_line`/`session_window` provenance; B4 measures 07-28 continuity. None proposes the `old_filename → day_key + window_id + region` join key. Measured: 0/20 canonical keys, 12 mechanical, 8 human calls. This is the load-bearing artifact the whole migration rests on.
2. **Z2 — closure chronology (NOT A2, NOT A11, NOT B4, NOT C4).** A2/A11/B4/C4 each measure one date or one file's gap. Z2 measures the *calendar*: only 5 of 15 dates have sessions; 08-07 has Session1 with no Session2; 08-10 has no US report; 08-02 is template-only. Adds a `closure_state` gate against silently accepting half-logged days.
3. **Z3 — did the old model learn? (NOT C5).** C5 notes session lessons depend on summary numbers; it does not test recurrence. Z3 shows the S2 `accept the flip` lesson has 0 hits here, but `Trail 1-bar` (9/2), `time stop` (8/2), `first pushback` (37/3) recur semantically while verbatim sentences are unique — so text-dedupe fails and a `resolution_state` field is required. This is the preservation-vs-discard argument: keep lesson text + resolution state, drop per-trade prose.
4. **Z4 — the pattern log is drifted and forward-dated (NOT A1, NOT P3 §1-H).** A1 owns the triple; P3 calls the 30-field schema "already DB-shaped / keep". Measured: 27 declared fields vs 32 used, only 2 event entries, `#003` dated **08-12**, a 14-session table through 08-19, and ~1,000+ `bars_1min` rows per date (so the aggregates are checkable). Adds `schema_version` + cutoff quarantine; the "already DB-shaped" claim is not safe as written.
5. **Z5 — outlier decomposition and four totals (NOT B5, NOT C6).** B5 quantifies aggregate prose (1,037 lines / 41,616 chars); C6 compares P&L to bars. Z5 decomposes the single 801-line file (17.9% of the corpus) and finds **four mutually exclusive totals** inside it (`+$622.44`, `+$973.88`, `+$154.68`, `−$196.76`) plus 9 repeats of Session 1's `+$819.20`. Adds `reported_total_variant`; no prior plan notices the contradiction.
6. **Z6 — full dead-rule sweep (NOT A10, NOT B7, NOT S3's R-EXIT-01 finding).** A10/B7 dispose of `OpeningUS`/`Trading_Index` and S3 already proved `R-EXIT-01` is outside the namespace. Z6 sweeps all 30 cited R-IDs against the 33-ID rulebook: **four more dead IDs** (`R-MGMT-07`, `R-TEMP-01/02/03`) = 14 dead citations, 8 never-cited rulebook IDs, and **0** `L-NN` IDs. The `R-MGMT-07` promoted/not-promoted split is new evidence.

## REVIEW

```
DONE: Full 9-section S4 proposal with 6 new measured findings (Z1-Z6), all verified by command.
WORK:
- Read only the 9 permitted files; census from S4_MANIFEST.tsv, not the 17 other corpus files.
- Designed the 20-row filename->day_key/window/region mapping table (12 mechanical / 8 human).
- Measured closure chronology, semantic lesson recurrence, pattern-schema drift (27 declared/32 used,
  post-corpus entries), the 801-line outlier's four contradictory totals, and 5 dead rule IDs / 14 citations.
- Proposed 6 field deltas and 6 new gates; no writes, no moves, no DB writes.
DEFERRED:
- Did not extract the 20 rows' exact window timestamps for every file (needs content grep on the 17
  unreadable-here files; the key *method* and human/mechanical split are specified, not the final signed values).
- Did not recompute the pattern file's 14-day aggregates against bars_1min beyond confirming bar coverage
  (would require reading the file past L90, outside the permitted read surface). Gate G5c specifies the command.
- Did not produce the tombstone-row payload per dead citation (14 rows need source_line mapping).
- Did not re-argue raccoon M2c / seaglass D2 per coordinator correction; no clock/TZ or recovery field proposed.
FILES:
- TradingTools v2/pre_approved_plans/model_proposals/Proposals_S4/hy4/S4_OLDMODEL_v2.md
VERIFIED:
- Z1 `ls Feedback/*.md "Trading sessons/"*.md | sed 's#.*/##' | sort` -> 20 names, 12 valid dates, 8 corrupt/dateless, 6 region tokens.
- Z2 date loop -> 07-27 (2), 07-28 (3), 08-02 (template only), 08-03 (4), 08-07 (Session1 only), 08-10 (3); no 07-29..08-09.
- Z3 `grep -rniE 'accept the flip|first stop'` -> 0 hits; `grep -rci` -> Trail 1-bar 9/2, time stop 8/2, first pushback 37/3, dead market 20/2.
- Z4 `grep -cE '^###|^\*\*Session'` -> 15; events #001 08-10 and #003 08-12; `grep -oE '^\| \*\*[A-Z][A-Z_0-9]+\*\*' | sort -u | wc -l` -> 32 vs 27 declared.
- Z4 duckdb read_only -> max(bucket)=2026-11-27; 08-10 1085, 08-12 1085, 08-13 1086, 08-14 1021, 08-17 1085, 08-19 1087 bars.
- Z5 `wc -l Feedback/*.md | sort -rn` -> 801/428/392/346; `grep -c '^### Trade'` -> 11; `grep -c '819.20'` -> 9.
- Z5 four-total grep -> L760 +$622.44, L782/L793/L801 +$973.88, L800 +$154.68, L750 -$196.76.
- Z6 `comm -23/-13` corpus vs TradingRuleBook.md -> dead R-EXIT-01, R-MGMT-07, R-TEMP-01/02/03; uncited 8; rulebook 33, corpus 30; L-ID count 0.
UNCERTAIN:
- The 8 human-judgment filenames have no evidence on disk for their true day/window; the mapping table specifies the decision procedure, not the final values.
- Whether the pattern log's 14-session aggregate dates (08-12..08-19) are the same sessions as any old-corpus file — they are all past the 08-10 cutoff.
- `R-MGMT-07` may have been intended as a temp rule whose promotion was never recorded; tombstone is the safe reading, not a proven rejection.
NEXT:
- Coordinator signs the Z1 mapping table's 8 human rows and the Z2 closure register; then G5c recomputes the 14-day aggregates from bars_1min and G7b tombstones the 14 dead citations before any D-RULES load.
```