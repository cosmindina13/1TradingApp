# BUILD STRATEGY — how to actually build Trading PRODUCTION in `TradingTools v2/miniend`

> Written 2026-12-08 UTC · coordinator (Hermes) · **planning only, nothing executed**
> Measured against the live tree (commands in §7). Answers one question:
> **"Do we build from scratch, or copy/paste from the original `TradingTools/miniend/TradingWorkflow`?"**
> Answer, up front: **neither. Neither build-from-scratch nor a straight copy/paste — it is a LAYERED COPY: byte-copy the code, sky-build the structure, then migrate truth from the records.** This doc is the executable form of `Plans/…/Trading PRODUCTION/MANIFEST.md`'s gate order, made runnable by a fleet.

---

## 0. THE ANSWER (one line)

**Copy the *code* and the *plan*; compose the *tree* from the frozen listing; import the *truth* from the broker records.** Three different verbs for three different materials. Building from scratch re-invents 278 files of proven measurement code (`scripts/`, 33 MB). Copy/pasting `TradingWorkflow/` copies 3 markdown corpora, 6 threads' worth of a retired model, and the exact files the plan was written to fix. **`TradingWorkflow/` is not the thing being rebuilt — it is the archived corpus the rebuild consumes.** The thing being rebuilt is the **tree + pipeline** that currently lives in `TradingTools/miniend/scripts/` and `TradingTools/etl/` — and neither of the two proposed extremes handles that.

---

## 1. What the two candidate approaches actually are — measured

| Candidate | What it would copy | Files | Verdict |
|---|---|---:|---|
| **(A) Build from scratch** | nothing | 0 | ❌ re-invents `scripts/` (263 `.py`, 2.5 MB) + `etl/` (27 `.py`, 6,572 lines) + `TradingWorkflow` corpora |
| **(B) Copy `TradingWorkflow/`** | the old markdown corpus + 6 CSVs + 1 findings dir | 89 live files | ❌ **this is not the code at all** — it's `Feedback/` 11, `Old TradingSessons/` 6, `Trading sessons/` 72 (of which `findings/` is 54 JSON = the S1 "54 vs 45" item, `query-ai-scripts/` is the live 5-file scripts). It is exactly what S1/S4/S5 **archive, migrate, and extract** *from*. |
| **(C) LAYERED COPY (recommended)** | byte-copy `scripts/` + `etl/`; build the frozen tree; migrate the corpus per section | 263 + 27 source files | ✅ only approach that matches the frozen plans |

**The trap in (B):** copying `TradingWorkflow/` gives "same as the original" — *including* the 3-name md5 triple (`4a827785…` ×3), 07-27's two non-overlapping sections, the `_0815` log truncated at 35 of 52, `Trading sessons` (a name the validator will reject), 4 P&L sign styles, and the live 5-file scripts that S5 must extract **before** archive. Copying it is copying the debt, not the asset. The user's instinct ("there should be an order documented") is correct and the order exists — it just points at `scripts/`+`etl/` as the *material*, and at `TradingWorkflow/` as the *corpus to migrate*.

---

## 2. The layered model — five layers, five verbs

The docs already say "copy, never move" (S1 §4). What they do NOT say, and this doc makes explicit, is that the build has **five layers with five different verbs**, and mixing two verbs on one layer is where the build goes wrong.

| Layer | Source | Verb | When | Gate |
|---|---|---|---|---|
| **L0 — Environment** | `.venv` (3.11.15, duckdb 1.5.5), canonical `TradingTools/data/` (pinned `ff377058…`, 410,529,792 B) | **REUSE** (no second venv, no DB copy) | G0 | `.role`/datasource pin |
| **L1 — Code (live scripts)** | `scripts/` 263 py + `etl/` 27 py + `query-ai-scripts/` 5 | **COPY byte-for-byte**, then one mechanical sweep (`_paths.py` / `config.py` resolver) — *never* rewrite in a new style | S5-G0 | `compileall` 0 err; `--help` exit 0; `grep` old-literal = EMPTY |
| **L2 — Structure (the tree)** | the frozen listing in `S1_FINAL.md` §2, 269 lines, **0 open nodes** | **BUILD SKY-FIRST** (make every directory + `.role` marker + `root_manifest.json` first, then prove each leaf is reachable) — do NOT copy the old directory shape, it is the shape with the wrong names | S1-G0 → S1-G1 | every path `.role`-marked; validator green |
| **L3 — Corpus (old model)** | `TradingWorkflow/` (Feedback, Old TradingSessons, Trading sessons) + `testing_trading-11_24/25/26/` | **MIGRATE by rules** (collapse the triple, split 07-27, gate the truncated log, import evidence→DB **before** archive) — never a straight copy | S4 + S3-G9 | md5 survivor map; `evidence→DB` before archive; idempotent input_digest |
| **L4 — Records (truth)** | 15 CSVs (504 fills/$22,374.36) + 11-26's 3 CSVs (40 fills, date-checked) | **CALL, don't hand-roll** — use the keeper parser `parse_grid_csv.py` / `csv_to_index_md.py`; never a 3rd ad-hoc `csv.DictReader` | S4 fills census | Σ per-date = 504/544; `count(distinct fill_id)`; date assert |
| **L5 — Rendering (the day file)** | S2's frozen 8-section skeleton + scribe fragments | **GENERATE, never edit** (append-only fragments → renderer → day file) | S2 step 8 | second render = byte-identical no-op |

**Each layer's verb is non-negotiable.** Copy a structure → you inherit the debt. Build the code sky-first → you re-invent proven math. Hand-roll the records → 4 P&L sign styles come back. Rewrite the renderer as hand edits → the day file becomes another mutable doc (the exact thing S2 N1 forbids).

---

## 3. The build sequence — 4 phases, 10 gates, each with ONE named verifier

`MANIFEST.md`'s 9 steps are the canonical *order*; they are not a *schedule* — they lack owners, entry/exit artifacts, and a rollback per gate. This is the runnable expansion. **One gate in flight at a time; one verifier per gate; no gate starts on the previous gate's word — it starts on the previous gate's artifact.**

### PHASE 0 — FREEZE (before any production write) · 1–2 days · blocks everything

| # | Gate | Work | Verifier (artifact, not a green tick) |
|---|---|---|---|
| **P0.1** | **DB-root pin** (`S1-G0`) | pin `TradingTools/data/` by sha256+object count; hard-error on `E:/1TradingApp/data/` (12,288 B stub) | `06_datasource.tsv` = 1 ACTIVE + 1 FORBIDDEN; query against the forbidden root **raises**, not silently returns 0 |
| **P0.2** | **Formatting split** (`Step 0`, we_forgot_etl) | `auto_grid()` stops parsing CSVs; **`csv_to_index_md.py` is the one CSV→md parser**; settle the `--session-md` sink and the `(session_id, HH:MM:SS, …)` fingerprint | one CSV parser in the tree (`grep` for a second `DictReader` = 0); fingerprint includes session_id; `--dry-run` prints a fragment-shaped block |
| **P0.3** | **Plan-drift patch** (§6) | apply the 6 blocking corrections found in §6 before B3 spends them | edits landed in `Trading PRODUCTION/*.md`; MANIFEST sha256 table re-headered |

**Exit P0:** the tree is pinned, the DB root is armed to fail loudly, one CSV parser exists, and the plan no longer contradicts itself. Nothing was copied yet.

### PHASE 1 — MATERIAL (copy + sweep) · 2–3 days

| # | Gate | Work | Verifier |
|---|---|---|---|
| **P1.1** | **Code copy** (start of `S5-G0`) | `cp -r` `scripts/` → `v2/miniend/scripts`; `etl/` (KEEP 9 + `config.py`) → `v2/miniend/etl`; `query-ai-scripts/` (5 files) → `v2/miniend/scripts/live/query-ai`; `scribe_v1/` → scripts census; strip `__pycache__` | `find` counts equal source; `compileall` 0 errors |
| **P1.2** | **Path sweep** (`S5-G0`) | one `_paths.py` (reader) + `etl/config.py` (writer) derived from `REPO_ROOT`; sweep the 96 files carrying absolute `E:\1TradingApp\...` literals; delete the one hardcoded `sys.path.insert` in `scan_07_00am_opening.py:18`; **do NOT add `FORBIDDEN_DB` here** (that arm belongs to the tree, not the code — adding it now locks the legacy literals as canon) | MIGRATION_PLAN §1.4 trio: `grep "TradingTools[/\\]data"` = EMPTY, `run_section.py --check` exit 0, `orchestrator/run_all.py --dry-run` resolves |
| **P1.3** | **Legacy-proof-of-equivalence** | 3 dates v1 vs v2 evidence JSON byte-diff (07-31/08-05/08-11 excluded — rollover, no session) | 0 diffs, named dates in the verify log |

**Exit P1:** v2 runs the same code on the same data and proves it byte-identically. **No structure changed yet.** This is the safety net: if the build goes wrong, P1 is a working tree.

### PHASE 2 — STRUCTURE (the frozen tree) · 3–5 days

| # | Gate | Work | Verifier |
|---|---|---|---|
| **P2.1** | **Sky build** (`S1-G0/G1`) | create every directory + `.role` marker + `root_manifest.json` from `S1_FINAL.md` §2 verbatim; **no node added, no node imagined** — terminal nodes are pinned by the three manifest TSVs | every path has `.role` or hard error; **0 nodes outside the frozen listing** |
| **P2.2** | **Pointer audit BEFORE freeze** (`S6-G0a` — S6 owns, S1 consumes) | 12 dead pointer rename-intents recorded; **0 `Load X` → missing file**; **desc ≤60 chars across all 9 project-store skills** (7 fail today) | pointer map has 12 rows with intent; `awk` desc-length gate = 0 over cap; **renaming done BEFORE paths freeze** |
| **P2.3** | **Corpus migration** (`S4-G7`) — only after `S3-G9` evidence→DB | 20-file corpus → 6 day containers; triple collapsed by md5 survivor; both 07-27 sections preserved; 11-24 migrated (never archived) as the current session | 6 day files; md5 survivor map; `grep -ri sessons` = 0 in new paths; 11-24 present in `miniend/reports/` |
| **P2.4** | **Tree freeze** (`S1-G1` consumes P2's proof) | freeze paths for real; `record_class` + `source_layer` on every row schema | `04_verbatim-packages.tsv` child-for-child = 493 non-pyc |

**Exit P2:** the tree exists, its paths are frozen, and every dead pointer was fixed *against the new paths* rather than baked in. **This is the gate order's entire reason to exist** — every later section reads frozen paths.

### PHASE 3 — RECORDS + REPORT · 3–5 days

| # | Gate | Work | Verifier |
|---|---|---|---|
| **P3.1** | **Fills census** (`S4-G1/G2b` → `S1-G1`) | 15 CSVs → 504/$22,374.36 via `parse_grid_csv`(**not** a new parser); 11-26's 40 fills after the UTC-offset (`A1.3`) date-assert | Σ per-date table; `count(distinct fill_id)=504`(→544); 07-27 = 111/$5,852.24; **any row dated 12-07/08 = FAIL** |
| **P3.2** | **Evidence→DB before archive** (`S3-G9`) | 8 dated rules + trade/scorecard evidence to DB, `read_only=False` only here | evidence rows queryable; DB hash changed **only** here, re-pinned |
| **P3.3** | **Template + schema freeze** (`S1-G6`) | 32-rule namespace (ID-by-ID census, MF1 closed); ONE frozen 8-section template; `bars_1min` 26-col | 0 unresolved R-IDs; 8 sections; no `___`; template arithmetic check |
| **P3.4** | **Day-file render prototype** (`S2` N12, 18 steps at `S2_FINAL.md:109`) | fragments → day file, one-way; ETL `A3.1/A6.1` close here (S2-coupled, see §6-D) | second render = byte-identical; day-net = Σ block-net diff 0.00; `record_class` present |

**Exit P3:** a broker-record census that matches the CSVs, a DB that owns the evidence, and one rendered day file. **Now, and only now, is a report allowed to exist.**

### PHASE 4 — HARDEN · 2 days

| # | Gate | Work | Verifier |
|---|---|---|---|
| **P4.1** | **Skills** (`S6` G0d/e/f/g/h) | 7 constant columns + `spread` flagged; sell-gate recorded as **two owners two sections** (1.5 pre-London vs 2.0 London Open, never copied across); `BUILDUP_MIN_TICKS` single-source or declared duplicate; run or scope the 6 examples | per-window recorded in G0e with baselines; skill desc gate green |
| **P4.2** | **Delete gate** (`S1-G10`) | delete old folders + 21 plan docs (keep `13_STRUCTURE_CONTRACT.md`); empty the `Trading sessons` name | rollback proven from the P0 snapshot; manifest sign-off |

---

## 4. Fleet assignment — which engine runs which gate

Rules from the project: opencode workers are **free** and are the default for delegated work; Bonsai is local and trusted for ≤3-file in-place edits (T2); Hermes is the **last judge** and pays the bill. Under **no** circumstances is real position/account data routed through `*-free` (it trains upstream) — and here that's moot in spirit only: the fills are the user's own record, so **the fills census runs on a local/paid rail and Hermes verifies it**, not on a free model's word.

| Gate | Runner | Why |
|---|---|---|
| P0.1 pin / P0.3 patches | **Hermes** (you, me) | tiny, high-blast-radius, needs judgment |
| P0.2 formatting split | **Bonsai T2** (≤3 files: `auto_grid` call path, `csv_to_index_md`, one shared util) | small, in-place, reversible; user already trusts T2 |
| P1.1 copy | **opencode `dex`/`mimo`** | byte-exact mechanical (`cp -r`, count, strip pyc) |
| P1.2 sweep | **opencode `supervisor`**, `dex` workers | 96-file regex sweep + compileall; self-verifying with a printed command |
| P1.3 equivalence | **Hermes** verifies, worker runs | read-only diffs; I read the actual diff, not the claim |
| P2.1 sky build | **opencode `supervisor`** (`deepseek`) | the 269-line frozen listing is the spec; no judgment beyond it |
| **P2.2 pointer audit** | **Hermes** + **Bonsai T3 (two-phase)** | touches every skill's pointer **and** freezes paths — highest "wrong thing baked in" risk, so two-phase + my read-back |
| P3.1 fills census | **local python script first, then Hermes** on the actual numbers | the arithmetic is scripted, not model-inferred (user's standing preference); **no free model touches the numbers** |
| P3.2 evidence→DB | **Hermes-verified worker**, DB hash before/after | any write → L3 verification (git diff / read-back) |
| P3.3/P3.4 | **opencode `deepseek` + Hermes review** | reasoning-heavy template/renderer; acceptance is a command |
| P4 | **Hermes** | final judge, delete gate |

**The loop for every gate:** dispatch → STOP → the REVIEW arrives on `notify` → **batch verification into that same turn** → accept or re-dispatch with a corrected brief. **Never poll.** The REVIEW is a self-report; **green is not evidence** (`MANIFEST.md` line 71) — the verifier artifact in §3 is what I accept.

---

## 5. The three things that will actually go wrong (and the guard already in the plan)

| Risk | Why it is real here | Guard that must be armed |
|---|---|---|
| **Silent wrong-DB** | v2 can run on the old `E:/1TradingApp/data/` stub and look fine (MIGRATION_PLAN line 78/149) | `FORBIDDEN_DB` hard error at **P0.1**, before any query — and the sweep is forbidden from adding it (P1.2) |
| **A green `--check` on a stale store** | processed `bars` max = **2026-09-15**, raw = **2026-11-27** (S1 P2/P6) | freshness gate = `(count, max(bucket))` equality raw vs processed, not `--check` exit 0 |
| **A report built before the census** | a report built first launders a record missing **46 fills / $3,141.69** on 07-27 and **$625.16** on 11-24 | **P3.4 cannot start until P3.1 passes** — the one hard edge in the order |

Plus the four the second-pass review already caught and the plans half-fixed: `run_daily.py` is **not** inventoried although it orchestrates the whole DB build (§6-A); group A is **not** dead — `bars_1min` is built by DROP+**RENAME** in `add_null_safe_views.py`, which an `INSERT` grep cannot see (§6-B); `BUILDUP_MIN_TICKS=40` is defined at **3 live sites** (§6-E); S6's **gates are non-harvestable from S6_FINAL.md** — only G0a/d/e/f/g/h appear, and no doc carries a gate *table* mapping gate→artifact (§6-C).

---

## 6. Plan-drift: what must be patched before Phase 3 spends it

These are measured contradictions *between the plan files and the live tree*, not design debates. Each is small; each is blocking at exactly one gate.

| # | Drift | Measured | Patch |
|---|---|---|---|
| **A** | `run_daily.py` uninventoried | it is the only orchestrator that runs the DB build (`run_replay_pipeline`→…→`run_historical_pipeline`) | add to P1.1 copy set + S5-G0 "rewire the root orchestrator"; it is the **4th** perf.db writer |
| **B** | "19 excluded" vs the 1-min leg | `bars_1min` built via `add_null_safe_views.py:14` DROP+RENAME — **not** an `INSERT` | S5-G0 must either un-exclude the 3 scripts or declare `bars_1min` frozen with a **named builder-owner** (a rebuild is a reporting job; say who does it) |
| **C** | S6 gates G0b/G0c + gate table missing | only G0a/d/e/f/g/h appear anywhere; no doc has a `gate → artifact` table | mint S6's gate table at P4.1's first step; **without it a fleet cannot assign a gate** |
| **D** | S2's step-8 acceptance is S2-coupled | `migrate_index_md`/`session_aggregator` (ETL A3.1/A6.1) need a day file that does not exist until S2's renderer | **stop claiming S5-G0 completes them** (ETL_ADJUSTMENT already says so): stub against a frozen 21-col fixture at P1, close at P3.4 |
| **E** | `BUILDUP_MIN_TICKS=40` at 3 sites | `common.py:43`, `event_french_market_v4.py:62`, `event_london_opening.py:90` | P4.1 records it as single-source or declared duplicate before any sell-gate rewrite |
| **F** | The three `(all)…` corpus-dir drifts in the plan docs vs live names | `Trading sessons` (typo), `Old TradingSessons` (typo), `Feedback` | S4-G7 routes them by G2; **P2.3 verifies `grep -ri sessons` = 0 in NEW paths, not that the source is clean** |

*(These are the six that block a gate.

### Status of each drift at gate P0.3 (2026-12-08)

| # | Drift | Applied where | Status |
|---|---|---|---|
| **A** | `run_daily.py` uninventoried | `S5_FINAL.md` → "Plan-drift corrections applied at gate P0.3" | **APPLIED (coordinator)** |
| **B** | `bars_1min` DROP+RENAME, not INSERT | `S5_FINAL.md` → same section | **APPLIED (coordinator)** |
| **C** | S6 gates G0b/G0c + gate table missing | **`S6_FINAL.md`** → new "Plan-drift corrections applied at gate P0.3" section carries the full `gate → artifact → owner` table | **APPLIED (P0.3 orca rail)** |
| **D** | S2 step-8 acceptance is S2-coupled | `S5_FINAL.md` → same section | **APPLIED (coordinator)** |
| **E** | `BUILDUP_MIN_TICKS=40` at 3 sites | **this §6, below** — declared **DECLARED DUPLICATE**, owner named | **APPLIED (P0.3 orca rail)** |
| **F** | Three corpus-dir typo drifts | **`docs/p0_3.md`** → durable S4-G7/G2 routing rule + P2.3 verification command | **APPLIED (P0.3 orca rail)** |

Full write-up of all six with the table above: `TradingTools v2/docs/p0_3.md`.

### E — `BUILDUP_MIN_TICKS=40`: declared duplicate, owner named

Measured against the live tree (`grep -rn BUILDUP_MIN_TICKS --include=*.py`, excluding
`__pycache__`). All definitional sites carry the **same value (40)**, so this is not a value
fork — it is a **triplication of one constant**:

| Site | Line | Form | Live? |
|---|---|---|---|
| `scripts/pipeline/07-09am_open/tools/event_french_market_v4.py` | `62` | module-level `BUILDUP_MIN_TICKS = 40` | **live** |
| `scripts/pipeline/07-09am_open/render_parts/report_parts/common.py` | `43` | module-level `BUILDUP_MIN_TICKS = 40`, self-documented *"mirrors event_french_market_v4.py"* | **live** |
| `scripts/pipeline/09-10am_open/tools/event_london_opening.py` | `90` | dict key `"BUILDUP_MIN_TICKS": 40` inside a THRESHOLDS-style mapping | **live** |

Plus 3 `.retired/` copies (`09-10am_open/.retired/…_event_london_opening.py:82`,
`10-11am_open/.retired/…_event_london_open_v1.py:58` and `:76`) — all value 40, all retired.

**Declaration (this is the P4.1 record):**

- **Classification: `DECLARED DUPLICATE`, not single-source.** No import relationship exists
  between the three sites — `common.py` does not import `event_french_market_v4`, and neither
  imports the other; each re-declares the literal. Collapsing them into one import would be a
  code change, which P4.1 is not authorized to make and which would break
  `tests/test_event_french_market_v4.py:473` (`assert m.BUILDUP_MIN_TICKS == 40`) until the
  import was threaded through every consumer. **Record the fork; do not silently merge it.**
- **Which file OWNS the constant:** **`scripts/pipeline/07-09am_open/tools/event_french_market_v4.py:62`.
  `common.py:43` names it as its own source (`#: mirrors event_french_market_v4.py`), and the
  09-10am dict key is a per-window parameter bag that merely carries the same number.
  Owner = the Pre-London detector (window 06:45–07:50, per D16).**
- Change protocol: if `BUILDUP_MIN_TICKS` ever changes, the edit lands at
  `event_french_market_v4.py:62` **first**, then propagates to `common.py:43` and to the
  `event_london_opening.py:90` dict — and G0e's `constant_source_of_truth` field must be
  re-stamped. Drift detector: `grep -rn "BUILDUP_MIN_TICKS" --include=*.py scripts/ | grep -v __pycache__ | grep -oP '(?<=BUILDUP_MIN_TICKS.{0,6})\d+' | sort -u` must return exactly one value.
- Contrast with D16's `SELL_BAR_VOL_RATIO_MIN`, which IS a genuine two-value fork (1.5 vs 2.0,
  two sections, never copied across). `BUILDUP_MIN_TICKS` is the same number three times.

*(The plan's own note — `MANIFEST.md` line 5 — that "everything outside this folder is archived" means the `Archive/trading_structure_plans/pre_approved_plans/PRODUCTION/` copy is **not** the authority; only `Plans/Approved plan (not started)/Trading PRODUCTION/` is. Do not patch the archived copy.)*

---

## 7. Where the plan lives now (so nobody re-authors it)

- **Authority:** `TradingTools v2/Plans/Approved plan (not started)/Trading PRODUCTION/` — 7 plan files + `we_forgot_etl/` 9 files. The `.../Archive/trading_structure_plans/pre_approved_plans/PRODUCTION/` copy is a byte-twinned earlier stage — **do not edit it**.
- **Order of record:** `MANIFEST.md` §Gate order (lines 32-46) governs; `HANDOVER_PHASE6.md:72` is cited as canonical section order; this doc's §3 is its runnable expansion.
- **One open inventory item:** `S1_FINAL.md` §2 lists `_plan/13_STRUCTURE_CONTRACT.md` but it is **not found on disk today** (find returned nothing). P1.1 must either source it (`Archive/trading_structure_plans/...`) or S1-G10's "keep 13" is a ghost. Measure before deleting anything.
- **Standing rule:** `record_class` + `source_layer` on every row; **UTC literal**; **never fabricate** — `NOT-RECOVERABLE`/`DB_UNRESOLVED`.

---

## 8. One-line recommendation

**Build it as a layered copy: copy `scripts/`+`etl/` byte-identical (Phase 1, proven equivalent), build the `S1_FINAL.md` tree sky-first with a pointer audit before the freeze (Phase 2), then migrate the `TradingWorkflow/` corpus and the broker CSVs under the gate order — fills before report, evidence before archive, idempotent re-runs (Phase 3), and never let a free model touch a fill number.** The raccoon does not throw out the chicken bone; it labels it, soaks it in the right bin, and only eats the parts the plan says are food. ✨🦝
