# S6 CONSOLIDATED — SKILLS (iteration 1: coordinator reduction)

> Author: Raccoon (coordinator) · Date: 2026-12-07 · Section: S6 SKILLS (skill tree consolidation)
> Basis: P2_S6_FINAL, P3_S6_DATA, and the four proposals (raccoon v2, tinsel-alpha v2,
> seaglass-alpha v2, hy4 v2). For S6 all four are v2 (no v3_FULL exists).
> Rule: **plans only** — no file moved, no skill edited, no DB written.
> **This is a REDUCTION, not a union.** Every retained number names its command; every drop names why.

---

## 0. One-line finding

**The skills' problems are not size — they are truth and reachability.** The 200-line target condemned the two skills that already comply (`miniend` 161 procedure lines, `daily-events` 135) while barely noticing the only real breach (`raccoon-coach` 270). Meanwhile the actual damage is elsewhere: **12 unique broken/wrong path targets** across the 3 skills, a **12 KB `data/replaydata.duckdb` stub at repo root** that silently shadows the 410 MB canonical DB, **15 of 26 `bars_1min` columns undocumented** including every microstructure field, and **frontmatter descriptions at 219/140/225 chars against a 60-char cap** — a failure that never raises an error, the skill is simply never selected. The consolidated design: **measure procedure not total, fix reachability first, and never delete an algorithm because its filename died.**

---

## 1. Build order this section sits in (HANDOVER §3)

| Constraint | Owner | S6's action |
|---|---|---|
| S1 tree paths are final | S1→S6 | every skill pointer repointed to the S1 tree |
| S3 owns the label vocabulary | S3→S6 | cite locked labels only; invent none |
| S4 flattens review evidence to DB | S4→S6 | raccoon-coach keeps the review *procedure*, not the output |
| Skills stay GLOBAL, references go PROJECT | S6 invariant | anchor guard makes a stray load fail loudly |

---

## 2. The census — measured (all 3 in scope, 8 others out) — **RE**

| Skill | SKILL.md lines | Chars | Preamble | **Procedure** | Dir total | In P2 scope |
|---|---:|---:|---:|---:|---:|---|
| `raccoon-coach` | **372** | 17,696 | 101 | **270** | 372 | yes |
| `miniend` | **244** | 13,012 | 82 | **161** | 244 | yes |
| `daily-events` | **235** | 11,378 | 99 | **135** | **477** (235 + 159 + 81) | yes |
| `session-continuity` | 230 | 10,926 | 0 | 230 | 230 | no (general coding) |
| `db-data-pipeline` | 147 | 7,986 | 85 | 61 | **501** (+354 refs) | no (ETL) |
| `project-structure` | 93 | 3,837 | 0 | 93 | 93 | no (infra) |

**Commands:** `wc -l .hermes/skills/*/SKILL.md` · `wc -c .hermes/skills/*/SKILL.md | sort -rn` · `wc -l .hermes/skills/daily-events/references/*.md` · procedure = lines from `## Detailed Reference` onward.

**P2's targets were estimates and are refuted:** measured, `miniend` (161) and `daily-events` (135) already pass the 150-180/180 procedure targets. Only `raccoon-coach` (270) breaches 200 — by 70, and ~100 of its lines are not procedure at all.

**Scope hygiene:** P2 names 6 out-of-scope skills; **3 do not exist** in the tree (`charttools-layer-design`, `nt-chart-reading`, `trading-session-prep`) — phantom scope that will mislead future dispatches. *(MEASURE-FIRST: they may exist in another profile.)*

---

## 3. The load-bearing findings (each with its command) — **RE**

| # | Finding | Command |
|---|---|---|
| **F1** | **P2's size target inverts the work.** Procedure-only: `miniend` 161 ✅, `daily-events` 135 ✅, `raccoon-coach` **270 ❌**. Trimming to totals would cut the two compliant skills and leave the breach. | line offset from `## Detailed Reference` per SKILL.md |
| **F2** | **`raccoon-coach`'s 70-line breach is not instruction** — 4 blocks: tool docs `L173-221` (~49), roast templates `L354-361`, soft-paw `L362-368`, playbook/pillar map `L330-353`. ~100 lines, all non-procedure. Move them and the skill is ~170. | `grep -n '^## ' .hermes/skills/raccoon-coach/SKILL.md` |
| **F3** | **`daily-events` is a 477-line directory, not a 235-line skill.** `references/operational.md` (159) duplicates `SKILL.md:108-235` verbatim. P2 budgets 180 and never counts the 242 reference lines. | `wc -l .hermes/skills/daily-events/references/*.md` |
| **F4** | **12 unique broken/wrong path targets across the 3 skills.** raccoon-coach: 3 (`references/operational.md` MISS, `TradingRuleBook-checklist.md` MISS, `market-feedback.md` MISS-retired). miniend: 5 (`references/operational.md` MISS, `src/time_region_perf.py` MISS, `scripts/spike_analyzer.py` WRONG-PATH, `import_session.py` MISS, `create_perf_db.py` MISS). daily-events: 4 (all 4 named root scripts MISS). **4 of these are `Load references/operational.md` steps that cannot run** (miniend L56,L85; raccoon-coach L54,L104). | path-token extraction + `os.path.exists()` per target |
| **F5** | **A 12 KB stub shadows the real database.** `data/replaydata.duckdb` at repo root = **12,288 B**; canonical `TradingTools/data/replaydata.duckdb` = **410,529,792 B**. The root `data/` holds NO `historicaldata.duckdb`. A query with a relative path opens the stub and returns empty rows instead of failing. | `ls -la data/replaydata.duckdb "TradingTools/data/replaydata.duckdb"` |
| **F6** | **15 of 26 `bars_1min` columns are undocumented.** `DESCRIBE bars_1min` → 26 columns; miniend tables 10 and names 11. Unnamed: `buy_volume, sell_volume, cvd, trade_count, large_trade_count, large_trade_volume, max_trade_size, bid_price_0, ask_price_0, spread_bps, weighted_mid, bid_depth_0_5, ask_depth_0_5, liquidity_score_0_10, vwap_dev_bps`. An agent cannot query a column it does not know exists. | `duckdb ... "DESCRIBE bars_1min"` on canonical replay DB |
| **F7** | **The `daily-events` algorithm is ALIVE under a fifth filename.** `07-09am_open/tools/event_french_market_v4.py` implements two-pass resistance + buildup + sell-off with the skill's **exact constants** (0.40 / 1.3 / 4t / 1.3 / 20t) and the same price-unit fix; its docstring still says `pre_london_scanner_v4.py`. **The name died; the algorithm did not.** Deleting the procedure on the "dead scripts" finding would destroy the only correct spec of a running detector. | `sed -n '1,90p;160,360p' .../event_french_market_v4.py` |
| **F8** | **Skill publishes a field the pipeline deliberately suppresses.** `resistance_zone_detected` is NOT published (decided 2026-10-02, `reference.py:169-175`) because the zone counts momentum bars and has no cross-day denominator; the skill lists `zone.detected` as a first-class output. | `grep -rni 'resistance_zone_detected\|NOT published' .../reference.py` |
| **F9** | **`loudest_bar_*` is not a resistance signal.** `study_tools.py:145`: "max(vol_ratio) — the volume argmax only, NOT a resistance candidate: it ignores body_pct and wick entirely." The skill carries no such caveat. | `grep -rni 'loudest_bar\|ignores body_pct' .../study_tools.py` |
| **F10** | **Live sell/buildup gates are absent from the skill.** `BUILDUP_MIN_TICKS=40`, `SELL_BAR_RANGE_RATIO_MIN=1.5`, `SELL_BAR_VOL_RATIO_MIN=1.5`, `MIN_DROP_TICKS=10`, `WINDOW_MIN=6` all live; the skill's Three Components row has **no sell gate at all**, so the sell detector is not reproducible from the skill. | `grep -nE 'BUILDUP_MIN_TICKS\|SELL_BAR_.*_MIN\|MIN_DROP_TICKS' .../event_french_market_v4.py` |
| **F11** | **Skill windows and the rulebook disagree.** Skill: Pre-London `06:45–07:50`, London Open `09:00`. `Daily_Events_UTC.md`: Pre-London `07:00–08:00`, London Open `08:00`. Two authorities, neither stating precedence. | `grep -oE '[0-9]{2}:[0-9]{2}[–-][0-9]{2}:[0-9]{2}'` on both files |
| **F12** | **Frontmatter descriptions breach the 60-char cap 3/3** — 219 / 140 / 225 — and there are **0 provenance fields** (`owner`/`last_verified`/`verify_command`/`version`, grep exit 1). An over-cap description is a *silent* failure: the skill is never selected, and nothing errors. | per-skill description length loop; provenance grep exit 1 |
| **F13** | **One documented query example crashes.** `time_region` → exit 1, `KeyError: 'win_rate'` at `src/time_region_analysis.py:241`, zero rows. `spike` on canonical replay DB → exit 0, 62 rows. **1 pass / 1 fail** — entry-point `--help` liveness is not example health. | `_run_query.py time_region`; `_run_query.py spike --db <canonical>` |
| **F14** | **`.agents/skills` is a junction, not a second store.** `-> /e/1TradingApp/.hermes/skills`; both list the same 9 directories. Duplicating into it would create drift, not redundancy. | `ls -la .agents/skills` |

---

## 4. What dies / merges / moves (dispositions)

| # | Source | Disposition | Why |
|---|---|---|---|
| 1 | `raccoon-coach` tool docs `L173-221` | **MOVE → `rules/query-tool.md`**; keep a one-line invoke in the skill | F2; the coach must not lose its entry point (17 refs to `_raccoon_query.py`) |
| 2 | `raccoon-coach` roast + soft-paw libraries | **MOVE → `reference/voice-library.md`** (CONTENT.LIBRARY) | F2; samples to imitate, not procedure; unrecoverable elsewhere |
| 3 | `raccoon-coach` playbook/pillar map | **MOVE → `reference/pointer-map.md`** | F2; pure pointer table |
| 4 | `raccoon-coach` session-start / time-jump / live coaching | **KEEP** | F1; the actual procedure |
| 5 | `miniend` queries + schema + memory map | **KEEP structure; FIX content** | F5/F6: the defects are wrong path + stale schema, not size |
| 6 | `miniend` `L186` example `--db "data/historicaldata.duckdb"` | **REPOINT** to canonical absolute path | F5; relative path hits the stub trap |
| 7 | `miniend` schema table `L118-132` | **REPLACE** with a 26-column inventory or `DESCRIBE` pointer | F6; 15 columns invisible today |
| 8 | `daily-events` `SKILL.md` procedure | **KEEP** + add a "live implementation" pointer | F7; algorithm is LIVE_MATCH |
| 9 | `daily-events` 4 dead root script names | **REPOINT** to `07-09am_open/tools/event_french_market_v4.py` etc. | F4/F7 |
| 10 | `daily-events/references/operational.md` | **DROP** after verifying SKILL.md carries the canonical copy | F3; verbatim duplicate, ~129 lines |
| 11 | `daily-events/references/quick-checklist.md` | **KEEP standalone + ADD a pointer from SKILL.md** | F3; useful but currently an orphan target |
| 12 | `miniend`/`raccoon-coach` `references/operational.md` load steps (4 sites) | **REMOVE or REPOINT** | F4; the target does not exist, so the step cannot run |
| 13 | All 3 frontmatter descriptions | **TRIM to ≤60 chars**, keep the trigger verb | F12 |
| 14 | All 3 frontmatters | **ADD** owner / last_verified UTC / verify_command | F12 |
| 15 | `TradingRuleBook-checklist.md` pointer (raccoon-coach L352 vs L157 "NOT present") | **REMOVE** the stale pointer | F4; file MISS and the skill self-contradicts |
| 16 | All 3 skills' reference pointers | **REWRITE to S1 tree paths** | S1 owns the final tree |
| 17 | All 3 skills | **ADD** project-root anchor guard (fail loudly outside the tree) | skills stay global, references go project |

**Net: ~100 lines leave `raccoon-coach` (nothing deleted), one duplicate reference file drops, 12 broken pointers get repointed, 3 frontmatters get trimmed and stamped. No skill is resized for size's sake.**

---

## 5. Migration order with gates

| # | Gate | Step | Pass condition |
|---|---|---|---|
| 1 | **S6-G0** | Re-baseline preamble vs procedure per skill; `daily-events` counted as a **directory** | procedure counts recorded (270/161/135); dir total 477 |
| 2 | **S6-G0a** | **Pointer audit** — extract every path token, classify RESOLVES/BROKEN/WRONG_PATH/ORPHAN | every BROKEN has a disposition; **0 "Load X" instructions point at a missing file** |
| 3 | **S6-G0b** | Project-coupling audit | coupling documented (already present today, not new) |
| 4 | **S6-G0c** | **DB-path canon audit** | 0 examples resolve to the root stub or a nonexistent DB |
| 5 | **S6-G0d** | **Schema-coverage audit** vs `DESCRIBE bars_1min` | documented columns == 26, or an explicit `DESCRIBE` pointer |
| 6 | **S6-G0e** | **Algorithm-equivalence check** (daily-events vs live code) | 0 unrecorded mismatches |
| 7 | **S6-G0f** | **Execute 2 documented miniend examples** | both exit 0 **and** return ≥1 row |
| 8 | **S6-G0g** | **Window diff** skill vs `Daily_Events_UTC.md` | 0 unlabelled disagreements; rulebook declared authoritative |
| 9 | **S6-G0h** | **Frontmatter gate** | description ≤60 chars 3/3; provenance block 3/3 |
| 10 | **S6-G1** | Classify every block PROCESS/REFERENCE/CONTENT/POINTER | every block exactly one label; 0 unlabelled |
| 11 | **S6-G2** | Move `raccoon-coach`'s 3 non-procedure blocks | ≤200 procedure lines; **0 deletions, only relocation** |
| 12 | **S6-G3** | Rewrite pointers to S1 tree + fix every BROKEN found in G0a | 0 broken pointers; 0 old-tree pointers |
| 13 | **S6-G4** | Add project-root anchor guard | a load outside the tree errors, not degrades |
| 14 | **S6-G5** | `daily-events` directory budget + reference graph | 477 acknowledged; `quick-checklist.md` reachable or explicitly standalone |

**Hard rules:** G0 before any trim (F1) · G0a-before-G2 (never move what you have not traced) · **G0e before any `daily-events` rewrite** (F7 — never delete an algorithm on a filename evidence) · G0f before claiming an example works.

---

## 6. Field dictionary — deltas only

| Field | Type / rule | Why |
|---|---|---|
| `block_label` | PROCESS \| REFERENCE \| CONTENT \| POINTER, one per section | 0 labelled blocks today (F2) |
| `procedure_lines` / `preamble_lines` | reported separately | target applies to procedure only (F1) |
| `dir_total_lines` | a skill's size is its directory | `daily-events` 477 not 235 (F3) |
| `reference_paths[]` | explicit list, validated against the S1 tree | 12 broken targets (F4) |
| `pointer_status` | RESOLVES \| BROKEN \| WRONG_PATH \| ORPHAN_TARGET | F4/F3 |
| `runnable_command` | RUNS_HELP \| RUNS \| BROKEN_PATH \| UNVERIFIED | F13: `--help` is not a run |
| `db_path_status` | CANONICAL \| AMBIGUOUS_RELATIVE \| WRONG_TARGET \| **STUB_RISK** | the 12 KB root stub (F5) |
| `schema_coverage` | documented_columns / real_columns + missing list | 10/26 today (F6) |
| `algorithm_status` | LIVE_MATCH \| LIVE_DRIFT \| DEAD \| UNVERIFIED | F7/F8/F9/F10 |
| `example_status` + `example_rows` | RETURNS_ROWS \| CRASHES \| EMPTY \| UNVERIFIED + count | F13: 1 pass / 1 crash |
| `window_authority` | RULEBOOK \| SKILL \| SPLIT_UNLABELLED | F11 |
| `project_coupled` | bool + the matched path tokens | already true today (F4) |
| `frontmatter.description_chars` / `provenance_present` | int / bool | F12: 219/140/225, 0 provenance |

---

## 7. Decisions (recommendation + rejected)

| # | Decision | Recommendation | Rejected |
|---|---|---|---|
| S6-D1 | size target | apply to **procedure only** | apply to totals — condemns the two compliant skills (F1) |
| S6-D2 | `raccoon-coach` breach | move 3 blocks (~100 lines) to references | trim instructions to fit 200 — cuts capability for a bad number (F2) |
| S6-D3 | `daily-events` sizing | budget the **directory** (477) | count SKILL.md only — understates by 242 lines (F3) |
| S6-D4 | roast/soft-paw content | `CONTENT.LIBRARY` reference | delete as persona fluff — unrecoverable voice (F2) |
| S6-D5 | dead `references/operational.md` steps | remove or repoint; **never** create placeholder files | create placeholders — preserves a bad pattern and duplicates content (F4) |
| S6-D6 | `miniend` DB paths | canonical `TradingTools/data/…` only + a stub warning | keep relative paths — cwd variance is the bug (F5) |
| S6-D7 | `miniend` schema | full 26-column inventory or `DESCRIBE` pointer | keep "same 26-column schema…" prose — hides 15 columns (F6) |
| S6-D8 | `daily-events` algorithm | **keep**, pin to the live file, G0e as recurring check | delete on the "dead scripts" finding — destroys the only correct spec (F7) |
| S6-D9 | `zone.detected` publication | skill says do NOT publish; use `resistance_detected` + hit count | add to cross-day tables — two tag definitions in one table (F8) |
| S6-D10 | window authority | **rulebook wins**; skill windows labelled *measurement windows* | copy skill windows into the rulebook — creates a second authority (F11) |
| S6-D11 | frontmatter | ≤60-char description + 3-line provenance block | leave as-is — silent non-load, no error to debug (F12) |
| S6-D12 | example health | G0f fails until `time_region` is fixed; mark BROKEN now | treat `--help` exit 0 as proof — liveness is not execution (F13) |
| S6-D13 | `.agents/skills` | alias only (junction); never duplicate into it | register as a second store — same tree, guaranteed drift (F14) |
| S6-D14 | out-of-scope list | name only skills that exist; state why each is excluded | keep 3 phantom names — misleads future dispatches (F2-scope) |

---

## 8. Rejected because (explicit)

| Dropped | Because |
|---|---|
| P2's 200/150-180/180 totals | procedure-only, `miniend` (161) and `daily-events` (135) already comply (F1) |
| "trim `miniend` and `daily-events` for size" | they pass; the defects are wrong paths and stale schema (F1/F5/F6) |
| `daily-events` SKILL.md as the size unit | it is a 477-line directory (F3) |
| `references/operational.md` placeholder files | preserves a broken pattern and duplicates content (F4) |
| deleting the `daily-events` procedure | the algorithm is LIVE_MATCH under `event_french_market_v4.py` (F7) |
| `resistance_zone_detected` in cross-day tables | deliberately suppressed 2026-10-02 — momentum bars, no denominator (F8) |
| `loudest_bar_*` as a resistance signal | volume argmax only, ignores body and wick (F9) |
| publishing `zone.detected` as skill output | contradicts the renderer's recorded decision (F8) |
| copying skill windows into the rulebook | creates a second authority instead of resolving the conflict (F11) |
| relative DB paths in examples | the 12 KB root stub makes the failure look like empty data (F5) |
| the hand-written 10-column schema table | 15 of 26 columns invisible to any agent (F6) |
| treating `--help` exit 0 as "the example works" | `time_region` exits 1 with a traceback (F13) |
| long frontmatter descriptions | silent non-selection; nothing errors (F12) |
| duplicating skills into `.agents/skills` | it is a junction to the same tree (F14) |
| P2's 6 out-of-scope names | 3 do not exist in the tree (scope F2) |
| deleting 26 uncited rules (carried from S3) | silence may be a diligence gap, not rot |

---

## 9. Open / MEASURE-FIRST (blocks only the named gate)

- **M1 → G0a.** Some "broken" script pointers may be intentional renames; only the 4 `operational.md` load steps are certain dead. Resolve each before deleting an instruction.
- **M2 → G0d.** `historicaldata.duckdb` was not `DESCRIBE`d; the "same 26-column schema" claim is assumed, not verified.
- **M3 → G0e.** `event_french_market_v4.py` is the only live carrier found; a second implementation under an unsearched filename is not excluded.
- **M4 → G0g.** The 2026-10-02 "do not publish" decision is read from a renderer comment; the deciding document was not in the proposals' permitted set.
- **M5.** Whether `session-continuity` (230 lines, 0 preamble) belongs in S6 at all — P2 excludes it without a stated reason and it duplicates no trading procedure (measured: incidental mentions only).
- **M6.** The 3 phantom out-of-scope skills may exist in another Hermes profile — check before declaring them absent.

---

## REVIEW
```
DONE: S6 consolidated reduction (iteration 1). 9 sections + explicit rejected-because.
      F1-F14 load-bearing findings; 17 dispositions; 14 gates; 13 field deltas; 14 decisions.
WORK: Read P2/P3 + raccoon/tinsel/seaglass/hy4 v2. Reduced four overlapping proposals to one
      buildable plan; kept every measured number, dropped every unmeasured recommendation.
VERIFIED: numbers carried from the four proposals' command-backed measurements (F1-F14).
UNCERTAIN: M1-M6 (pointer intent, historicaldata schema, second implementation, publish decision,
      session-continuity scope, phantom skills in another profile).
NEXT: hand to Bonsai (68k subagent) for iteration 2 — if it fits; S4 proved it may not.
```
