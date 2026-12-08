# Tinsel Alpha S1 Proposal — Structure Contract v2

> **Author:** Tinsel Alpha (opencode worker, general-purpose)
> **Date:** 2026-12-06
> **Section:** S1 SKELETON — the keystone
> **Basis:** P2_S1_FINAL.md + P3_S1_DATA.md + P2_POLISH.md + P2_SECTION_MAP.md + SIMILAR_DATA_STRUCTURES.md (one representative per group) + raccoon format reference
> **Rule:** Plans only. No file moves. No DB writes. Originals in `pre_approved_plans/` untouched.

> **What this version changes most:** corrects the build order (labels/template/schema *before* S1 migration), names the two-database reality instead of a vague `perf.db`, adds an explicit CSV→DB import step for the 504 grid rows the raccoon draft never migrates, preserves the 6 window section-packages verbatim under a path-reference gate, and replaces "verify before next step" with a measured Phase-0 freeze, per-step gates, a naming validator, and a delete-soak with rollback. See §9.

---

## 1. The Tree (v2)

```
TradingTools v2/
+-- rules/            # D-RULES — single source of truth for rules & stable references
|   +-- TradingRuleBook.md          # 1079 lines; ONE census after M4 (28/31/32 resolved)
|   +-- TradingRuleBook-index.md    # 169 lines; scenario cheat-sheet block dies (§3a)
|   +-- Daily_Events_UTC.md         # 212 lines; ASCII map dies, table stays
|   +-- OBV_MFI_RuleBook.md         # 80 lines; status enum added, evidence → DB refs
|   +-- query-catalog.md            # SQL reference (named explicitly, not implicit)
|   +-- perf.db.schema.md           # legacy-schema doc — see DB note below
|   +-- trading-reference.md        # POINTER STUB with expiry (§5), dies after grep-clean
|   +-- trade-analysis.md           # REDUCED to field pointer; unique 35% → guidance/
+-- guidance/         # D-GUIDANCE — methodology citing rules by R-ID, never restating them
|   +-- README.md                   # admission test + why the folder exists (created first)
|   +-- (populated ONLY from trade-analysis.md unique ~35% and S3-labelled methods)
+-- reference/        # D-REFERENCE — stable lookup data; admission test in §1.1
|   +-- pattern-log.md              # pattern schema (S2 §2) — the ONLY initial file
+-- session/          # D-SESSION — exactly ONE session store
|   +-- template/
|   |   +-- session_template.md     # ONE canonical 8-section template (frozen AFTER S2/S3, §4)
|   |   +-- pre-session_prep.md     # from 11-24_trading_prep_9_10am.md (only prep artifact)
|   +-- YYYY-MM-DD_NQ_<window>.md   # current reports ONLY (count by glob, §5-D6; 3 named, 5 claimed)
|   +-- archive/
|       +-- REPORT-OLD/             # 07-27..08-07 Feedback (11 files) — original names kept
|       +-- REPORT-UNSTRUCTURED/    # 08-03/08-10 group — one survivor per md5, all slots in manifest
|       +-- UNCLASSIFIED/           # event_phase_classifier_*.md + 2 .py measurers (§5-D5)
+-- evidence/         # D-EVIDENCE-DB (files) — machine output, re-derivable; DB is canonical
|   +-- findings/     # source JSONs staged here, then imported; cold-retained one cycle (§5-D7)
+-- tooling/          # D-TOOLING — code (added; missing from P2_S1 tree, flagged P2_POLISH §1)
|   +-- shared/       # scripts/shared/ (41 files)
|   +-- shared_features/  # scripts/shared_features/ (77 files)
|   +-- charttools/   # scripts/charttools/ (76 files)
|   +-- query-ai/     # scripts/query-ai-scripts/ (5 files: 4 .py + 1 .md)
|   +-- windows/      # 6 section-packages PRESERVED VERBATIM (see §1.2 — do not flatten in S1)
|       +-- 07-09am_open/  09-10am_open/  10-11am_open/
|       +-- 11-12am_open/  12-1pm_open/   1-230pm_open/
+-- index/            # D-DOCS
|   +-- Trading_Index.md            # rewritten AFTER dead refs fixed; DB-only columns leave (§3a)
|   +-- event-list.md               # ONLY if it is a doc index (§5-D1 content test — else merges/dies)
+-- data/             # D-EVIDENCE-DB (stores) — see DB note below; never a dumping ground
|   +-- replaydata.duckdb           # RAW ETL source, READ-ONLY (bars_*_raw + views); never written
|   +-- global_processed.duckdb     # PROCESSED store tools/charts read (bars, sessions, window_catalog)
|   +-- perf.db                     # LEGACY only; schema measured (M16) before any copy decision
+-- _plan/            # this plan's output (01..13); 13_STRUCTURE_CONTRACT.md survives, rest tombstoned
    +-- manifests/    # NEW: pre/post inventories, md5 matrix, survivor map, validation logs (§8)
```

**Skills stay OUTSIDE the tree** (`.hermes/skills`: miniend, raccoon-coach, daily-events). S1 creates no skill copies; §4 moves skill *references*, never skill files.

**Out of perimeter (declared, not silently dropped):** project-root `AGENTS.md`, `opencode.json`, `.opencode/team/`, `architecture/` and the scripts *outside* `TradingTools v2/` are not moved by S1. Any path from inside the tree pointing at them is recorded in the M15 reference census before a move. The raccoon tree pretends `TradingTools v2/` is the whole world; S1 must state its fence or the first move breaks a root-relative link.

### 1.1 Admission tests (why `guidance/` and `reference/` are not empty-folder traps)

An empty folder is not design — git does not even track one. A file enters:

- **`guidance/`** only if it teaches *how to apply* a rule and cites it by `R-ID` (no restated rule text). Founder file is `guidance/README.md` stating that test; content lands only after the S3 label pass and the `trade-analysis.md` unique-35% extraction (M26).
- **`reference/`** only if it is stable lookup data with no date and no session slot (pattern schema today). A dated or session-shaped file belongs in `session/`; a derived file belongs in DB/`evidence/`.
- **`rules/`** only if it *is* a rule or a normative reference for one. Anything else filed there re-creates the original misclassification that §7-R1 warns about.

### 1.2 The window dirs are section-packages, not loose scripts

P3_S1 §1 measured 493 non-pyc files across the 6 `*_open` dirs (29–142 each), each dir internally `run_section.py` + `section.meta.json` + `pipelines/` + `renderers/` + `render_parts/` + `chart/` + `findings/` + `tools/` + `docs/` + `tests/`. Flattening them into `tooling/` in S1 would destroy the per-window entrypoint. **S1 decision: transplant each package byte-for-byte under `tooling/windows/<window>/`, internal layout untouched.** Deduplication across packages (AST/token similarity, M12/M19) is an S5 decision taken *after* the transplant, with the M15 path-reference gate passed — never during the move itself.

### 1.3 Two databases, two jobs (correcting the raccoon `data/` block)

Per project law (AGENTS.md): `replaydata.duckdb` is the RAW source — read-only, `bars_{1sec,5sec,15sec,1min}_raw` + `l2_snapshots_1sec_raw`, `_raw`-less names are views. `global_processed.duckdb` is the PROCESSED store (`bars`, `sessions`, `window_catalog`), rebuilt by `tools/migrate_bars.py --write`, verified `--check`. The raccoon tree lists only `replaydata.duckdb` + `perf.db` and implies one undifferentiated store — copying that into a schema would miswire every later section. **S1 names both stores, forbids writing to raw, and treats `perf.db` as legacy-until-measured (M16): no copy, no import, no deletion until its tables/row-counts are inventoried against the two DuckDBs.**

---

## 2. Naming Rules (tightened — validator-ready)

Base rules from P2_S1 §2 stand. What follows makes them enforceable and adds the forbidden patterns the corpus actually exhibits:

- **Session report:** `YYYY-MM-DD_NQ_<window>.md`, UTC date, `<window>` = `EU` or `HHMM-HHMM`.
  Validator: `^\d{4}-\d{2}-\d{2}_NQ_(EU|\d{4}-\d{4})\.md$` plus a real-calendar-date check (kills `2026-08-010`).
- **Reference/rule doc:** `<topic>.md`, lowercase-hyphen, no date, no spaces.
- **Evidence file:** `<type>_<YYYYMMDD>_<HHMMSS>.<ext>` for *new* outputs. The 54 legacy findings keep source names (`2026-07-30_event_data.json`); the manifest maps old-name → DB row, so renaming history is never required to import it (§5-D7).
- **Lessons are not files.** S8 inside the session report, always.
- **R-IDs are never reused.** A retired rule keeps its ID with a `RETIRED` tombstone line (R-MGMT-07, §5-D8). Reusing an ID silently rewires every citation.
- **Archive files keep their original core name** (folder carries the status). Renaming `2026-08-10_NQ_EU.md` to a survivor name destroys the slot provenance the §3c manifest exists to preserve.
- **Forbidden patterns (migration-blocking):** leading `(-` or stray punctuation (`(-2026-08-03_NQ_template.md`); extra-0/typo dates; spaces or the `Sessons` typo in any *new* path (`Old TradingSessons/`, `Trading sessons/` die as names even where content survives); uppercase topic docs; `ET` anywhere in a filename or body (UTC-only); `_v2`/`_final`/`_new` suffixes (status lives in the folder, not the name).
- **Window dirs keep their existing names** (`07-09am_open` …) until a code grep (M15) proves no entrypoint hardcodes them. Renaming for tidiness is how a package stops running.
- **Case:** Windows filesystems are case-insensitive — two names differing only by case are one file. The manifest check (§8) asserts no case-only collisions in the target tree.

---

## 3. What Dies (content + files + data-quality)

### 3a. Content-level deletions (inside surviving files)

| What dies | Why | Source |
|---|---|---|
| Blank "key levels" blocks, placeholder "rules checked" lines (11-24 EU) | Empty scaffold | P2_S1 §3 |
| Prediction outcome blocks duplicating the trades table | DERIVED-COPY | P2_S1 §3 |
| Session summary metrics/narrative/scorecards (11-24, 11-25) | DERIVED-COPY, stated up to 3× | P2_S1 §3; P3_S1 §3 |
| "Pause playback" footers | PROCESS.TODO-MARKER | P2_S1 §3 |
| Inherited-doctrines master table (both 11-24 files) | Merged into rulebook | P2_S1 §3 |
| ASCII visual map (`Daily_Events_UTC.md:29-130`) | Restates table at `:9-25` | P3_S1 §3 |
| Scenario cheat sheet (`RuleBook-index.md:47-60`) | Restates IDs at `:10-43` | P3_S1 §3 |
| One-bar/bar-close rules (`trading-reference.md:18-20`) | Dup of R-ENTRY-01/03 | P3_S1 §3 |
| Level-1 questions (`trade-analysis.md:33-49`) | Restate rulebook fields | P3_S1 §3 |
| Split Visual + Characteristics fields | MERGE into one description (~25 lines/rule ×31) | P3_S1 §2 |
| Stored derived values (`duration_min`, tick/P&L recomputes) | Recompute from source; already wrong 10/10 | P3_S1 §2/§5 |
| ET time literals (`trading-reference.md:28,127` `20:30 ET`) | UTC-only law | P3_S1 §2/§5 |
| `section.meta.json` census/stages/chart blocks as *stored text* | DB-ONLY (§3, P3_S1 §2) | P3_S1 §2 |
| Format defects: leading `ver `, eight `\|\|` rows (index `:1,:33-40`); `Very  ow`, stray `/` (Daily_Events `:25-26`) | Corrupt literals — fix by lookup against source, never by guessing a token | P3_S1 §5 |

*Preserve-literals caution:* a defect is repaired only where the correct literal is recoverable from the surviving twin/table. Where it is not, the line is tombstoned in the manifest, not silently "fixed". Never "fix" a token that fails a stated format by inventing its replacement.

### 3b. File-level deletions (entire files, each after its gate in §4)

| What dies | Why / gate |
|---|---|
| 11_25 `template_NQ_EU_*` report *content* | Reports wearing a template's name; originals exist (P2_S1 §3) |
| 11_25 patterns event entries + 14-day aggregates | Re-derivable from `replaydata.duckdb` (P2_S1 §3) |
| `trading-reference.md` rule content | 65% dup of rulebook → pointer stub first, file dies at stub expiry (§5-D3) |
| One copy per byte-identical group (md5 `dc7778c7`, `d659ac7f`, triple `4a827785`) | Survivor mapping recorded in `_plan/manifests/` *before* deletion (§3c) |
| The 7 non-canonical findings key-sets as *files* | Collapsed to 1 DB schema; source files cold-retained one cycle, then die (§5-D7) |
| `.pyc` / `__pycache__` (262 files under `scripts/`) | Machine-generated — delete only where a matching `.py` source exists (M19) |
| Misnamed source folders (`Old TradingSessons/`, `Trading sessons/`) | CSVs/reports migrate to DB/`session/`; the typo'd names die with the folders (§4, last step) |
| 21 plan documents after rebuild | `13_STRUCTURE_CONTRACT.md` survives; the rest die only after §8 validation passes |
| Old source folders | Die at the delete gate (§4 step 13), after the soak — not at validation |

**Explicitly NOT dying in S1:** the 12 NinjaTrader CSVs (504 rows) — their *rows* migrate to DB (§4 step 9); the files then cold-retire with findings. No CSV is deleted on the strength of an index that holds only 17 rows.

### 3c. Data-quality deletions (P3_S1 §5 — absent from P2_S1)

| What dies / is quarantined | Why |
|---|---|
| `2026-08-010_NQ_US.md` slot | Extra-0 corrupted date; content is the unfilled template |
| `(-2026-08-03_NQ_template.md` slot | Same md5 `4a827785` triple — one survivor, three slots mapped |
| Third slot `2026-08-10_NQ_MID.md` | Same triple; survivor keeps ONE slot name, other two recorded as aliases in manifest |
| `R-EXIT-01` citations (`Trading_Index.md:42`, `08-10_EU:161`) | No such rule in book or index — dead ref; tombstone, do not invent a rule to justify it |
| `TradingRuleBook-template.md` citations (`RuleBook.md:11,1079`; index `:4`) | File absent from root — dead ref; remove or point at the surviving template, per M20 census |
| 11_24 archive's 8 uninventoried files | **Disposition unknown** — inventoried by md5/name in Phase 0 (M23) before any deletion is even proposed |

Every §3c deletion records: survivor path, dead path(s), md5, size, and the gate number that authorised it. A deletion without a manifest row does not happen.

---

## 4. Migration Order (with gates, owners, and rollback)

**Sequencing correction.** P2_POLISH §2 fixes the build order **S3 label pass → S2 template build → S5 disposition/schema → S4 flatten → S1 migration → S6 skill trims**, and notes S1 building its template (old step 3) *before* the label pass is backwards. This plan therefore splits S1 into a folder-only Phase A (safe early) and the migration Phase B (after template + schema freeze). The raccoon draft migrates reports at step 5 on a template frozen at step 4 with no label pass — that order is rejected here.

**Global rules:** copy, never move, until the delete gate. Every step writes its output to the manifest. `git status` is captured at Phase 0 and before the delete gate (tracked files have a baseline; untracked targets get a `cp "$f" "$f.orig"` pre-overwrite copy in the same command).

| # | Step | Owner | Gate to proceed |
|---|---|---|---|
| 0 | **MEASURE & FREEZE.** Full manifest (path/size/md5, both trees); M1–M26 (§6); snapshot/`git status`; M15 path-reference census; lock label vocab vintage (SECTION_MAP §5) | S1 | G0: manifest saved, counts reconciled, vocab pinned. No folder created before G0 |
| 1 | **Schema first.** S5 designs D-EVIDENCE-DB schema + writer (findings 7→1, CSV 23-col, raw-vs-processed split §1.3). S1 creates `evidence/` + `data/` folders only | S5 owns, S1 hosts | G1: target schema reviewed; `note` nullable; derived fields marked recompute-on-read |
| 2 | **Template freeze.** S3 labels → S2 builds the 8-section template + `pre-session_prep.md`; activate dormant `REPORT.*` labels (S2 §§4/5/7/8) | S3→S2 | G2: every cited R-ID resolves; zero dormant labels left unmapped |
| 3 | Build empty target folders (incl. `tooling/`, `manifests/`, `UNCLASSIFIED/`) + `guidance/README.md` admission test | S1 | ls matches §1 exactly |
| 4 | Copy rules set into `rules/`; apply §3a content deletions here (ASCII map, cheat sheet, dup rules) | S1 (+S3 labels) | G3: M4 census = one number everywhere; M9 zero unresolved R-IDs in `rules/` |
| 5 | Migrate CURRENT reports into `session/`; strip §3a; backfill machine fields from DB/grids, human fields marked per §5-D4 (never fabricated) | S1 (+S2) | G4: 8 sections present; every mandatory field filled or `NOT-RECOVERABLE`; naming validator (§2) passes |
| 6 | Migrate OLD reports into `session/archive/`; one survivor per md5 group; classifier md+py → `UNCLASSIFIED/` | S1 (+S4) | G5: survivor map complete (every dead slot → survivor); M23 11_24-archive disposition recorded |
| 7 | Reduce `trading-reference.md` → pointer stub; extract unique 35% → `guidance/`; `trade-analysis.md` → field pointer | S1 (+S3) | G6: 13 unique blocks located (M26); stub carries expiry + grep-clean condition |
| 8 | Copy `findings/` (54) + verify per-file JSON parse and key-set census | S1 (+S5) | G7: M6/M18 resolved (54 vs 45 explained; 7 key-sets enumerated) |
| 9 | **Import grids + findings to DB.** 12 CSVs / 504 rows + 54 findings → D-EVIDENCE-DB; per-row disposition migrated/duplicate/excluded-with-reason | S5 writer, S1 hosts | G8: row reconciliation §8 passes; duration/P&L recompute mismatch count recorded (expect ≠0 vs stored) |
| 10 | Move code into `tooling/` (shared, shared_features, charttools, query-ai); windows transplanted **verbatim** to `tooling/windows/` | S1 (+S5) | G9: M15 zero unresolved old-path references *after* transplant; M19 entrypoints intact; `.pyc` deleted only with source present |
| 11 | `reference/pattern-log.md` lands; `event-list.md` resolved per §5-D1 | S1 (+S2) | File present, admission test (§1.1) recorded |
| 12 | Rewrite `Trading_Index.md` → `index/` (dead refs fixed first); trim 3 skills LAST, global location, anchors checked | S1 (+S6) | G10: M22 anchor guard — every skill-referenced path resolves; skills still global, no copies |
| 13 | **Full §8 validation**, then **delete gate**: old folders + 21 plan docs (keep 13) removed; evidence sources cold-retire | S1 | G11: all §8 checks pass + manifest sign-off. **Rollback remains possible until here** — snapshot from step 0 is the restore point |

**Why the delete gate is last and separate:** the raccoon draft deletes old folders one step after validation. Validation passing on the *new* tree does not prove the *old* tree is dispensable (a missed 11_24-archive file, a grid row with no disposition). Delete is its own signed step against the survivor/disposition manifest, after a soak in which the copied tree has been opened and run (window entrypoint smoke, §8).

---

## 5. Open Decisions — Resolved (with rejected alternative + revisit trigger)

| # | Decision | **Resolution** | Rejected alternative / revisit when |
|---|---|---|---|
| D1 | `event-list.md` placement (listed in both `rules/` and `index/`) | **Content test:** if it enumerates event *times*, merge into `Daily_Events_UTC.md` (rules) and the file dies; if it enumerates *documents*, it lives in `index/`. M14 measures which. | Raccoon asserts `rules/` unmeasured. Revisit only if content is genuinely both — then split, do not double-home |
| D2 | `tooling/` folder | **Add it**, structure per §1 (incl. verbatim windows §1.2) | Absence is not an option: S5 already routes there (P2_POLISH §1) |
| D3 | `trading-reference.md` (09) final form | **Pointer stub with expiry:** stub holds R-ID pointers + the merge record; file dies when a repo-wide grep shows zero inbound references. No indefinite stub | Full-delete breaks inbound links; permanent thin-wrapper becomes a second rulebook. Revisit at stub-expiry grep |
| D4 | Backfill of rebuilt current reports | **Backfill machine fields only** (MAE/MFE, OBV/MFI, exit quality, violations) from `bars_1min`/grids where M16 proves the columns exist. **Lessons (S8) are human-only — never backfilled/fabricated.** Unrecoverable mandatory fields get the literal marker `NOT-RECOVERABLE` + manifest reason, never a blank (blank reads as "not yet done", marker reads as truth) | Leave-empty (hollow new format, P2_POLISH §3) and full-backfill (invented lessons) both rejected |
| D5 | `event_phase_classifier_*.md` (+ 2 `.py` measurers in `Trading sessons/`) | **Quarantine:** `session/archive/UNCLASSIFIED/`, manifest-flagged, examined in S4. Unexamined content is never classified, but it also does not stay "in place" outside the final tree | Raccoon leaves them in place — then the final tree has a hole. Revisit at S4 disposition |
| D6 | 5 current reports (S1) vs 3 named (S2) | **Definition, then count:** "current" = files directly under `session/` matching the §2 validator, excluding `template/` and `archive/`. M13 lists them by name; the count is whatever the glob returns — never asserted in advance | Asserting 5 (or 3) unmeasured. The glob *is* the answer |
| D7 | 54 findings files after DB import | **DB canonical, files cold-retained one cycle** under `evidence/findings/`, then deleted at the delete gate if G8 reconciliation still passes. 7 key-sets → 1 schema, `note` nullable (8-file variant lacks it) | Immediate delete loses the only pre-import record if the import is wrong; permanent retention keeps a rival store. 54-vs-45 count explained by M18 first |
| D8 | `R-MGMT-07`; dormant `REPORT.*`; 9th section | **R-MGMT-07: verify in appendix, then RETIRE + tombstone** (never reuse ID). **REPORT.* activated** when the S2 template freezes (G2). **9th section: drop as a block, tombstone its labels** — append-only vocab, drop blocks never labels (P2_POLISH §3) | Silent broken refs tree-wide (P2_POLISH §6-R1) |
| D9 | D-EVIDENCE-DB ownership | **S5 owns schema + writer; S1 owns folders + migration.** Named here so step 1 of §4 cannot be skipped | Unowned store (every other section dumps into it, P2_POLISH §2) |
| D10 | DB files in `data/` | **Both DuckDBs named with roles (§1.3); `perf.db` legacy-until-measured (M16).** Raw is read-only; processed is the read path; rebuild path (`tools/migrate_bars.py`) recorded in `perf.db.schema.md`'s successor doc | Raccoon's undifferentiated `replaydata + perf.db` block |
| D11 | Standalone lesson files | **Do not create.** Lessons live in S8 | Parallel-store problem returns |
| D12 | Pre-session prep | Keep as `session/template/pre-session_prep.md` (only prep artifact) | — |
| D13 | Skill placement | **Global (`.hermes/skills`), references in-tree, never duplicated** (P2_POLISH §2). Final tree paths frozen *before* S6 trims, or the anchor guard is meaningless | Copying references into skills (two truths, both stale) |
| D14 | `guidance/` initial population | `README.md` admission test first (§1.1); content only from verified unique-35% extraction (M26) | Pre-populating from unlabelled sources re-creates `trading-reference.md` under a new name |

---

## 6. What Must Be MEASURED Before Building (M1–M26, with pass thresholds)

Phase 0 (step 0) produces every baseline below; later gates re-run the starred ones. "Pass" is stated now so a measurement cannot be quietly redefined after the fact.

| # | Measurement | Baseline (known) | Pass threshold |
|---|---|---|---|
| M1 | Top-level + per-node inventory (`ls -la`, counts by node/extension) | 94 TradingWorkflow; 11_24 14; 11_25 12; 796 non-pyc scripts | Manifest saved; every file has exactly one §1 target or an explicit UNCLASSIFIED row |
| M2 | md5 matrix, 08-10 group | Triple `4a827785` (5106 B) + pairs `dc7778c7`, `d659ac7f` | Every group: 1 survivor, all slots mapped (§3c) |
| M3 | md5 matrix, 08-03 group incl. template pair | Pair identity reported, group incomplete | Same as M2 |
| M4 | Rule census: frontmatter vs `### R-` headings vs index rows | 28 vs 31 vs 32 | **One number** in all three places; ID-by-ID delta listed (in-index-not-book and vice-versa) |
| M5 | `Trading_Index` recompute (all 17 rows: duration, ticks, P&L vs grid) | duration wrong 10/10 sampled | Mismatch count *per field* recorded; stored values never copied as truth |
| M6 | Findings key-set census + per-field null/missing counts | 7 key-sets (14/14/8/6/1/1/1); ~8 lack `note` | 1 target schema; nullable fields chosen from counts, not guessed |
| M7 | File counts by node/extension, pre-tree | §1 numbers above | Post-tree counts reconcile to manifest ± documented deletions only |
| M8 | CSV reconciliation | 389 (Old) + 31 (11_24) + 84 (11_25) = **504 rows** vs Index 17 | Every one of 504 rows: migrated / duplicate-of-X / excluded-with-reason. 17 is a *selection*, not a total — equality is NOT required (§7-R5) |
| M9 | R-ID resolution: every cited ID → rulebook heading | `R-EXIT-01` unresolved | **Zero unresolved** (tombstones count as resolved-with-retirement) |
| M10 | Skill line counts + reference-path inventory | 3 skills, unmeasured | Lines recorded vs 200-line *proxy*; anchor paths listed for G10 |
| M11 | Backfill feasibility per current report: MAE/MFE + OBV/MFI columns exist per bar? at what grain? | P2_POLISH §5 asks; unanswered | Column-level yes/no per field → drives D4; absent column ⇒ `NOT-RECOVERABLE`, not a blank |
| M12 | Scripts clone census (AST/token similarity, 493 window `.py`) | 1 exact-hash pair baseline | Similarity report saved; dedup deferred to S5 (§1.2) — measurement only in S1 |
| M13 | Current reports **by name** (S1 says 5, S2 names 3) | 3 named: 11-24 EU, 11-24 0900-1000, 11-25 EU (+2 sub-windows) | Glob result (§5-D6) listed; discrepancy explained file-by-file |
| M14 | `event-list.md` actual location + content type | Location disputed (rules/ vs index/) | Content class recorded → D1 test fires mechanically |
| M15 | **Path-reference census:** every hard/relative reference to old paths (`TradingWorkflow/`, `scripts/`, `testing_trading-*`, typo'd folders) in code, skills, docs | Unmeasured — *the* move-breaker | Counted before step 3; **zero unresolved after step 10** (G9) |
| M16 | **DB inventory:** tables/views + row counts in `replaydata.duckdb`, `global_processed.duckdb`, `perf.db`; `max(bucket)` for NQ re-queried (never a remembered date — AGENTS.md law); perf.db overlap vs the DuckDBs | perf.db role assumed, never measured | Schema map saved; perf.db copy/import/delete decided from data (D10) |
| M17 | CSV header proof: all 12 files share the 23-col header? header-row hash + per-file row counts | "Same header" asserted (SIMILAR §4) | 12/12 header hashes equal (or exceptions listed); per-file counts sum to 504 |
| M18 | Findings recount: 54 files vs `45 .json` by glob | 54 (P2_S1) vs 45 (P3_S1 §1) | Extension breakdown explains 9; G7 needs this number settled |
| M19 | Window package census: 6× `run_section.py` + `section.meta.json` present? py/json/md/meta split of 493; `.pyc`↔`.py` pairing for 262 caches | 493 non-pyc; 262 pyc | Entrypoints confirmed; no `.pyc` deleted without a `.py` sibling |
| M20 | Dead-reference census: markdown links + file citations (`TradingRuleBook-template.md` ×3) + R-ID citations repo-wide | ≥3 known dead refs | Zero unresolved at G11; each fix is point-at-survivor or tombstone |
| M21 | Filename/content defect census: validator failures (§2), `ET` literals, `‖` rows, typo dates | §3c list | Zero validator failures in the *target* tree at G11 |
| M22 | Skill reach baseline: lines (M10) + time-to-resolve each referenced path under the anchor guard | 5-turn reach is S6's governing target | Baseline timed now; G10 re-times after trims. 200 lines is a proxy, reach governs (P2_POLISH §1) |
| M23 | 11_24 archive: 8 files inventoried (name/md5/content class) | **Never inventoried by any prior plan** | Each file has a §1 target or UNCLASSIFIED row before step 6 |
| M24 | Template-pair diffs beyond md5: for non-identical near-twins, line-diff size | Pairs are byte-identical (md5-known) | Survivor choice justified by diff, not md5 alone, where hashes differ |
| M25 | Rollback baseline: `git status` (tracked vs untracked), tree size, snapshot location | Unmeasured | Restore-from-snapshot rehearsed in a temp copy during §8 |
| M26 | `trading-reference.md` unique-block extraction: the 13 blocks, their line ranges, destinations | 65% dup ⇒ ~64 unique lines of 183 | Every unique block has a destination (rulebook R-ID or guidance file) before D3 stub |

---

## 7. Risks

**R1 — Misclassification at step 0 poisons the whole tree (load-bearing).**
Top-level counts already disagree across plans ("4 dirs + 5 docs" vs listing 3+6; findings 54 vs 45). One misclassified item makes every downstream target wrong. *Mitigation:* G0 manifest + M1/M18 before any folder exists; the tree (§1) is amended from the manifest, never the reverse.

**R2 — Stored derived data is already wrong; copying it canonises the error (top data risk).**
`duration_min` wrong 10/10; rule census 28/31/32. If the DB schema imports stored values, later validation passes against fiction. *Mitigation:* M4/M5 are hard gates (G3/G8); derived fields are recompute-on-read; mismatches are reported, never silently normalised.

**R3 — Sequencing: migrating onto an unfrozen template/schema.**
Copying reports (old step 5) before S3 labels and the S5 schema freeze means re-migrating when they land. *Mitigation:* §4 Phase A/B split — folders early, migration only after G1+G2.

**R4 — Moves break hardcoded paths (windows & skills).**
493 window files and 3 global skills reference old locations. A transplant that "succeeds" while entrypoints point at ghosts is the likeliest silent failure. *Mitigation:* M15 census, G9 zero-unresolved, §8 entrypoint smoke, M19 package census.

**R5 — Forcing false equalities in reconciliation.**
504 CSV rows ≠ 17 Index rows ≠ 23 session-table rows, and that is not prima facie an error — the Index is a selection. Demanding equality would fabricate rows or delete real ones. *Mitigation:* per-row disposition (M8), not totals-matching.

**R6 — Backfill invents content.**
Machine fields can be recomputed; lessons/violations judgement cannot. A backfilled S8 reads as history and poisons later analysis. *Mitigation:* D4 — machine-only backfill, `NOT-RECOVERABLE` markers, human fields stay human.

**R7 — Survivor deletion erases provenance.**
Deleting two of three md5-triple slots loses *which session dates* the survivor stood for — fatal if the survivor is later read as a real session. *Mitigation:* survivor map (§3c) is a permanent `_plan/manifests/` record; unfilled-template content is labelled, never presented as a session.

**R8 — Label-vocabulary vintage drift.**
Docs were written against evolving vocabularies (SECTION_MAP §5); `SESSION.PRE-LONDON`-family labels map to no labelled rule. Rebuilding S3/S4 on different vintages scatters same-label blocks. *Mitigation:* vocab pinned at G0; single home in S3, cited everywhere else.

**R9 — Windows-specific hazards.**
Case-insensitive name collisions, spaces/typos in legacy folder names, and long paths can fail or silently merge files on copy. *Mitigation:* §2 case check, M1 manifest on the *target* filesystem, copy-not-move until G11.

**R10 — Pointer stubs and empty folders become permanent clutter.**
A stub without expiry is a second source of truth within a year; an empty `guidance/` is a broken promise. *Mitigation:* D3 expiry-grep, §1.1 admission tests, `README.md` as the folder's founding file.

---

## 8. Validation (executable checks, tied to gates)

Run at G11 (and the starred checks at their step gates). Every check emits a saved artifact under `_plan/manifests/`; "eyeballed it" is not a check.

1. **Manifest equality.** Pre/post file manifests (path, size, md5) diff completely: every pre file is accounted as survived-at / merged-into / DB-imported / deleted-at-gate-N. Nothing vanishes unexplained. *(M1, G11)*
2. **Naming validator.** All target-tree filenames pass §2 rules (session regex + calendar dates, no forbidden patterns, no case-only collisions, no `ET`). *(M21)*
3. **8-section presence.** Each current report parses to the 8 S2 sections; every mandatory field is non-empty or carries the `NOT-RECOVERABLE` marker; zero placeholders (`pause playback`, TODO markers, blank key-level blocks). *(G4)*
4. **ID resolution.** Every R-ID cited in `session/`, `index/`, `rules/`, `guidance/` resolves to a heading or a RETIRED tombstone; `rules_count` = headings = index rows = the M4 number. *(M4/M9/M20, G3)*
5. **Row reconciliation.** 504 CSV rows disposed per-row (M8); 54 findings parsed 100% and imported to the single target schema with per-field null counts published; 17 Index rows recomputed, mismatch counts per field recorded. *(G8)*
6. **Duplicate-group proof.** Each md5 group (M2/M3/M24) has exactly one survivor file and a complete slot map. *(G5)*
7. **Code integrity.** Each transplanted window package's `run_section.py` exists and its `--check`/import smoke passes; `tools/migrate_bars.py --check` still verifies the processed DB after any move. *(M19, G9)*
8. **Skill anchors.** Every path referenced by the 3 global skills resolves in the final tree; reach re-timed vs M22 baseline. *(G10)*
9. **Copy-never-move audit.** Old tree byte-identical to the step-0 manifest until G11; no target file lacks a manifest source row.
10. **Rollback rehearsal.** Restore the step-0 snapshot into a temp directory; manifest-diff the restore. A rollback that has never been tried is a hope, not a plan. *(M25)*

**Acceptance:** checks 1–10 green, with the only permitted non-zero counts being the *documented* ones (M5 recompute mismatches, M8 excluded rows with reasons, `NOT-RECOVERABLE` field markers). Any other failure blocks the delete gate.

---

## 9. What this version does differently (vs P2_S1_FINAL and the raccoon draft)

1. **Build order fixed.** Raccoon migrates reports (its step 5) on a self-frozen template; P2_POLISH §2 requires S3 labels → S2 template → S5 schema first. §4's Phase A/B split adopts the polish order with per-step owners and rollback.
2. **CSV import step added.** Neither P2_S1 (step 6 copies findings only) nor raccoon (CSV rows appear only inside a validation bullet) ever migrates the 12 grids / 504 rows anywhere. §4 step 9 + M8/M17 close that hole.
3. **Two-database truth.** §1.3/M16/D10 replace raccoon's `replaydata + perf.db` block with the raw-readonly / processed-read-path pair and a measure-before-deciding rule for the legacy `perf.db`.
4. **Windows preserved, not just relocated.** §1.2 transplants the 6 section-packages verbatim with an entrypoint-integrity gate (G9/M19); raccoon groups them under `tooling/` without noting what lives inside them.
5. **Measurements M15–M26 are new** (path-reference census, DB inventory, CSV header proof, 54-vs-45 recount, window census, dead-ref census, defect census, skill-reach timing, the never-inventoried 11_24 archive, template diffs, rollback rehearsal, unique-block extraction) — added to the consolidated M1–M14, each with a pass threshold instead of a bare baseline.
6. **Decisions get rejected alternatives + revisit triggers** (§5), stub expiry (D3), machine-only backfill with `NOT-RECOVERABLE` markers (D4), and quarantine-instead-of-leave-in-place for the classifier files (D5) — raccoon resolves the same decisions but leaves them unconditional.
7. **Delete is a separate gate after a soak** (§4 step 13, §8 check 9), not the step after validation; and `guidance/`/`reference/` get admission tests (§1.1) instead of arriving empty.
8. **Validation is executable** (§8): a naming validator, published null counts, entrypoint smokes, and a rollback rehearsal — where prior drafts list topics ("row reconciliation") without the checks that would run them.

*Scope note:* this is S1 only. S2–S6 dispositions (template sections beyond the freeze gate, full rulebook labelling, old-model flattening, script dedup, skill trims beyond the anchor check) are referenced as gates and owners, never pre-empted here.
