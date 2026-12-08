# P3-S1 — SKELETON data shape (Phase 3)

## 1. Actual folder/file shapes found (per tree node: what sits there, counts)
- `TradingWorkflow/` — 94 files: root 6 `.md` (TradingRuleBook.md 1079 lines, TradingRuleBook-index.md 169, trading-reference.md 183, trade-analysis.md 357, Daily_Events_UTC.md 212, OBV_MFI_RuleBook.md 80); `Feedback/` 11 `.md` (2026-07-27..08-07, +1 template); `Old TradingSessons/` 6 NinjaTrader `.csv`, 389 data rows; `Trading sessons/` 11 files (9 `.md` reports/index/event-list/plan/status + 2 `.py` measurers), `findings/` 54 files (45 `.json` by glob), `query-ai-scripts/` 5 files (4 `.py` + 1 `.md`) + 1 `.pyc`.
- `scripts/` — 1058 files incl. 262 `__pycache__`/`.pyc` (796 excl.). Six `*_open` window dirs = 493 non-pyc files (29–142 each; `.py` + payload `.json` + `.md` + `section.meta.json`/`run_section.py`); charttools 76, shared+shared_features 118 non-pyc.
- `testing_trading-11_24/` 14 files (3 reports, 3 grids, 8 archive); `testing_trading-11_25/` 12 files (3 reports, 3 templates, 6 grids).

## 2. Field-level disposition (KEEP / MERGE / DB-ONLY / DROP)
- **KEEP (docs, canonical):** rule_id, title, section, Tags, Cross-references, Concept, Data Parameters SQL — the per-rule pattern at TradingRuleBook.md:18-42, repeated ×31 headings. Session prediction fields time/window/status/text/rationale/key levels (2026-11-25_NQ_EU.md:13-32).
- **MERGE:** Visual + Characteristics → one description field (TradingRuleBook.md:22-28); trading-reference Hard/Entry rules → rulebook by R-ID (trading-reference.md:9-20); trade-analysis Level/template fields → session template (trade-analysis.md:78-99); OBV-MFI ID/hypothesis/status/evidence table → rules with status enum (OBV_MFI_RuleBook.md:34-42), its examples → DB evidence refs (:49-62).
- **DB-ONLY:** Trading_Index 21 columns session_id…notes (Trading_Index.md:13-33); NinjaTrader CSV raw fields (Trade number…Bars, header row of each grid); findings JSON fields; session-summary metrics; section.meta.json stages/census/chart blocks.
- **DROP (stored copies):** duration_min and other derived values (recompute), summary/scorecard restatements of trade tables, index scenario sheet, ASCII session map, ET time literals, `.pyc` caches, byte-identical placeholder files (§5).

## 3. Slop / too verbose / repeated content (file + line)
- Daily_Events_UTC.md:29-130 — ASCII visual map restates the table at :9-25.
- TradingRuleBook-index.md:47-60 — scenario cheat sheet restates IDs/purposes already tabled at :10-43.
- trading-reference.md:18-20 — one-bar/bar-close rules duplicate R-ENTRY-01/03 (index :19,21).
- trade-analysis.md:33-49 — Level-1 questions restate rulebook entry/stop/target fields.
- 2026-11-24_NQ_EU.md:9-23 — inherited-doctrines table+list restate rulebook/doctrine content; :195-205 summary repeats trades :179-189; :214-228 scorecard repeats the same net/win-rate a third time.
- 2026-11-25_NQ_EU.md:143-150 — summary repeats trades :129-141; :152-158 lessons repeat :150.
- TradingRuleBook.md:22-28 — (~25 lines/rule ×31).

## 4. Old→new mapping (tree node -> target)
- TradingWorkflow root rulebook/index/Daily_Events/OBV_MFI -> rules/; trading-reference.md + trade-analysis.md (reduced) -> rules/ + guidance/ pointers.
- Feedback/ + Trading sessons/ dated reports (incl. 2026-08-010_NQ_US.md) -> session/archive/; testing_trading-11_24/11_25 reports -> session/; their templates -> session/template/ (one copy); their grids + `Old TradingSessons/` CSVs -> data/ (DB import).
- Trading_Index.md + event-list.md -> index/; Trading sessons/findings/ -> evidence/findings/ + DB tables per §2.
- `scripts/` window/shared/charttools code, query-ai-scripts/, event_phase_classifier plan/status -> **no target in the label tree** (unmapped; §5/§7).

## 5. Data-quality issues (dupes, missing, dead refs)
- Byte-identical triple (5106 B, md5 4a827785…): Feedback `(-2026-08-03_NQ_template.md` = `2026-08-010_NQ_US.md` = `2026-08-10_NQ_MID.md` — unfilled template ("# YYYY-MM-DD_INSTRUMENT — Session Template") sitting in two session slots; `2026-08-010` also carries the extra-0 date typo.
- Cross-tree pairs: 11_25 `template_NQ_EU_patterns.md` = `2026-08-10_NQ_EU_patterns.md` (md5 d659ac7f…); 11_25 `template_NQ_EU_session.md` = `2026-08-10_NQ_EU.md` (md5 dc7778c7…).
- Rule census disagrees: frontmatter `rules_count: 28` (TradingRuleBook.md:4) vs 31 `### R-` headings vs 32 index table rows.
- Dead refs: `TradingRuleBook-template.md` cited at TradingRuleBook.md:11,1079 and TradingRuleBook-index.md:4 — absent from the root listing; `R-EXIT-01` cited at Trading_Index.md:42 and 2026-08-10_NQ_EU.md:161 — no such rule in book/index.
- Trading_Index.md `duration_min` wrong on all 10 rows sampled: e.g. :41 entry/exit 07:36:25→07:46:39 = 10.23 min, stored 2.9; :42 = 13.42 min, stored 0.7.
- Format defects: TradingRuleBook-index.md:1 leading `ver `, :33-40 eight `||` double-pipe rows; Daily_Events_UTC.md:25 `Very  ow`, :26 stray `/`; trading-reference.md:28,127 `20:30 ET` against UTC-only.
- Findings JSON: 45 files, 7 distinct key-sets (largest 14/14/8/6, plus 1/1/1); an 8-file variant lacks `note`. OBV_MFI_RuleBook.md:40 `OBV-MFI-05` evidence is "(needs example)"; :45 nothing is HOLDS yet.

## 6. How we validate (counts, overlap)
- File counts by node/extension before/after (94; 796 non-pyc scripts) and md5 manifest equality for the §5 groups (one survivor each).
- Row reconciliation: grids 389 (Old) + 31 (11_24) + 84 (11_25) = 504 CSV data rows vs Trading_Index 17 rows vs session trade tables (10 + 13 rows) — every row accounted migrated/duplicate/excluded.
- ID overlap: every R-ID cited in sessions/index resolves to a rulebook heading (baseline unresolved: R-EXIT-01); rules_count = headings = index rows.
- Schema overlap: findings key-sets collapse 7 → 1 target schema with per-field missing counts reported.

## 7. What must be MEASURED before building
- md5 over all 94 TradingWorkflow + 26 testing_trading files: group count, sizes, survivors (baseline: 1 triple + 2 cross-tree pairs above).
- ID-by-ID delta for the 28/31/32 rule census; list IDs in index-but-not-book and book-but-not-index.
- Recompute all 17 Trading_Index rows: duration from entry/exit, ticks from price diff, P&L from grid Profit/Commission — mismatch count per field (baseline 10/10 durations).
- findings/ per-field null/missing counts per key-set variant (45 files, 7 schemas) before fixing nullable targets.
- scripts clone census: exact-hash baseline is 1 pair (`core/__init__.py`=`_shared/__init__.py`); measure AST/token similarity across the 493 window-dir `.py` files before any shared/ merge.
- Coverage: % rules with ≥3 clean examples (OBV_MFI baseline 0 HOLDS, :45).

## 8. One risk
Stored derived fields have already diverged from source (duration_min wrong 10/10 sampled; three rule counts): if the DB schema copies them as-is, the errors become canonical and every later validation passes against wrong data.
