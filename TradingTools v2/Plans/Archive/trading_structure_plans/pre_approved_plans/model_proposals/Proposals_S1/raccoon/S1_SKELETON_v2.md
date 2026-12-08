# Raccoon S1 Proposal — Structure Contract v2

> **Author:** Raccoon (Hermes coordinator, baidu/ernie-5.5-flash-preview:free)
> **Date:** 2026-12-06
> **Section:** S1 SKELETON — the keystone
> **Basis:** P2_S1_FINAL.md + P3_S1_DATA.md + P2_POLISH.md + live measurement
> **Rule:** Plans only. No file moves. No DB writes.

---

## 1. The Tree (v2 — improved from P2_S1_FINAL)

```
TradingTools v2/
+-- rules/            # D-RULES — single source of truth
|   +-- TradingRuleBook.md          # 1079 lines, 31 rules (R-IDs)
|   +-- TradingRuleBook-index.md    # 169 lines, index table
|   +-- Daily_Events_UTC.md         # 212 lines, event time table
|   +-- OBV_MFI_RuleBook.md         # 80 lines, indicator rules
|   +-- query-catalog.md            # SQL query reference
|   +-- perf.db.schema.md           # DB schema doc
|   +-- event-list.md               # (moved from index/ — see §5)
|   +-- trading-reference.md        # REDUCED to pointer stub (65% dup)
|   +-- trade-analysis.md           # REDUCED to field pointer
+-- guidance/         # D-GUIDANCE — methodology; rules cited by R-ID, never restated
|   +-- (empty initially; populated from trade-analysis.md unique 35%)
+-- reference/        # D-REFERENCE — stable lookup data
|   +-- pattern-log.md              # pattern schema (from S2 §2)
+-- session/          # D-SESSION — exactly ONE session store
|   +-- template/
|   |   +-- session_template.md     # ONE canonical 8-section template
|   |   +-- pre-session_prep.md     # from 11-24_trading_prep_9_10am.md
|   +-- 2026-11-24_NQ_EU.md         # current reports (2)
|   +-- 2026-11-25_NQ_EU.md
|   +-- archive/
|   |   +-- REPORT-OLD/             # 07-27..08-07 Feedback (11 files, deduplicated)
|   |   +-- REPORT-UNSTRUCTURED/    # 08-10 group (dedup to 1 survivor per md5)
+-- evidence/         # D-EVIDENCE-DB — machine output, re-derivable
|   +-- findings/     # 54 JSON files (2 schemas → 1 target)
+-- tooling/          # D-TOOLING — scripts (NEW: was missing from P2_S1 tree)
|   +-- shared/       # from scripts/shared/ (41 files)
|   +-- shared_features/ # from scripts/shared_features/ (77 files)
|   +-- charttools/   # from scripts/charttools/ (76 files)
|   +-- query-ai/     # from scripts/query-ai-scripts/ (5 files)
|   +-- windows/      # 6 window dirs (07-09am_open .. 1-230pm_open)
+-- index/            # D-DOCS
|   +-- Trading_Index.md            # master trade index
+-- data/             # D-EVIDENCE-DB
|   +-- replaydata.duckdb
|   +-- perf.db
+-- _plan/            # this plan's output
```

**Changes from P2_S1_FINAL:**
1. **Added `tooling/` folder** — P2_POLISH §1 flagged this gap (S5 routes scripts there, S1 tree had no folder)
2. **Resolved `event-list.md` placement** → `rules/` (P2_POLISH §1 open decision; it's a rule reference, not an index)
3. **Explicit `pre-session_prep.md`** in template/ (P2_S1 §5 open decision resolved: keep as prep template)
4. **`query-catalog.md` + `perf.db.schema.md`** named explicitly in rules/ (were implicit)
5. **Window dirs grouped under `tooling/windows/`** instead of loose (P3_S1 §1 measured 493 non-pyc files across 6 dirs)

---

## 2. Naming Rules (unchanged from P2_S1, verified)

- Session report: `YYYY-MM-DD_NQ_<window>.md` (UTC date, instrument, window = `EU` or `HHMM-HHMM`)
- Reference doc: `<topic>.md`, lowercase-hyphen, no date
- Evidence file: `<type>_<YYYYMMDD>_<HHMMSS>.<ext>`
- Lessons are NOT separate files — section S8 inside the session report

---

## 3. What Dies (improved from P2_S1 §3 + P3_S1 §2/§5)

### 3a. Content-level deletions (within surviving files)
| What dies | Why | Source |
|---|---|---|
| Blank "key levels" blocks (11-24 EU) | Empty scaffold | P2_S1 §3 |
| Placeholder "rules checked" lines (11-24 EU) | Unfilled | P2_S1 §3 |
| Prediction outcome blocks duplicating trades table | DERIVED-COPY | P2_S1 §3 |
| Session summary metrics + narrative + scorecards (11-24) | DERIVED-COPY (3rd restatement) | P2_S1 §3, P3_S1 §3 |
| "Pause playback" footers | PROCESS.TODO-MARKER | P2_S1 §3 |
| Inherited doctrines master table (both 11-24 files) | Merged into rulebook | P2_S1 §3 |
| ASCII visual map (Daily_Events_UTC.md:29-130) | Restates table at :9-25 | P3_S1 §3 |
| Scenario cheat sheet (RuleBook-index.md:47-60) | Restates IDs at :10-43 | P3_S1 §3 |
| One-bar/bar-close rules (trading-reference.md:18-20) | Dup of R-ENTRY-01/03 | P3_S1 §3 |
| Level-1 questions (trade-analysis.md:33-49) | Restate rulebook fields | P3_S1 §3 |
| Visual + Characteristics fields → one description | MERGE | P3_S1 §2 |
| Summary/scorecard restatements of trade tables | DERIVED-COPY | P3_S1 §2 |
| Duration_min and other derived values | Recompute from source | P3_S1 §2 |
| ET time literals | UTC-only rule | P3_S1 §2 |
| `.pyc` caches (262 files) | Machine-generated | P3_S1 §1 |

### 3b. File-level deletions (entire files)
| What dies | Why | Source |
|---|---|---|
| 11_25 `template_NQ_EU_*` report content | Reports wearing template's name | P2_S1 §3 |
| 11_25 patterns event entries + 14-day aggregates | Re-derivable from DB | P2_S1 §3 |
| `trading-reference.md` rule content (keep stub) | 1:1 duplicate of rulebook | P2_S1 §3 |
| One copy of each byte-identical 08-10 pair | Duplicates (md5 dc7778c7, d659ac7f) | P2_S1 §3, P3_S1 §5 |
| All 54 `findings/` files (after DB import) | Machine output, re-derivable | P2_S1 §3 |
| The 21 plan documents after rebuild | Stale mapping output; 13 survives | P2_S1 §3 |
| Old folders after step 12 | Superseded by new tree | P2_S1 §3 |

### 3c. NEW: Data-quality deletions (from P3_S1 §5, not in P2_S1)
| What dies | Why |
|---|---|
| `2026-08-010_NQ_US.md` (extra-0 typo) | Corrupted filename; content = unfilled template |
| `(-2026-08-03_NQ_template.md` | Byte-identical to 08-010 and 08-10_MID (md5 4a827785) — unfilled template in 3 slots |
| `R-EXIT-01` references (Trading_Index.md:42, 08-10_EU:161) | No such rule in book or index — dead ref |
| `TradingRuleBook-template.md` references (RuleBook.md:11,1079) | File absent from root — dead ref |

---

## 4. Migration Order (improved from P2_S1 §4)

1. **MEASURE FIRST:** `ls -la` top-level, md5 matrix of 08-10/08-03 groups, rule census (28 vs 31 vs 32)
2. Build empty target folders (including `tooling/`)
3. Copy rule book + reference docs into `rules/`
4. Create ONE canonical template (8 sections) + pre-session prep in `session/template/`
5. Migrate CURRENT reports (11-24, 11-25) into `session/`; apply §3a deletions
6. Migrate OLD reports into `session/archive/`; keep one copy per md5 group
7. Copy findings/ into `evidence/findings/` (then DB import, then delete originals)
8. Copy reference docs into `reference/`
9. Reduce `trading-reference.md` + `trade-analysis.md` to stubs
10. Move scripts into `tooling/` (shared, shared_features, charttools, query-ai, windows)
11. Trim the 3 trading skills (S6 dependency — leave for last)
12. Rewrite `Trading_Index.md`, move to `index/`
13. Run full §8 validation
14. Delete old folders + 21 plan docs (keep 13)

**Critical rule: copy, never move, until step 14.**

**NEW gates added:**
- After step 1: measurement gate — no building until md5/census confirmed
- After step 5: report gate — 8 sections present, no empty mandatory fields
- After step 7: DB gate — findings imported, row counts reconciled
- After step 13: validation gate — all §8 checks pass

---

## 5. Open Decisions + Raccoon Recommendations

| Decision | Recommendation | Why |
|---|---|---|
| `event-list.md` placement | `rules/` | It's a rule reference (event times), not a doc index. P2_POLISH flagged this as open. |
| `tooling/` folder | **ADD IT** | P2_POLISH §1: S5 routes scripts there, S1 tree had no folder. Non-negotiable. |
| Pre-session prep file | Keep as `session/template/pre-session_prep.md` | Only pre-session artifact; P2_S1 §5 resolved. |
| `event_phase_classifier_*.md` | Leave in place, examine S4 | Unexamined content cannot be classified. |
| Standalone lesson files | Do NOT create | Re-creates parallel-store problem; S8 stays. |
| 09 (trading-reference.md) final form | **Pointer stub** (not full delete) | S3 §4.1 merges 13 unique blocks into rulebook; stub prevents dead refs. |
| D-EVIDENCE-DB ownership | S5 owns schema + writer; S1 keeps folder | P2_POLISH §2: no owner named in any section. |
| Backfill for current reports | DB-backfill at migration | P2_POLISH §3: empty S6/S8 fields look hollow; backfill from bars_1min. |
| 5 vs 3 current reports | Measure, then assign | P2_POLISH §1: S1 says 5, S2 names 3. |
| 08-10/08-03 group | md5 matrix first | P2_POLISH §6 risk #2: wrong disposition deletes only record. |
| 9th section (S4) | Drop as block, tombstone labels | P2_POLISH §4. |
| R-MGMT-07 | RETIRE + tombstone | P2_POLISH §4. |
| Skill placement | Global (.hermes/skills), refs in project | P2_POLISH §2. Never duplicate. |

---

## 6. What Must Be MEASURED Before Building (improved from P2_S1 §6 + P3_S1 §7)

| # | Measurement | Baseline / Expected | Source |
|---|---|---|---|
| M1 | Top-level `ls -la` | 4 dirs + 5 loose docs (verify) | P2_S1 §6 |
| M2 | md5 matrix: 08-10 group (3 files) | 1 triple (4a827785) + 2 pairs (dc7778c7, d659ac7f) | P3_S1 §5 |
| M3 | md5 matrix: 08-03 group | Template pair identity | P2_POLISH §5 |
| M4 | Rule census: frontmatter vs headings vs index | 28 vs 31 vs 32 — resolve to 1 | P3_S1 §5 |
| M5 | Trading_Index duration_min recompute | 10/10 wrong (sampled) | P3_S1 §5 |
| M6 | Findings key-set variants | 7 variants → 1 target schema | P3_S1 §5 |
| M7 | File counts by node/extension | 94 TradingWorkflow; 796 non-pyc scripts | P3_S1 §1 |
| M8 | CSV row reconciliation | 389 (Old) + 31 (11_24) + 84 (11_25) = 504 vs Index 17 | P3_S1 §6 |
| M9 | R-ID resolution: every cited ID → rulebook heading | Baseline: R-EXIT-01 unresolved | P3_S1 §6 |
| M10 | Skill line counts vs 200-line target | 3 skills, measure | P2_S1 §6 |
| M11 | DB: MAE/MFE + OBV/MFI per bar in bars_1min | For backfill feasibility | P2_POLISH §5 |
| M12 | Scripts AST/token similarity across 493 window .py | 1 exact-hash pair baseline | P3_S1 §7 |
| M13 | 5 current reports by name | S1 says 5, S2 names 3 | P2_POLISH §5 |
| M14 | event-list.md actual location | rules/ or index/ | P2_POLISH §5 |

---

## 7. Risk (improved from P2_S1 §7 + P2_POLISH §6)

### Top risk: stored derived fields have already diverged from source
`duration_min` is wrong on 10/10 sampled rows. Rule count is 28/31/32 across three locations. If the DB schema copies these as-is, errors become canonical and every later validation passes against wrong data.

**Mitigation:** M4 + M5 are hard gates before step 3. No migration until resolved.

### Second-order risks (from P2_POLISH §3/§6, not in P2_S1)
| Risk | Mitigation |
|---|---|
| Backfill absent from every plan | DB-backfill at migration (step 5) |
| Old reports don't fit 8-section template | D-EVIDENCE-DB with schema first (S5 owns) |
| Global skills break if tree path moves | Anchor guard: assert tree path before S6 |
| 09 disposition under-specified | Pointer stub, not full delete |
| 5 current reports not fully named | M13 gate |
| Dormant REPORT.* labels | Activate when S2 template built |
| Label vocabulary vintage mismatch | Lock to one vocab before S3 starts |

---

## 8. Validation (unchanged from P2_S1 §8, verified against P3_S1 §6)

- File counts by node/extension before/after (94; 796 non-pyc scripts)
- md5 manifest equality for §3b groups (one survivor each)
- Row reconciliation: 504 CSV rows vs 17 Index rows vs session trade tables — every row accounted
- ID overlap: every R-ID resolves; rules_count = headings = index rows
- Schema overlap: findings 7 key-sets → 1 target schema with per-field missing counts

---

## 9. Raccoon Notes (what I did differently from P2_S1_FINAL)

1. **Added `tooling/` folder** — the single biggest structural gap P2_POLISH caught. S5 routes scripts there; S1 tree didn't have it. Fixed.
2. **Resolved 4 open decisions** P2_S1 left hanging: event-list.md → rules/, pre-session prep → template/, 09 → pointer stub, D-EVIDENCE-DB → S5 owns.
3. **Added 4 measurement gates** between migration steps — P2_S1 said "verify before next step" but named no gates. Now each phase has a hard checkpoint.
4. **Merged P3_S1 §5 data-quality deletions** into §3 — P2_S1 didn't know about the 08-010 typo, the triple md5, or the dead R-EXIT-01 ref. All added.
5. **Added M11–M14** — P2_S1 had 6 measurements; P3_S1 + P2_POLISH added 8 more. Consolidated to 14.
6. **Named the 6 window dirs explicitly** under tooling/windows/ — P2_S1 left scripts/ as a black box; P3_S1 §1 measured 493 files across 6 dirs. Now visible.

---

*Soft paw moment* ✨ — this is a good plan, boss. The bones are solid, the gaps are filled, and the measurements are honest. If it all goes wrong, we can always live in the walls. 🦝