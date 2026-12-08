# P3-S6 — SKILLS data shape (Phase 3)

## 1. Actual skill structure found (per skill: sections, line counts)

All skills share wrapper: frontmatter/triggers, nav metadata, duplicated `# title`,
intro, `## Navigation`, `## Contract`, `## Detailed Reference` pointer — then old
body inlined anyway. Procedure/reference split not yet done. Total 1,091 lines.

- **miniend — `SKILL.md` 244 lines.** Contract: Data authority, Entry points.
  Body: Available Queries (11 rows), Database Schema Reference (historicaldata,
  replaydata, perf.db 6 tables), Query Examples (6), Memory Map, Ad-Hoc Routing,
  Tools in `query-ai-scripts/`, Troubleshooting, Raccoon Logic.
- **raccoon-coach — `SKILL.md` 372 lines.** Contract: Purpose, Data authority,
  Entry points, Relationships, Verification. Body: Golden Rule (no future data),
  Time Jump, Session Start, `_raccoon_query.py` (Usage/Flags/Output/Rules),
  Live Coaching Steps 0-5, Analysis Framework, Coaching Approach, Trade Data
  Scan, Trade Upload Pipeline, Playbook Reference Map, Pillar Docs, Roast
  Templates, Soft Paw Moments, Key Principle.
- **daily-events — `SKILL.md` 235 lines.** Contract as raccoon-coach. Body:
  Time Window, Overview, Future Events, Three Components, Two-Pass Resistance
  Detection, Usage, Output Structure, Pitfall: Unit Conversion, Pitfall:
  `buildup_ticks` scope, Baseline (2026-08-10), Event Infrastructure, Related.
- **daily-events/references/operational.md — 159 lines; quick-checklist.md — 81 lines.**
  operational duplicates the SKILL body; quick-checklist: 3 Components,
  At-a-Glance Status, When to Use.

## 2. Field-level disposition (KEEP / MERGE / DB-ONLY / DROP)

Rule: procedure ("do") stays in skill; stable truth ("true") → project reference;
per-date instance data → DB-only, pulled on demand.

- **KEEP (skill, procedure):** triggers; Navigation/Contract/Data-authority;
  miniend query-run + empty-husk check; raccoon Golden Rule, Time Jump, Session
  Start, Live Coaching Steps 0-5, Analysis Framework; daily Two-Pass order,
  Usage, Verification.
- **MERGE (one canonical copy in reference):** schema summaries → perf.db/DuckDB
  schema reference; thresholds in Three Components + quick-checklist; event-
  script inventory in miniend + daily-events; Playbook Map + Pillar Docs tables.
- **DB-ONLY (instance data, not loaded):** daily Baseline values and London-Open
  aggregates, per-date event measurements/logs, query result examples' outputs.
  Schema/column lists are reference, not DB.
- **DROP (from loaded skill):** duplicate titles, Raccoon Logic slogans, verbatim
  Roast/Soft-Paw exemplar scripts, dead `TradingRuleBook-checklist.md` row.

## 3. Slop / too verbose / repeated content (file + line)

- Duplicate titles: miniend `SKILL.md:42,44,89`; raccoon-coach `SKILL.md:35,37,109`;
  daily-events `SKILL.md:40,42,106`.
- False pointers: miniend `SKILL.md:83-87` and raccoon-coach `SKILL.md:102-107`
  claim body lives in `references/operational.md`, yet body is inlined
  (miniend:89-244; raccoon:109-372) and that file is missing for both.
- daily-events `references/operational.md:33-160` duplicates `SKILL.md:108-235`
  verbatim except frontmatter/wrapper (~129 lines).
- raccoon-coach lists `trade-analysis.md` twice (`SKILL.md:152,154` and `:348,349`);
  says `TradingRuleBook-checklist.md` NOT present `:157` but lists it `:352`.
- raccoon-coach 3-question rule repeated `:254,308`; coaching exemplars
  `:233-275` repeat Coaching Approach `:299-308`, Roast `:354-360`, Soft Paw `:362-367`.
- miniend Tools prose `:223-224` (TOOL-ISSUES/chunk_writer) is reference-length;
  ownership note `:226` duplicates raccoon query-tool docs.
- miniend Schema Reference `:116-148` restates `perf.db.schema.md` pointed to at
  `:97,139`; Query Examples `:150-194` restate Available Queries `:100-114`.
- daily-events Future Events `:128-141` overlaps miniend event rows `:109-113`;
  quick-checklist thresholds/baselines `:12-21,27-32,40-46` repeat SKILL `:147-149,217-224`.

## 4. Old→new mapping (skill block -> target skill/reference)

- miniend procedure → `miniend` skill; query-catalog → `rules/query-catalog.md`;
  perf.db schema summary → `rules/perf.db.schema.md`; Memory Map/Troubleshooting/
  Tools → miniend reference; event-script rows → daily-events reference (one copy).
- raccoon-coach Session Start/Live Coaching/Analysis → `raccoon-coach` skill;
  query flags/output → its reference; Playbook+Pillar (merged) → reference;
  post-session review procedure stays, output → session template, evidence → DB.
- daily-events Two-Pass/Usage → `daily-events` skill; window/component/threshold
  definitions → `rules/Daily_Events_UTC.md`; quick-checklist stays standalone
  reference; `operational.md` duplicate → drop after canonical-copy check;
  Baseline/per-date values → DB-only.
- Every skill reference pointer gets project-root anchor + "missing tree: report,
  don't guess" guard (P2 §5).

## 5. Data-quality issues (overlap, dead paths, missing refs)

- Dead: `miniend/references/operational.md`, `raccoon-coach/references/operational.md`;
  spot-check missing `scripts/event_measurer.py`, `scripts/pre_london_scanner_v4.py`.
- Overlap triple-sited: thresholds (SKILL, operational, quick-checklist);
  event scripts (miniend+daily); playbooks (raccoon Map+Pillar).
- Inconsistent windows: daily `SKILL.md:110` 06:00-07:30 vs `:124` 06:45-07:50;
  resistance 07:16-07:19 `:147` vs 07:17-07:19 quick-checklist `:17`.
- External refs unverified in scope: `event-pattern-detection` (miniend:109,111),
  `vision-live` (miniend:244), `trading-session-prep`/`nt-chart-reading` (raccoon:139,159).
- Paths use old `TradingTools/` tree; will dangle under `TradingTools v2/` without re-anchor.

## 6. How we validate (line counts, overlap check)

- `wc -l` each new skill: procedure <200 lines (P2 target); references inventoried, exempt.
- Overlap: `diff` skill vs reference bodies; grep headings/threshold strings —
  zero duplicated blocks like operational.md remain.
- Dead-path sweep: every cited path/skill exists; missing = fail, not warn.
- Load test: one read loads skill; ≤1 reference lookup per step (turn target).
- Delta table: old 1,091 lines → new skill/reference/DB-only split, reconciled.

## 7. What must be MEASURED before building

- Procedure-vs-truth line counts per block (validates <200 target; P2 §6-7 open).
- Exact overlap: daily windows vs `Daily_Events_UTC.md`; raccoon review vs
  session template; operational duplicate canonical direction.
- Existence + line counts of every referenced script, skill, schema file.
- Whether Baseline/aggregate numbers recompute from DB (DB-only precondition).
- Loaded-token/turn cost before and after split.

## 8. One risk

Deleting/merging the operational duplicate or moving windows before measuring
which copy is canonical could delete the only working procedure copy while
pointers quietly dangle — measure first, keep one copy until new tree verifies.
