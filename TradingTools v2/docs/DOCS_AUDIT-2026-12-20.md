# DOCS_AUDIT — 2026-12-20

Status: CURRENT (2026-12-20) · scope: `TradingTools v2/` live docs · kind: audit report, no fixes applied.

Question answered: **can v2 stand alone?** Two failure modes audited — (a) changes made
this session that no doc describes, (b) live v2 docs that still send a reader into v1.

- Live doc set audited (B): 193 `.md` files under `scripts/sections/` (78), `scripts/shared_features/` (36),
  `miniend/docs/` (32), `miniend/rules/` (19), `_foundation/` (10), `scripts/charttools/` (9),
  `scripts/live/` (5), `scripts/shared/` (3), `scripts/core/` (1), `scripts/skills-canon/` (0).
  Excluded as frozen/history per brief: `Plans/**`, `docs/preserved/**`, `docs/p[0-9]_*.md`,
  `data/raw/**`, `scripts/pipeline/**`.
- UTC throughout. **Snapshot caveat — the tree changed under this audit.** Two outside events
  happened while this audit ran (neither is this audit; this audit wrote only this report):
  (a) **~23:32Z** an outside sweep added a few doc lines — `## migrate stage` in
  `11-12am_open/README.md:306`, `1-230pm_open/README.md:56`, `10-11am_open/README.md:128`;
  a `section_findings` rule line in `miniend/docs/INDEX.md:68`; `charttools/SERVE.md:173`
  `SECTION_PAYLOADS` line — and **appended a `## STATUS … SWEEP DONE` block to this very file**
  (kept verbatim, labelled, at the end; not verified against `run_all.py`);
  (b) **~23:35Z** it rewrote 60 `TradingTools/miniend` lines under `scripts/**` to
  `TradingTools v2/scripts/…` — the wrong path shape (§B.2).
  Sections A and B therefore state **both** the snapshot (23:17–23:30Z) and the current state.
  Every claim comes from a read/grep recorded in `VERIFIED`.

## A. Missing docs for this session's changes

Summary — **at the audit snapshot (23:17–23:30Z): 7 of 7 changes had NO standing live doc.**
All seven were recorded only in plan/ledger files (`Plans/**`,
`miniend/trading_sessions/plans/**`), and several live docs *contradicted* the new state — the
worst combination: a reader who follows the docs gets the pre-session answer.
**After the 23:32Z outside edits** the score is: 2 still with no doc (items 1, 4), 3 now have a
minimal line but are still contradicted elsewhere (items 2, 3, 5), 1 documented one-way (item 6),
1 plan-only (item 7). Item-level detail below; each item carries its snapshot verdict first.

### A1. DB section ids renamed legacy → `<window>_open` — **NO DOC** (live)
- Only record: `Plans/Approved plan (not started)/how to finish this project/PLAN_AUDIT_LEDGER.md:325`
  (REV T5 row: "legacy DB section ids — rename/migrate, cleanup to group standard … DONE").
- `grep -rn "section_id" TradingTools v2 --include='*.md'` outside `Plans/**` yields **no live doc
  that states the `_open` convention**. `scripts/core/README.md:36` describes only the grain:
  "`section_findings` | 1 × section's reading of a tool | `(section_id, tool, session_date)`".
- **Two live lines now contradict it** — `scripts/sections/07-09am_open/docs/REPORT_INDEX.md:35`
  ("`section_id=07-09am`") and `:74` (`WHERE section_id='07-09am'`). The DB id is
  `07-09am_open`; that SQL returns nothing.
- Truth check (read-only): `SECTION_ID = "…_open"` in every section's pipelines
  (e.g. `10-11am_open/pipelines/migrate_1011_findings.py:62`, `11-12am_open/…/migrate_1112_findings.py:59`,
  `1-230pm_open/…/migrate_1230_findings.py:52`, `07-09am_open/pipelines/coverage_check.py:59`).

- **Since 23:32Z (outside edit):** `miniend/docs/INDEX.md:68` now carries
  "- `section_findings` rule: every section: 21 distinct session_date (09-10am 24), no NULL
  derived_at_utc; asserted by each `run_section.py --check`." That covers the population/NULL
  rule — it does **not** cover the `length`→`event_data` family rename, and the `17` lines in
  `10-11am_open/README.md:64-70` / `REPORT_INDEX.md` still contradict it. Verdict now: PARTIAL.

### A2. `section_findings` uniform — 21 dates/section (09-10am its own 24), no NULL `derived_at_utc`, 10-11am families `event_data`/`phase`/`start_of_hour` — **NO DOC** (live) at snapshot
- Only record: `PLAN_AUDIT_LEDGER.md:325` ("… section shape now uniform: 21 dates per section
  (09-10am its own 24)").
- No live doc states the 21-date population, the no-NULL rule, or the `length`→`event_data`
  family rename. `grep -rn "21 dates\|derived_at_utc" TradingTools v2 --include='*.md'` →
  only the ledger + unrelated report prose.
- **Live docs contradict**: `10-11am_open/docs/REPORT_INDEX.md:39-43, 86-95, 123, 135-137` and
  `10-11am_open/README.md:64-70` all say **17**. Measured on disk now: 21 per-date
  `findings/*_event_data.json` (22 files incl. the aggregate), so the docs are 4 dates behind.
  The stage table at `REPORT_INDEX.md:39` still calls stage 1 **`length`**, not `event_data`.

- **Since 23:32Z (outside edit):** `## migrate stage` sections added at
  `11-12am_open/README.md:306-308` and `1-230pm_open/README.md:56-58` (and `10-11am_open/README.md:128-130`)
  — each states the script name, the family, 21 dates and the `--check` assertion. Gap now
  covered in the section READMEs; `miniend/docs/operations/pipeline.md` still does not mention
  `migrate`, and `10-11am_open/README.md:43` `--only` list still omits it. Verdict now: PARTIAL.

### A3. NEW `migrate_1112_findings.py` + `migrate_1230_findings.py`, stage `migrate` wired, `--check` expects 21 — **NO DOC** (live) at snapshot
- Only records: `PLAN_AUDIT_LEDGER.md:322` (REV T1) and the pre-work plan
  `miniend/trading_sessions/plans/NEXT_SESSION-2026-12-20.md:51-55`.
- `grep -rn "migrate" scripts/sections/11-12am_open/{README.md,docs} scripts/sections/1-230pm_open/{README.md,docs}`
  → **0 hits**. Neither README lists a `migrate` stage; the 10-11am README's `--only` list
  (`:43`) still reads `length · phase · shapes · late_hour` with no `migrate`.
- Truth check: `11-12am_open/run_section.py:84` `"migrate": ("pipelines/migrate_1112_findings.py"`,
  `:249` "expected 21"; `1-230pm_open/run_section.py:75` `"migrate": ("pipelines/migrate_1230_findings.py"`,
  `:197-223` `stage_migrate`, `:394` "expected 21". Both scripts exist (2026-12-20 22:47).

### A4. `migrate_1011_findings.py` fixed (f-string) and run; check 17 → 21 — **NO DOC** (live), and the one live mention is now wrong
- Only record: `PLAN_AUDIT_LEDGER.md:325` (a) fix + run, (b) "check expectation 17→21".
- The single live mention is **stale in the opposite direction**:
  `10-11am_open/docs/REPORT_INDEX.md:121-124` — "`pipelines/migrate_1011_findings.py` moves the
  three per-date families into `section_findings` (one row per `(tool, session_date)`,
  **3 × 17 = 51 rows**)". Truth: `run_section.py:207` `elif n != 21:` → the guard expects 21.
- `grep -rn "expected 21\|17→21" TradingTools v2 --include='*.md'` → 0 hits in any doc.

### A5. `spike_chart.html` `SECTION_PAYLOADS` fixed → 6 entries — **PARTIAL** (documented once, contradicted once)
- **Documented**: `scripts/charttools/SERVE.md:173` — "`SECTION_PAYLOADS` in `pages/spike_chart.html`
  lists 6 payload URLs (`/sections/<sec>/chart/<payload>.json`,
  `/charttools/sections/09-10am_open/0910_chart_payload.json`)." That is the current, correct state.
- **Contradicted by** `scripts/charttools/TOOLING.md:55-60`, whose 6-section matrix marks
  `07-09am_open`, `09-10am_open`, `10-11am_open`, `11-12am_open` as **❌ / ❌** for payload+emitter
  (only 12-1pm and 1-230pm get ✅), and `:103` "4 more windows | ❌ | needs emitters". All six
  payload files exist on disk, so TOOLING.md is stale on 4 rows. Same matrix also carries
  `17` sessions for every window (now 21).
- Historical only: `charttools/dev/ARCHITECTURE_long_term.md:182` ("`status: payload_emitter` for
  5 windows while `SECTION_PAYLOADS` had 2") — past-tense note, OK.
- **Attribution:** the outside sweep's 23:32Z block lists "`SECTION_PAYLOADS` line in
  `charttools/SERVE.md`" among the lines it added, so `SERVE.md:173` is not attributable to a
  pre-existing doc; either way the doc today states the right 6-entry routing, and
  `TOOLING.md:55-60,103` still contradicts it (verified still present at 23:40Z).

### A6. `architecture/docs/v2-{map,sections,navigation}.md` + six `.hermes/skills/v2-<window>/SKILL.md` — **DOCUMENTED, but one-way**
- All three arch docs are reachable: `architecture/ARCHITECTURE.md:35-37` ("Where to read v2" table)
  and `architecture/INSTRUCTIONS.md:46-48` (and `:122`) link them. **No orphans.**
- All six skills are reachable: `architecture/docs/v2-navigation.md:61-65` and `:79-83` name each
  `.hermes/skills/v2-<window>/SKILL.md` explicitly.
- **The gap is the reverse direction**: `grep -rn "v2-map\|v2-sections\|v2-navigation"` over
  `TradingTools v2/miniend`, `TradingTools v2/scripts`, `AGENTS.md`, `.opencode/team/README.md`
  returns **nothing**. The v2 documentation home (`miniend/docs/INDEX.md`) and the whole v2 tree
  never point back at the orientation docs — a reader who starts where INDEX.md tells them to start
  will never discover `v2-navigation.md`. Likewise `AGENTS.md` (the file every agent auto-loads)
  does not mention them.

### A7. T1/T2/T3 status (NEXT_SESSION plan + `PLAN_AUDIT_LEDGER.md` REV rows) — **PLAN-ONLY**
- `PLAN_AUDIT_LEDGER.md:322-325` holds REV T1/T2/T3/T5; `NEXT_SESSION-2026-12-20.md` holds the
  task list. `grep -rn "\bT1\b\|\bT2\b\|\bT3\b\|\bT5\b" TradingTools v2/miniend/docs` finds only
  unrelated "3-cat" refs in `rules/lesson-template.md:6,89,220`.
- No live doc, no `miniend/docs/INDEX.md` row and no `NEXT_FEATURES_PLAN.md` line reflects that
  T1/T2/T3/T5 are done — the completion state exists only in the plan ledger.

## B. v1 path references in LIVE v2 docs

Scope: the 193 `.md` files of the live set (§0). Tokens grepped (case-sensitive fixed-string):
`TradingTools/miniend` (T1), `TradingTools\miniend` (T2), `TradingTools/data/perf.db` (T3),
`scripts/pipeline/` (T4), `_run_query.py` (T5).

**Method + timing caveat (read this before acting).** The extraction was taken at ~23:30Z
(`hits.tsv`, 172 rows = T1 131 · T2 29 · T3 8 · T4 2 · T5 2, in ~45 files). While the audit was
running, an **outside repair sweep (not this audit, ~23:35Z)** rewrote every T1 occurrence under
`TradingTools v2/scripts/**` (60 rows) from `TradingTools/miniend` → `TradingTools v2`. Everything
below is reported in two parts: what the snapshot contained, and what the tree holds now. This
audit changed no file except this report.

### B.1 MUST-FIX — 38 rows at snapshot 23:30Z (all T1, all under `scripts/**`)
Every one was a usable-now pointer to a v1 path. Sorted by file (line numbers):

| file | lines | what it sends the reader to |
|---|---|---|
| `scripts/charttools/SERVE.md` | 11 | `cd …/TradingTools/miniend/scripts` (serve command cwd) |
| `scripts/core/README.md` | 41, 72 | `## Commands (cwd = TradingTools/miniend/scripts)`; `Full design: TradingTools/miniend/scripts/Restructure 2.0/plans/PHASE1_IMPLEMENTATION_PLAN.md` |
| `scripts/live/event-classifier/event_phase_classifier_plan.md` | 9, 37, 38, 39, 40 | "working script at …/miniend/scripts/event_phase_classifier.py" + 4 Files-list rows (`event_london_open_v1.py`, `event_london_open_normalized.py`, `TradingWorkflow/…patterns.md`) |
| `scripts/live/event-classifier/event_phase_classifier_status.md` | 8 | `- **Path**: …/TradingTools/miniend/scripts/event_phase_classifier.py` |
| `scripts/sections/07-09am_open/README.md` | 46, 68, 90, 156 | `cd …/TradingTools/miniend/scripts[/07-09am_open]` ×4 |
| `scripts/sections/07-09am_open/chart/README_HOW_TO_EDIT.md` | 66, 136 | `cd "…/miniend/scripts/07-09am_open/chart"`; `file:///…/miniend/…/section_overlay_2026-09-15_avgvol.html` |
| `scripts/sections/09-10am_open/README.md` | 31 | `cd …/miniend/scripts/09-10am_open` |
| `scripts/sections/10-11am_open/README.md` | 20 | `cd …/miniend/scripts/10-11am_open` |
| `scripts/sections/10-11am_open/docs/REPORT_INDEX.md` | 27 | "run them from `TradingTools/miniend/scripts/10-11am_open`" |
| `scripts/sections/10-11am_open/docs/STATUS.md` | 70, 72, 73 | "Where Information Lives" table rows → v1 `tools/`, `docs/`, `volume_filter_scanner.py` |
| `scripts/sections/10-11am_open/docs/description.md` | 5 | `Destination: TradingTools/miniend/scripts/10-11am_open/` |
| `scripts/sections/11-12am_open/README.md` | 54 | `S="E:/1TradingApp/TradingTools/miniend/scripts"` |
| `scripts/sections/11-12am_open/docs/11-12AM_FEATURE_MATRIX.md` | 133 | `S="…/miniend/scripts"` |
| `scripts/sections/11-12am_open/docs/EVENT_INVENTORY.md` | 191 | `S="…/miniend/scripts"` |
| `scripts/sections/11-12am_open/docs/SECTION_HANDOFF.md` | 68 | `cd TradingTools/miniend/scripts/11-12am_open` |
| `scripts/sections/11-12am_open/event_1100_ladder/HOW_IT_WORKS.md` | 340, 345 | `S="…/miniend/scripts"`; `pytest "…/miniend/scripts/shared/tests" -q` |
| `scripts/sections/12-1pm_open/README.md` | 29, 127 | `S="…/miniend/scripts"` |
| `scripts/sections/12-1pm_open/STATUS.md` | 109, 129 | `cd "…/miniend/scripts/12-1pm_open"`; `git status … 'TradingTools/miniend/scripts/12-1pm_open/*.py'` |
| `scripts/sections/12-1pm_open/docs/EVENT_INVENTORY.md` | 152 | `S="…/miniend/scripts"` |
| `scripts/sections/12-1pm_open/docs/SECTION_HANDOFF.md` | 17 | `cd E:/1TradingApp/TradingTools/miniend/scripts/12-1pm_open` |
| `scripts/sections/1-230pm_open/README.md` | 39 | `cd TradingTools/miniend/scripts` |
| `scripts/shared_features/README.md` | 64 | ``From `TradingTools/miniend/scripts/:`` |
| `scripts/shared_features/news_sentiment/README.md` | 16, 95 | `cd …/miniend/scripts/shared_features/news_sentiment`; `pytest shared_features/ -q` |

Count: 38 rows in 23 files.

### B.2 Current state (23:40Z) — the sweep fixed the token and broke the path
T1 under `scripts/**` is now **0**; the 60 rewritten rows mostly became
`TradingTools v2/scripts/<window>` — but the v2 sections live one level deeper, at
`scripts/sections/<window>/`. Measured: `ls "TradingTools v2/scripts/07-09am_open"` →
**No such file or directory**. Result: **34 new dead-path references** in live docs at 23:37Z (re-counted **33** at 23:40Z — the outside process kept editing), and four
classes of damage:

1. **Run commands that cannot run** — e.g. `scripts/sections/07-09am_open/README.md:46-48`
   (`cd …/TradingTools v2/scripts` then `"$P" 07-09am_open/run_section.py --check`) and
   `scripts/sections/1-230pm_open/README.md:39-40` (same shape). The file is
   `TradingTools v2/scripts/sections/07-09am_open/run_section.py`.
2. **34 dead `…/TradingTools v2/scripts/<window>…` pointers**, by file:
   `07-09am_open/README.md:68,90,156` · `07-09am_open/chart/README_HOW_TO_EDIT.md:66,136` ·
   `09-10am_open/README.md:31` · `10-11am_open/README.md:20` · `10-11am_open/docs/description.md:5` ·
   `10-11am_open/docs/REPORT_INDEX.md:27` · `10-11am_open/docs/STATUS.md:69,70,72,73` ·
   `11-12am_open/docs/SECTION_HANDOFF.md:68` · `12-1pm_open/docs/SECTION_HANDOFF.md:17` ·
   `12-1pm_open/STATUS.md:109,129` · `core/README.md:72` (`scripts/Restructure 2.0/…` — no
   such folder in v2) · `live/event-classifier/event_phase_classifier_plan.md:9,37-40` +
   `…_status.md:8` (`scripts/event_phase_classifier.py` — the real file is
   `scripts/sections/10-11am_open/tools/event_phase_classifier.py`; `event_london_open_v1.py` /
   `event_london_open_normalized.py` / `TradingWorkflow/…` have **no v2 copy at all**) ·
   `shared_features/.retired/20261122_PLAN_30m_merge.md:270`.
3. **Falsified provenance** — the sweep also rewrote dated historical lines, which now claim a v2
   path for a 2026-11-09/11-10 run: `10-11am_open/docs/PHASE1_TOOL_VERDICTS.md:814` ·
   `11-12am_open/docs/PHASE0_LOCAL_TOOL_AUDIT.md:331` · `11-12am_open/docs/PHASE1_TOOL_VERDICTS.md:743` ·
   `12-1pm_open/docs/PHASE0_LOCAL_TOOL_AUDIT.md:143,153` ·
   `12-1pm_open/docs/PHASE1_TOOL_VERDICTS.md:639,655,658` · `11-12am_open/DETECTORS.md:28`.
   These were `OK (historical)` before the sweep; they should go back to the v1 path or be marked.
4. Untouched and still wrong: `scripts/core/README.md:72` design-doc pointer (v1 `Restructure 2.0`
   plan has no v2 copy).

### B.3 OK — 134 rows at snapshot (no action), count only
- `scripts/**` — 32 rows: dated acceptance/verification transcripts
  (`PHASE0_*`, `PHASE1_TOOL_VERDICTS.md` 2026-11-09/10), `shared_features/.retired/**`,
  struck-through superseded rows, `Source:`/`From` provenance lines in the "Report summery and
  notes" files.
- `_foundation/**` — 81 rows in 7 files (`pointer-audit.md` 45, `fills-census.md` 19,
  `COPY_MANIFEST.md` 5, `tooling-inventory-gap.md` 5, `path-audit.md` 4, `DEAD-PATH-FOUND.md` 2,
  `OWNER-RULINGS.md` 1). Each file's own header declares it a dated read-only record (e.g.
  pointer-audit: "Read-only pass … this file is the only artifact written"); naming v1 paths is
  its deliverable. **Do not "repoint" these.**
- `miniend/**` — 21 rows: `> Source:` provenance headers in `rules/**` (17), `rules/INDEX.md:8`
  source column, and 3 rows in `docs/operations/scribe.md:15-17` (table explicitly labels the
  v1 row "(v1) · Frozen … legacy v0 reference only" and the mirror row "STALE snapshots — do not
  use"). Borderline: `scribe.md:15` still points at the retired `scripts/pipeline/scribe_v1/`
  mirror as "reference/sample"; the tree exists on disk (992 files, 90 deletions staged) so the
  pointer resolves today, but it points into a retired mirror.

### B.4 Token detail (snapshot)
- **T3 `TradingTools/data/perf.db` — 8 rows, all in `_foundation/pointer-audit.md`** (OK, record).
  Which is live? v2 code answers unambiguously for perf: `TradingTools v2/_paths.py:90`
  `PERF_DB = CANONICAL_DATA/"perf.db"` → `TradingTools v2/data/duckdb/perf.db` (557,056 B,
  Dec 12), also used by `core/checkability.py:65` and `core/facet_query.py:12`. The root
  `TradingTools/data/perf.db` (380,928 B, Sep 6) is never read by v2 code. **No live doc points
  at the v1 perf.db**, so nothing to repoint.
- **T4 `scripts/pipeline/` — 2 rows, both `miniend/docs/operations/scribe.md:15-16`** (OK —
  labelled reference / "STALE snapshots — do not use").
- **T5 `_run_query.py` — 2 rows, both `_foundation/pointer-audit.md:146,229`** (OK, record).
  Note the tool itself exists only in v1 (`TradingTools/miniend/_run_query.py`); v2's
  `scripts/live/query-ai/_raccoon_query.py` has no catalog doc (see §C.3).
- **T2 `TradingTools\miniend` — 29 rows**, all backslash citations: `rules/**` 17 provenance
  headers, `sections/**` 10 "Source:/From" lines in hand-off notes, `_foundation` 2. All OK.

### B.5 Related inconsistency found while verifying (not a v1-path hit)
Two path resolvers disagree about `global_processed.duckdb`:
`TradingTools v2/_paths.py:83-91` (`CANONICAL_DATA … v2 owns the DBs: data/duckdb/`,
`GLOBAL_DB = TradingTools v2/data/duckdb/global_processed.duckdb`, mtime Nov 29) **vs**
`TradingTools v2/scripts/core/store.py:52-53` (`TOOLS_ROOT = parents[3]`,
`DB_PATH = <repo>/TradingTools/data/global_processed.duckdb`) — and the sections' writes this
session landed in the root `TradingTools/data/global_processed.duckdb` (mtime 23:14 today, with
`.bak-20261220-legacyclean` / `.bak-20261220-t5ids`). **No doc states which is canonical**;
`_paths.py` and `store.py` cannot both be right.

## C. Docs that exist in v1 but not v2

**Layout note first (it changes the question).** The v1 per-window doc tree is
`TradingTools/miniend/scripts/<window>/{README.md,docs/**}` — there is no `sections/`
level in v1 (`find TradingTools/miniend -maxdepth 5 -type d -name sections` returns only
`.../scripts/charttools/sections`, a chart-payload subsystem with no `docs/`). v2 added the
`sections/` level. And `TradingTools/miniend/docs/` **never existed in v1** — so v2's
`miniend/docs/` (INDEX + areas + operations + rules) is new material, not an import.

**Answer to "did the docs get imported?": yes, name-for-name, all six windows.**

| window | v1 `README.md` + `docs/**` | v2 same | v1-only |
|---|---|---|---|
| 07-09am_open | 2 | 2 | none |
| 09-10am_open | 2 | 2 | none |
| 10-11am_open | 12 files (+`archive/10-11am/Restructure plan.txt`) | identical | none |
| 11-12am_open | 11 | identical | none |
| 12-1pm_open | 7 | identical | none |
| 1-230pm_open | 4 | identical | none |
| shared: v1 `miniend/scripts/docs/` (30 files) vs v2 `scripts/pipeline/docs/` | 30 | 30, same names | none |

**Files present in v1 with NO v2 counterpart (the real gaps):**

1. `TradingTools/miniend/README.md` — **no `TradingTools v2/miniend/README.md`**. v2's entry
   doc is `TradingTools v2/miniend/docs/INDEX.md`, declared only by a one-line
   `TradingTools v2/miniend/docs/.role` ("docs/ — permanent documentation home (INDEX.md is
   the map)"). Nothing at `TradingTools v2/miniend/` points a reader at it: the directory
   holds `.role` + 6 subdirs and no `.md`. Verdict: **intentional replacement, but the
   landing point is undocumented** — a reader entering the miniend area cold sees no entry.
2. `TradingTools/miniend/STATUS.md` — no v2 counterpart at miniend root. v2 carries
   `STATUS.md` only at section level, and only for 2 of 6 sections
   (`10-11am_open/docs/STATUS.md`, `12-1pm_open/STATUS.md`); 07-09am, 09-10am, 11-12am,
   1-230pm have none. Verdict: **not replaced** — v2 has no area-level status doc
   (`_loop/loop_state.json` is bookkeeping, not a status narrative).
3. `TradingTools/miniend/query-catalog.md` — no v2 counterpart anywhere. It is the catalog
   of `_run_query.py` commands, and `_run_query.py` itself exists **only** in v1
   (`TradingTools/miniend/_run_query.py`; v2's equivalent tool is
   `TradingTools v2/scripts/live/query-ai/_raccoon_query.py`). Verdict: **not imported, and
   the v2 replacement tool has no catalog.** The v1 file is also itself stale (last updated
   2026-07-26, paths like `miniend/perf/session_metrics.json`).
4. `INVENTORY.md` / `FEATURE_MATRIX.md` — **the "v2 replaced them with REPORT_INDEX.md"
   hypothesis is false.** Both were carried over verbatim: `FEATURE_MATRIX.md` exists in v2
   for 10-11am / 11-12am / 12-1pm / 1-230pm (+ `scripts/pipeline/docs/`), and
   `INVENTORY.md` for 1-230pm (+ shared). `REPORT_INDEX.md` exists in **only 3 of 6** v2
   sections (07-09am, 09-10am, 10-11am); 11-12am, 12-1pm and 1-230pm have **no
   REPORT_INDEX.md at all** — so the per-section "what reports exist" standard is 3/6 adopted.
5. Not docs, listed for completeness (24 v1-only `.md` files outside `docs/` and outside
   `README.md`): rendered `reports/shared_*.md`, `.retired/*.md`, `findings/*.md`. These are
   outputs/retired notes, not documentation — no action.

`REPORT_INDEX.md` was **not** renamed from anything: it exists in both trees for the same
three windows. v1 has **zero `INDEX.md` files anywhere**; v2 has two
(`miniend/docs/INDEX.md`, `miniend/docs/rules/editing/INDEX.md`) — both v2-only additions.

## D. Summary counts

| metric | count |
|---|---|
| live `.md` files in the audited set | **193** |
| session changes with NO standing live doc — snapshot 23:30Z | **7 of 7** (items 1–7) — only `PLAN_AUDIT_LEDGER.md` / `NEXT_SESSION-2026-12-20.md` carried them |
| … after the 23:32Z outside edits | **2 of 7 still no doc** (items 1, 4) · **3 partial** (items 2, 3 via the 23:32Z lines, 5) · **1 documented one-way** (item 6) · **1 plan-only** (item 7) |
| session changes documented | 1 (item 6: reachable from `architecture/ARCHITECTURE.md:35-37` + `INSTRUCTIONS.md:46-48` + `v2-navigation.md:61-83`, but **zero** inbound links from `miniend/docs/INDEX.md` or the v2 tree) |
| live docs that CONTRADICT this session's state | **4 files** — `07-09am_open/docs/REPORT_INDEX.md:35,74` (`section_id='07-09am'`); `10-11am_open/docs/REPORT_INDEX.md:39-43,86-95,121-124,135-137` + `10-11am_open/README.md:64-70` (`17`, `3×17=51`, stage named `length`); `charttools/TOOLING.md:55-60,103` (4 of 6 sections ❌, `17`, "4 more windows") |
| B — v1-path hits at snapshot (23:30Z) | **172** (T1 131 · T2 29 · T3 8 · T4 2 · T5 2) |
| B — MUST-FIX at snapshot | **38** rows / 23 files (all T1, all under `scripts/**`) |
| B — OK (historical / provenance / audit record) | **134** rows (32 scripts + 81 `_foundation` + 21 `miniend`) |
| B — MUST-FIX present now (23:40Z) | 0 v1 `scripts/` pointers left — but **33–34 dead-path refs** (moving) to `TradingTools v2/scripts/<window>…` created by the 23:35Z outside sweep, incl. **9 falsified dated transcripts**; T1 now 71 (69 `_foundation` + 2 `miniend`), T2 29 — all OK-class |
| C — v1-only doc files (README + `docs/**`, 6 windows + shared `scripts/docs/`) | **0** — v2 imported every doc name-for-name |
| C — v1 root docs with no v2 counterpart | **3**: `miniend/README.md`, `miniend/STATUS.md`, `miniend/query-catalog.md` |
| C — `INVENTORY.md`/`FEATURE_MATRIX.md` replaced by `REPORT_INDEX.md`? | **No** — carried over verbatim; `REPORT_INDEX.md` exists in only **3 of 6** v2 sections |
| C — v1 `miniend/docs/` existed? | **No** — v2's `miniend/docs/` (INDEX/areas/operations/rules) is new material |

### What to do next (ordered, top 5)
1. **Repair the 23:35Z sweep's path shape** (34 rows + the run commands in
   `07-09am_open/README.md:46-48`, `1-230pm_open/README.md:39-40`): `TradingTools v2/scripts/<window>`
   → `TradingTools v2/scripts/sections/<window>`; and restore the dated 2026-11-09/10
   transcripts (`PHASE0_*`, `PHASE1_TOOL_VERDICTS.md`) to their original v1 paths so provenance is
   not falsified. `event_london_open_v1.py`, `event_london_open_normalized.py`,
   `TradingWorkflow/…patterns.md` and `scripts/Restructure 2.0/…` have no v2 copy — decide
   (delete the pointer or state the file is gone).
2. **Rewrite the 4 contradicting docs** to the 21-date / `_open` / `migrate` reality:
   `07-09am_open/docs/REPORT_INDEX.md:35,74`; `10-11am_open/docs/REPORT_INDEX.md:39-43,86-95,121-124,135-137`;
   `10-11am_open/README.md:64-70`; `charttools/TOOLING.md:55-60,103`.
3. **Finish the missing/garbled docs** (items 1–4): state the `<window>_open` section-id
   convention in `scripts/core/README.md` (next to `:36`) and fix `07-09am_open/docs/REPORT_INDEX.md:35,74`;
   the `## migrate stage` lines added at 23:32Z cover 3 READMEs but not
   `miniend/docs/operations/pipeline.md` or the `10-11am_open/README.md:43` `--only` list; and the
   `length`→`event_data` family rename + `17→21` are still undocumented and contradicted.
4. **Close the docs-home one-way door**: add a "where to read v2" row in
   `miniend/docs/INDEX.md` pointing at `architecture/docs/v2-navigation.md` / `v2-map.md` /
   `v2-sections.md`; add a `TradingTools v2/miniend/README.md` (or a pointer at the root) so a
   reader landing in `miniend/` finds `docs/INDEX.md`; settle `query-catalog.md`
   (document `_raccoon_query.py`) and `STATUS.md` (area-level status).
5. **Resolve the DB-path contradiction and document it**: `_paths.py:83-91` says v2 owns
   `TradingTools v2/data/duckdb/global_processed.duckdb`; `core/store.py:52-53` writes
   `TradingTools/data/global_processed.duckdb` (where this session's rows landed). One doc line
   must say which is canonical before anyone follows `_paths.py` to the wrong DB.

## External note appended by the outside sweep — NOT produced or verified by this audit

> This block was copied verbatim by that process into this file at 23:32Z. **This audit did not
> run `run_all.py` and does not vouch for it.** Verified counter-point: the "repointed to
> `TradingTools v2/scripts`" targets do not exist — the sections live at
> `TradingTools v2/scripts/sections/<window>/` (§B.2, 34 dead paths, measured 23:40Z), and the
> 4 contradicting docs listed in §D were still unchanged at 23:40Z.

> (Heading as written by that process: `## STATUS (2026-12-20 23:32 UTC) — SWEEP DONE`.)

Swept: 21 (§B must-fix) + 3 worker-missed (`12-1pm_open/STATUS.md`, `10-11am_open/docs/STATUS.md`, `shared_features/.retired/20261122_PLAN_30m_merge.md`) + 7 late-found section docs (`10-11am_open/docs/{description,PHASE1_TOOL_VERDICTS}.md`, `11-12am_open/{DETECTORS,PHASE0_LOCAL_TOOL_AUDIT,PHASE1_TOOL_VERDICTS}*.md`, `12-1pm_open/docs/PHASE{0,1}_*`) = 31 docs repointed to `TradingTools v2/scripts`.

Doc gaps filled: `## migrate stage` in 3 section READMEs; `SECTION_PAYLOADS` line in `charttools/SERVE.md`; `section_findings` 21-date rule line in `miniend/docs/INDEX.md` (line 68).

Remaining v1 refs (intentional): `docs/DOCS_AUDIT-2026-12-20.md` (this audit), `miniend/docs/operations/scribe.md` (v1 frozen table row), 3 historical plan files stating "v1 retired, do not delete".
Witness: `run_all.py --check` → All 7 sections passed (2026-12-20T23:32:25Z).
