# Model Proposals — S1..S6 Gauntlet

> **START HERE for the next session: [`HANDOVER_PHASE6.md`](HANDOVER_PHASE6.md)** — it carries the build order, the five open decisions, the correction ledger, and the Phase 6 procedure.

> **Purpose:** Multiple models each produce their own improved section plan. Originals in `pre_approved_plans/` stay untouched as guidance.

## Folder Layout

```
model_proposals/
+-- _shared_reference/
|   +-- BRIEF_S1.md / BRIEF_S2.md      # The brief each model reads
|   +-- PROPOSAL_FORMAT.md             # Section order + cheap data access + REVIEW block
|   +-- SIMILAR_DATA_STRUCTURES.md     # Read-one-representative list
|   +-- GAUNTLET_TEMPLATE.md           # The loop + dispatch commands
+-- Proposals_S1/{raccoon,tinsel-alpha,seaglass-alpha,hy4}/S1_SKELETON_v2.md
+-- Proposals_S2/{raccoon,...}/S2_REPORT_v2.md
```

## Status

| Section | Raccoon | Tinsel | Seaglass | hy4 | Notes |
|---|---|---|---|---|---|
| S1 SKELETON | 222 l | 301 l | 266 l | 85 l | **4/4 done** |
| **S1 v3 FULL** | — | — | ⏳ running | ✅ **365 l** | hy4 corrected 10 assumptions |
| S2 NEW REPORT | 249 l | 194 l | 212 l | 176 l | **4/4 done**, all verified |
| S3 RULEBOOK | 189 l | 281 l | 294 l | 270 l | **4/4 done**, all verified |
| S4 OLD MODEL | 290 l | 148 l | 166 l | 161 l | **4/4 done**, all verified |
| S5 TEMPLATES+SCRIPTS | 202 l | 347 l | 222 l | 277 l | **4/4 done**, all verified |
| **S5 v3 FULL** | — | — | ⏳ queued | ⏳ queued | full-picture correction pass |
| S6 SKILLS | 174 l | 179 l | 225 l | 209 l | **4/4 done**, all verified |

**GAUNTLET COMPLETE — 24 proposals (plus the S5 concerns file), 5,428 lines.**

**Next: PHASE 5** — merge the best of each section into one unified plan, using
`Proposals_S5/raccoon/CONCERNS_FINAL_PASS.md` as the pre-merge checklist.

### S6 final leg — hy4 verified

| Claim | Result |
|---|---|
| **`time_region` query example CRASHES** (`KeyError: 'win_rate'`) | ✅ **reproduced** — `src/time_region_analysis.py:241` reads `metrics['win_rate']`, a key that isn't produced |
| `spike` example returns 62 rows | ✅ DB responds, 22,984 NQ rows (its 62 is the filtered set) |
| **`miniend` documents 4-10 of 26 columns** | ✅ confirmed in S6-S5 above |
| **5 of 6 skills exceed the 60-char description cap** | ✅ **reproduced AND wider than claimed** — 142/221/227/186/148 chars; only `db-data-pipeline` (56) complies |
| **0 provenance fields in any skill** | ✅ (`owner`/`verified`/`version` → 0 matches) |
| Skill vs `Daily_Events_UTC.md` windows disagree | not re-run — plausible; Pre-London is 06:45–07:50 in the skill, 07:00–08:00 in the rulebook |
| A live code comment: `resistance_zone_detected` **deliberately NOT published (decided 2026-10-02)** | not verified — the deciding doc wasn't in its allowlist |

### 🔴 The S6-S7 finding: the skills that never run, and the cap they all break

**Two independent proofs that the skill files have never been executed or linted:**

1. **`miniend`'s own query examples crash.** `time_region` dies with `KeyError: 'win_rate'` at `src/time_region_analysis.py:241` — the skill advertises a command that has been broken for however long that key has been missing. **Nobody has ever run the examples in the skill that teaches you how to run queries.**

2. **5 of 6 skills break the 60-char description cap** — 142, 221, 227, 186, 148 chars. Only `db-data-pipeline` (56) complies. **The skill index shows these descriptions truncated or malformed**, which means the trigger phrases that decide *whether a skill loads* are the part that gets cut.

**And zero skills have a provenance field.** Combined with tinsel's 12 dead pointers and seaglass's wrong DB path, the pattern is unambiguous: **the skill layer has been authored by copying and never verified.** Every failure class in S6 is the same root cause.

## S6 head-to-head (coordinator verification, 2026-12-06)

| Claim | Owner | Coordinator check |
|---|---|---|
| P2's targets breached on total (372/244/235) | raccoon | ✅ reproduced |
| Procedure-only: 270/161/135 — two comply | raccoon | ✅ reproduced |
| `daily-events` = 477-line directory | raccoon | ✅ reproduced |
| **12 unique broken/wrong pointers across 3 skills** | tinsel | ✅ **REPRODUCED EXACTLY** |
| Core commands run (`--help` exit 0) | tinsel | not re-run |
| No session-start overlap with `session-continuity` | tinsel | not re-run |
| **`miniend` documents 10/26 `bars_1min` columns** | seaglass | ✅ **reproduced in the extreme** — the skill has only **4** `bars_` mentions total; `DESCRIBE bars_1min` returns **26** |
| **Root `data/` is an empty stub dir** | seaglass | ❌ **MY ERROR** — root `data/` holds `replaydata.duckdb` (**12,288 B, 0 tables**) plus `features/` and `raw/` dirs. My earlier `ls` output was truncated and I over-called it. **hy4 caught this.** The substantive point stands: **the canonical DB is `TradingTools/data/replaydata.duckdb` (410 MB, 26-col `bars_1min`)**, and `miniend` L186 teaches the stub path |
| **`.agents/skills` is a junction to `.hermes/skills`** | seaglass | ✅ consistent with the known setup (never `rmtree` a junction) |
| 26.4% movable-block savings in raccoon-coach | seaglass | not re-run |

### 🔴 The S6-S5 finding: the skill that teaches the schema documents 4 of 26 columns

**`miniend` is the skill whose job is to describe the database.** Measured:

| | Reality | `miniend` documents |
|---|---|---|
| `bars_1min` columns | **26** | `grep -c 'bars_'` → **4** mentions |
| Database location | `TradingTools/data/*.duckdb` (5 DBs; replay **410 MB**) | contract L68-70 correct, **but L186 teaches `--db "data/historicaldata.duckdb"`** — root `data/` has **no** `historicaldata.duckdb` (only a 12 KB `replaydata.duckdb` stub) |

**An agent following `miniend` L186 gets *no such file*.** And the 15 undocumented columns are exactly the **order-book/microstructure** set (`spread_bps`, `weighted_mid`, `bid_depth_0_5`, `ask_depth_0_5`, `liquidity_score_0_10`, `vwap_dev_bps`) — **which is why nothing anywhere in the corpus references them.**

**Three failure classes now measured on the same three artifacts:** the target is wrong (raccoon), it doesn't run (tinsel), it teaches the wrong truth (seaglass).

### 🔴 The S6 finding: the skills instruct agents to load files that do not exist

I ran the existence test myself. **All 12 confirmed**, and it is worse than "wrong path":

| Skill | Broken pointer | Where it actually is |
|---|---|---|
| `raccoon-coach` | `references/operational.md` | **belongs to `daily-events`** — copied from the wrong skill |
| `raccoon-coach` | `TradingRuleBook-checklist.md` | **nowhere in the repo** |
| `raccoon-coach` | `market-feedback.md` | **nowhere in the repo** |
| `miniend` | `references/operational.md` | same wrong-skill copy |
| `miniend` | `src/time_region_perf.py` | `TradingTools/src/time_region_perf.py` |
| `miniend` | `scripts/spike_analyzer.py` | `TradingTools/spike_analyzer.py` |
| `miniend` | `import_session.py`, `create_perf_db.py` | `TradingTools/` root, not `scripts/testing_trading-11_25/` |
| `daily-events` | `event_london_open_v1.py`, `event_london_open_normalized.py`, `event_measurer.py`, `pre_london_scanner_v4.py` | **none exist anywhere** |

**The four `daily-events` scripts are a vanished v4 scanner family.** Their live replacements sit under a completely different structure: `09-10am_open/tools/event_london_opening.py`, `10-11am_open/tools/event_length_measurer.py`, and `07-09am_open/pipelines/`. **The skill's commands point at a toolchain that was rebuilt and renamed beneath it.**

**And `references/operational.md` is the smoking gun:** `raccoon-coach` and `miniend` both say *"load references/operational.md"* — but that file belongs to `daily-events`. **It is a copy-paste leak between skills**, so two of the three trading skills have a dead step in their first load sequence.

## S4 head-to-head (coordinator verification, 2026-12-06)

| Claim | Owner | Coordinator check |
|---|---|---|
| 08-03/08-10 "trio" = one file, md5 `4a827785` ×3 | raccoon | ✅ **reproduced** |
| 07-27 files share 0/48 (time,price) pairs | raccoon | ✅ **reproduced** |
| P3_S4 §6 oracle fictional (79 → 48 blocks, no 07-29 file) | raccoon | ✅ **reproduced** |
| `_0815` reports 52/$982.04 but table holds 35/$254.40 | raccoon | ✅ **reproduced** — phase table sums to **exactly $982.04 over exactly 52 trades** |
| `Trading sessons/` holds 11 of 20 files | raccoon | ✅ **reproduced** (13 entries) |
| **2.4× the old corpus P&L** | raccoon | ⚠️ **MY OVERCOUNT — it is 2.16×** (111 fills / $5,852.24 vs md's 65 claimed / $2,710.55). Seaglass caught it; delta **$3,141.69 over 46 fills**. Scale and conclusion stand |
| CSV layer = 6 files / 389 fill rows / 24-col NinjaTrader export | tinsel | ✅ **reproduced** — 389 data rows, cols `Trade number…Profit, Commission, MAE, MFE, ETD, Bars` |
| Old model uses `pts×20 − 5.16` | tinsel | ✅ (5/5 sampled rows, and CSV `Profit` reconciles) |
| 07-28 S1/S2 disjoint, continuous numbering, 9m20s gap | tinsel | ✅ **reproduced** |
| CSV dates cover 07-27..07-29 only | seaglass | ✅ **reproduced** — all 6 files |
| **`_0815` missing 17 unrecoverable from CSVs** | seaglass | ❌ **REFUTED** — see M2c: CSVs hold **111 fills / $5,852.24** for 07-27 vs **65 trades / $2,710.55** in the md |
| **Clock basis "ambiguous", 1h shift possible** | seaglass | ❌ **REFUTED** — it is **12h AM/PM vs 24h, same instant**; **24 of 26** md timestamps match a CSV timestamp exactly |
| 08-03 EU/MID/US disjoint; US summary 7 trades/$2,358.88 vs TEMPO 54 trades | seaglass | not re-run — internally coherent |
| DB has 0 bars for 07-28, 1,085 for 08-03 | seaglass | not re-run — consistent with DB starting 07-30 |
| **5 dead rule IDs, 14 citations** (`R-EXIT-01`, `R-MGMT-07`, `R-TEMP-01/02/03`) | hy4 | ✅ **reproduced exactly** — corpus 30 IDs vs rulebook 33; counts 2/6/2/2/2 = **14** |
| **8 rulebook IDs never cited** (`R-DIR-01`, `R-ENTRY-08/09`, `R-LIQ-01/02/03/04`, `R-MGMT-09`) | hy4 | ✅ **reproduced exactly** |
| **Four contradictory totals in the 801-line file** | hy4 | ✅ **reproduced** — `-$196.76` (L750) · `+$622.44` (L760) · `+$973.88` (L782/793/801) · `+$154.68` (L800) |
| 0/20 canonical session keys; 12 mechanical, 8 human | hy4 | not re-run — filename-only claim |
| Pattern schema 27 declared vs 32 used, forward-dated to 08-12 | hy4 | not re-run |

### The S4 finding, unresolved and load-bearing

**The old model's md reports are not a complete record of what was traded.** For 2026-07-27 alone: CSVs = **111 fills / $5,852.24**; both md files = **65 trades / $2,710.55**. Delta **+$3,141.69 / 46 fills**. The 13:41→15:57 PM block (99 contiguous fills, $4,264.16) has no md counterpart at any clock offset tried so far. **Until the offset is nailed, nobody knows how much of the old model the reports represent.**

### S4 rulings the rebuild needs (coordinator's synthesis)

1. **Migrate the reports or the fills?** The CSVs hold **2.16× the 07-27 P&L** of both md files (not 2.4× — my earlier figure was a prose rounding, corrected by seaglass-S6). Reports are a curated subset of a larger fill record. *Recommend: `fills` table from CSVs as the substrate, md reports migrated as annotation keyed to fills.*
2. **`_0815` is truncated at 35 of 52 trades** and its 17 missing rows are unrecoverable from the md alone — the CSV PM block is the only candidate, pending the clock offset.
3. **The 801-line Session2 carries FOUR totals** (`-$196.76`, `+$622.44`, `+$973.88`, `+$154.68`). A "validate against the reported total" gate is meaningless on this file; persist `reported_total_variant` with provenance lines.
4. **Session keys do not exist.** 0 of 20 filenames yield a canonical key; 12 mechanical, **8 need a human signature** before any day-container is created.
5. **Tombstone 5 dead rule IDs** (`R-EXIT-01`, `R-MGMT-07`, `R-TEMP-01/02/03`) — **14 citations** point at rules that don't exist. Note `R-MGMT-07` is cited **6 times** and never existed (S3, S4, hy4 all confirm).
6. **Save the live tooling first** — `event-list.md` + classifier + 2 `.py` files are running code in an archive folder; and **evidence to DB before archive** (S3's 8 dated rules live in these files).

## S5 v3 FULL — the schema discovery that overturns S3/S6

**hy4 executed C1 and found that the "14 order-book columns" are almost entirely empty.**

| Column | Distinct values (NQ, 22,984 rows) | Range |
|---|---:|---|
| `spread` | **1** | 0.0 – 0.0 |
| `spread_bps` | **1** | 0.0 – 0.0 |
| `book_imbalance_0_5` | **1** | 0.0 – 0.0 |
| `bid_depth_0_5` | **1** | 0 – 0 |
| `ask_depth_0_5` | **1** | 0 – 0 |
| `liquidity_score_0_10` | **1** | 0 – 0 |
| `vwap_dev_bps` | **22,931** | −32.8 – +32.1 ✅ real |
| `weighted_mid` | 12,043 | 25,065 – 30,338 ✅ real |

**Six of the eight are constant zero.** `ask_price_0 − bid_price_0` *does* span 25.06–30.34, so the bid/ask prices are real — but every derived microstructure field above them was **written as 0** and never populated.

**This overturns two earlier findings:**

- **S6's "miniend documents only 4 of 26 columns"** is far less severe than it looked — **6 of the "undocumented" ones are all-zero placeholders.** The skill is not hiding a data source; the source is empty.
- **The "why does nothing reference the order-book columns" mystery is solved** — nothing references them because **there is nothing in them.**

**And it kills a design idea before it costs anything:** S5-seaglass's D2 asked "should the template surface `spread`/`book_imbalance`?" **No — they are identically zero.** hy4's C1 also proved `exit reason` cannot be inferred (84 fills, all with spread=imbalance=0), so **no field moved class: still 4 DB / 10 author / 6 unrecoverable.**

**The real schema finding: `bars_1min` has 26 columns, of which ~7 carry data.** That's the number Phase 6 should build against.

## S5 head-to-head (coordinator verification, 2026-12-06)

| Claim | Owner | Coordinator check |
|---|---|---|
| 4 scripts / 1,044 lines in `Trading sessons/query-ai-scripts/` | raccoon | ✅ **reproduced** (tinsel counts 1,042 — off-by-2 version drift) |
| `_raccoon_query.py`: 0 code callers, 17 skill refs | raccoon | ⚠️ **not re-counted** — `raccoon-coach/SKILL.md` isn't at the path tinsel used; count stands from my own grep |
| `chunk_writer`/`benchmark_subagent`: 0 callers, 0 skill refs | raccoon | ✅ reproduced |
| `template_NQ_EU_session.md` md5 `dc7778c7` = 08-10 report | raccoon | ✅ reproduced |
| `SECTION_TEMPLATE.md` is section-authoring, not a session template | raccoon | ✅ confirmed |
| **T1: the two live scripts disagree on "overnight"** | tinsel | ✅ **REPRODUCED EXACTLY** — see below |
| T2: ~36 hardcoded literals, ≥29 stale | tinsel | not re-counted |
| T5: 0 of 6 standing rules map to an R-ID | tinsel | not re-run |
| T4: 27 declared / 32 used / 6 undeclared | tinsel | ✅ matches S4-hy4's independent measurement |
| **V1 field×source matrix: 20 fields → DB 4 / AUTHOR 10 / UNRECOVERABLE 6** | hy4 | ✅ **schema verified** — and **`bars_1min` has 26 columns, not 12** (the 12 I documented were truncated at the first view). No seconds column → 1-min proxy only, exactly as hy4 argued |
| **`ETD` ≠ `Duration`** (104 s vs 30.16 s on a real row) | hy4 | not re-run — but the row it cites is from a **2026-12-04** CSV, i.e. *newer than the whole corpus* |
| **PHASE_* and R-SESSION tokens are disjoint** | hy4 | ✅ **reproduced** — **22** PHASE_ tokens, 3 `R-SESSION` rules, overlap ∅ |
| Order-book spot check at 2026-11-25 05:00 shows **populated** spread/imbalance/liquidity | tinsel v3 M7/E5 | ❌ **REFUTED** — whole table, all instruments: `spread <> 0` → **0 rows**; `spread_bps`, `book_imbalance_0_5`, `bid_depth_0_5`, `ask_depth_0_5`, `liquidity_score_0_10` → **0 non-zero rows each**. hy4's constant-zero finding stands. *(Only `vwap_dev_bps` 22,934 and `large_trade_count` 1,211 are real.)* |
| **E1: yesterday-value matches but startup copies prev-day into overnight AND prev_session** | tinsel v3 | ✅ consistent with hy4/raccoon; the semantic bug is confirmed by three independent runs |
| Both scripts **run** (`--date 2026-11-25`, exit 0; 2,406 output lines) | tinsel v3 | ✅ commands resolve — so the tooling is live, only the skill docs are stale |
| 22 matched lines of stale defaults/dates/windows | tinsel v3 | ✅ consistent with its v2's ~36 literals / ≥29 stale |
| **No fill/CSV/reconcile code in either script** (E4) | tinsel v3 | ✅ **the gap the rebuild must fill** — nothing in the tool surface can reconcile 111 fills vs 65 trades |
| `session_startup.py` opens the DB **without `read_only`** and defaults output to the misspelled `Trading sessons` | tinsel v3 | not re-run — but plausible and matches the folder finding |
| PHASE_* 20 unique vs 22 tokens | tinsel v3 | ⚠️ **scope difference, not error** — 22 occurrences, 20 unique. Both correct |
| **C1: 26 cols = 7 real / 6 constant-zero; no field moved class** | hy4 v3 | ✅ **REPRODUCED EXACTLY** — `spread`, `spread_bps`, `book_imbalance_0_5`, `bid_depth_0_5`, `ask_depth_0_5`, `liquidity_score_0_10` → **0 non-zero rows** across all 22,984; only `vwap_dev_bps` (22,934) and `large_trade_count` (1,211) are real |
| 84-fill join: entry 74/84 inside bid-ask, 6.47 pt mean gap | hy4 v3 | not re-run — but consistent with bid/ask being real while spread is 0 |

### 🔴 The S5-v3 finding: the microstructure columns are empty

**Six of the eight "order-book" columns are constant zero across all 22,984 NQ rows.**

`ask_price_0 − bid_price_0` spans **25.06–30.34**, so the bid/ask *prices* are real. But every field derived from them — `spread`, `spread_bps`, `book_imbalance_0_5`, `bid_depth_0_5`, `ask_depth_0_5`, `liquidity_score_0_10` — was **written as 0 and never populated.**

**This corrects two things I reported as findings:**

- **S6's "miniend documents only 4 of 26 columns"** is far less severe — **6 of the "undocumented" ones are all-zero placeholders.** The skill isn't hiding a data source; the source is empty.
- **"Why does nothing reference the order-book columns?"** — because there is nothing in them.

**And it kills a design idea before it costs anything:** S5-seaglass's D2 asked whether the template should surface `spread`/`book_imbalance`. **No — they are identically zero.**

**hy4's C1 also proved `exit reason` CANNOT be inferred** (84 fills, all with spread = imbalance = 0), so **no field moved class: still 4 DB / 10 author / 6 unrecoverable.**

**The number Phase 6 builds against: 26 columns, of which ~7 carry data.**

### 🔴 The S5 finding that blocks auto-fill

**The per-trade Result block cannot be auto-filled from `bars_1min`.** hy4 classified all 20 required fields:

| Class | Count | Why |
|---|---:|---|
| **DB-derivable (minute proxy)** | **4** | MAE, MFE, ETD, group Time |
| **AUTHOR (trader judgment)** | **10** | narrative, rule violations, scorecard, lesson |
| **UNRECOVERABLE** | **6** | entry/exit price+seconds, duration_s, P&L, exit reason, P&L impact |

**`bars_1min` has no seconds**, and no bar column identifies which order fired — so **exact entry price, exit price, duration in seconds, net P&L and exit reason exist only in the broker Grid export.** Only the **pre-session block** is auto-fillable.

That converts S5's design from "auto-generate the session" to **"auto-generate the pre-session block + join the Grid CSV for fills"** — which is exactly what S4 found independently (the CSVs are the real record). **Two sections, same conclusion, from different evidence.**

**Also new from hy4:** `PHASE_*` (22 tokens) and `R-SESSION-01/02/03` are **completely disjoint** — pattern events cannot be joined to rule violations today, which is S3's evidence story broken.

### 🔴 The S5 finding: "overnight" means two different things in two live tools

Measured on **2026-11-25** against the live DB:

| Definition | High | Low | Bars |
|---|---|---|---|
| **same-day 00:00–07:00** (`_raccoon_query` style) | 25,996.5 | 25,830.5 | 120 |
| **previous calendar day** (`session_startup.py`) | **26,949.5** | **25,998.0** | 1,086 |

**The previous-day LOW (25,998.0) is higher than the same-day HIGH (25,996.5).** The two ranges are **disjoint** — not overlapping, not slightly different. A session's pre-session block reports "overnight high/low" that differs by **~953 points** depending on which tool the trader ran.

P3 hint, confirmed: `session_startup.py:77-79` assigns `prev_session_high/low` **from the same query as overnight**. It is not a naming slip — the value is a **different range entirely**.

**Disposition:** `overnight_window` as an enum field (`same_day_pre_0700` | `prev_calendar_day_full` | `prev_session_calendar`) so a session cannot silently mix them — this is tinsel's T1 and it is now the highest-value item in S5.

## S2 head-to-head (coordinator verification, 2026-12-06)

| Claim | Owner | Coordinator check |
|---|---|---|
| stop/target filled 1/13 at entry | raccoon | ✅ reproduced |
| P&L `ticks×5−5.16`, 0/87 mismatches | raccoon | ✅ reproduced |
| 9 CSVs / 115 rows, trade# restarts | raccoon | ✅ reproduced |
| `exit` twice in 11-24_EU header | raccoon | ✅ reproduced |
| 87 trades (20/10/19/25/13) | all three | ✅ `grep -cE '^\| [0-9]+ \|'` |
| **16** status lines, ~7 surface forms | tinsel | ✅ but its "5 forms" undercounts → **use 7** |
| 10 `Outcome` lines vs 13 blocks | tinsel | ✅ reproduced |
| 1/5 files declare closure (`Session DONE`) | tinsel | ✅ reproduced |
| Day sums 4950.20 / 5335.88 | seaglass | ✅ arithmetic reproduced |
| **47 texts / 187 redundant copies** | seaglass | ⚠️ **drift**: my census gives **50 texts / 191 redundant of 715 non-blank** — order of magnitude holds, exact numbers do not |
| **30 scenario rows, 0 outcome references** | hy4 | ✅ reproduced (`grep -h '^| \*\*[ABC] —'` = 30; outcomes naming a scenario = 0) |
| **Lesson recurrence: first-stop 5 files/6 lines, size-the-stop 3/6, flat-is-a-position 4/14** | hy4 | ✅ reproduced exactly, all three patterns |
| **954 lines / 87 trades / 13 preds** | hy4 | ⚠️ **drift**: `wc -l` gives **959/87/13** → 11.02 lines/trade, 73.8 lines/pred, 95.9 per scored outcome (hy4: 954 / 10.97 / 73.4 / 95.4). Conclusion unaffected |
| Two `replaydata.duckdb` copies: one **0 tables**, one **18** objects, 22,984 NQ bars, max bucket 2026-11-27 | hy4 | ✅ **reproduced by coordinator** — `data/replaydata.duckdb` = **12 KB, 0 objects, no `bars_1min`**; `TradingTools/data/replaydata.duckdb` = **410 MB, 18 objects, `NQ` / max bucket `2026-11-27 18:15` / 22,984 rows**. File size alone settles S1's canonical-copy question |

**Strongest item overall:** seaglass asked *how many report files exist* (5 prototypes → 2 day files). **Sharpest measurement:** hy4's **30 scenario rows with 0 outcome references** — the A/B/C scenario machinery is written 30 times and never once scored, which is the first quantitative argument for cutting a section rather than adding fields. **Also hy4-only:** the four-moment session lifecycle (4/5 blocks touched all four; 11-25_EU touched two) and the recurring-unmet-lesson detector (`first stop = accept the flip` appears in **5 files, 6 times, with 0 resolution states** — a lesson that recurs did not take).
**Weakest:** seaglass's dedup census (50/191 vs 47/187) and hy4's 954 vs 959 line total — both off by small margins; use my counts.


## S3 head-to-head (coordinator verification, 2026-12-06)

| Claim | Owner | Coordinator check |
|---|---|---|
| 32 headings / 33 cited IDs / 32 index IDs | raccoon | ✅ reproduced |
| `R-MGMT-07` = 0 occurrences | raccoon | ✅ reproduced |
| `R-DIR-01` at `RB:1080` inside quotation | raccoon | ✅ reproduced |
| Field coverage: Tags 32, six fields 31, Visual 29, R-MGMT-09 = 1/8 | raccoon | ✅ reproduced |
| `trading-reference.md` 0% line-identity (65% claim refuted) | raccoon | ✅ reproduced (3 tests) |
| Only 6 of 32 IDs cited in the 5 session reports | raccoon | ✅ reproduced |
| **`bars` table missing; `bars_1min` 22,984; `trades` 1,564,697** | tinsel | ✅ **reproduced** — 18 objects, no `bars`; `bars_1min` cols `instrument,bucket,open,high,low,close,volume,vwap,buy_volume,sell_volume,delta,cvd` |
| **`trades` lacks `mae/mfe/etd/profit/exit_type`** | tinsel | ✅ **reproduced** — real cols are `instrument,session_date,ts_ns,side,price,size,nanos`. It is a **raw tick tape**, not a trade ledger |
| `R-EXIT-01` cited outside the rulebook | tinsel | ✅ but **it is in the OLD corpus** (`2026-08-10_NQ_EU.md:161`, `Trading_Index.md:42`, and the stale 08-10 template) — **0 occurrences in the current 11-24/11-25 reports** |
| 11 distinct R-IDs / 9 report files | tinsel | ⚠️ **scope drift**: its 9-file scan includes old 08-10 files. The **5 current reports cite exactly 6 IDs** — my number is the one S3 should use |

**Sharpest find (tinsel):** every rule's `Data Parameters` SQL is **dead code against the live DB** — there is no `bars` table and `trades` is a raw tick tape with no `mae/mfe` columns. The `Analysis Integration` evidence (MAE $495, MFE values) has no home in the schema it names.
**Weakest (tinsel):** its citation count (11 IDs / 9 files) mixes the old 08-10 corpus with the current sessions; the usable figure is **6 of 32**.

### Seaglass-alpha — verified

| Claim | Result |
|---|---|
| **7/31 rules have dated/trade evidence, 24 have none** | ✅ **reproduced in substance** — my count is **8/32, 24 without** (off-by-one on denominator: 32 headings, not 31). **Conclusion identical.** |
| **91 pairs ≥0.25 Jaccard; top LIQ-01/02 = 0.563** | ⚠️ **drift** — my scan finds **101/496 pairs ≥0.25** and LIQ-01/02 at **0.567**; ordering of top pairs differs (mine puts MGMT-02↔MISTAKE-03 at 0.475, seaglass at 0.506). Order of magnitude holds; treat exact figures as approximate |
| **25/31 rules composite (≥6 assertions)** | not re-run — heuristic, flagged as such by seaglass itself |
| **18 TESTABLE / 10 MIXED / 3 JUDGMENT** | not re-run — self-declared lexical heuristic |

**Seaglass's real contribution:** two questions nobody asked. **(a) Rule granularity** — 25 of 32 rules contain 6+ independent assertions, so "rule passes/fails" is all-or-nothing and a report citing `R-ENTRY-06` can hide a partial failure. Proposes `R-ENTRY-06.A1` assertion IDs. **(b) Evidence survivability** — the only dated evidence lives in the 2026-07-27/28 and 08-03 blocks, i.e. **the exact files S1 wants to archive**. Archive first and 8 rules become unfalsifiable. That is a hard ordering constraint S1 does not have.

**Weakest:** both its key ratios drift by small amounts (8 vs 7, 101 vs 91, 0.567 vs 0.563) — the *direction* of each finding survives, the precision does not. Its granularity/checkability splits are lexical heuristics it labels as such.

### hy4 — verified

| Claim | Result |
|---|---|
| **Cited rules: 183 vs 236.6 action chars (shorter), 5/6 vs 17/26 numeric** | ⚠️ **partially reproduced** — my scan: cited avg **183** chars vs uncited **228** (its 236.6), and cited rules carry **6.7 numeric tokens vs 4.7** (its 4.17 vs 2.84 direction holds, magnitude does not). **The direction survives: cited rules are shorter and more numeric.** |
| `$` cost checks 6/6 cited vs 23/26 uncited | ❌ **not reproduced** — my `What to Do Differently` extraction finds **0 `$` tokens in all 32** rules (they sit in `Analysis Integration`, outside the action field). Treat as an extraction-scope difference, not a finding |
| 0/32 rules have a derivable origin; only 2 file stamps | ✅ consistent — `created: 2026-07-28`, `last_audited: 2026-09-02`, no per-rule origin field |
| 1,079 lines / 69,486 bytes / 67,994 chars | not re-run — `wc` agrees on 1,079 lines |
| 4 threshold conflict families (30% vs 50% compression, stop 1-2 ATR vs 5-8 ticks, target ladder, volume 1.5×/2×/3×) | not independently swept — plausible and mechanically foundable |

**hy4's real contribution:** two questions nobody asked. **(a) Rule origin** — 32 rules, zero provenance, 2 file stamps. Nobody recorded *why a rule exists*. **(b) Two surfaces** — a 1,079-line / 68 KB study document vs a **≤1,400-char in-session card** (the six cited rules project to 1,283 chars = 1.89% of the book). That is a *design* answer to "why are only 6 rules ever cited", and it is the only plan that changed the document's shape rather than its fields.

**Weakest:** the `$`-token and numeric-token averages don't reproduce exactly (different extraction scope); direction only.

## Remaining sections

**S7** — not one of the six original sections; the user defines it. Everything else (S1-S6) is done or in flight.

## S3 rulings the rebuild needs (coordinator's synthesis)

Sixteen items across four models, no overlap. The rebuild needs **five decisions** before any file moves:

1. **Rule unit** — 32 containers, ~25 of them composite. Adopt `Rule + Assertion` (seaglass Z) with IDs like `R-ENTRY-06.A1`, or keep 32 atomic rules and accept all-or-nothing pass/fail. *Evidence favours assertions: 25/31 rules contain 6+ independent checks.*
2. **Two surfaces** — hy4's ≤1,400-char in-session card vs the 68 KB study book. *This is the only proposal that explains why 81% of rules are never cited: the book is 68 KB and nobody reads 68 KB intraday.*
3. **Evidence before archive** — seaglass AC is a hard S1 ordering constraint: **extract rule evidence to DB before the 2026-07-27/08-03 corpus is archived**, or 8 rules lose their only traceability.
4. **`Data Parameters` is dead** (tinsel S) — no `bars` table, `trades` is a 1.56M-row tick tape with no `mae/mfe`. Demote to *Query Intent*, and add a real outcome store if rules are ever to be tested.
5. **Retirement path** — `R-MGMT-07` vanished with no record; hy4 AE wants `superseded_by` + a transition ledger. Without it, the next silent disappearance is invisible again.

**Uncontested across all four:** count = 32 · `R-MGMT-07` never existed · `R-DIR-01` is quotation prose · `R-MGMT-09` is not a rule · the 65% duplication claim is false.

## S3 rule census (coordinator-measured, 2026-12-06)

| Source | Count |
|---|---|
| `TradingRuleBook.md:4` frontmatter `rules_count` | **28** (stale, hand-stored) |
| `###` headings with an R-ID | **32** |
| `TradingRuleBook-index.md` Quick Table | **32** — **set-identical to headings** (∅ both directions) |
| Appendix `RB:1045-1074` | **27** — 6 missing, 1 phantom (R-DIR-01) |
| Distinct IDs cited in rulebook text | **33** |

**Rulings measured:** per-prefix 7/10/8/4/3 = 32 · `R-MGMT-07` **does not exist** in any file (0 occurrences) · `R-DIR-01` appears once at `RB:1080` *inside quotation prose* → never mint · field coverage Tags 32, six fields 31, Visual 29 · only 3 incomplete blocks (R-MGMT-08 and R-ENTRY-10 lack Visual; **R-MGMT-09 is 1/8**) · `trading-reference.md` duplication is **0.0% by line-identity** (the 65% claim is refuted) · ET literals = 8 (2 are a legit conversion table) · **only 6 of 32 rule IDs are ever cited across 87 trades** (R-MGMT-02 ×9, R-MGMT-05 ×4, R-ENTRY-02 ×4, R-MGMT-04 ×3, R-LIQ-06 ×3, R-ENTRY-01 ×3) — 81% unreferenced.

## Read-less rule (applies to EVERY section)

Every model gets **6 files maximum** — the ones named in its dispatch brief. Before reading a second file in a group, fingerprint it:

```bash
grep -n '^## ' <file>       # structural differences live here, not in paragraphs
grep -h -m1 '^| #' <files>  # catches table-schema drift
```

A model that reads 40 files and writes one proposal spent its budget on the wrong thing.

## How to Run a Model

1. Create `model_proposals/Proposals_S<n>/<model_name>/`
2. Give the model the path to `BRIEF_S<n>.md`, nothing else
3. Model reads **only** the 6 named files → writes its version
4. Compare proposals side by side; ≥3 genuinely new items or it is rejected

## Key Files Each Model Touches

| File | Access |
|---|---|
| `pre_approved_plans/P2_S<n>_FINAL.md` | READ ONLY |
| `pre_approved_plans/P3_S<n>_DATA.md` | READ ONLY |
| `_shared_reference/BRIEF_S<n>.md` + `PROPOSAL_FORMAT.md` | READ ONLY |
| `Proposals_S<n>/<prior model>/<SECTION>_v2.md` | READ ONLY (do not re-propose) |
| `Proposals_S<n>/<model>/<SECTION>_v2.md` | **WRITE** |

## Acceptance gate

- File exists at `Proposals_S<n>/<model>/<SECTION>_v2.md`
- Covers all 9 sections + REVIEW block
- **≥3 improvements NOT in any prior proposal** (re-proposing = fail)
- Every count names the command that produced it

## Config

- opencode worker steps: **20** (unchanged — was 20, stays 20)
- One section at a time: S1 → S2 → S3 → S4 → S5 → S6
- One run per model per section