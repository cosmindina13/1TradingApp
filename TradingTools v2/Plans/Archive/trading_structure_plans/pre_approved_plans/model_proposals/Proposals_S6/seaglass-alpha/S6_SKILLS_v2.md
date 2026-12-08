# Seaglass Alpha S6 Proposal — SKILLS v2

> Author: seaglass-alpha (opencode worker) · Date: 2026-12-07 · Section: S6 SKILLS
> Basis: P2_S6_FINAL.md, P3_S6_DATA.md, Proposals_S6/raccoon/S6_SKILLS_v2.md (ban list A), Proposals_S6/tinsel-alpha/S6_SKILLS_v2.md (ban list B), .hermes/skills/miniend/SKILL.md (full read, 244 lines), miniend block grep, disk/DB verification commands.
> Rule: **plans only** — no file moved, no skill edited.

---

## 0. One-line finding (priority X2+X3)

**`miniend` teaches mostly-correct canonical DB paths in its Contract table, but it contains a wrong relative example (`data/historicaldata.duckdb` at L186) that resolves to the 12 KB root stub (`E:/1TradingApp/data/replaydata.duckdb` exists as 12288-byte stub; real replay DB is `TradingTools/data/replaydata.duckdb`, 410529792 bytes), and its schema reference documents only 10 of 26 real `bars_1min` columns — hiding 16 microstructure/order-book columns (`spread`, `spread_bps`, `weighted_mid`, `bid_depth_0_5`, `ask_depth_0_5`, `liquidity_score_0_10`, `vwap_dev_bps`, plus volume/cvd/trade-size fields). An agent loading this skill can query the wrong file and will not know the microstructure columns exist.**

---

## 1. The skill census (measured; procedure vs preamble)

Baseline census facts from raccoon (ban A.1/A.2/A.3/A.4/A.7/A.8) and tinsel are **accepted, not re-proposed**. This section adds the missing `miniend` block ledger (X1) and a load-cost proxy (X4).

### 1.1 Census (from verified measurements)

| Skill | SKILL.md lines | SKILL.md chars | Dir total chars | Preamble / Procedure (raccoon, ban A.2) | Notes |
|---|---:|---:|---:|---:|---|
| raccoon-coach | 372 | 17696 | 17696 | 101 / 270 | only genuine procedure breach (ban A.1/A.2) |
| miniend | 244 | 13012 | 13012 | 82 / 161 | procedure-compliant (ban A.2); but has 5 broken/wrong pointers (ban B.1) and wrong-path/schema gaps (X2/X3) |
| daily-events | 235 | 11378 | 22480 | 99 / 135 | directory 477 lines / 22480 chars (ban A.4/A.7 context; dir chars measured here) |

Commands: `wc -l .hermes/skills/*/SKILL.md`; `wc -c .hermes/skills/*/SKILL.md | sort -rn`; `wc -c .hermes/skills/daily-events/SKILL.md .hermes/skills/daily-events/references/operational.md .hermes/skills/daily-events/references/quick-checklist.md`.

### 1.2 X1 — miniend block-level ledger (every H2/H3 labeled PROCESS / REFERENCE / CONTENT / POINTER)

Source: `grep -n '^## \|^### ' .hermes/skills/miniend/SKILL.md`.

| Line | Block (H2/H3) | Label | Why (procedure vs truth vs sample vs pointer) |
|---:|---|---|---|
| 50 | `## Navigation` | POINTER | Routes to entry points, project-structure/nav tool, and `references/operational.md` (dead pointer per ban B.1/B.2). |
| 62 | `## Contract` | REFERENCE | Policy container; child blocks hold authority/entry rules. |
| 64 | `### Data authority` | REFERENCE | "What is true": which store is authoritative for which need. |
| 74 | `### Entry points` | POINTER | File/path list to query runner/catalog/scripts/helpers/validator. |
| 83 | `## Detailed Reference` | POINTER | Explicitly points to `references/operational.md` (missing). |
| 91 | `## 🗺️ miniend — Data Analysis Command Center` | REFERENCE+CONTENT (mixed) | Scope rule/gotcha is policy (REFERENCE); "command center" framing is voice (CONTENT). Should be split: keep scope/gotcha as REFERENCE, drop/relocate slogan. |
| 100 | `## ⚡ Available Queries` | REFERENCE | Lookup catalog (what queries exist). |
| 116 | `## 🗄️ Database Schema Reference` | REFERENCE | Stable-ish schema/truth claims (but currently stale/incomplete: X3). |
| 118 | `### historicaldata.duckdb → bars_* tables` | REFERENCE | Schema table (incomplete vs real 26 cols). |
| 133 | `### replaydata.duckdb → bars_* tables (same schema + extensions)` | REFERENCE | Claims "same 26-column schema..." (partly true) but hides extension columns by name. |
| 137 | `### perf.db — SQLite (6 tables)` | REFERENCE | Schema summary (duplicates/pointer to perf.db.schema.md). |
| 150 | `## 📋 Query Examples` | PROCESS | Command invocations ("how to run"). Contains a wrong-path example (L186). |
| 152 | `### 1. session_metrics` | PROCESS | Run command + source. |
| 159 | `### 2. trade_time_distribution` | PROCESS | Run command + source. |
| 166 | `### 3. time_region_analysis` | PROCESS | Run command + params. |
| 174 | `### 4. perf_time_region` | PROCESS | Run command. |
| 181 | `### 5. spike_analysis` | PROCESS | Run command; **wrong relative DB path** (`data/historicaldata.duckdb`). |
| 189 | `### 6. available_instruments` | PROCESS | Run command. |
| 195 | `## 🧠 Memory Map (No Re-Loading Needed)` | REFERENCE+POINTER | Maps files->functions->DBs; lookup table, not a procedure. |
| 205 | `## 🔍 Ad-Hoc Exploration Routing (absorbed from data-investigator)` | POINTER+REFERENCE | Routing table (where to go) + ad-hoc snippets (mini process). |
| 217 | `## 🧰 Tools in `query-ai-scripts/` (your AI toolkit)` | REFERENCE+POINTER | Tool descriptions/when-to-use; ownership note points to raccoon-coach skill. |
| 228 | `## 🛠️ Troubleshooting` | REFERENCE | Symptom/solution lookup. |
| 237 | `## 🦝 Raccoon Logic` | CONTENT | Slogans/voice ("raccoon finds fastest path... shiny trash pile"). Last bullet is a POINTER to `vision-live`. |

**Count (H2/H3 blocks = 22):** PROCESS = 7 (all Query Examples incl. 6 children) · REFERENCE = 9 (Contract/Data authority, Queries, Schema + 3 children, Memory Map partly, Troubleshooting, Command Center partly) · CONTENT = 1 clear + 1 mixed (Raccoon Logic; Command Center has voice) · POINTER = 5 clear + 2 mixed (Navigation, Entry points, Detailed Reference, Memory Map partly, Ad-Hoc Routing partly). No block is pure "do this workflow" except query examples; the actual routing procedure is thin and fragmented.

**X1 finding:** miniend is mostly REFERENCE/POINTER with a small PROCESS island (query examples). That means "procedure-only under 200" (ban A.2) passes partly because the file is not procedure-heavy; it is a mixed manual. This is different from raccoon-coach's diagnosed breach (ban A.3) and from tinsel's pointer audit (ban B).

---

## 2. What dies / merges / moves

No re-proposal of ban A or B. Deltas below are only X1/X2/X3/X4/X5/X6-driven.

| # | Item | Disposition | Why (evidence) |
|---|---|---|---|
| D-X2-1 | miniend L186 example `--db "data/historicaldata.duckdb"` | **REPOINT to canonical path** (`TradingTools/data/historicaldata.duckdb` or explicit absolute) | As written it resolves relative to cwd; repo root has `data/replaydata.duckdb` stub (12288 B) and no `data/historicaldata.duckdb` — wrong target/risk. |
| D-X2-2 | Missing warning about root `data/replaydata.duckdb` stub | **ADD one-line guard** in Data authority / Troubleshooting | Root stub exists (`data/replaydata.duckdb`, 12288 bytes) while canonical is `TradingTools/data/replaydata.duckdb` (410529792 bytes). miniend never names the stub. |
| D-X2-3 | Ambiguous DB names in examples/prose ("historicaldata.duckdb / replaydata.duckdb" without path) at L182/L199/L201/L235 | **QUALIFY with canonical directory** | Contract table already gives canonical `TradingTools/data/...` paths (L68-70); other mentions drift. |
| D-X3-1 | Schema table L118-132 (10 cols) + "same 26-column schema..." L135 | **REPLACE with generated/complete column inventory or a pointer to a generated schema reference** | Real `bars_1min` has 26 columns (DESCRIBE). Missing by name: buy_volume, sell_volume, cvd, trade_count, large_trade_count, large_trade_volume, max_trade_size, bid_price_0, ask_price_0, spread_bps, weighted_mid, bid_depth_0_5, ask_depth_0_5, liquidity_score_0_10, vwap_dev_bps (15). `spread` named only in prose. |
| D-X3-2 | "real microstructure data..." claim L135 without column names | **MAKE EXPLICIT** (name the microstructure columns) or link to schema source | Agents cannot query columns they don't know exist; this is the concrete invisibility mechanism. |
| D-X1-1 | Mixed blocks (L91 Command Center, L195 Memory Map, L205 Routing, L237 Raccoon Logic) | **SPLIT by label** on next edit pass | X1 ledger shows mixed PROCESS/REFERENCE/CONTENT/POINTER blocks; keep scope rule (REFERENCE), move slogans (CONTENT) to CONTENT.LIBRARY candidate per ban A.6 context, keep routing pointers. |
| D-X5-1 | P2 assumption "one copy only" vs two visible skill paths | **DOCUMENT the junction** (`.agents/skills -> /e/1TradingApp/.hermes/skills`) in S6 notes/gate | Not a second store; it is one store exposed twice. Prevents false "missing skill" diagnoses. |
| D-X6-1 | Dead `references/operational.md` load instruction (miniend L56,L85; raccoon-coach L54,L104) | **REMOVE/REPOINT at G0a** (tinsel D-A/D-B owns the fix; this adds cost measurement) | Each dead load step costs an agent 1-2 turns (read fail + search/guess). Two skills * 2 mentions = 4 dead-pointer encounters before any real work. |

---

## 3. The label vocabulary (PROCESS / REFERENCE / CONTENT / POINTER / RESOLVES-BROKEN)

Uses locked labels from ban A.3/A.6 context and P2/S3 direction: **PROCESS**, **REFERENCE**, **CONTENT**, **POINTER**. Tinsel's pointer-status axis (RESOLVES/BROKEN/WRONG_PATH/ORPHAN) is used as measurement qualification (ban B context), not a new label.

Applied to X1 (miniend):
- **PROCESS** = runnable/how-to step (query commands). Valid only if command/path resolves now (tinsel B.8) — L186 fails this test (wrong relative DB path).
- **REFERENCE** = stable truth/lookup (data authority, schema, query catalog, troubleshooting, memory map).
- **CONTENT** = voice/sample/slogan (Raccoon Logic). No executable value.
- **POINTER** = path/name/map to another file/tool/skill (Navigation, Entry points, Detailed Reference, routing table).
- **RESOLVES/BROKEN/WRONG_PATH** (status): used in §6 for pointer/path checks; does not replace the 4 labels.

X1 result: miniend is 7 PROCESS / 9 REFERENCE / 2 CONTENT (1 mixed) / 7 POINTER (2 mixed) by H2/H3 blocks. The skill's "procedure" is narrow; the bulk is reference/pointer material with stale/wrong details.

---

## 4. Migration order with gates

Builds on raccoon S6-G0..G5 and tinsel S6-G0a/G0b (accepted baseline). Adds X2/X3-specific gates; no re-ordering of A/B gates.

| Gate | Step | Pass condition |
|---|---|---|
| **S6-G0** | (raccoon, ban A.8/A.7) re-baseline preamble/procedure/dir totals | unchanged |
| **S6-G0a** | (tinsel, ban B.7) pointer audit RESOLVES/BROKEN/WRONG-PATH/ORPHAN | unchanged; must include miniend L186 relative DB path as WRONG_PATH |
| **S6-G0b** | (tinsel) project-coupling audit | unchanged |
| **S6-G0c (NEW, X2)** | **DB-path canon audit for miniend**: every `.duckdb`/`.db` mention classified as canonical / ambiguous / wrong-path / stub-risk | No example resolves to `data/replaydata.duckdb` stub or nonexistent `data/historicaldata.duckdb`; contract and examples agree on `TradingTools/data/...`. |
| **S6-G0d (NEW, X3)** | **Schema-coverage audit**: compare miniend-documented `bars_*` columns to `DESCRIBE bars_1min` (real DB) | A generated column list (or explicit "see DESCRIBE") replaces the hand-written 10-column subset; missing microstructure columns named. |
| **S6-G1** | (raccoon) classify blocks PROCESS/REFERENCE/CONTENT/POINTER | miniend ledger from §1.2 used as the measured starting point. |
| **S6-G2** | (raccoon) move raccoon-coach non-procedure blocks | unchanged |
| **S6-G3** | Rewrite/fix pointers to S1 tree paths + fix BROKEN/WRONG_PATH | includes D-X2-1/D-X2-3/D-X3-1. |
| **S6-G4** | Add project-root anchor guard (P2 §5) | guard also warns: "do not use root `data/replaydata.duckdb` (stub)". |
| **S6-G5** | daily-events dir budget + reference graph | unchanged |

**Hard rule:** do not trim miniend for size (it passes procedure target per ban A.2). Fix X2/X3 correctness first; size is not the bug.

---

## 5. Field dictionary — YOUR DELTAS ONLY

No new field changes beyond raccoon (ban A fields) and tinsel (pointer_status/runnable_command/project_coupled/parent_points). Deltas are measurement axes only:

1. **`db_path_status`** (measurement axis, per DB path token in a skill): `CANONICAL` | `AMBIGUOUS_RELATIVE` | `WRONG_TARGET` | `STUB_RISK`. Measured by path resolution + file size/existence.
2. **`schema_coverage`** (measurement axis, per skill schema section): `documented_columns / real_columns` with missing-column list. Measured by `DESCRIBE` against canonical DB.
3. **`block_label` applied ledger** (X1 artifact): per H2/H3 block in miniend — label + line range + mixed? flag. (Uses raccoon's `block_label` concept; this proposal supplies the missing miniend ledger.)

If no schema/field additions are desired, treat these as audit columns in S6-G0c/G0d, not permanent runtime fields.

---

## 6. Measurements — each with the exact command

| # | Claim | Command | Result |
|---|---|---|---|
| M-X1-1 | miniend H2/H3 block inventory (22 blocks) | `grep -n '^## \|^### ' .hermes/skills/miniend/SKILL.md` | 22 headings: L50,62,64,74,83,91,100,116,118,133,137,150,152,159,166,174,181,189,195,205,217,228,237 (see §1.2). |
| M-X2-1 | miniend DB-path mentions | `grep -nE '\.duckdb|\.db|perf\.db' .hermes/skills/miniend/SKILL.md` | 24 matching lines. Canonical `TradingTools/data/...` appears (L68-70,97,139,210,234). Ambiguous relative appears at L186: `--db "data/historicaldata.duckdb"`. Generic names appear at L22-24,135,182,190,199,201,235. |
| M-X2-2 | Root stub vs canonical replay DB | `ls -la data/replaydata.duckdb "TradingTools/data/replaydata.duckdb"` | `data/replaydata.duckdb` = **12288 bytes** (Aug 5 15:20). `TradingTools/data/replaydata.duckdb` = **410529792 bytes** (Dec 3 02:19). Not equal. |
| M-X2-3 | Root data/ has no historicaldata.duckdb; TradingTools/data does | `ls -la data/ | head -10; ls -la TradingTools/data/ | head -10` | `data/` contains only `features/ raw/ replaydata.duckdb` (stub). `TradingTools/data/` contains `global_processed.duckdb, historicaldata.duckdb (11546624), news_sentiment.duckdb, perf.db, perf.db.schema.md, replaydata.duckdb`. |
| M-X2-4 | miniend states canonical data dir but gives one contradictory relative example | manual read of L93 + L186 | L93: "All data lives in `E:\1TradingApp\TradingTools\data\`". L186: `python miniend/_run_query.py spike --db "data/historicaldata.duckdb" --instrument NQ` (relative; would not resolve to TradingTools/data from repo root). |
| M-X3-1 | Real `bars_1min` column count | `"C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -c "import duckdb; con=duckdb.connect('TradingTools/data/replaydata.duckdb',read_only=True); cols=con.execute('DESCRIBE bars_1min').fetchall(); print('COL_COUNT=',len(cols)); [print(c[0],'|',c[1]) for c in cols]"` | `COL_COUNT= 26`. Columns: instrument, bucket, open, high, low, close, volume, vwap, buy_volume, sell_volume, delta, cvd, trade_count, large_trade_count, large_trade_volume, max_trade_size, bid_price_0, ask_price_0, spread, spread_bps, weighted_mid, bid_depth_0_5, ask_depth_0_5, book_imbalance_0_5, liquidity_score_0_10, vwap_dev_bps. |
| M-X3-2 | miniend documents 10 columns explicitly in schema table | read L118-132 (schema table) | Table names 10: instrument, bucket, open, high, low, close, volume, vwap, delta, book_imbalance_0_5. L135 mentions "vwap, delta, book_imbalance, spread, etc." in prose (+1 name not in table = spread). |
| M-X3-3 | Coverage gap | derived from M-X3-1 minus M-X3-2 | **10/26 explicitly tabled (38.5%)**; **11/26 named anywhere in schema section** (adds `spread` prose mention). **15/26 unnamed** including microstructure/order-book: buy_volume, sell_volume, cvd, trade_count, large_trade_count, large_trade_volume, max_trade_size, bid_price_0, ask_price_0, spread_bps, weighted_mid, bid_depth_0_5, ask_depth_0_5, liquidity_score_0_10, vwap_dev_bps. |
| M-X4-1 | SKILL.md load-cost proxy (chars) | `wc -c .hermes/skills/*/SKILL.md | sort -rn` | raccoon-coach 17696, miniend 13012, daily-events 11378, session-continuity 10926, modern-web-guidance 8973, db-data-pipeline 7986, free-worker-dispatch 5125, run-daily 5054, project-structure 3837; total 83987 chars. |
| M-X4-2 | Token estimate (rough, ~4 chars/token) | derived: `chars/4` | raccoon-coach ~4424 tok, miniend ~3253 tok, daily-events ~2845 tok (SKILL.md only). Daily-events dir ~5620 tok (22480 chars). Total all SKILL.md ~20997 tok. |
| M-X4-3 | raccoon-coach movable-block savings (ban A.3 blocks, measured for cost) | `python -c "..."` (lines 173-221, 330-368 char count) | L173-221 = 48 lines / 2104 chars (~526 tok). L330-368 = 38 lines / 2569 chars (~642 tok). Total movable = 4673 chars (~1168 tok), **26.4%** of raccoon-coach SKILL.md. Per-turn saving when loaded: ~1168 tok. |
| M-X5-1 | `.agents/skills` is a junction to `.hermes/skills` (one store, two names) | `ls -la .agents/skills 2>&1 | head -20; echo "==="; ls -la .hermes/skills 2>&1 | head -20` | `.agents/skills -> /e/1TradingApp/.hermes/skills` (symlink/junction). Both list identical 9 skill dirs. |
| M-X5-2 | Missing P2 "out-of-scope" skills are absent from this store too | `find . -name "SKILL.md" -path "*nt-chart-reading*" ...` | No `nt-chart-reading`, `trading-session-prep`, or `charttools-layer-design` SKILL.md found in repo. Also absent from my session's available_skills list. |
| M-X6-1 | Dead `references/operational.md` load-step cost | `grep -n "operational.md" .hermes/skills/miniend/SKILL.md .hermes/skills/raccoon-coach/SKILL.md` | 4 pointer mentions total: miniend L56,L85; raccoon-coach L54,L104. Both target files missing (ban B.1/B.2). |
| M-X6-2 | Minimum wasted turns (text-derived) | reasoning from M-X6-1 + ban B.1 | Per encounter: 1 turn to read missing file (fail) + 1 turn to search/guess = 2 turns. 2 skills × 1 load instruction = **2-4 wasted turns** at session start before useful work; repeated if agent re-reads both mentions. Cost is deterministic from skill text (instruction says "Load..."). |

---

## 7. Open decisions + recommendation (+ rejected alternative)

- **D-X2: How should miniend reference DB paths?** **Recommend:** make `TradingTools/data/<name>.duckdb` (or an explicit project-root-anchored path) the only form in examples; add a one-line stub warning ("`data/replaydata.duckdb` at repo root is a 12 KB stub — do not query it"). *Rejected alternative:* keep relative `data/...` examples because "cwd may vary" — rejected because cwd variance is exactly why relative paths are dangerous; the stub makes the failure silent-looking.
- **D-X3: How should miniend carry schema?** **Recommend:** replace the hand-written 10-column table with (a) a compact grouped column list covering all 26 names, or (b) a `DESCRIBE bars_1min` command + pointer to a generated schema reference, plus an explicit note that order-book/microstructure columns exist (`bid/ask/spread/depth/imbalance/liquidity/vwap_dev`). *Rejected alternative:* keep "same 26-column schema..." prose — rejected because it hides the 16 unnamed columns and caused the observed invisibility (no corpus use).
- **D-X1: Should miniend be split by label now?** **Recommend:** no move now; record the X1 ledger as S6-G1 input and split only when G0a-G0d fixes land. *Rejected alternative:* trim/split miniend immediately for size — rejected because procedure count already passes (ban A.2) and the real defects are wrong path + stale schema.
- **D-X5: Are there two skill stores?** **Recommend:** treat `.agents/skills` as an alias only (junction to `.hermes/skills`) and document it in S6 audit; do not duplicate skills. *Rejected alternative:* register both as stores — rejected because they resolve to the same tree (M-X5-1), so duplication would create drift.
- **D-X6: What is the minimum fix for dead load steps?** **Recommend:** delete/replace "Load references/operational.md..." with an inline "if needed, see <canonical ref>" only after G0a confirms canonical target; until then mark BROKEN and do not load. *Rejected alternative:* create placeholder `references/operational.md` files — rejected because it would preserve a bad pointer pattern and duplicate content (ban B.2 copy-paste risk).

---

## 8. Risks

- **R1 (load-bearing, X2): Wrong/stub DB path causes silent empty or wrong analysis.** The root `data/replaydata.duckdb` is a real file (12288 B) so a query may open it and return empty results instead of failing loudly. miniend's L186 relative example increases this risk.
- **R2 (load-bearing, X3): Schema under-documentation hides usable microstructure data.** 15/26 columns are unnamed in miniend; agents will not use `spread`, `spread_bps`, `weighted_mid`, `book_imbalance_0_5` context, `liquidity_score_0_10`, `vwap_dev_bps`, or depth/cvd columns unless they discover them by accident.
- **R3 (X6): Dead load instructions waste turns and erode trust.** 4 dead `references/operational.md` mentions across 2 skills (M-X6-1) create deterministic read-fail loops.
- **R4 (X1): "Procedure-compliant" can hide a bad skill.** miniend passes line-count procedure target (ban A.2) while being mostly reference/pointer and containing correctness defects; size gates alone would miss X2/X3.
- **R5 (X5): Alias confusion.** `.agents/skills` junction is harmless but can mislead audits into counting two stores; missing nt-chart-reading/trading-session-prep/charttools-layer-design are genuinely absent from this store (M-X5-2), not hidden in the alias.

---

## 9. What this version does differently vs P2_S6_FINAL, P3_S6_DATA, raccoon AND tinsel — numbered, naming the ban item each is NOT

1. **X1 — miniend block-level ledger (every H2/H3 labeled).** Produced the missing block ledger for `miniend`: 22 H2/H3 blocks labeled PROCESS/REFERENCE/CONTENT/POINTER with line ranges and mixed flags (§1.2). Raccoon labeled raccoon-coach's 4 blocks (ban A.3) and tinsel audited pointers (ban B.1/B.7); neither produced a miniend block ledger. **Not ban A.3, not ban B.1/B.7.**
2. **X2 — DB-path canon/stub audit (priority).** Measured that root `data/replaydata.duckdb` is a 12288-byte stub while canonical `TradingTools/data/replaydata.duckdb` is 410529792 bytes; showed miniend's contract uses canonical paths but L186 uses relative `data/historicaldata.duckdb` (wrong-path/stub-risk). **Not ban B.1/B.5** (tinsel counted broken pointers generally; this identifies a specific wrong relative DB-path example and the stub-vs-canonical trap). 
3. **X3 — schema-coverage measurement against real DB (priority).** `DESCRIBE bars_1min` shows 26 columns; miniend tables 10 and names 11 in the schema section, leaving 15 microstructure/order-book columns unnamed (including `spread_bps`, `weighted_mid`, `bid_depth_0_5`, `ask_depth_0_5`, `liquidity_score_0_10`, `vwap_dev_bps`, `bid_price_0/ask_price_0`, volume/cvd/trade-size fields). **Not ban A.1-A.8, not ban B.1-B.8** (no prior proposal compared miniend's schema text to actual DESCRIBE output).
4. **X5 — skill-store alias proof.** Proved `.agents/skills` is a symlink/junction to `.hermes/skills` (same 9 skill dirs), so not a second store; also confirmed nt-chart-reading/trading-session-prep/charttools-layer-design are absent from repo. **Not ban B** (tinsel noted 3 missing from expected path; this establishes alias-vs-store status with command evidence).
5. **X6 — dead-pointer turn-cost measurement.** Quantified the deterministic cost of dead `references/operational.md` instructions: 4 mentions across miniend/raccoon-coach, both targets missing => 2-4 wasted session-start turns. **Not ban B.2/B.7** (tinsel identified the broken pointers; this prices their turn cost).
6. **X4 — load-cost token proxy with movable-block savings.** Converted char counts to rough tokens (~4 chars/token) and measured raccoon-coach movable blocks at 4673 chars (~1168 tok, 26.4%). Supports but does not re-propose ban A.1/A.3/A.4/A.7/A.8; the new value is token/cost-per-turn proxy. **Not ban A.1/A.3/A.4/A.7/A.8.**

Bans respected: no re-proposal of A.1-A.8 or B.1-B.8. Raccoon/tinsel findings cited as baseline where used.

---

## REVIEW

DONE: X1/X2/X3/X4/X5/X6 investigated with commands; proposal written with 9 sections + REVIEW. Priority X2+X3 completed.

WORK:
- Read the 6 required files (PROPOSAL_FORMAT.md, P2_S6_FINAL.md, P3_S6_DATA.md, raccoon S6, tinsel-alpha S6, miniend SKILL.md full).
- Built miniend H2/H3 block ledger (22 blocks) and labeled each PROCESS/REFERENCE/CONTENT/POINTER.
- Verified DB paths/sizes: root `data/replaydata.duckdb` 12 KB stub vs canonical `TradingTools/data/replaydata.duckdb` 410529792 bytes; confirmed miniend has canonical contract paths but one wrong relative example (`data/historicaldata.duckdb`).
- Verified schema coverage: `DESCRIBE bars_1min` = 26 columns; miniend documents 10 in table / 11 named in section; 15 microstructure columns unnamed.
- Verified skill-store alias: `.agents/skills -> /e/1TradingApp/.hermes/skills`; missing charttools-layer-design/nt-chart-reading/trading-session-prep not in repo.
- Measured char/token proxy and movable-block savings; quantified dead operational.md pointer turn cost.

DEFERRED:
- Did not produce a generated replacement schema block (would be an edit/action); proposal-only.
- Did not audit historicaldata.duckdb schema parity column-by-column beyond the "same 26-column schema" claim (assumed same family; DESCRIBE checked on replaydata bars_1min only).
- Did not re-audit raccoon-coach/daily-events block ledgers (ban A/B already cover; only miniend required by X1).

FILES:
- TradingTools v2/pre_approved_plans/model_proposals/Proposals_S6/seaglass-alpha/S6_SKILLS_v2.md

VERIFIED:
- X1 ledger headings: `grep -n '^## \|^### ' .hermes/skills/miniend/SKILL.md` => 22 H2/H3 blocks listed in §1.2.
- X2 DB mentions: `grep -nE '\.duckdb|\.db|perf\.db' .hermes/skills/miniend/SKILL.md` => 24 lines; includes canonical TradingTools/data paths and relative `data/historicaldata.duckdb` at L186.
- X2 stub vs canonical: `ls -la data/replaydata.duckdb "TradingTools/data/replaydata.duckdb"` => 12288 bytes vs 410529792 bytes.
- X2 data dirs: `ls -la data/ | head -10; ls -la TradingTools/data/ | head -10` => root has stub only; TradingTools/data has historicaldata+replaydata+perf.db+schema.
- X3 real schema: Python duckdb `DESCRIBE bars_1min` on `TradingTools/data/replaydata.duckdb` => `COL_COUNT=26` with full column list.
- X3 coverage: manual count from miniend L118-136 => 10 tabled, 11 named in section, 15 unnamed.
- X4 chars: `wc -c .hermes/skills/*/SKILL.md | sort -rn` => total 83987; raccoon 17696/miniend 13012/daily-events 11378.
- X4 movable block chars: python line-range char count => L173-221 2104 chars, L330-368 2569 chars, total 4673 chars (26.4%).
- X4 daily-events dir chars: `wc -c .hermes/skills/daily-events/SKILL.md .../references/operational.md .../references/quick-checklist.md` => 11378+8100+3002=22480.
- X5 alias: `ls -la .agents/skills` => symlink to `/e/1TradingApp/.hermes/skills`; both dirs list same 9 skills.
- X5 missing skills: `find . -name "SKILL.md" -path "*nt-chart-reading*"` (and trading-session-prep/charttools-layer-design) => no matches.
- X6 dead pointers: `grep -n "operational.md" .hermes/skills/miniend/SKILL.md .hermes/skills/raccoon-coach/SKILL.md` => 4 mentions (miniend L56,L85; raccoon L54,L104).

UNCERTAIN:
- `historicaldata.duckdb` bars_1min schema was not DESCRIBEd; assumed same 26-column family per miniend L135 claim (plausible but unverified).
- Token estimate uses rough 4 chars/token heuristic (not model-tokenized).
- "2-4 wasted turns" is a deterministic text-derived estimate; actual agent behavior may vary (some may recover faster).

NEXT:
- Run S6-G0a/G0c/G0d as scripted audits (pointer/path/schema) before any skill edit; fix miniend L186 and add stub warning + full column list/reference as the first correctness patch.
