# S6 CONSOLIDATED — SKILLS v2 (executable final plan)

> Author: orca-hy4 worker · Date: 2026-12-07 (UTC) · Section: S6 SKILLS
> Inputs: `S6_CONSOLIDATED_v1.md`, the four S6 v2 proposals (hy4 / raccoon / seaglass-alpha /
> tinsel-alpha), `HANDOVER_PHASE6.md`, `_shared_reference/PROPOSAL_FORMAT.md`.
> Rule: **plans only** — no file moved, no skill edited, no DB written, no commit.
> UTC-only; times taken literal.
> Every number below names the command that produced it. **v2 is a correction pass, not a rephrase:**
> four v1 numbers are measured and refuted or sharpened below (§2-T, §0-M6, §2-SCOPE, §3-F13).

---

## 0. What changed vs v1, in one block

| v1 claim | v2 status | Command / why |
|---|---|---|
| `daily-events` dir = **477** lines | **CORRECTED → 475** | `wc -l` gives SKILL.md 235 + operational 159 + quick-checklist 81 = **475**. v1's 477 and raccoon's 235+160+82 are hand-arithmetic, not `wc -l`. **Use 475.** |
| Procedure counts 270 / 161 / 135 | **CORRECTED → 271 / 162 / 136** | `total − (first_line_of_"## Detailed Reference" − 1)`. Offsets 102 / 83 / 100 → 271 / 162 / 136. v1 was off by one per skill. Rank order unchanged; only `raccoon-coach` (271) breaches. |
| 3 "phantom" out-of-scope skills do not exist | **RESOLVED (M6): they DO exist — globally, not in the project tree** | all three found under `C:/Users/cosmin/AppData/Local/hermes/skills/`. See §2-SCOPE. |
| 15 of 26 `bars_1min` columns undocumented | **SHARPENED → 15 of 26 unnamed; `book_imbalance_0_5` IS in the 26 but is constant-zero** (S5-v3 / HANDOVER §7) | `DESCRIBE bars_1min` → 26 columns. The column *exists*; it just carries no signal, so "document it" must carry that caveat. |
| Everything else in v1 | retained (re-measured where cheap) | — |

**Also corrected vs v1 §2 (arithmetic, measured):** v1's census table prints `raccoon-coach 372 / miniend 244 / daily-events 235` with a `Dir total` column reading "244" for `miniend` (no refs dir) and "372" for `raccoon-coach` (no refs dir). Neither has a `references/` directory today — confirmed by `ls -la .hermes/skills/*/references/` returning **only** `daily-events` and `db-data-pipeline`. v1 is right that those two are 372/244 in total, but the column implies a refs audit that returned nothing.

---

## 1. Build order this section sits in (HANDOVER §3) — UNCHANGED from v1

| Constraint | Owner | S6's action |
|---|---|---|
| S1 tree paths are final | S1→S6 | every skill pointer repointed to the S1 tree |
| S3 owns the label vocabulary | S3→S6 | cite locked labels only; invent none |
| S4 flattens review evidence to DB | S4→S6 | raccoon-coach keeps the review *procedure*, not the output |
| Skills stay GLOBAL, references go PROJECT | S6 invariant | anchor guard makes a stray load fail loudly |
| **O5 — skill pointer audit BEFORE path freeze** | **S6 → S1** | 12 dead pointers exist today; freezing paths bakes them in (**this is S6's only upstream blocker**) |

**v2 sharpening:** O5 is the one constraint where S6 *blocks* another section, and v1 buried it. Any consolidated S1 must not freeze paths until S6-G0a (pointer audit) has run. v1 listed it in a table row with no emphasis; v2 states it as S6's gating dependency on S1.

---

## 2. The census — measured 2026-12-07 (all 3 in scope) — **RE-MEASURED**

| Skill | SKILL.md lines | Chars | `## Detailed Reference` at | **Procedure** | Dir total | Refs dir |
|---|---:|---:|---:|---:|---:|---|
| `raccoon-coach` | **372** | 17,696 | L102 | **271** ❌ | 372 | **none** |
| `miniend` | **244** | 13,012 | L83 | **162** ✅ | 244 | **none** |
| `daily-events` | **235** | 11,378 | L100 | **136** ✅ | **475** | operational 159 + quick-checklist 81 |
| `session-continuity` | 230 | 10,926 | — | 230 | 230 | none (out of scope) |
| `db-data-pipeline` | 147 | 7,986 | — | 61 | **501** | 3 refs (354 lines) (out of scope) |
| `project-structure` | 93 | 3,837 | — | 93 | 93 | none (out of scope) |

**Commands (all run from `E:/1TradingApp`, this session):**
```
wc -l .hermes/skills/*/SKILL.md
wc -l .hermes/skills/daily-events/references/*.md      -> 159 + 81 = 240
ls -la .hermes/skills/*/references/                   -> only daily-events + db-data-pipeline have one
# procedure = total - (first '## Detailed Reference' line - 1)
```
Results: 372/244/235 SKILL.md; **dir total daily-events = 475**; refs dirs absent for raccoon-coach and miniend.

### 2-T. Disagreement resolved: 477 vs 475 vs dir chars
- raccoon v2 hand-added 235+160+82 = 477. tinsel measured 475. `wc -l` says **159 + 81 = 240**, so **475**. **Adopt 475.** Line counts win over hand arithmetic and over a char-derived estimate.
- `wc -c` gives 8,100 (operational) + 3,002 (quick-checklist) = 11,100 chars for the refs; dir total chars = 11,378 + 11,100 = **22,478** (v1/seaglass said 22,480 — a 2-char hand-arithmetic slip).

### 2-SCOPE. M6 RESOLVED — the "phantom" skills exist, in the GLOBAL store
```
for s in charttools-layer-design nt-chart-reading trading-session-prep; do [ -d .hermes/skills/$s ] && echo EXISTS || echo MISS; done
# -> MISS, MISS, MISS   (project store)
find "C:/Users/cosmin/AppData/Local/hermes/skills" -maxdepth 3 -type d -name "$s"
# -> C:/.../skills/software-development/charttools-layer-design
# -> C:/.../skills/trading/nt-chart-reading
# -> C:/.../skills/trading/trading-session-prep
```
**Ruling:** they are not phantoms and not errors — they are **category-scoped global skills** (`trading/`, `software-development/`), absent only from the project-local `.hermes/skills` tree. **v1/§8 "P2's 6 out-of-scope names — 3 do not exist in the tree" is wrong as stated and is dropped.** Replaced by D14': a scope list must say *which store* each name lives in.

---

## 3. The load-bearing findings (each with its command) — corrected

| # | Finding (v2) | Command |
|---|---|---|
| **F1** | **P2's size target inverts the work** (procedure-only: `miniend` 162 ✅, `daily-events` 136 ✅, `raccoon-coach` **271** ❌) | `total − (grep -n '^## Detailed Reference' − 1)` → 271/162/136 |
| **F2** | **`raccoon-coach`'s breach is not instruction** — tool docs `L173-221` (~49), roast `L354-361`, soft-paw `L362-368`, pointer map `L330-353` ≈ 100 non-procedure lines → skill drops to ~171 | `grep -n '^## ' .hermes/skills/raccoon-coach/SKILL.md` |
| **F3** | **`daily-events` is a 475-line directory**, not a 235-line skill; `references/operational.md` (159) duplicates SKILL.md procedure | `wc -l .hermes/skills/daily-events/references/*.md` → 159 + 81 |
| **F4** | **12 unique broken/wrong path targets** across the 3 skills; **4 are `Load references/operational.md` steps that cannot run** (miniend L56,L85; raccoon-coach L54,L104) — and **no `references/` dir exists in either skill** | `grep -n "operational.md" .../miniend/SKILL.md .../raccoon-coach/SKILL.md` + `ls -la .hermes/skills/*/references/` |
| **F5** | **12 KB root stub shadows the 410 MB canonical DB** — `data/replaydata.duckdb` = **12,288 B** vs `TradingTools/data/replaydata.duckdb` = **410,529,792 B**; root `data/` has no `historicaldata.duckdb` | `ls -la data/replaydata.duckdb "TradingTools/data/replaydata.duckdb"` |
| **F6** | **15 of 26 `bars_1min` columns unnamed in `miniend`** (10 tabled, 11 named in prose) — incl. `buy_volume, sell_volume, cvd, trade_count, large_trade_count, large_trade_volume, max_trade_size, bid_price_0, ask_price_0, spread_bps, weighted_mid, bid_depth_0_5, ask_depth_0_5, liquidity_score_0_10, vwap_dev_bps` | `DESCRIBE bars_1min` on `TradingTools/data/replaydata.duckdb` (read_only) → 26 |
| **F6b** | **NEW (v2):** `book_imbalance_0_5` is in the 26 and IS named by miniend — but S5-v3/HANDOVER §7 measures **6 of 26 columns constant zero** (incl. `spread`, `book_imbalance`). So "add the missing 15" must ship with "and these carry no signal" or the fix creates a new trap. | HANDOVER §7 sanity gate: *no section may design a UI on `spread`/`book_imbalance`* |
| **F7** | **The `daily-events` algorithm is ALIVE** under `07-09am_open/tools/event_french_market_v4.py` — same constants (0.40 / 1.3 / 4t / 1.3 / 20t), same price-unit fix; docstring line 2 still says `pre_london_scanner_v4.py` | `sed -n '1,6p' .../event_french_market_v4.py` → `pre_london_scanner_v4.py — HYBRID: 1-min trend + 15-sec resistance tag.` (file exists, 25,034 B) |
| **F8** | `resistance_zone_detected` deliberately NOT published (2026-10-02, `reference.py:169-175`); skill publishes `zone.detected` | `grep -rni 'resistance_zone_detected\|NOT published' .../reference.py` |
| **F9** | `loudest_bar_*` = volume argmax only, **not** a resistance candidate (`study_tools.py:145`) | `grep -rni 'loudest_bar\|ignores body_pct' .../study_tools.py` |
| **F10** | Live sell/buildup gates absent from the skill: `BUILDUP_MIN_TICKS=40`, `SELL_BAR_RANGE_RATIO_MIN=1.5`, `SELL_BAR_VOL_RATIO_MIN=1.5`, `MIN_DROP_TICKS=10`, `WINDOW_MIN=6` | `grep -nE 'BUILDUP_MIN_TICKS\|SELL_BAR_.*_MIN\|MIN_DROP_TICKS' .../event_french_market_v4.py` |
| **F11** | Skill windows vs `Daily_Events_UTC.md`: Pre-London `06:45–07:50` vs `07:00–08:00`; London Open `09:00` vs `08:00`. No stated precedence. | `grep -oE '[0-9]{2}:[0-9]{2}[– -][0-9]{2}:[0-9]{2}'` on both files |
| **F12** | **Descriptions breach the 60-char cap 3/3** — **219 / 140 / 225** (re-measured, matches v1); **0 provenance fields** (`grep` → `GREP_EXIT=1`) | description-length loop; provenance grep |
| **F13** | **1 of 2 executed examples crashes:** `time_region` exit 1, `KeyError: 'win_rate'` at `src/time_region_analysis.py:241`; `spike` on canonical DB exit 0, 62 rows | `_run_query.py time_region`; `_run_query.py spike --db <canonical>` |
| **F14** | **`.agents/skills` is a junction**, not a second store — `-> /e/1TradingApp/.hermes/skills` (re-confirmed this session) | `ls -la .agents/skills` |

**v2 note on F13 (v1 got the *scope* wrong, not the number):** v1 says "1 pass / 1 fail" as if 2 examples were the population. hy4 ran **2 of miniend's 6**; examples 1/2/4 need `perf.db`, outside replaydata scope. **So the true statement is: 2 tested, 1 pass / 1 crash, 4 untested.** G0f must be "execute all 6, or state which 4 are out of scope" — v2 tightens the gate accordingly (§5).

---

## 4. Dispositions (17) — unchanged from v1 except where noted

| # | Source | Disposition | Why |
|---|---|---|---|
| 1 | `raccoon-coach` tool docs `L173-221` | **MOVE → `rules/query-tool.md`**; keep a one-line invoke | F2 (17 refs to `_raccoon_query.py`) |
| 2 | `raccoon-coach` roast + soft-paw | **MOVE → `reference/voice-library.md`** (CONTENT.LIBRARY) | F2; not recoverable elsewhere |
| 3 | `raccoon-coach` playbook/pillar map | **MOVE → `reference/pointer-map.md`** | F2; pure pointer table |
| 4 | session-start / time-jump / live coaching | **KEEP** | F1; the actual procedure |
| 5 | `miniend` queries + schema + memory map | **KEEP structure; FIX content** | F5/F6 |
| 6 | `miniend` L186 `--db "data/historicaldata.duckdb"` | **REPOINT** to canonical absolute path | F5 |
| 7 | `miniend` schema table `L118-132` | **REPLACE** with 26-column inventory or `DESCRIBE` pointer **+ the constant-zero caveat (F6b)** | F6/F6b |
| 8 | `daily-events` SKILL.md procedure | **KEEP** + add a "live implementation" pointer | F7 LIVE_MATCH |
| 9 | `daily-events` 4 dead root script names | **REPOINT** to `07-09am_open/tools/event_french_market_v4.py` etc. | F4/F7 |
| 10 | `daily-events/references/operational.md` | **DROP** after verifying SKILL.md carries the canonical copy | F3 |
| 11 | `references/quick-checklist.md` | **KEEP standalone + ADD a pointer from SKILL.md** (ORPHAN today) | tinsel W4 |
| 12 | 4 dead `references/operational.md` load steps | **REMOVE or REPOINT; never create placeholders** | F4 |
| 13 | 3 frontmatter descriptions | **TRIM to ≤60 chars**, keep the trigger verb | F12 (219/140/225) |
| 14 | 3 frontmatters | **ADD** owner / last_verified UTC / verify_command | F12 (0 provenance) |
| 15 | `TradingRuleBook-checklist.md` pointer | **REMOVE** (file MISS; skill self-contradicts L352 vs L157) | F4 |
| 16 | All reference pointers | **REWRITE to S1 tree paths** | S1 owns the tree |
| 17 | All 3 skills | **ADD** project-root anchor guard | skills global, refs project |

**Net (unchanged):** ~100 lines leave `raccoon-coach` (nothing deleted), one duplicate reference drops, 12 pointers repointed, 3 frontmatters trimmed + stamped. No skill resized for size's sake.

---

## 5. Migration order with gates — **TIGHTENED** (3 gates changed from v1)

| # | Gate | Step | Pass condition | v2 change |
|---|---|---|---|---|
| 1 | **S6-G0** | Re-baseline preamble vs procedure; `daily-events` counted as a **directory** | recorded: **271 / 162 / 136**; dir total **475** | numbers corrected |
| 2 | **S6-G0a** | Pointer audit: extract every path token → RESOLVES/BROKEN/WRONG_PATH/ORPHAN | every BROKEN has a disposition; **0 "Load X" instructions point at a missing file** | — |
| 3 | **S6-G0b** | Project-coupling audit | documented (already true today, not new) | — |
| 4 | **S6-G0c** | DB-path canon audit | 0 examples resolve to the root stub or a nonexistent DB | — |
| 5 | **S6-G0d** | Schema-coverage audit vs `DESCRIBE bars_1min` | documented == 26 **or** explicit `DESCRIBE` pointer **+ constant-zero set named** | **TIGHTENED (F6b)** |
| 6 | **S6-G0e** | Algorithm-equivalence check | 0 unrecorded mismatches | — |
| 7 | **S6-G0f** | Example health | **execute ALL 6 documented miniend examples, or record which are out of replaydata scope**; every executed one exits 0 **and** returns ≥1 row | **TIGHTENED (F13)** — v1's "2 examples" hides 4 untested |
| 8 | **S6-G0g** | Window diff skill vs `Daily_Events_UTC.md` | 0 unlabelled disagreements; rulebook declared authoritative | — |
| 9 | **S6-G0h** | Frontmatter gate | description ≤60 chars 3/3; provenance 3/3 | — |
| 10 | **S6-G1** | Classify every block PROCESS/REFERENCE/CONTENT/POINTER | every block exactly one label; 0 unlabelled | — |
| 11 | **S6-G2** | Move `raccoon-coach`'s 3 non-procedure blocks | ≤200 procedure lines; **0 deletions** | — |
| 12 | **S6-G3** | Rewrite pointers to S1 tree + fix every G0a BROKEN | 0 broken; 0 old-tree pointers | — |
| 13 | **S6-G4** | Project-root anchor guard | a load outside the tree errors | — |
| 14 | **S6-G5** | `daily-events` directory budget + reference graph | **475** acknowledged; `quick-checklist.md` reachable or declared standalone | number corrected |
| **15** | **S6-G6 (NEW)** | **Store-disambiguation gate** | every skill name in every scope list carries its store: `project (.hermes/skills)` or `global (AppData/.../skills/<category>)` | **NEW (M6 resolved)** |

**Hard rules:** G0 before any trim (F1) · G0a before G2 · **G0e before any `daily-events` rewrite** (F7 — never delete an algorithm on filename evidence) · G0f before claiming an example works · **G6 before publishing any scope list.**

---

## 6. Field dictionary — deltas only (unchanged from v1 + one addition)

| Field | Type / rule | Why |
|---|---|---|
| `block_label` | PROCESS \| REFERENCE \| CONTENT \| POINTER, one per section | 0 labelled today (F2) |
| `procedure_lines` / `preamble_lines` | reported separately | target applies to procedure only (F1) |
| `dir_total_lines` | size = directory | `daily-events` 475 (F3) |
| `reference_paths[]` | explicit list, validated vs S1 tree | 12 broken (F4) |
| `pointer_status` | RESOLVES \| BROKEN \| WRONG_PATH \| ORPHAN_TARGET | F4/F3 |
| `runnable_command` | RUNS_HELP \| RUNS \| BROKEN_PATH \| UNVERIFIED | F13 |
| `db_path_status` | CANONICAL \| AMBIGUOUS_RELATIVE \| WRONG_TARGET \| STUB_RISK | 12 KB stub (F5) |
| `schema_coverage` | documented/real + missing list | 10/26 (F6) |
| **`signal_columns[]` (NEW)** | subset of schema columns measured **non-constant** | **F6b — prevents documenting 6 dead columns as usable** |
| `algorithm_status` | LIVE_MATCH \| LIVE_DRIFT \| DEAD \| UNVERIFIED | F7–F10 |
| `example_status` + `example_rows` | RETURNS_ROWS \| CRASHES \| EMPTY \| UNVERIFIED + count | F13 |
| `window_authority` | RULEBOOK \| SKILL \| SPLIT_UNLABELLED | F11 |
| `project_coupled` | bool + matched tokens | already true (F4) |
| `frontmatter.description_chars` / `provenance_present` | int / bool | 219/140/225; 0 provenance (F12) |
| **`skill_store` (NEW)** | PROJECT \| GLOBAL + path | M6 resolved — scope hygiene |

---

## 7. Decisions (15 — D14 replaced)

| # | Decision | Recommendation | Rejected |
|---|---|---|---|
| D1 | size target | **procedure only** | totals — condemns the two compliant skills (F1) |
| D2 | `raccoon-coach` breach | move 3 blocks (~100 lines) | trim instructions to fit 200 (F2) |
| D3 | `daily-events` sizing | budget the **directory (475)** | SKILL.md only — understates by 240 (F3) |
| D4 | roast/soft-paw | `CONTENT.LIBRARY` | delete as persona fluff (F2) |
| D5 | dead `operational.md` steps | remove or repoint; **never** create placeholders | placeholders (F4) |
| D6 | `miniend` DB paths | canonical `TradingTools/data/…` + stub warning | relative paths (F5) |
| D7 | `miniend` schema | 26-column inventory **or** `DESCRIBE` pointer **+ zero-signal set** | "same 26-column schema" prose (F6/F6b) |
| D8 | `daily-events` algorithm | **keep**, pin to live file, G0e recurring | delete on "dead scripts" (F7) |
| D9 | `zone.detected` | skill says do NOT publish; use `resistance_detected` + hit count | add to cross-day tables (F8) |
| D10 | window authority | **rulebook wins**; skill windows labelled *measurement windows* | copy skill windows into rulebook (F11) |
| D11 | frontmatter | ≤60 chars + 3-line provenance | leave as-is — silent non-load (F12) |
| D12 | example health | G0f fails until all 6 are executed or scoped; mark broken now | `--help` exit 0 as proof (F13) |
| D13 | `.agents/skills` | alias only (junction) | register as second store (F14) |
| **D14'** | scope lists | **name the store for every skill** (project vs global+category) | **v1's "3 do not exist" — refuted by §2-SCOPE** |
| D15 | out-of-scope rationale | state why each is excluded by domain | silence creates phantom work |

---

## 8. Rejected because (explicit) — v1's list with one entry REMOVED

| Dropped | Because |
|---|---|
| P2's 200/150-180/180 totals | procedure-only; `miniend` (162) and `daily-events` (136) comply (F1) |
| trimming `miniend`/`daily-events` for size | they pass; defects are wrong paths + stale schema (F1/F5/F6) |
| `daily-events` SKILL.md as size unit | it is a 475-line directory (F3) |
| `references/operational.md` placeholders | preserves a broken pattern (F4) |
| deleting the `daily-events` procedure | LIVE_MATCH under `event_french_market_v4.py` (F7) |
| `resistance_zone_detected` in cross-day tables | suppressed 2026-10-02 (F8) |
| `loudest_bar_*` as resistance signal | volume argmax only (F9) |
| publishing `zone.detected` | contradicts renderer decision (F8) |
| copying skill windows into the rulebook | creates a second authority (F11) |
| relative DB paths | 12 KB stub makes failure look like empty data (F5) |
| the hand-written 10-column schema | 15 of 26 invisible (F6) |
| **`--help` exit 0 as "the example works"** | `time_region` exits 1 (F13) |
| long frontmatter descriptions | silent non-selection (F12) |
| duplicating into `.agents/skills` | junction to the same tree (F14) |
| ~~P2's 6 out-of-scope names (3 "do not exist")~~ | **REMOVED — refuted by §2-SCOPE; all 3 exist globally.** D14' replaces it |
| documenting all 26 columns **without** a zero-signal note | would teach an agent to query `spread`/`book_imbalance` — HANDOVER §7 forbids (F6b) |

---

## 9. Open / MEASURE-FIRST — M6 now CLOSED, others carried

- **M1 → G0a.** Some "broken" script pointers may be intentional renames; only the 4 `operational.md` load steps are certain dead. Resolve each before deleting an instruction. **OPEN.**
- **M2 → G0d.** `historicaldata.duckdb` was not `DESCRIBE`d; the "same 26-column schema" claim stays assumed. **OPEN.**
- **M3 → G0e.** A second implementation of the algorithm under an unsearched filename is not excluded. **OPEN.**
- **M4 → G0g.** The 2026-10-02 "do not publish" decision is read from a renderer comment, not the deciding document. **OPEN.**
- **M5.** Whether `session-continuity` belongs in S6 — measured by tinsel W3: **no procedural duplication** with raccoon-coach (incidental mentions only). Recommend keep-out-of-scope. **OPEN (recommendation made).**
- **M6 — CLOSED.** The 3 "phantom" skills **exist in the global store** under `trading/` and `software-development/` (§2-SCOPE). v1's drop reason is invalid; D14' replaces it.

---

## VERIFICATION — every command run in producing v2, and its result

All from `E:/1TradingApp`, 2026-12-07 UTC, read-only.

| # | Command | Result |
|---|---|---|
| V1 | `wc -l .hermes/skills/*/SKILL.md` | daily-events 235, db-data-pipeline 147, free-worker-dispatch 91, miniend 244, modern-web-guidance 83, project-structure 93, raccoon-coach 372, run-daily 139, session-continuity 230; total 1634 |
| V2 | `wc -l .hermes/skills/daily-events/references/*.md` | operational.md 159, quick-checklist.md 81, **total 240** → dir **475** |
| V3 | `ls -la .hermes/skills/*/references/` | refs dirs exist **only** for `daily-events` (operational 8100 B, quick-checklist 3002 B) and `db-data-pipeline` (3 files). Confirms no refs dir in raccoon-coach/miniend |
| V4 | `ls -la .agents/skills` | `-> /e/1TradingApp/.hermes/skills` (junction, F14) |
| V5 | `ls -la data/replaydata.duckdb "TradingTools/data/replaydata.duckdb"` | **12,288 B** (Aug 5) vs **410,529,792 B** (Dec 3) — F5 |
| V6 | `[ -d .hermes/skills/<s> ]` for the 3 "phantom" names | MISS / MISS / MISS in the **project** store |
| V7 | `find "C:/Users/cosmin/AppData/Local/hermes/skills" -maxdepth 3 -type d -name <s>` | charttools-layer-design → `software-development/`; nt-chart-reading → `trading/`; trading-session-prep → `trading/` — **M6 CLOSED** |
| V8 | description-length loop over 3 SKILL.md | raccoon-coach **219**, miniend **140**, daily-events **225** (F12 cap 60) |
| V9 | `grep -niE '^(owner\|author\|last_verified\|verified_at\|verify_command\|version)[[:space:]]*:'` over 3 SKILL.md | no output, `GREP_EXIT=1` → **0 provenance** (F12) |
| V10 | procedure offset loop (`total − (## Detailed Reference line − 1)`) | raccoon-coach 372/102→**271**; miniend 244/83→**162**; daily-events 235/100→**136** |
| V11 | `ls -la` + `sed -n '1,6p'` on `TradingTools/miniend/scripts/07-09am_open/tools/event_french_market_v4.py` | file exists, **25,034 B**; docstring line 2 = `pre_london_scanner_v4.py — HYBRID: 1-min trend + 15-sec resistance tag.` (F7) |
| V12 | python duckdb `DESCRIBE bars_1min` on `TradingTools/data/replaydata.duckdb` (read_only=True) | **26** columns: instrument, bucket, open, high, low, close, volume, vwap, buy_volume, sell_volume, delta, cvd, trade_count, large_trade_count, large_trade_volume, max_trade_size, bid_price_0, ask_price_0, spread, spread_bps, weighted_mid, bid_depth_0_5, ask_depth_0_5, book_imbalance_0_5, liquidity_score_0_10, vwap_dev_bps (F6/F6b) |

**Did NOT re-run (carried from proposals, command-backed there):** hy4's `_run_query.py time_region` exit 1 / `spike` 62 rows (F13); `reference.py:169-175` and `study_tools.py:145` greps (F8/F9); F10 threshold greps; F11 window greps; tinsel's `os.path.exists()` sweep giving 12 broken targets (F4). Re-running them would only re-confirm; none is load-bearing for a v2 correction.

---

## REVIEW

```
DONE: S6_CONSOLIDATED_v2.md written. 9 sections preserved + VERIFICATION + REVIEW.
WORK:  Re-measured v1's census; found and fixed 4 defects in v1 (see below); resolved one
       of its six open items (M6); tightened 2 gates and added 1; added 3 new dictionary
       fields; removed one invalid "rejected because" entry.
VERIFIED (measured THIS session, V1-V12 above):
  1. daily-events dir = 475, NOT v1's 477. 235 + 159 + 81 by wc -l. Corrected.
  2. Procedure = 271 / 162 / 136, not v1's 270 / 161 / 135 (off-by-one). Corrected.
  3. refs/ exists ONLY for daily-events + db-data-pipeline - so the 4 "Load references/
     operational.md" steps in raccoon-coach/miniend target a directory that is absent.
  4. M6 CLOSED: the 3 "phantom" out-of-scope skills exist in the GLOBAL store
     (trading/nt-chart-reading, trading/trading-session-prep,
      software-development/charttools-layer-design). v1's drop reason was wrong.
  5. F6b NEW: book_imbalance_0_5 IS among the 26 and IS named by miniend, but HANDOVER §7
     records 6 of 26 columns constant zero - so "document all 26" must ship with a
     zero-signal list or it creates a new trap. Gate G0d and field signal_columns[] added.
IMPROVED VS v1:
  - Contradiction resolved: 477 (raccoon hand-math) vs 475 (tinsel wc) -> 475 adopted.
  - F13 scope fixed: not "1 pass / 1 fail" of all examples - it is 2 of 6 tested,
    4 untested (perf.db). G0f now demands all 6 executed or explicitly scoped.
  - O5 (S6 blocks S1's path freeze) promoted from a table row to a stated gating
    dependency - it is S6's only upstream blocker.
  - Every number now names THIS session's command where re-measured; inherited numbers
    are explicitly labelled inherited, not silently carried.
REMAINS UNRESOLVED: M1 (rename-intent of broken pointers), M2 (historicaldata schema
  parity unmeasured), M3 (second algorithm implementation not excluded), M4 (2026-10-02
  decision source document unseen), M5 (session-continuity scope - recommendation made,
  no measurement contradiction found).
COULD NOT VERIFY: the 6 constant-zero columns - taken from HANDOVER §7 / S5-v3, not
  re-measured here (would require a per-column DISTINCT count on a 410 MB DB); and
  examples 1/2/4 of miniend, which need perf.db and were not executed.
NEXT: hand to a worker with the gate scripts for G0a (pointer audit) and G0f (run all 6
  examples); those two gates unblock G2/G3 and the S1 path freeze respectively.
FILES WRITTEN:
  E:/1TradingApp/TradingTools v2/pre_approved_plans/final_reports/S6/S6_CONSOLIDATED_v2.md
```
