# Tinsel Alpha S6 Proposal — SKILLS v2

> Author: tinsel-alpha (opencode worker) · Date: 2026-12-07 · Section: S6 SKILLS
> Basis: P2_S6_FINAL.md, P3_S6_DATA.md, Proposals_S6/raccoon/S6_SKILLS_v2.md (measured), raccoon-coach/SKILL.md (full read), daily-events/references/quick-checklist.md (full read), grep/wc/existence checks on disk.
> Rule: **plans only** — no file moved, no skill edited.

---

## 0. One-line finding (priority W1)

**The trading skills do not fully run as written: core raccoon-coach commands (`_raccoon_query.py`, `session_startup.py`) execute, but the skills contain broken file pointers (missing `references/operational.md` in raccoon-coach and miniend, missing event scripts named by daily-events, missing miniend tool paths, and stale playbook pointers). The "load references/operational.md" instruction is a dead procedural step in 2/3 trading skills.**

---

## 1. The skill census (measured, all skills)

### 1.1 All `.hermes/skills/*/SKILL.md` (line + char cost proxy)

| Skill | SKILL.md lines | SKILL.md chars | Refs (lines) | Dir total (lines, where refs exist) | Trading? | In P2 scope? |
|---|---:|---:|---|---:|---|---|
| raccoon-coach | 372 | 17696 | 0 (refs dir missing) | 372 | Yes | Yes |
| miniend | 244 | 13012 | 0 (refs dir missing) | 244 | Yes | Yes |
| daily-events | 235 | 11378 | operational 159 + quick-checklist 81 | 475 | Yes | Yes |
| session-continuity | 230 | 10926 | 0 | 230 | No (general coding) | No (named out-of-scope by P2) |
| db-data-pipeline | 147 | 7986 | known-issues 170 + etl-script-reviews 110 + etl-script-map 74 | 501 | Data/ETL (trading-adjacent) | No |
| project-structure | 93 | 3837 | 0 | 93 | Infra/nav | No |
| run-daily | 122* | 5054 | 0 | 122* | Ops | No |
| modern-web-guidance | 101* | 8973 | many (non-trading guides) | large | No | No |
| free-worker-dispatch | 95* | 5125 | 0 | 95* | Ops/dispatch | No |

\* line counts for non-focus skills from `wc -l` quick check omitted in detail except char proxy; focus measurement used the 6 required files + targeted greps. Char proxy command covers all SKILL.md files.

**P2-named "6 out-of-scope" check (W2):** P2 §4.5 / dispatch names `session-continuity, project-structure, db-data-pipeline, charttools-layer-design, nt-chart-reading, trading-session-prep`. On disk: session-continuity EXISTS, project-structure EXISTS, db-data-pipeline EXISTS. **charttools-layer-design MISSING, nt-chart-reading MISSING, trading-session-prep MISSING** from `.hermes/skills/`. P2 excludes 6 names but 3 are absent from this tree.

---

## 2. What dies / merges / moves

**No re-proposal of ban list A.** The moves below are only the W1/W4/W6-driven deltas (broken pointers / dead refs / coupling guards):

| # | Item | Disposition | Why (evidence) |
|---|---|---|---|
| D-A | `raccoon-coach` -> `references/operational.md` load instruction (L54, L104-107) | **FIX or DROP pointer** | Target missing on disk (`MISS .hermes/skills/raccoon-coach/references/operational.md`). A procedure step that says "Load..." cannot run. |
| D-B | `miniend` -> `references/operational.md` (L56, L85) | **FIX or DROP pointer** | `.hermes/skills/miniend/references/` missing. Same dead procedural pointer. |
| D-C | `daily-events` body script pointers to root-level `scripts/event_london_open_v1.py`, `event_london_open_normalized.py`, `event_measurer.py`, `pre_london_scanner_v4.py` | **REPOINT to actual locations or mark stale** | All 4 MISS at named paths; actual event scripts exist under subdirs (`10-11am_open/tools/event_length_measurer.py`, `09-10am_open/tools/event_london_opening.py`) while the named root scripts were not found. Runnability break for Usage commands. |
| D-D | `miniend` tool paths: `src/time_region_perf.py`, `scripts/spike_analyzer.py`, `scripts/testing_trading-11_25/import_session.py`, `scripts/testing_trading-11_25/create_perf_db.py` | **REPOINT/VERIFY** | MISS at named paths; `spike_analyzer.py` exists at `TradingTools/spike_analyzer.py` (wrong path in skill). |
| D-E | `raccoon-coach` `TradingRuleBook-checklist.md` pointer (L352) vs L157 "NOT present" | **REMOVE stale pointer** | File MISS; skill self-contradicts (says NOT present, then lists it). |
| D-F | `raccoon-coach` `market-feedback.md` mention (L152 "retired") | **KEEP mention only if marked retired; no load pointer** | File MISS; text already says retired - harmless but dead name. |
| D-G | `daily-events` `references/quick-checklist.md` | **KEEP, but add explicit pointer from SKILL.md** | File exists (81 lines) but SKILL.md has no "quick-checklist" pointer (grep exit 1). Orphan reference: useful but undiscoverable from parent. |
| D-H | `db-data-pipeline` SKILL.md line 123 pointer to `TradingTools/etl/etl-script-map.md` | **REPOINT to actual ref path** | Named path MISS; actual ref exists at `.hermes/skills/db-data-pipeline/references/etl-script-map.md`. (Out of P2's 3, but a broken-pointer class example.) |

---

## 3. The label vocabulary (PROCESS / REFERENCE / CONTENT / POINTER — cite locked)

Cite (locked by P2 §4.4 / S3 vocabulary direction / raccoon proposal): **PROCESS** ("do"), **REFERENCE** ("true/lookup"), **CONTENT** ("sample to imitate"), **POINTER** ("map to other file/location").

Application in this proposal (delta only, not re-proposing raccoon's block map):
- **PROCESS (runnable):** a step is only PROCESS if its command/path resolves on disk now. W1 shows several PROCESS-labeled instructions fail this test (dead `Load references/operational.md` step; dead script commands).
- **POINTER:** every file/path token is a POINTER; W1/W4 classify pointers as `RESOLVES` / `BROKEN` / `WRONG-PATH` / `ORPHAN-TARGET`.
- **REFERENCE:** quick-checklist.md is REFERENCE/LOOKUP but currently an ORPHAN-TARGET (no parent pointer).
- **CONTENT:** unchanged (ban A.6 owns destination).

No new label invented; I only add a pointer-status sub-qualification (RESOLVES/BROKEN/WRONG-PATH/ORPHAN) as a measurement axis, not a vocabulary replacement.

---

## 4. Migration order with gates

Builds on raccoon's S6-G0..G5 (ban A items) but inserts a W1 gate before moves (measurement-first, runnability-first):

| Gate | Step | Pass condition |
|---|---|---|
| **S6-G0** | (raccoon) re-baseline preamble/procedure/dir totals | unchanged from ban A.8 / A.7 |
| **S6-G0a (NEW, W1)** | **Pointer audit: extract every file/path token from the 3 trading skills; classify RESOLVES/BROKEN/WRONG-PATH/ORPHAN** | Broken-pointer table produced; every BROKEN has disposition (fix pointer / move file / drop instruction). No "load X" instruction points to a missing file. |
| **S6-G0b (NEW, W6)** | **Project-coupling audit: list project-root/absolute/DB-path references per skill** | Known coupling documented; anchor-guard decision made with current-state baseline (not "new after rebuild" assumption). |
| **S6-G1** | (raccoon) classify blocks PROCESS/REFERENCE/CONTENT/POINTER | unchanged |
| **S6-G2** | (raccoon) move raccoon-coach non-procedure blocks | unchanged |
| **S6-G3** | Rewrite pointers to S1 tree paths **and fix BROKEN pointers found in G0a** | 0 broken pointers; 0 old-tree pointers (where target exists in S1 tree). |
| **S6-G4** | Add project-root anchor guard (P2 §5) | Guard matches actual coupling found in G0b. |
| **S6-G5** | daily-events dir budget + reference graph | quick-checklist is either pointed-at or explicitly declared standalone with discoverable index. |

---

## 5. Field dictionary — YOUR DELTAS ONLY

Deltas only (raccoon's A.8/A.7 fields assumed):

1. **`pointer_status`** — per referenced path token: `RESOLVES` | `BROKEN` | `WRONG_PATH` | `ORPHAN_TARGET` (file exists but no parent points to it). Measured by disk existence test.
2. **`runnable_command`** — for command examples: `RUNS_HELP` | `RUNS` | `BROKEN_PATH` | `UNVERIFIED`. Measured by `--help`/execution probe.
3. **`project_coupled`** — boolean/enum per skill: does SKILL.md contain project-absolute or project-relative paths (`TradingTools/`, `.duckdb`, `.venv`, `E:/1TradingApp`)? Measured by grep.
4. **`parent_points`** — for each reference file: list of parent SKILL.md files that reference it (or `NONE`).

No other field changes.

---

## 6. Measurements — each with the exact command

| # | Claim | Command / method | Result |
|---|---|---|---|
| M-W1-1 | raccoon-coach referenced file-like tokens (unique) | `grep -oE '[A-Za-z0-9_./\\:-]+\.(md|py|duckdb|db|csv|png)' .hermes/skills/raccoon-coach/SKILL.md \| sort -u` | 21 tokens (includes `_raccoon_query.py`, `session_startup.py`, `references/operational.md`, playbooks, DBs, scripts) |
| M-W1-2 | Broken/missing pointer targets (disk existence test) | Python `os.path.exists()` over extracted paths (see command log: `python - <<'PY' ...`) | **BROKEN:** `.hermes/skills/raccoon-coach/references/operational.md` MISS; `TradingRuleBook-checklist.md` MISS; `market-feedback.md` MISS (named as retired). **RESOLVES:** `_raccoon_query.py`, `session_startup.py`, `perf.db`, `replaydata.duckdb`, `Trading_Index.md`, `migrate_index_md.py`, `vision/capture_nt.py`, `.venv/Scripts/python.exe`, architecture files, trade-analysis/trading-reference/TradingRuleBook/TradingRuleBook-index. |
| M-W1-3 | Core commands actually run (`--help`) | `"E:/1TradingApp/.venv/Scripts/python.exe" "TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/_raccoon_query.py" --help \| head -12` ; same for `session_startup.py` | Both return usage/help (exit 0). `_raccoon_query.py` supports `--date/--from/--lock/--to/--instrument/--levels/--compact/--digestion/--hourly/--mid-setup`. |
| M-W1-4 | miniend broken pointers | `grep -n "references/" .hermes/skills/miniend/SKILL.md` + `ls .hermes/skills/miniend/references/` + existence test | `references/operational.md` referenced at L56,L85 but `miniend/references/` dir missing. Also `src/time_region_perf.py` MISS; `scripts/spike_analyzer.py` MISS at named path (`TradingTools/spike_analyzer.py` exists elsewhere = WRONG_PATH); `scripts/testing_trading-11_25/import_session.py` MISS; `scripts/testing_trading-11_25/create_perf_db.py` MISS. |
| M-W1-5 | daily-events broken pointers | existence test for paths named in daily-events SKILL.md | BROKEN at named paths: `scripts/event_london_open_v1.py`, `scripts/event_london_open_normalized.py`, `scripts/event_measurer.py`, `scripts/pre_london_scanner_v4.py` (all MISS). RESOLVES: `10-11am_open/tools/event_length_measurer.py`, `09-10am_open/tools/event_london_opening.py`, `Daily_Events_UTC.md`, `event-list.md`, `2026-08-10_NQ_EU_patterns.md`, `findings/`, both refs files. |
| M-W1-6 | Broken-pointer count (conservative, unique named targets) | manual count from M-W1-2/4/5 (unique missing/wrong targets) | **raccoon-coach:** 3 unique broken targets (`references/operational.md`, `TradingRuleBook-checklist.md`, `market-feedback.md` [retired name]) + 2 load-instruction sites pointing at missing operational.md. **miniend:** 5 broken/wrong targets (`references/operational.md`, `src/time_region_perf.py`, `scripts/spike_analyzer.py` wrong path, `import_session.py`, `create_perf_db.py`). **daily-events:** 4 broken script targets. **Total unique broken/wrong targets across 3 skills: 12.** |
| M-W6-1 | Are skills already project-coupled today? | `grep -nE 'TradingTools/|E:/|E:\\|\.hermes/|\.venv|replaydata\.duckdb|perf\.db|_raccoon_query|session_startup' .hermes/skills/{raccoon-coach,miniend,daily-events}/SKILL.md \| head` (per file) | **Yes, already coupled.** raccoon-coach: 30+ matches including absolute `E:/1TradingApp/...`, `.venv/Scripts/python.exe`, `TradingTools/data/perf.db`, `replaydata.duckdb`, `Trading sessons/query-ai-scripts`. miniend: `TradingTools/miniend/...`, `TradingTools/data/*.db`, `E:\\1TradingApp\\...` paths. daily-events: `TradingTools/miniend/scripts/...`, `E:/1TradingApp/...`, `/e/1TradingApp/.venv/...`. |
| M-W6-2 | Coupling is not new post-rebuild | same grep evidence + path existence | All 3 already contain project-rooted absolute/relative paths and project DB names. P2 §5's "new property" is **already true today**; rebuild may worsen/relocate it, but coupling exists now. |
| M-W3-1 | raccoon-coach session-start/time-jump procedure locations | `grep -n "Session Start\|Time Jump\|Time Jump Protocol\|Session Start Protocol" .hermes/skills/raccoon-coach/SKILL.md` | L124 `## Time Jump Protocol`, L135 `## Session Start Protocol` (also live-coaching protocol around them). |
| M-W3-2 | session-continuity overlap with raccoon-coach session-start procedure | `grep -n "Session Start\|Time Jump\|UTC\|lock\|session_startup\|_raccoon_query" .hermes/skills/session-continuity/SKILL.md` | Matches are incidental examples only: L61/L143/L154 mention `_raccoon_query.py`/`session_startup.py` as example tasks; L41 "UTC date" in STATUS template; no Time Jump protocol, no trading-session-start procedure, no no-future-data lock. Headings show general PLAN/STATUS coding workflow. **No procedural duplication.** |
| M-W4-1 | Reference files present | `find .hermes/skills -name '*.md' -path '*references*' -exec wc -l {} \; \| sort -rn` | 5 trading-skill refs: db-data-pipeline known-issues 170, etl-script-reviews 110, etl-script-map 74; daily-events operational 159, quick-checklist 81. (modern-web-guidance has many non-trading refs.) |
| M-W4-2 | Parent points at ref? | `grep -n "<refname>" <parent>/SKILL.md` | daily-events: `operational.md` referenced (L55,L102) ✅; `quick-checklist.md` NOT referenced (grep exit 1) ❌ ORPHAN_TARGET. db-data-pipeline: known-issues/etl-script-reviews/etl-script-map referenced by absolute `.hermes/skills/...` paths (L115,117,118) ✅ but line 123 also points to `TradingTools/etl/etl-script-map.md` which MISS (BROKEN duplicate pointer). miniend/raccoon-coach: reference `references/operational.md` but refs dir missing ❌ BROKEN. |
| M-W2-1 | The 6 named out-of-scope skills exist? | `for s in session-continuity project-structure db-data-pipeline charttools-layer-design nt-chart-reading trading-session-prep; do if [ -d .hermes/skills/$s ]; then echo yes; else echo MISSING; fi; done` + `ls .hermes/skills/` | Exists: session-continuity (230 lines), project-structure (93), db-data-pipeline (147 + 354 refs). Missing: charttools-layer-design, nt-chart-reading, trading-session-prep. |
| M-W5-1 | Char cost proxy (load cost) | `wc -c .hermes/skills/*/SKILL.md \| sort -rn` | raccoon-coach 17696 chars (largest SKILL.md), miniend 13012, daily-events 11378 (SKILL.md only), daily-events dir 22480 chars total. Total SKILL.md chars across all skills 83987. |
| M-W5-2 | raccoon-coach move savings proxy | size of identified non-procedure blocks from ban A (L173-221 ~49 lines, 330-368 ~39 lines) as rough proxy; chars not line-exact measured here | ~88 lines / roughly ~24% of 372-line file would move if ban A.3 accepted; **estimate only** (char count per block not measured). |

---

## 7. Open decisions + recommendation (+ rejected alternative)

- **D-W1-A: How to treat missing `references/operational.md` in raccoon-coach/miniend?** **Recommend:** remove/replace the "Load references/operational.md..." instruction with an inline pointer to the actual canonical location (or inline the needed procedure) and make G0a fail on missing load targets. *Rejected alternative:* keep the pointer as "future refactor target" — rejected because it is a current broken PROCEDURE step, not a future naming issue.
- **D-W1-B: daily-events root-level script names (`event_london_open_v1.py`, etc.)** **Recommend:** verify canonical current script locations, then repoint SKILL.md to the real paths (or delete dead commands). *Rejected:* leave as-is because "scripts dir exists" — the named files do not exist.
- **D-W4-A: quick-checklist.md orphan status.** **Recommend:** add one explicit pointer from daily-events SKILL.md to `references/quick-checklist.md` (and keep it standalone per P2). *Rejected:* merge into SKILL.md — would bloat SKILL.md and contradict P2's standalone-reference decision.
- **D-W6-A: P2 §5 "new property" wording.** **Recommend:** rewrite §5 premise to "already project-coupled today; rebuild must not worsen and must add an explicit anchor/guard." *Rejected:* keep P2 wording — it is factually contradicted by M-W6-1.
- **D-W2-A: Out-of-scope list hygiene.** **Recommend:** P2 should name only skills that exist (or mark missing) and state why session-continuity/project-structure/db-data-pipeline are excluded (different domain / infra / ETL). *Rejected:* keep stale names — creates phantom scope.

---

## 8. Risks

- **R1 (load-bearing): Broken procedural pointers make skills non-runnable in the exact places they claim to be procedures.** raccoon-coach/miniend instruct the agent to load `references/operational.md` which does not exist; daily-events gives command lines for missing scripts. A user following the skill hits a dead end. (W1)
- **R2 (load-bearing): Project-coupling is already present, so "global skill" assumption is already unsafe.** Moving refs without anchor/guard will compound an existing coupling problem, not create a new one. (W6)
- **R3: Wrong-path vs missing-path ambiguity.** `spike_analyzer.py` exists at `TradingTools/spike_analyzer.py` but miniend points to `TradingTools/miniend/scripts/spike_analyzer.py`; fixing by "delete pointer" would lose a real tool. Needs repoint, not deletion. (W1)
- **R4: Orphan reference (`quick-checklist.md`) is useful but invisible.** P2 calls it standalone, but no parent points to it; agents won't discover it unless they guess the path. (W4)
- **R5: Out-of-scope skill names are stale.** 3/6 named "out-of-scope" skills are absent, which can mislead future dispatches into searching for files that don't exist. (W2)

---

## 9. What this version does differently vs P2_S6_FINAL, P3_S6_DATA and raccoon — numbered, naming the ban item each is NOT

1. **W1 — Runnability/broken-pointer audit (function test).** I traced commands and file pointers: `_raccoon_query.py --help` and `session_startup.py --help` RUN (exit 0), but 12 unique named targets across the 3 trading skills are BROKEN/WRONG_PATH (including missing `references/operational.md` load steps in raccoon-coach+miniend and 4 missing daily-events script paths). P2/P3/raccoon measured size/structure; none tested whether instructions execute or resolve. **Not ban A.1-A.8** (not about line targets, preamble %, 4 blocks, dir line total as sizing claim, 5-turn constraint, CONTENT.LIBRARY, dir_total_lines field, or preamble-vs-procedure counting).
2. **W6 — Project-coupling is already true today.** Grep shows all 3 trading skills already contain project-absolute/relative paths (`TradingTools/...`, `E:/1TradingApp/...`, `.venv`, `perf.db`, `replaydata.duckdb`). P2 §5 frames coupling as a "new property" after rebuild; measurement shows it already exists. **Not ban A.1-A.8.**
3. **W3 — Cross-skill overlap measured (raccoon-coach vs session-continuity): NO procedure duplication.** session-continuity is a general PLAN/STATUS coding workflow; its `_raccoon_query.py`/UTC mentions are incidental examples, not a trading session-start/time-jump protocol. P2's "one copy of a procedure" risk is not evidenced by this pair. **Not ban A.1-A.8.**
4. **W4 — Reference graph/orphan audit.** `daily-events/references/quick-checklist.md` exists (81 lines) but daily-events SKILL.md never points to it (ORPHAN_TARGET). db-data-pipeline SKILL.md contains a broken duplicate pointer to `TradingTools/etl/etl-script-map.md` (MISS) while the actual ref exists under `.hermes/skills/db-data-pipeline/references/`. **Not ban A.1-A.8** (different from "budget refs" / dir size; this is pointer-graph correctness).
5. **W2 — P2's out-of-scope list is stale/under-specified.** Of the 6 named out-of-scope skills, 3 exist (session-continuity, project-structure, db-data-pipeline) and 3 are missing from `.hermes/skills/` (charttools-layer-design, nt-chart-reading, trading-session-prep). P2 does not say why the existing 3 are excluded. **Not ban A.1-A.8.**
6. **W5 — Load-cost proxy (chars) confirms raccoon-coach is the largest SKILL.md.** raccoon-coach 17696 chars; miniend 13012; daily-events SKILL.md 11378 but dir 22480. This supports (but does not re-propose) raccoon's size diagnosis; the new value is the char-cost proxy and the daily-events dir char total. **Not ban A.1-A.8** (supports context, but the new item is token-cost proxy, not the same as line-count claims A.1/A.7).

Ban-list check: I did **not** re-propose A.1 (200-line targets breached), A.2 (preamble 27-43% / two comply on procedure), A.3 (4 raccoon-coach blocks ~100 lines), A.4 (daily-events 477-line dir), A.5 (5-turn/one-reference violated 3/3), A.6 (CONTENT.LIBRARY destination), A.7 (`dir_total_lines`), or A.8 (preamble vs procedure counted separately). I cited raccoon where those are baseline facts.

---

## REVIEW

DONE: W1-priority runnability/pointer audit completed for the 3 trading skills; W6/W3/W4/W2/W5 also measured. Proposal written.
WORK:
- Read 6 required files (format, P2, P3, raccoon S6, raccoon-coach SKILL.md full, quick-checklist.md full).
- Extracted/checked path pointers and command runnability (`--help`) for raccoon-coach/miniend/daily-events; measured skill census and reference graph.
- Wrote 9-section proposal with off-ban findings and command-backed measurements.
DEFERRED:
- Did not measure char cost per moved block (only rough proxy from raccoon's line ranges).
- Did not fully audit modern-web-guidance references (non-trading, out of scope for S6).
- Did not resolve canonical replacement paths for all broken daily-events scripts (need file-location decision).
FILES:
- TradingTools v2/pre_approved_plans/model_proposals/Proposals_S6/tinsel-alpha/S6_SKILLS_v2.md
VERIFIED:
- W1 commands run: `_raccoon_query.py --help` and `session_startup.py --help` returned usage (commands shown in M-W1-3).
- W1 broken pointers: existence test via Python `os.path.exists()` over extracted paths (M-W1-2/4/5) => 12 unique broken/wrong targets across 3 skills.
- W6 coupling: `grep -nE 'TradingTools/|E:/|E:\\|\.hermes/|\.venv|replaydata\.duckdb|perf\.db|_raccoon_query|session_startup' ...` showed project paths in all 3 trading SKILL.md files (M-W6-1).
- W3 overlap: grep for Session Start/Time Jump/UTC/lock/session_startup/_raccoon_query in session-continuity showed incidental examples only, no matching procedure (M-W3-1/2).
- W4 ref graph: `find .hermes/skills -name '*.md' -path '*references*' -exec wc -l {} \;` and parent grep showed quick-checklist orphan + db-data-pipeline broken duplicate pointer (M-W4-1/2).
- W2 scope list: existence loop showed charttools-layer-design/nt-chart-reading/trading-session-prep missing (M-W2-1).
- W5 char proxy: `wc -c .hermes/skills/*/SKILL.md | sort -rn` (M-W5-1).
UNCERTAIN:
- Some "broken" script pointers may have been intentionally renamed/moved; I verified absence at named paths but did not search every possible replacement name beyond targeted `find` patterns.
- `market-feedback.md` is marked retired in raccoon-coach text; counting it as broken pointer is conservative (it is dead as a file, but not an active load step).
- db-data-pipeline broken pointer is outside the 3-skill P2 scope but included as W4 evidence.
NEXT:
- Run G0a pointer audit as a scripted gate (extract path tokens -> existence check -> fail on BROKEN load instructions) before any S6 move/trim.
- Confirm canonical locations for the 4 missing daily-events scripts and repoint or remove dead usage commands.