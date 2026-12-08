# Seaglass Alpha S1 Proposal — Structure Contract v2

> **Author:** seaglass-alpha (opencode worker, general-purpose)
> **Date:** 2026-12-06
> **Section:** S1 SKELETON — the keystone
> **Basis:** P2_S1_FINAL.md + P3_S1_DATA.md + P2_POLISH.md + P2_SECTION_MAP.md + SIMILAR_DATA_STRUCTURES.md (one representative per group) + raccoon + tinsel drafts (both read; nothing they already claim is re-proposed here)
> **Rule:** Plans only. No file moves. No DB writes. Originals in `pre_approved_plans/` untouched. Scope: writes only inside `model_proposals/seaglass-alpha/`.

> **What this version adds beyond raccoon AND tinsel** (not previously proposed by either): corrects the *source-root reality* (sources are in `TradingTools/miniend/`, target is `TradingTools v2/`; `query-catalog.md` / `perf.db` / `perf.db.schema.md` live outside `TradingWorkflow/`; tinsel's "scripts outside `TradingTools v2` are not moved" fence contradicts its own move step); pins *DB identity* (two `replaydata.duckdb` copies on disk; `global_processed.duckdb` / `perf.db` / `historicaldata.duckdb` / `news_sentiment.duckdb` / `data/features/replay.duckdb` outside the target; `perf.db` home `TradingTools/data/`); corrects the *window-package uniformity* claim (actual per-dir layout differs; `reports/` + `README.md` omitted by both; `09-10am_open` lacks `chart/`; `11-12am_open`/`12-1pm_open` lack `render_parts/`/`findings`; in-package junk); adds `section.meta.json` *census self-report drift* + `schema`-id + `docs.missing` validation; distinguishes *per-window* `findings/`/`reports/`/`event_*` + `scripts/findings/` from the global 54; maps previously-unmapped scripts subtrees (`_shared`, `core`, `orchestrator`, `tools`, `docs`, `tests`, `Trading sessons/query-ai-scripts`, loose notes); fixes `query-ai-scripts` *location* (not `scripts/query-ai-scripts`); corrects *CSV count* (15 on disk vs "12" claimed) + `504` recount-need + export-timestamp-vs-session-date + `Playback101`/replay + `NQ SEP26` + 24-col trailing-comma header + `$`-formatted money + US-locale timestamps + no-TZ; adds *Windows integrity* measurements (CRLF/LF, BOM, encoding, trailing-newline, `.gitignore`/`git check-ignore`, no `.gitattributes`); resolves the *verbatim-transplant vs no-spaces/no-typo naming* contradiction; and adds novel open-decision resolutions, risks, validation checks, and a `NOT-RECOVERABLE`/`UNCLASSIFIED` hardening. See §9. Already-covered items (raccoon+tinsel): `tooling/`, two-database truth, CSV→DB import step, verbatim window transplant, Phase A/B build order, 08-010 / triple-md5 / dead-R-EXIT-01 / dead-`TradingRuleBook-template.md` deletions, 14+ measurements, delete-gate-after-soak, pointer-stub-with-expiry, machine-only backfill + `NOT-RECOVERABLE`, classifier quarantine, `guidance/`+`reference/` admission tests, `event-list.md` test, `UNCLASSIFIED`, perf.db-legacy-until-measured, etc. are NOT repeated here.

---

## 1. The Tree (v2)

Root target `TradingTools v2/`; source root pinned `TradingTools/miniend/` (see §1.1).

```
TradingTools v2/
+-- rules/                 # D-RULES — rules & normative references only
|   +-- TradingRuleBook.md
|   +-- TradingRuleBook-index.md
|   +-- Daily_Events_UTC.md
|   +-- OBV_MFI_RuleBook.md
|   +-- query-catalog.md            # source: TradingTools/miniend/query-catalog.md (NOT in TradingWorkflow root; NOT counted in P3's 94)
|   +-- perf.db.schema.md           # source: TradingTools/data/perf.db.schema.md (NOT under TradingWorkflow; NOT TradingTools v2/data/)
|   +-- event-list.md               # placement per content test; single home (see §5-N4)
|   +-- trading-reference.md        # pointer stub w/ expiry (already-covered pattern; listed for completeness)
|   +-- trade-analysis.md           # reduced to field pointer (already-covered; listed)
+-- guidance/              # D-GUIDANCE — methodology citing R-IDs, never restating; admission test README first
+-- reference/             # D-REFERENCE — stable lookup; admission test
+-- session/               # D-SESSION — exactly ONE session store
|   +-- template/
|   +-- archive/
+-- evidence/              # D-EVIDENCE-DB files; DB canonical
|   +-- findings/                    # global Trading sessons/findings source; staged then imported (already-covered retention pattern)
+-- tooling/               # D-TOOLING — code (already-covered node); see §1.3 for corrected inner mapping
|   +-- windows/                     # verbatim section-packages; see §1.3 (corrected inner inventory)
+-- index/
+-- data/                  # see §1.2 — actual DBs are NOT currently inside TradingTools v2/
+-- _plan/
|   +-- manifests/
```

### 1.1 Source roots are pinned; target is separate (NEW — neither draft verified on disk)

- **`SRC_ROOT = TradingTools/miniend/`.** Actual sources (measured): `TradingWorkflow/` at `TradingTools/miniend/TradingWorkflow` (6 root `.md` + `Feedback/` + `Old TradingSessons/` + `Trading sessons/`, NOT inside `TradingTools v2/`); `scripts/` at `TradingTools/miniend/scripts`; `query-catalog.md` at `TradingTools/miniend/query-catalog.md`; `query-ai-scripts/` at `TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts`.
- **`TARGET_ROOT = TradingTools v2/`.** Measured current contents of `TradingTools v2/`: `_plan/`, `pre_approved_plans/`, `Approved plan (not started)/`, `completed plans/`, `Instruction_short_term.md`, `TRADING_SESSION_SKILLS.md`. There is NO existing `TradingWorkflow/`/`scripts/` inside it. P2/P3's `TradingWorkflow/` + `scripts/` shorthand and the claim `query-catalog.md`/`perf.db.schema.md` sit in `TradingWorkflow/` root are **unverified inheritance**; raccoon/tinsel copy it.
- **`perf.db` + `perf.db.schema.md` home = `TradingTools/data/`**, not `TradingWorkflow/` and not `TradingTools v2/data/`. `replaydata.duckdb` + `global_processed.duckdb` are NOT currently inside `TradingTools v2/` (see §1.2). S1 places targets; it does not assume sources already live inside the target root.
- **Fence correction vs tinsel.** Tinsel §1 declares "scripts outside `TradingTools v2/` are not moved" AND §4 moves scripts into `tooling/`. These conflict. Resolution: **scripts ARE moved** from `SRC_ROOT` into `TARGET_ROOT/tooling/`; the out-of-perimeter fence applies ONLY to `E:\1TradingApp\`-root items (`AGENTS.md`, `opencode.json`, `.opencode/team/`, `architecture/`, `E:\1TradingApp\data/`, `TradingTools/data/` DBs, `TradingTools/miniend/...` non-tree leftovers listed in §3/M-N*), not to `SRC_ROOT` code. Project-root `TradingTools v2 (ignore)` and `TradingTools` are out of perimeter.
- **`_plan/` collision.** `TradingTools v2/_plan/` already exists (`briefs/`). S1 writes into it; does not assume empty. `_plan` currently contains `01..13` outputs elsewhere; `13_STRUCTURE_CONTRACT.md` survives.

### 1.2 DB nodes are named with real locations + identity (NEW — corrects/extends already-covered two-database truth)

Two-database truth is already covered; the NOVEL part is **where DBs live and which copy is canonical**. Neither draft verified on disk.

- `data/replaydata.duckdb` **target**, but source candidates are TWO copies: `E:\1TradingApp\data\replaydata.duckdb` AND `E:\1TradingApp\TradingTools\data\replaydata.duckdb`. **MN-DB1 measures md5/size + `max(bucket)` per copy; canonical pinned before targeting.** Raw read-only; never written; `_raw` + views. (AGENTS.md law.)
- `data/global_processed.duckdb` **target**; source `E:\1TradingApp\TradingTools\data\global_processed.duckdb` (`bars`, `sessions`, `window_catalog`; `tools/migrate_bars.py --write` / `--check`). Rebuilt, not copied. (AGENTS.md law.)
- `data/perf.db` legacy-until-measured; source `E:\1TradingApp\TradingTools\data\perf.db`. (already-covered pattern; location corrected.)
- **Other DBs NOT claimed by S1 + not targeted:** `E:\1TradingApp\TradingTools\data\historicaldata.duckdb`, `E:\1TradingApp\TradingTools\data\news_sentiment.duckdb`, `E:\1TradingApp\data\features\replay.duckdb`, `E:\1TradingApp\data\raw`, `E:\1TradingApp\data\features`. Neither draft mentions them. They are **fenced out** unless MN-DB2 assigns a target or `UNCLASSIFIED`; no silent copy, no silent delete.
- **Non-DB DB-adjacent at `TradingTools/data/`** (`perf.db.schema.md` handled; `perf.db` handled; `historicaldata*`, `news_sentiment*`) and `TradingTools/miniend/data/` (`available_instruments.json`) need explicit disposition (§3 / UNCLASSIFIED).

### 1.3 Window packages — corrected inner inventory (NEW vs tinsel §1.2)

Verbatim transplant of the 6 `*_open` packages (already-covered) is fine, but the inner inventory BOTH drafts got wrong is corrected. `SIMILAR_DATA_STRUCTURES` §6 says "1 internal structure"; disk says otherwise. Per-package REAL extras (measured):

- **Both omitted `reports/`** (e.g. `07-09am_open/reports/`: `07-09am.html`, `*_spike_measurements.md`, `REPORT_top_metrics_*.md`, `shared_*.md`, …) **and `README.md`.**
- `09-10am_open` has **no `chart/`.**
- `11-12am_open` has **no `render_parts/`, no `tests/`, no `findings/`-uniformity**; extra `DETECTORS.md`, `event_1100_consumption/`, `event_1100_ladder/`, `event_1100_opening/`, `event_1100_smc/`, `event_1100_structures/`, `event_1100_*`, `Report  summery and notes 11-12am.md` (**double space + "summery" typo**).
- `12-1pm_open` has **no `findings/`, no `render_parts/`**; extra `archive/`, `12-1pm_events.md`, `12-1pm_moves.md`, `Events_i_see.md`, `STATUS.md`, `PROGRESS.md`, `FUTURE_UPDATES.md`, `AUDIT_MISMATCHES.md`, `AUDIT_PROGRESS.md`, `Report  summery and notes 12-1pm.md`.
- `10-11am_open` extra `context/`, `volume_filter_09_11.json`, `volume_filter_details.json`; has `render_parts`, `chart`.
- `1-230pm_open` extra `event_data/`, `schemas/`.
- `scripts/_shared` **and** `scripts/shared` both exist; `scripts/core`, `scripts/orchestrator`, `scripts/tools`, `scripts/docs`, `scripts/tests`, `scripts/__pycache__`, loose `_census_sites.json`, `_render_census.py`, `contract_validator.py`, `verify_section_compiles.py`, `Notes.md`, `Notes Proposals.md`, `Organising reports/`, `Tools on demand that need organise.md`, `Tools_to_add.md` are **unmapped** by both drafts.
- **`scripts/findings/`** — a THIRD findings store (`orchestrator/`, `start_of_hour_all.json`, `volume_regime/`), distinct from global `Trading sessons/findings/` (54) and per-window `*/findings/`. Not addressed by either draft.
- **`query-ai-scripts` location error.** It is `TradingWorkflow/Trading sessons/query-ai-scripts/` (4 `.py` + `TOOL-ISSUES.md` + `__pycache__`); there is NO `scripts/query-ai-scripts/`. raccoon/tinsel/P3 map `scripts/query-ai-scripts/`. Corrected mapping: `TradingWorkflow/Trading sessons/query-ai-scripts` → `tooling/query-ai/`, and separately dispose `Trading sessons` `event_phase_classifier_*` / `measure_*.py` (already-covered quarantine) and `OpeningUS.md`, `event-list.md`, `Trading_Index.md`, `TradingRuleBook*` inside `Trading sessons`. (`Trading sessons` also embeds `query-ai-scripts`.)

### 1.4 Naming collision resolution inside verbatim packages (NEW)

Verbatim transplant vs no-spaces/no-typo naming are in tension. Resolution: naming rules (§2) apply to **migration-created names**; a verbatim-transplanted package is exempt as a unit with a `VERBATIM` manifest flag; **inner non-entrypoint junk files are candidates for separate disposition (§3, `UNCLASSIFIED`) but entrypoint-critical names are never renamed**; `Report  summery and notes *.md` (space+typo) is not referenced → disposition, not rename, while package stays verbatim; double-space/typo names inside packages are recorded in manifest, not silently "fixed."

---

## 2. Naming Rules (base + NOVEL additions)

Base rules stand (P2 §2; not re-listed): session `YYYY-MM-DD_NQ_<window>.md` (`EU`|`HHMM-HHMM`, real calendar, kills `2026-08-010`); reference `<topic>.md` lowercase-hyphen no-date; evidence `<type>_<YYYYMMDD>_<HHMMSS>.<ext>`; lessons only S8; R-IDs never reused + `RETIRED` tombstone; archive keeps original core name; `_v2/_final/_new` forbidden; `ET` forbidden in name+body (UTC-only); no case-only collisions on case-insensitive Windows; window dirs keep names until grep-clean; no spaces in NEW paths; no `Sessons` typo in NEW paths. (Raccoon+tinsel cover these.)

**NOVEL naming rules neither draft states:**

- **Session-date vs practice-date vs export-date are three different dates; name the file by SESSION date.** `2026-11-24_NQ_EU.md` header says `market date 11-24 (practiced 12-04)`; its grids are `NinjaTrader Grid 2026-12-04 ...`. The `YYYY-MM-DD_NQ_` prefix = **market/session date**, NOT practice wall-clock date and NOT export timestamp. (CSV inside-file times decide session attribution; see §6-N-CSV3.)
- **CSV grid files are NOT renamed into the session tree; they are DB-imported.** Existing names carry **export timestamps** (`NinjaTrader Grid 2026-12-04 08-01 AM.csv`, `US NinjaTrader Grid 2026-08-04 02-41 AM.csv`, spaces) and `Old TradingSessons`/`Trading sessons` typo folders; they die with DB import; **no forbidden-pattern check applies to them as new names; session attribution comes from content.**
- **`UNCLASSIFIED` slot name = literal `UNCLASSIFIED`,** no invented target name; manifest carries original name + md5. (already-covered quarantine, naming pinned.)
- **`NOT-RECOVERABLE` marker is a reserved literal,** distinct from `UNCLASSIFIED`, blank, `RETIRED`, `NOT-RECOVERABLE`. (already-covered marker, pinned as reserved word.)
- **Line-ending + encoding policy (NEW):** new text docs are **UTF-8 no BOM + LF + single trailing newline**; on Windows, `.gitattributes` `* text=auto` + explicit `eol`; **byte-identity (md5) manifest checks are run AFTER normalization, not before**; never "fix" content token to satisfy format; recorded in manifest.
- **Inside-package junk hygiene:** in-package `*.md` notes (`STATUS/PROGRESS/FUTURE_UPDATES/AUDIT_*`, `DETECTORS.md`, `Report  summery and notes *.md`, `TOOL-ISSUES.md`, `Tools_to_add.md`, `Notes*.md`, `Organising reports`) get disposition; **never folded into `rules/` silently**; double-space/typo inner names recorded, not renamed under verbatim.
- **`_shared` vs `shared` not merged by name assumption**; `core` vs `_shared` `__init__.py` identity (already-covered pair baseline) verified before any merge; merge deferred.
- **`event-list.md` single home**; not both `rules/` + `index/`. (already-covered test; pinned.)
- **`query-catalog.md`** location corrected (§1.1); **`perf.db.schema.md`** location corrected (§1.1).
- **Canonical R-ID citation syntax:** bare `R-XXX-NN`; no `R-XXX-NN-vN`, no `R-XXX-NN#`; retired = same ID + `RETIRED` tombstone; `R-EXIT-01`/`TradingRuleBook-template.md` citations tombstoned (already-covered; pinned).

---

## 3. What Dies (NOVEL additions only; content/file/data-quality already covered by both drafts is NOT re-listed)

Both drafts already list all P2/P3 deletions + 08-010 + triple md5 + dead refs + `.pyc` + `Sessons` folders + 21 plan docs + format defects + `query-ai`/`shared` mapping. NOVEL:

### 3a. Content-level (NEW)
| What dies | Why |
|---|---|
| `section.meta.json` `census`/`docs`/`chart`/`promotion` blocks presented as *truth* in the target without re-validation | self-reported; drift vs disk; DB recomputes (extends already-covered DB-ONLY) |
| CSV **trailing empty 24th column** + data-row trailing comma | header is 24-col w/ trailing comma, not 23; normalize on import (extends "CSV raw DB-only") |
| `$`-currency formatting / comma-thousands in CSV money fields | store numeric; strip `$`,`,`; `Profit`,`Cum. net profit`,`Commission`,`Clearing/Exchange/IP/NFA Fee`,`MAE`,`MFE`,`ETD` (extends "derived recompute") |
| `M/D/YYYY h:mm:ss AM/PM` US-locale CSV timestamps treated as literal session times | UTC-only; verify tz + normalize ISO-8601 UTC; reject `ET` (extends UTC-only) |
| `Account=Playback101` / `Strategy=NQ 1 None` / `Instrument=NQ SEP26` practice-replay metadata as session truth | replay-practice account; instrument `NQ SEP26` not bare `NQ`; session date from content not filename (data-quality) |
| `TradingTools v2/_plan` pre-existing `briefs/` etc. carried as if S1-owned | S1 writes into `_plan`, does not assume empty |
| In-package `VERBATIM` junk after disposition (see §1.4) | recorded then disposed; never silently kept |

### 3b. File-level (NEW)
| What dies | Why |
|---|---|
| `scripts/query-ai-scripts` *as a claimed source path* | does not exist; real source is `TradingWorkflow/Trading sessons/query-ai-scripts` (naming/citation fix, not a file kill) |
| `TradingTools v2/TRADING_SESSION_SKILLS.md` + `Instruction_short_term.md` + `Approved plan (not started)/` + `completed plans/` if S1 fences them | explicit disposition required; not silently migrated; `pre_approved_plans/` untouched |
| `TradingTools v2 (ignore)/` | already ignored; not migrated; recorded |
| `TradingTools/miniend/scripts/findings/`, per-window `findings/`/`reports/`/`event_*`, `scripts/_shared`, `scripts/orchestrator`, `scripts/tools`, `scripts/docs`, `scripts/tests`, `scripts/core`, `scripts/__pycache__`, loose notes, `Organising reports`, `Tools*`, `_census_sites.json`, `_render_census.py`, `contract_validator.py`, `verify_section_compiles.py`, `TradingTools/miniend/data/available_instruments.json` | UNMAPPED by both drafts → explicit disposition: keep-in-place / `UNCLASSIFIED` / DB-derived-drop / tooling target; **no silent omission** (does not auto-kill; requires gate) |
| `TradingTools/data/historicaldata.duckdb`, `news_sentiment.duckdb`, `E:\1TradingApp\data\features\replay.duckdb`, `data/raw`, `data/features` | not S1 targets; fenced; not silently copied or deleted (§1.2) |
| duplicate `replaydata.duckdb` copy (non-canonical after MN-DB1) | one canonical raw source; second copy not targeted; not deleted until reconciled + gate (not auto-kill) |

### 3c. Data-quality (NEW)
| What dies / quarantined | Why |
|---|---|
| claim "12 CSVs / 504" without re-measure | disk has **15** grid CSVs; `504` recount w/ CSV parser (naive `wc -l`=503, trailing-newline, trailing-comma); per-row disposition (already-covered mechanic; corrected inputs) |
| session attribution from CSV **filename** | filename=export timestamp; session date from `Entry time`/`Exit time`; replay practice `2026-11-24` practiced `12-04`; `Old TradingSessons/NinjaTrader Grid 2026-08-02…` contains `7/27/2026` |
| `schema` id mismatch in `section.meta.json` (`miniend.section_meta/1` unknown/drift) | AGENTS.md: unknown `schema` id INVALID; measured before DB-only |
| `census.*` counts in `section.meta.json` not matching disk | drift; recompute; recorded |
| CRLF/BOM/encoding/trailing-newline variants in migrated text | normalized pre-merge; manifest; no token guessing (format-defect hardening; both drafts only md5) |
| case-only + double-space + typo inner names inside verbatim packages | recorded `VERBATIM`; not renamed; not used as new names (§1.4) |

---

## 4. Migration Order (NOVEL sequencing/measurements; Phase A/B + gates already covered are not re-derived)

Existing already-covered skeleton retained: Phase A folders-early / Phase B migrate-after-template+schema; S3 labels → S2 template → S5 schema → S4 flatten → S1 migration → S6 trims; copy-never-move; manifests; gates; delete-gate-after-soak; rollback. NOT re-listed. NOVEL insertions:

| # | Step | NOVEL gate |
|---|---|---|
| N0 | **Pin source+target roots** (§1.1) + **pin canonical DB** (§1.2) + **inventory actual `TradingTools v2/` current contents** | no `SRC/TARGET` ambiguity; canonical `replaydata.duckdb` chosen; second copy fenced; no work before measured roots |
| N0b | **Fence audit** (§1.1): `E:\1TradingApp\data`, `TradingTools/data`, `E:\1TradingApp\TradingTools v2 (ignore)`, `architecture/`, `.opencode/`, `AGENTS.md`, `opencode.json`, `_plan/` existing contents | in-perimeter vs out recorded; no silent move of DBs / `_plan` / `pre_approved_plans` |
| N1 | **Uniformity + meta audit** of 6 windows (§1.3) | per-dir inner inventory saved; `reports/`,`README`,junk recorded; `section.meta.json` `schema`+`census` re-measured; `VERBATIM` flagged |
| N2 | **Findings-store audit** (§1.3) | global 54 vs per-window `findings/` vs `scripts/findings/`: duplicate/unique/regenerable map before any retention decision |
| N3 | **CSV audit** (§6-N-CSV) BEFORE DB import | 15 count; 504 recount w/ parser; 24-col header; `$`/`,`/tz/locale; session-date-from-content; `Playback101`/`NQ SEP26`; replay-practice vs live |
| N4 | **Windows-integrity audit** (§6-N-WIN) | CRLF/LF + BOM + encoding + trailing-newline + `.gitignore`/`git check-ignore` + no `.gitattributes`; normalize policy; case-only recheck |
| N5 | **Unmapped scripts triage** (§1.3/§3b) | `_shared`/`shared`/`core`, `orchestrator`, `tools`, `docs`, `tests`, loose notes, `scripts/findings`, `query-ai-scripts` real source → target/`UNCLASSIFIED`/drop; `Trading sessons` inner `query-ai-scripts` + `OpeningUS.md` + classifier + measurers |
| N6 | **`TradingTools v2` self-inventory** | existing `_plan`, `pre_approved_plans`, `TRADING_SESSION_SKILLS`, `Instruction_short_term`, `Approved plan (not started)`, `completed plans`, `_plan/briefs` dispositioned; write scope confirmed |
| — | **Delete gate** (already-covered) | novel preconditions: §3c novel gates + MN-DB + N1/N2/N4 recorded before any kill |

**Novel global rule:** "copy never move" applies to `SRC_ROOT`, NOT just intra-target; old source tree `TradingTools/miniend/` is untouched until delete gate; `pre_approved_plans/` and `E:\1TradingApp\`-root are read-only always. **No DB writes in S1 planning; DB import gated on N3.**

---

## 5. Open Decisions + Recommendation (NOVEL resolutions; already-covered decisions NOT re-listed)

| # | Decision | **Resolution** | Rejected / revisit |
|---|---|---|---|
| N1 | **Source root** | `SRC_ROOT=TradingTools/miniend/`; target `TradingTools v2/`; correct `query-catalog.md` + `perf.db.schema.md` + `perf.db` + `query-ai-scripts` locations (§1.1). | Inherit P2/P3 shorthand / assume sources inside target. Re-measure if `miniend` renames. |
| N2 | **Canonical raw DB** | Pin `replaydata.duckdb` canonical copy after **MN-DB1 md5 + `max(bucket)`**; target `data/replaydata.duckdb`; fence second copy; raw read-only. | Copy both; trust remembered path. (AGENTS.md `max(bucket)` rule.) |
| N3 | **Which DBs S1 targets** | Only `replaydata.duckdb`, `global_processed.duckdb`, `perf.db` (legacy-until-measured). `historicaldata.duckdb`, `news_sentiment.duckdb`, `replay.duckdb`, `data/raw`, `data/features` **fenced out / UNCLASSIFIED**. | Silently copy all DBs. Revisit per MN-DB2. |
| N4 | **`event-list.md` single home** | content test (already-covered); pinned; no double-home. | Both rules/+index/. |
| N5 | **Verbatim vs naming** | `VERBATIM` exemption + inner-junk disposition (§1.4). | Rename inner files; or apply no-space rule to transplanted package. Revisit per-package at S5 dedup. |
| N6 | **Per-window vs global findings** | Keep packages verbatim; separately measure duplicate/unique/regenerable (N2); already-covered retention; `scripts/findings` dispositioned. | Auto-delete inner findings; auto-import all. Revisit at S5. |
| N7 | **CSV count** | Re-measure; **15 on disk**; recount `504` w/ parser; per-row disposition; correct "12". | Inherit "12/504". |
| N8 | **CSV→session attribution** | session date from `Entry time`/`Exit time`; filename=export timestamp; `Playback101` replay flagged; `NQ SEP26`. | filename-date attribution. |
| N9 | **CSV schema normalization** | 24-col trailing-comma → DB; strip `$`,`,`; numeric money; ISO-8601 UTC; reject `ET`; verify tz. | literal `$`/US-locale storage. |
| N10 | **`section.meta.json`** | re-validate `schema` + `census`; `docs.missing`; not blindly DB-copied. | trust self-report. (extends already-covered DB-ONLY.) |
| N11 | **`query-ai-scripts`** | real source `TradingWorkflow/Trading sessons/query-ai-scripts`; `TOOL-ISSUES.md` dispositioned. | `scripts/query-ai-scripts`. |
| N12 | **Unmapped scripts** | triage §3b; no silent omission. | P3 "no target" + raccoon partial mapping. |
| N13 | **`TradingTools v2` existing contents** | dispositioned; `_plan` not assumed empty; `pre_approved_plans` read-only; `_plan/manifests` added. | overwrite. |
| N14 | **Line endings/encoding** | UTF-8 no-BOM LF + trailing newline; `.gitattributes`; `.gitignore`; md5 after normalize. | assume byte-identical copy on Windows. |
| N15 | **DB extra stores** | `TradingTools/data/perf.db.schema.md` home corrected; `perf.db.schema.md`→`rules/`; source DBs outside target noted. | assume `TradingWorkflow`/`TradingTools v2/data`. |

---

## 6. What Must Be MEASURED before building (NOVEL measurements; M1–M26 already listed by both drafts are NOT repeated)

| # | Measurement | Pass |
|---|---|---|
| **MN-ROOT1** | `ls` actual `SRC_ROOT=TradingTools/miniend` + `TARGET_ROOT=TradingTools v2`; pin `query-catalog.md`, `perf.db`, `perf.db.schema.md`, `query-ai-scripts`, `scripts/findings`, `_shared` real paths | roots pinned; no inherited shorthand |
| **MN-ROOT2** | `TradingTools v2` current-content inventory (`_plan`, `pre_approved_plans`, `TRADING_SESSION_SKILLS`, `Instruction_short_term`, `Approved plan (not started)`, `completed plans`, `_plan/briefs`, `TradingTools v2 (ignore)`) | dispositioned; write-scope confirmed |
| **MN-DB1** | **two `replaydata.duckdb` copies**: md5+size + `max(bucket)` NQ per copy; canonical pinned | canonical chosen; second fenced; raw read-only confirmed |
| **MN-DB2** | inventory extra DBs `historicaldata.duckdb`, `news_sentiment.duckdb`, `replay.duckdb`, `data/raw`, `data/features`, `TradingTools/data/*`, `E:\1TradingApp\data/*` | fenced or `UNCLASSIFIED`; no silent copy/delete |
| **MN-WIN1** | per-window REAL inner inventory (6 dirs); omitted `reports/`,`README`; `chart_dir` false; `render_parts`/`tests`/`findings` absent; in-package junk; `Report  summery and notes *.md`; `Report  summery...` double-space | `SIMILAR` "1 structure" corrected; `VERBATIM` + disposition |
| **MN-META1** | `section.meta.json` `schema`==`miniend.section_meta/1`; `census` vs disk; `docs.missing`; `chart.status`; `promotion`; `time_basis`/`window_min`/`bars_per_date` per package | schema id known; census re-measured; drift recorded |
| **MN-FIND1** | global 54 vs per-window `findings/`+`reports/`+`event_*` vs `scripts/findings/` vs `event_data/`; duplicate/unique/regenerable-by-`run_section.py`; per-window `findings_files` vs actual | map before retention; no auto-drop |
| **MN-CSV1** | **actual CSV count** = measured 15 (not 12); `Old TradingSessons` `US NinjaTrader Grid`; spaces in names | corrected; per-file list |
| **MN-CSV2** | **recount 504** with CSV parser (trailing-comma 24-col; trailing-newline; no `wc -l`); per-source totals vs claimed 389+31+84 | exact row total; trailing-comma/newline handling |
| **MN-CSV3** | **header proof**: 24 fields + trailing empty col (not 23); header-hash; `SIMILAR` says 23; data trailing comma | 15/15 or exceptions |
| **MN-CSV4** | **`$` money + comma-thousands + `Profit`/`Cum. net profit` + fees + `MAE`/`MFE`/`ETD` formatting**; strip `$`,`,`; negatives; `$0.00` | numeric; no CSV-breaking thousands |
| **MN-CSV5** | **timestamps `M/D/YYYY h:mm:ss AM/PM`, no TZ**; verify UTC (not ET); normalize ISO-8601 UTC; reject `ET`; UTC-only law | UTC verified; format normalized |
| **MN-CSV6** | **filename export-timestamp vs session-date**; `Old TradingSessons` `2026-08-02`→content `7/27/2026`; `2026-12-04` export in `2026-11-24_NQ` replay practiced `12-04` | session attribution from content; naming rule pinned |
| **MN-CSV7** | `Instrument=NQ SEP26` vs `NQ`; `Account=Playback101` replay-practice; `Strategy=NQ 1 None`; `Market pos.`; `Entry/Exit name`; `Cum. net profit` baseline | replay-practice vs live flagged; not session truth |
| **MN-WIN2** | **CRLF vs LF** per text file; **BOM**; **UTF-8 vs cp1252**; **trailing-newline**; then md5-after-normalize | normalized; no byte-identity check before normalize |
| **MN-WIN3** | **`.gitignore` + `git check-ignore`**; `__pycache__`/`*.pyc`; generated `chart/`/`findings/`; `_staging`; `data/*.duckdb` git-tracked?; `.gitattributes` absent | ignore policy; large-binary rollback safe; manifests tracked |
| **MN-WIN4** | **case-only collisions + double-space + typo inner names** in target + verbatim packages; `Report  summery and notes`, `Sessons`, `summery` | `VERBATIM` recorded; no NEW collisions |
| **MN-SCRIPT1** | `scripts/_shared` vs `shared`; `core`/`_shared __init__` pair; `orchestrator`/`tools`/`docs`/`tests`/`core`/`__pycache__`; `scripts/findings`; `query-ai-scripts` real location; loose notes; `Organising reports`; `Tools*`; `_census_*`; `contract_validator.py`; `verify_section_compiles.py`; `Notes*` | unmapped subtrees triaged; no silent omission |
| **MN-STATE1** | `git ls-files` + `git check-ignore` + `git status` on target + sources; `.orig`/`.gitattributes` state | rollback + scope safe on Windows |
| **MN-REPORT1** | session report `market date X (practiced Y)`; `Template basis`; `practiced` vs session; replay mode | naming by session date; `Playback101` link; not re-stated as live |

---

## 7. Risks (NOVEL; already-covered risks NOT re-listed)

| # | Risk | Mitigation |
|---|---|---|
| **RN1** | **Wrong source root** — assuming `TradingWorkflow`/`scripts` are inside `TradingTools v2`; `query-catalog.md`/`perf.db.schema.md`/`query-ai-scripts` mislocated | MN-ROOT1; §1.1 pinning; measured `ls`. |
| **RN2** | **Tinsel fence self-contradiction** — "scripts outside target not moved" + "move code into tooling" | §1.1 explicit fence: move `SRC_ROOT` code; out-of-perimeter only project-root + DBs + `_plan` + `pre_approved_plans`. |
| **RN3** | **DB canonicalization** — two `replaydata.duckdb`; unclaimed extra DBs; `perf.db` wrong home; `global_processed` rebuild vs copy | MN-DB1/DB2; §1.2; raw read-only; `migrate_bars.py --check`. |
| **RN4** | **Window-uniformity fiction** — transplant "verbatim" + assume uniform inner set; omitted `reports/`,`README`; missing `chart/`,`render_parts`,`findings`; in-package junk | MN-WIN1; §1.3; `VERBATIM` + disposition; no rename under verbatim. |
| **RN5** | **`section.meta.json` drift** — `census`/`docs`/`chart`/`promotion` self-reported ≠ disk; unknown `schema` | MN-META1; schema-id check; recompute; DB-only re-validation. |
| **RN6** | **Findings-store multiplicity** — global 54 + per-window + `scripts/findings`; retention decision wrong | MN-FIND1; map before retain. |
| **RN7** | **CSV myths** — "12" vs 15; `504` unverified; 23-col vs 24-col trailing-comma; `$` money; US-locale no-TZ; filename=export-timestamp; `Playback101`; `NQ SEP26`; replay-practiced session | MN-CSV1..7; parser recount; per-row disposition; UTC normalize; content-date attribution. |
| **RN8** | **Windows text/binary integrity** — CRLF/LF/BOM/encoding/trailing-newline; `.gitignore`; case-only; `__pycache__`; tracked `*.duckdb`; no `.gitattributes`; long paths | MN-WIN2/3/4 + MN-STATE1; normalize; ignore; no normalization-before-md5; recorded `VERBATIM`. |
| **RN9** | **Unmapped subtrees silently lost** — `scripts/*`, `Trading sessons` inner, `TradingTools v2` existing, `TradingTools/data`, project `data` | MN-SCRIPT1 + N5/N6; no silent omission; explicit disposition. |
| **RN10** | **Naming conflicts** — verbatim vs no-space/no-typo; reserved literals collide; `event-list` double-home; `Sessons`; `2026-12-04` export used as session date; R-ID reuse | §1.4 + §2; reserved words; `UNCLASSIFIED`≠`NOT-RECOVERABLE`≠`RETIRED`≠blank; single home; naming validator on NEW only. |
| **RN11** | **`TradingTools v2` not empty** — `_plan`, `pre_approved_plans`, `TRADING_SESSION_SKILLS`, `Instruction_short_term`, `Approved plan (not started)`, `completed plans`, `_plan/briefs`, `TradingTools v2 (ignore)` | MN-ROOT2; disposition; read-only `pre_approved_plans`; `_plan/manifests` separate. |
| **RN12** | **`query-ai-scripts` location** — real `TradingWorkflow/Trading sessons/query-ai-scripts`, not `scripts/query-ai-scripts` | §1.3; corrected mapping; `TOOL-ISSUES.md`. |

---

## 8. Validation (NOVEL checks; checks 1–10 + M-gates already in both drafts are NOT re-listed)

Run on target + pre-migration; artifacts under `_plan/manifests/`.

1. **Root pinning check.** `SRC_ROOT`/`TARGET_ROOT` resolve; `query-catalog.md`,`perf.db.schema.md`,`perf.db`,`query-ai-scripts`,`scripts/findings`,`_shared` real paths; `TradingTools v2` current inventory matches manifest. (MN-ROOT1/2)
2. **DB canonical check.** Canonical `replaydata.duckdb` md5 chosen; second copy fenced; `max(bucket)` recorded; raw read-only; `global_processed` rebuilt `--check`; `perf.db` home corrected; extra DBs `UNCLASSIFIED`/fenced. (MN-DB1/2; RN3)
3. **Window-uniformity check.** 6 packages real inner inventory; `reports/`,`README`; `chart_dir`; `render_parts`; `findings`; `schema==miniend.section_meta/1`; `census`==disk; `docs.missing`; `VERBATIM`; no in-package silent kill. (MN-WIN1 + MN-META1; RN4/RN5)
4. **Findings-store check.** global vs per-window vs `scripts/findings` duplicate/unique/regenerable recorded. (MN-FIND1; RN6)
5. **CSV integrity check.** count=measured; `504` recount w/ parser; 24-col trailing-comma; header-hash; `$`/`,` stripped; numeric money; US-locale→ISO-8601 UTC; tz verified; no `ET`; session-date from `Entry/Exit time`; `Playback101`; `NQ SEP26`; `Old TradingSessons`. (MN-CSV1..7; RN7)
6. **Windows-integrity check.** no CRLF/LF/BOM/encoding/trailing-newline variance in migrated text; md5-after-normalize; `.gitignore`/`git check-ignore`; no case-only collision; `VERBATIM` inner names recorded; `.gitattributes`. (MN-WIN2/3/4 + MN-STATE1; RN8)
7. **Unmapped-triage check.** every `scripts/*`, `Trading sessons` inner, `TradingTools v2` existing, `TradingTools/data`, `E:\1TradingApp\data`, `TradingTools/miniend/data` entry has disposition; `UNCLASSIFIED` allowed; nothing silently dropped. (MN-SCRIPT1 + N5/N6 + §3b; RN9)
8. **Naming hardening check.** reserved literals not colliding; `UNCLASSIFIED`/`NOT-RECOVERABLE`/`RETIRED` distinct; `event-list` single home; `query-ai-scripts` corrected; `perf.db.schema.md` corrected; canonical R-ID form; no `ET`; no `Sessons` in NEW; `VERBATIM` exemption recorded. (§2; RN10/RN12)
9. **Fence check.** `pre_approved_plans` untouched; `E:\1TradingApp\`-root read-only; `TradingTools v2 (ignore)` untouched; S1 writes only `TradingTools v2/{tree,_plan/manifests}` + `model_proposals/seaglass-alpha` scope as specified; `pre_approved_plans/*.md` not modified. (RN11 + scope)
10. **Rollback / git check.** `git ls-files`, `git check-ignore`, `git status`, `.gitignore`, `.orig` baseline; `_plan/manifests` tracked; `*.duckdb`/`__pycache__` ignored appropriately. (MN-STATE1; RN8 + already-covered rollback)

**Acceptance (novel subset):** checks above green + artifacts saved; already-covered checks (manifest equality, naming base, 8-section, R-ID, 504 per-row, dup groups, entrypoint smoke, skill anchors, copy-never-move, rollback rehearsal, delete-gate-after-soak) from raccoon/tinsel remain required and are not weakened; any novel non-zero count is *documented* (e.g. `UNCLASSIFIED`, `VERBATIM`, `NOT-RECOVERABLE`, measured 15-vs-12, `504` recount delta, `schema`/`census` drift counts) else blocks gate.

---

## 9. What this version does differently vs raccoon AND tinsel

Both prior drafts are strong; this version adds ONLY novel deltas (nothing already proposed by raccoon or tinsel is re-proposed; already-covered items such as `tooling/`, two-database truth, CSV→DB 504 import, verbatim windows, Phase A/B, 08-010/triple-md5/R-EXIT-01 deletions, 14+/M1–M26 measurements, delete-gate-after-soak, pointer-stub expiry, machine-only backfill + `NOT-RECOVERABLE`, classifier quarantine, admission tests, `UNCLASSIFIED`, perf.db-legacy-until-measured, `event-list` test are retained silently, not re-argued):

1. **Source-root reality correction.** Sources are `TradingTools/miniend/`, target `TradingTools v2/`; neither draft verified on disk. `query-catalog.md` (`TradingTools/miniend/`), `perf.db` + `perf.db.schema.md` (`TradingTools/data/`), `query-ai-scripts` (`TradingWorkflow/Trading sessons/`) locations corrected; `TradingTools v2` currently holds only `_plan`+`pre_approved_plans`+`Approved plan (not started)`+`completed plans`+`Instruction_short_term.md`+`TRADING_SESSION_SKILLS.md`. **(novel)**
2. **Tinsel fence contradiction resolved.** "scripts outside `TradingTools v2` not moved" vs "move code into `tooling/`" → move `SRC_ROOT` code; out-of-perimeter only project-root + DBs + `_plan` + read-only `pre_approved_plans`. **(novel)**
3. **DB identity pinned.** TWO `replaydata.duckdb` copies (`E:\1TradingApp\data` + `E:\1TradingApp\TradingTools\data`); canonical chosen by md5 + `max(bucket)`; `global_processed.duckdb` rebuilt not copied; `perf.db` home `TradingTools/data`; extra DBs `historicaldata.duckdb`, `news_sentiment.duckdb`, `replay.duckdb`, `data/raw`, `data/features`, `TradingTools/data/*`, `E:\1TradingApp\data/*` fenced/`UNCLASSIFIED`. Both drafts only name two DuckDBs + perf.db and assume target location. **(novel)**
4. **Window-package uniformity corrected.** Both listed 10 inner items, no `reports/`, no `README`, assumed uniform. Actual: `reports/`+`README` present; `09-10am` no `chart/`; `11-12am` no `render_parts`/`tests`; `12-1pm` no `findings`, extra `archive`/`STATUS`/`PROGRESS`/`FUTURE_UPDATES`/`AUDIT_*`; `10-11am` `context`+`volume_filter_*`; `1-230pm` `event_data`+`schemas`; `Report  summery and notes *.md` double-space+typo. **(novel)**
5. **`section.meta.json` drift validation.** `schema`==`miniend.section_meta/1`; `census{findings_files,report_files,pipeline_modules,tool_modules,renderer_modules,test_files,chart_dir,has_run_section}` == disk; `docs.required/optional/missing`; `chart.status`; `promotion`; `time_basis`/`window_min`/`bars_per_date`. Neither validates self-reported census vs disk. (extends already-covered DB-ONLY; adds check.) **(novel)**
6. **Findings-store multiplicity mapped.** global `Trading sessons/findings` 54 + per-window `*/findings/`,`reports/`,`event_*`,`event_data/`,`event_1100_*` + `scripts/findings/`. Both treat only global-54 + verbatim; neither audits duplicate/unique/regenerable. **(novel)**
7. **`query-ai-scripts` location fixed.** real `TradingWorkflow/Trading sessons/query-ai-scripts` (4 `.py`+`TOOL-ISSUES.md`), not `scripts/query-ai-scripts` (raccoon/tinsel/P3). **(novel)**
8. **Unmapped scripts subtrees triaged.** `scripts/_shared`+`shared`, `core`, `orchestrator`, `tools`, `docs`, `tests`, `__pycache__`, `scripts/findings`, loose `Notes*`, `Organising reports`, `Tools*`, `_census_*`, `contract_validator.py`, `verify_section_compiles.py`, `Trading sessons/OpeningUS.md`, `Trading sessons` inner `query-ai-scripts`, `TradingTools/miniend/data/available_instruments.json`, `TradingTools v2` existing contents. Neither silently omits. **(novel)**
9. **CSV count corrected + re-measure.** disk **15** (3+6+6) not "12"; `504` recount with CSV parser (naive `wc -l`=503; trailing-comma; trailing-newline); `Old TradingSessons` `US NinjaTrader Grid`. **(novel; counts contradiction exposed)**
10. **CSV content/schema novelties.** **24-col header + trailing empty column** (not 23); data-row trailing comma; **`$`-formatted money + comma-thousands** strip→numeric (`Profit`,`Cum. net profit`,`Commission`,`Clearing/Exchange/IP/NFA`,`MAE`,`MFE`,`ETD`); **US-locale `M/D/YYYY h:mm:ss AM/PM`, no TZ** verify-UTC→ISO-8601; `Instrument=NQ SEP26` (not bare `NQ`); `Account=Playback101` **replay-practice**; `Strategy=NQ 1 None`; `Market pos. Long/Short`; `Entry name=Entry`,`Exit name=Stop1`. **(novel)**
11. **Session-date vs practice-date vs export-date.** `YYYY-MM-DD_NQ_` = **session/market date**; `2026-11-24_NQ` `(practiced 12-04)`; CSV filename = **export timestamp**; session attribution from `Entry/Exit time`; `Old TradingSessons/NinjaTrader Grid 2026-08-02…`→`7/27/2026`; replay-practice flagged. Naming + data-quality. **(novel)**
12. **Windows integrity layer.** **CRLF vs LF, BOM, UTF-8 vs cp1252, trailing-newline** census; normalize BEFORE md5; `.gitattributes`; **`.gitignore`/`git check-ignore`**; `__pycache__`/`*.pyc`; generated `chart/`/`findings`; `_staging`; `*.duckdb` git-tracked check; `git ls-files`. Neither does encoding/line-ending nor ignore policy. (case-only already tinsel.) **(novel)**
13. **Verbatim-vs-naming contradiction resolved.** `VERBATIM` exemption; inner-junk disposition; double-space/typo recorded not renamed; entrypoint names preserved; naming validator on NEW only. Neither reconciles verbatim transplant with no-space/no-typo rule. **(novel)**
14. **Reserved-literal hardening + naming pinning.** `UNCLASSIFIED` vs `NOT-RECOVERABLE` vs `RETIRED` vs blank distinct; canonical R-ID form; `query-ai-scripts`/`perf.db.schema.md`/`query-catalog.md` homes; `event-list` single home; `_plan` not-assumed-empty. **(novel)**
15. **`TradingTools v2` self-inventory + scope.** existing `_plan`, `_plan/briefs`, `pre_approved_plans`, `TRADING_SESSION_SKILLS`, `Instruction_short_term`, `Approved plan (not started)`, `completed plans`, `TradingTools v2 (ignore)`, `_plan/manifests`; read-only `pre_approved_plans`; write scope. **(novel)**
16. **Fence widening.** out-of-perimeter = project-root `E:\1TradingApp\data`, `TradingTools/data`, `TradingTools/miniend` leftovers, `E:\1TradingApp\`-root, `architecture/`, `.opencode/`, `AGENTS.md`, `opencode.json`, `TradingTools v2 (ignore)`, `TradingTools`. Neither fully fences real DB/source roots. **(novel)**

*Scope note:* S1 only. S2–S6 referenced as gates/owners, not pre-empted. Novel additions are deltas; raccoon + tinsel stand unrepeated.
