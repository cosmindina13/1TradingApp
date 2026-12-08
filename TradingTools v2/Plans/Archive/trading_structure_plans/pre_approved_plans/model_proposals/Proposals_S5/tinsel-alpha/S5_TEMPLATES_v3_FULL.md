# Tinsel Alpha S5 Proposal v3 (FULL PICTURE) — TEMPLATES+SCRIPTS

> Author: tinsel-alpha (opencode worker) · Date: 2026-12-07 · Section: S5 TEMPLATES+SCRIPTS
> Basis: FULL Gauntlet. Read (12 requested): PROPOSAL_FORMAT.md, P2_S5_FINAL.md, P2_S5_DATA.md (**missing on disk** — see E6 note), raccoon S5_TEMPLATES_v2.md, hy4 S5_TEMPLATES_v2.md, seaglass-alpha S5_TEMPLATES_v2.md, my S5_TEMPLATES_v2.md, raccoon CONCERNS_FINAL_PASS.md, hy4 S1_SKELETON_v3_FULL.md, seaglass-alpha S1_SKELETON_v3_FULL.md, raccoon S4_OLDMODEL_v2.md, my S6_SKILLS_v2.md. Plus live DB/script measurements (this run).
> Rule: **plans only** — no file moved, no DB written. DB opened `read_only=True`.

---

## 0. What changed since my v2 — the assumption break list (E6)

I went through my 347-line v2 against the 10 coordinator-verified facts and the full S1-S6 picture. v2 was correct on T1 (overnight mismatch), T3 (TOOL-ISSUES tabulation), T5 (0/6 R-ID mapping), and the S4 folder collision framing — those survive. The rest has breaks.

| # | Verified fact / full-picture input | My v2 claim (line/section) | What v2 assumed | Why it is now false / incomplete | v3 correction |
|---|---|---|---|---|---|
| E6-1 | Fact 1: `bars_1min` has **26 columns** (not 27, not 12). 14 extras are order-book: `spread`, `spread_bps`, `weighted_mid`, `bid_depth_0_5`, `ask_depth_0_5`, `book_imbalance_0_5`, `liquidity_score_0_10`, `vwap_dev_bps`, `trade_count`, `large_trade_count`, `large_trade_volume`, `max_trade_size`, `bid_price_0`, `ask_price_0`. | v2 §6 C1: "27 cols" and "undercount by 15" | I corrected 12→27 but miscounted (12+14=26). I also treated extras as schema trivia. | `DESCRIBE bars_1min` returns **26** columns (M1). "27" is wrong. The 14 extras are the only bar-level microstructure fields a template could surface — v2 never assessed them (E5). | Fix count to 26. Add E5 decision: which of the 14 extras are worth surfacing vs noise. |
| E6-2 | Fact 2: CSV ratio is **2.16×**, not 2.4×. 07-27 = **111 fills / $5,852.24** vs md **65 claimed / $2,710.55**; delta **$3,141.69 over 46 fills**. | v2 never mentioned CSV/md ratio | S5 ignored S4's fill-record finding. | S4 M2c + S1 v3 make fills the canonical record. A template/script that reconciles to md reconciles to the wrong number. | Add E4: scripts produce no fill↔md reconciliation; S5 must cite `record_authority` (S1) and not treat md as record. |
| E6-3 | Fact 3: Root `data/` NOT empty — **12,288-byte `replaydata.duckdb` stub (0 tables)** plus `features/` and `raw/`. Canonical DB is `TradingTools/data/replaydata.duckdb` (**410 MB**). | v2 §6 noted stub but no guard | I didn't make DB-path pinning a script-fix requirement. | `_raccoon_query.py:36` hardcodes canonical path; `session_startup.py:30` defaults to it but accepts `--replay-db` and opens **without `read_only`** (:54). Neither guards against wrong/stub DB. | S5-G3 adds DB identity guard (path+row-count); keep read_only. |
| E6-4 | Fact 4: Only pre-session block is auto-fillable (4/20 per-trade DB-derivable, 10 author, **6 unrecoverable**). | v2 G4 said "all placeholders marked `db_derivable` + `units`" | Implied field-by-field fill; no hard pre-session/per-trade boundary. | S5 V1 proves Result block cannot be auto-filled from bars_1min. Entry/exit price+seconds, duration_s, P&L, exit reason, P&L-impact family are unrecoverable. | Split template into AUTO (pre-session) / BROKER (per-trade Result, Grid CSV) / AUTHOR (narrative). Use `trade_source` enum, not bool alone. |
| E6-5 | Fact 5: 12 dead pointers across 3 trading skills (S6), incl. `references/operational.md` belonging to `daily-events`. | v2 didn't cross-check skill pointers vs scripts | Didn't know if scripts were reachable only via dead pointers. | S6 M-W1-2/3: raccoon-coach/miniend reference `_raccoon_query.py` and `session_startup.py` by real paths and `--help` exits 0. **Scripts are reachable**. Missing `references/operational.md` (D-A/D-B) = no runbook, not no pointer. | E3: live+referenced but undocumented-by-runbook; fix is S6 pointer/doc work, not S5 deletion. |
| E6-6 | Fact 6: 4 live scripts + classifier sit inside `Trading sessons/` (misspelled, space). S4 archives it. | v2 G0 fixed collision abstractly | Correct but not aligned to S1 full-picture paths. | hy4/seaglass S1 v3 both land live code at `tooling/live/` before archive. Folder name has space/misspelling — quoting hazard. | Keep G0; concrete target `tooling/live/query-ai/` (agreed by both S1 trees). |
| E6-7 | Fact 7: 5 dead rule IDs, 14 citations; `PHASE_*` (22 tokens) ⊥ `R-SESSION-01/02/03`. | v2 T4 measured 20 PHASE_* unique, 0 cross-occurrences | Minor count drift (20 unique vs "22 tokens") and missed dead-ID hazard for T5. | "Cite by R-ID" is riskier: 5 dead rule IDs exist. PHASE_*↔R-SESSION still disjoint (M1 from v2 logic holds). | E6: keep 0/6 unmapped; add dead-ID tombstone warning. Count noted as ">=20 unique PHASE_* tokens observed" (my v2) vs coordinator "22". |
| E6-8 | Fact 8: `miniend` documents 4 of 26 columns and its own query examples crash. | v2 never referenced miniend | Treated schema as DB-only fact. | Stale skill doc will mislead future agents; template field map must anchor to `DESCRIBE bars_1min`, not miniend. | Risk note: S6 must fix miniend; S5 must not trust it. |
| E6-9 | Fact 9: 5 of 6 skills break 60-char description cap. | Not in v2 | — | S6 scope, no S5 template effect. | No S5 action. |
| E6-10 | Fact 10: S1 has two full-picture trees (hy4: `fills/`+`broker_export/`+`tooling/live/`; seaglass: `evidence/fills/`+`session/reports/`+`session/journal/`). S5 must land templates in ONE or name conflict. | v2 used abstract labels only | No concrete landing. | Both S1 trees agree on `tooling/live/query-ai/` and `session/template/` node. They conflict on fills/broker_export location and prep naming. | §3 lands S5 artefacts conflict-aware; S5 does not pick S1 fill/broker winner. |

**E6 summary:** column count 27→26; CSV ratio 2.16× not surfaced; root DB stub unguarded; db_derivable bool too weak (need 3-way source + block split); E3 reachability missing; folder path not aligned to S1 trees; PHASE_* count minor drift; miniend schema drift ignored; no E5 order-book assessment; no S1 landing decision.

*Missing input:* `P2_S5_DATA.md` (dispatch file #3) not found on disk (`E:\1TradingApp\TradingTools v2\pre_approved_plans\P2_S5_DATA.md`). I proceeded with P2_S5_FINAL + all S5/S1/S4/S6 files present.

---

## 1. The tool surface, swept for disagreements (E1) — the proof artifact

### E1.1 Method (mandatory)

Ran both scripts against canonical DB (`TradingTools/data/replaydata.duckdb`, 410,529,792 bytes, NQ 2026-07-30 05:00:00 → 2026-11-27 18:15:00, 22,984 rows; `read_only=True`) for **one date: 2026-11-25** (prev 2026-11-24, 1086 rows).

Commands:
```bash
cd "E:/1TradingApp" && "C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" "TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/_raccoon_query.py" --date 2026-11-25 --instrument NQ --to 18:15 > "C:/Users/cosmin/AppData/Local/Temp/opencode/s5_tinsel/raccoon_2026-11-25.txt"
cd "E:/1TradingApp" && "C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" "TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/session_startup.py" --date 2026-11-25 --instrument NQ --daily-checks-dir "C:/Users/cosmin/AppData/Local/Temp/opencode/s5_tinsel"
# scalar sweep (reproduces both scripts' SQL semantics, read_only)
"C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" "C:/Users/cosmin/AppData/Local/Temp/opencode/s5_tinsel/sweep.py"
```

### E1.2 Every scalar diff

| Scalar | raccoon_query.py | session_startup.py | Agree? | Class |
|---|---|---|---|---|
| overnight_high | 25996.5 (same-day `< 07:00:00`) | 26949.5 (ENTIRE prev calendar day) | **NO (953 pt diff)** | semantic window bug (T1) |
| overnight_low | 25830.5 | 25998.0 | **NO** | T1 |
| overnight_range | 166.0 | 951.5 | **NO** | derived from wrong window |
| overnight_midpoint | 25913.5 (derived) | 26473.75 | **NO** | cascades to ticks_from_midpoint |
| yesterday_high (prev calendar day) | 26949.5 (`query_yesterday_hl`) | 26949.5 (labeled "Yesterday" but copied from overnight) | **VALUE YES / SEMANTICS BROKEN** | startup sets `prev_session_high = overnight_high` (`session_startup.py:77-79`) |
| yesterday_low | 25998.0 | 25998.0 (same copy) | **VALUE YES / SEMANTICS BROKEN** | same |
| session_open / first bar | no named scalar (bar table starts 05:00) | first bar 2026-11-25 05:00:00 O=25971.0 H=25996.5 L=25968.0 C=25983.0 V=20429 VWAP=25983.326171875 | **N/A (startup-only)** | startup labels close as "price_at_open" (naming) |
| first-bar VWAP | no named scalar (has `query_vwap_at` arbitrary) | 25983.326171875 | **N/A** | capability differs |
| VWAP at lock (18:15) | last bar vwap 25750.525390625; close-vwap +42.4746 ticks | not produced | **N/A** | raccoon-only |
| today H/L | not printed as scalar | not printed | **N/A (both omit)** | both omit; DB gives 26170.25/25027.0 (range 1143.25) |
| round-number S/R | default `--levels 28621,28600` | computed from first-bar close: Support 25900 / Resistance 26000 (`[25800,25900,26000,26100]`) | **NO (raccoon default stale/harmful)** | wrong-answer output |
| regime/ADX | not produced | Trending (ADX 47.70, simplified 14 closes) | **N/A** | startup-only |
| bar counts | 379 green / 417 red (796 total) | not produced | **N/A** | raccoon-only |
| volume last 5 bars | printed | not produced | **N/A** | raccoon-only |
| ticks_from_midpoint | not produced | 491 ticks below overnight midpoint 26473.75 | **WRONG (cascades T1)** | uses wrong midpoint; vs raccoon-overnight midpoint 25913.5 price is ~70 ticks ABOVE, not 491 below |

### E1.3 Findings beyond T1

1. **T1 is confirmed and cascades.** "Overnight" means opposite windows (raccoon=same-day pre-07:00, startup=entire previous calendar day). Startup then copies that wrong "overnight" into `prev_session_high/low` and labels it "Yesterday's High/Low" too — same number, two names, one wrong window-name.
2. **Cascading wrong-answer scalar:** startup's headline "491 ticks below midpoint 26,473.75" is computed from the wrong overnight midpoint. Against the raccoon-overnight midpoint (25,913.5) the same price (25,983) is **above** midpoint. This is a trading-decision error, not a formatting issue.
3. **Stale defaults contaminate live output:** raccoon default `--levels 28621,28600` produced 2,406 lines of output for 2026-11-25, most of them "BROKE 28621/28600" on a ~25,800 session. The tool looked active but every level line was meaningless. (See E2 #1.)
4. **Scalar coverage is disjoint.** Only yesterday H/L values overlap (and semantics are broken). Startup produces regime/SR/open/midpoint; raccoon produces bar stream/VWAP-at-lock/level tests/bar counts. No shared scalar contract.
5. **Both omit today H/L** as a named scalar (DB: 26170.25/25027.0).

**E1 pass criterion met:** disagreement sweep run on one date; every scalar both produce diffed (plus disjoint scalars named).

---

## 2. What dies / merges / moves

Cites ban list A (raccoon v2) and ban B (tinsel v2) — not re-proposed: A1 folder collision, A2 skill-ref removal test, A3 dead scripts, A4 EU_session md5=report, A5 08-03 triple S4-owned, A6 SECTION_TEMPLATE not session template, A7 D-LIVE-TOOLING, A8 db_derivable+units+source_lines. B T1-T6, G0-G6.

### E2 — Stale/hardcoded literals in `_raccoon_query.py` (ranked by damage)

Evidence: M4 (`grep -nE ... _raccoon_query.py` => 22 matched lines).

| Rank | Literal(s) | Where | Stale value | Damage | Correct dynamic replacement |
|---|---|---|---|---|---|
| 1 (wrong-answer, silent) | `--levels` default `28621,28600` | `:15` doc example, `:46` argparse default | July-era NQ levels ~28600 while 2026-11-25 price ~25,800 (and 2026-12 session similar range) | Every default run emits "BROKE 28621/28600" on almost every bar (2406-line noisy output on 2026-11-25). Looks authoritative, is nonsense. | Default `None`; require `--levels` or compute from `round(current_price, -2)`/DB-derived session levels. |
| 2 (wrong decision scalar) | overnight window semantics + copied prev_session | `session_startup.py:62-79` (prev-day full copied to overnight and prev_session) / raccoon `query_overnight_hl` uses `<07:00` same-day | prev-day full 26949.5/25998.0 mislabeled as "Overnight" (should be same-day pre-07:00 25996.5/25830.5) | Cascades to wrong midpoint/ticks-from-midpoint ("491 ticks below midpoint" when actually ~70 above raccoon-overnight midpoint). | Split `overnight_pre_0700` and `prev_day_full`; never copy; expose both with explicit names. |
| 3 (stale narrative code path) | `for d in ['2026-07-27', '2026-07-28', '2026-07-29']` | `:334` in `run_mid_setup` | July 2026 fixed dates | Mid-setup always compares against 3 July dates regardless of session; meaningless for December. | Parameter `--context-dates` or compute last N trading dates from DB (`SELECT DISTINCT date(bucket) ... ORDER BY 1 DESC LIMIT N`). |
| 4 (stale doc examples) | `2026-08-03` | `:6,:9,:12,:15,:18,:21,:24` | 2026-08-03 | Misleads copy-paste runs; low runtime damage but trains wrong habit. | Replace with `YYYY-MM-DD` placeholder or a known-present recent date from DB; mark EXAMPLE. |
| 5 (session-specific hardcoded windows) | `08:00-09:00`, `09:00,10:00,11:00,12:00`, `12:50-13:10`, `07:00-15:00`, `09:20-10:10`, `11:55-12:40`, `13:25-14:00`, `11:20-11:36`, `11:36` | `:246,:251,:257-258,:268,:293-299,:303-304,:314-320` | Specific past-session narrative windows | Tool modes (`--digestion/--hourly/--mid-setup`) are hardwired to one day's story; wrong windows for other sessions. | Make windows CLI args with neutral defaults; keep narrative labels out of code. |
| 6 (semantic constant, keep but name) | `00:00` default, `07:00` overnight boundary | `:42`, overnight query | boundary convention | Not stale by date, but `07:00` is the hidden meaning of "overnight" — must be named. | Keep as named constant `OVERNIGHT_END_UTC='07:00'` and document. |

| Artefact | Disposition | v3 delta |
|---|---|---|
| `_raccoon_query.py` | KEEP → `tooling/live/query-ai/` (S1 v3). Fix in place. | E2: remove/parameterize stale defaults; fix overnight naming; add DB guard (E6-3). Reachable via skills (E3). |
| `session_startup.py` | KEEP → `tooling/live/query-ai/`. Fix in place. | Fix overnight/yesterday copy (L77-79); label first-bar close honestly; add DB guard; stop defaulting output into misspelled `Trading sessons/`; open DB read_only. |
| `chunk_writer.py` | REMOVE (A3). | No change. |
| `benchmark_subagent.py` | REMOVE (A3). | No change. |
| `TOOL-ISSUES.md` | KEEP in `tooling/live/query-ai/`; widen to data-logic defects (hy4 D5). | Add T1 overnight mismatch + E1 midpoint cascade + E2 stale defaults. |
| `template_11_25_session.md` + `temp-2026-08-02...` | MERGE inputs → ONE `session_template.md` at `session/template/session_template.md` | Split AUTO/BROKER/AUTHOR blocks (E6-4); `trade_source` enum. |
| `template_NQ_EU_patterns.md` | KEEP schema+heuristics; reconcile drift (T4); aggregates DB-only. | Add `window_bounds` (V4); no token join to R-SESSION. |
| `template_NQ_EU_session.md` | DELETE NAME, keep content as 08-10 report (A4). | No change. |
| `(-2026-08-03_NQ_template.md` | S4-owned (A5). | No change. |
| `11-24_trading_prep_9_10am.md` | KEEP as `guidance/pre_session_prep.md` (prose, not template). | Per V6 / both S1 trees: guidance, not template. |
| `SECTION_TEMPLATE.md` | KEEP in `D-GUIDANCE` (A6). | No change. |

**Net:** 4 scripts → 2 live + 2 dead. 6 templates → 1 session template + 1 pattern schema + 1 prep (guidance) + 1 section template (guidance) + 2 name-deaths.

---

## 3. The label vocabulary (locked destinations only)

Locked: `D-LIVE-TOOLING`, `D-SESSION-TEMPLATE`, `D-GUIDANCE`, `D-EVIDENCE-DB`, `D-RULES`. No new label.

**S1 full-picture landing (E6-10):**

| S5 artefact | hy4 S1 v3 | seaglass S1 v3 | v3 decision |
|---|---|---|---|
| 2 live scripts + TOOL-ISSUES | `tooling/live/query-ai/` | `tooling/live/query-ai/` | **AGREE** → `tooling/live/query-ai/` |
| session template | `session/template/session_template.md` | `session/template/template_NQ_session.md` | **Node agrees, name minor conflict** → `session/template/session_template.md` |
| prep doc | `guidance/pre-session_prep.md` | `guidance/prep/2026-11-24_prep_0900-1000.md` | **CONFLICT (generic vs dated instance)** → generic `guidance/pre_session_prep.md`; dated instances may live under `guidance/prep/` (S1-owned) |
| pattern schema | `reference/lookup/pattern-log.md` | archived EU_patterns (no lookup node shown) | **CONFLICT** → S5 extracts schema to `session/template/pattern_schema.md`; S1 owns reference/lookup placement |
| broker/fill record | `broker_export/` + `fills/` | `evidence/fills/` | **S1 CONFLICT, not S5-owned** → S5 cites RR-1/`record_authority`; does not pick winner |
| dead scripts | remove at S5-G2 | remove | **AGREE** |

---

## 4. Migration order with gates

Inherited S5-G0..G6 and hard rule **S5-G1 before S5-G2** (ban A/B). v3 adds sub-gates:

| Gate | Step | Pass condition |
|---|---|---|
| **S5-G0** | Move `query-ai-scripts/` as unit to `tooling/live/query-ai/` (both S1 trees agree) | folder moved; S4 archive excludes it; skill pointers updated (coordinate S6 G3). |
| **S5-G1** | Skill-ref + code-caller census before any deletion | table recorded; removal requires 0 callers AND 0 skill refs (A2). Evidence (E3/M5): raccoon-coach refs both scripts, `--help` exits 0. |
| **S5-G2** | Remove 2 dead scripts | `chunk_writer.py`, `benchmark_subagent.py` removed; TOOL-ISSUES updated. |
| **S5-G3** | Fix 2 live scripts in place | (a) T1: name windows `overnight_pre_0700` (same-day `<07:00`) vs `prev_day_full` / `yesterday_full`; never copy one into other. (b) E2: parameterize/remove stale defaults (see §2/E2). (c) DB guard: assert canonical DB path exists, not root stub, `bars_1min` has rows for instrument/date (E6-3). (d) SQL: bind params / no f-string interpolation of user args. (e) session_startup: open read_only; stop defaulting output into misspelled `Trading sessons/`; require explicit `--out`. |
| **S5-G3a (NEW)** | Stale-literal gate | `grep -nE '28621|28600|2026-07-27|2026-07-28|2026-07-29|2026-08-03' "_raccoon_query.py"` returns 0 code-default hits (docs may retain only if marked `EXAMPLE/STALE`). |
| **S5-G4** | Merge session templates into ONE `session_template.md` | 8-section skeleton; split fields into AUTO (pre-session) / BROKER (per-trade, Grid CSV) / AUTHOR (narrative). Every field carries `trade_source` (`grid_csv`|`bars_1min`|`trader_authored`) + `units` + `db_derivable` (A8 + hy4). 6 UNRECOVERABLE fields marked `NOT-RECOVERABLE` unless broker export present. |
| **S5-G4b** | Standing-rule disposition (T5) | 0/6 have verified R-ID. Do not "delete as copies cited by R-ID". Each becomes `UNMAPPED:<slug>` parking record or mapped by human; only verified duplicate (rule 3, hy4 V3) may be deleted after confirmation. Dead rule IDs (5, 14 citations) must be tombstoned, never minted. |
| **S5-G5** | Pattern schema reconcile + extract | Reconcile 27-declared/32-used drift (T4); fix `PHASE_B_RANGE` vs `PHASE_B_RANGE_RATIO`; add `window_bounds [start_utc,end_utc]` for UTC join (V4). No token join to R-SESSION. |
| **S5-G6** | Name-deaths | template_NQ_EU_session name removed (A4); 08-03 triple cited to S4 (A5). |

---

## 5. Field dictionary — YOUR DELTAS ONLY

Deltas beyond P2/P3 and ban A8/B (A8: `source_lines/source_path`, `db_derivable:bool`, `units` enum; B: `overnight_window`, `prev_session_ref_date`, `vwap_anchor`, `schema_version`, `rule_citation`, `default_stale_after`/`levels_source`).

| Field | Type / rule | Why (v3 delta) |
|---|---|---|
| `trade_source` | enum `grid_csv` \| `bars_1min` \| `trader_authored` | E6-4: 3-way source required; bool cannot express broker-only fields. (Adopts hy4 V1; mandatory at G4.) |
| `not_recoverable` | bool + literal `NOT-RECOVERABLE` when true | 6 per-trade fields cannot be fabricated from bars. Never blank. |
| `overnight_window_def` | enum `same_day_pre_0700` \| `prev_calendar_day_full` \| `custom` + `window_start_utc`/`window_end_utc` | E1: the name "overnight" is the bug; field forces declared window. |
| `db_identity` | `{path, size_bytes, bars_1min_rows, max_bucket}` | E6-3: prove which DB opened; root stub is 12,288 B / 0 tables. |
| `sr_source` | enum `computed_round` \| `manual_levels` \| `db_levels` + `stale_after` | E2: 28621/28600 stale manual defaults. |
| `window_bounds` | `[start_utc, end_utc]` on pattern events | V4: only viable join key to session windows; no PHASE_*→R-SESSION token join. |

No other field changes.

---

## 6. Measurements — each with the exact command

All commands run from `E:/1TradingApp`. DB access `read_only=True` on `TradingTools/data/replaydata.duckdb`.

**M1 — canonical DB + schema (26 cols, not 27/12).**
Command:
```bash
"C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -c "import duckdb,os; con=duckdb.connect('TradingTools/data/replaydata.duckdb',read_only=True); cols=con.execute('DESCRIBE bars_1min').fetchall(); print(len(cols)); print([c[0] for c in cols]); print(con.execute(\"SELECT instrument,min(bucket),max(bucket),count(*) FROM bars_1min WHERE instrument='NQ' GROUP BY 1\").fetchall()); con.close(); print(os.path.getsize('TradingTools/data/replaydata.duckdb')); print(os.path.getsize('data/replaydata.duckdb'))"
```
Result: **26 cols** `[instrument,bucket,open,high,low,close,volume,vwap,buy_volume,sell_volume,delta,cvd,trade_count,large_trade_count,large_trade_volume,max_trade_size,bid_price_0,ask_price_0,spread,spread_bps,weighted_mid,bid_depth_0_5,ask_depth_0_5,book_imbalance_0_5,liquidity_score_0_10,vwap_dev_bps]`. NQ `2026-07-30 05:00:00 / 2026-11-27 18:15:00 / 22984`. Canonical DB **410,529,792 B**. Root stub **12,288 B**.

**M2 — script DB paths / startup write path.**
Command:
```bash
cd "E:/1TradingApp" && grep -n "REPLAY_DB\|replaydata.duckdb\|read_only\|daily-checks-dir\|write_text" "TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/_raccoon_query.py" "TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/session_startup.py"
```
Result: `_raccoon_query.py:36` hardcodes `REPLAY_DB = PROJECT_ROOT/"TradingTools"/"data"/"replaydata.duckdb"`; `:56` opens `read_only=True`. `session_startup.py:30` defaults same path; `:31` defaults `--daily-checks-dir` to misspelled `Trading sessons`; `:54` opens **without read_only**; `:218` writes markdown.

**M3 — E1 disagreement sweep (both scripts, 2026-11-25).**
Commands: see §1.1 (actual script runs + `sweep.py`). 
Result (key scalars):
- overnight H/L: raccoon (same-day <07:00) `25996.5/25830.5` vs startup (prev-day full) `26949.5/25998.0` — **MISMATCH (953 pt high diff)**.
- overnight range: `166.0` vs `951.5` — **MISMATCH**.
- yesterday H/L: raccoon `26949.5/25998.0` == startup prev_session/yesterday labels `26949.5/25998.0` — **value match, semantic bug** (startup copies prev-day into overnight and yesterday).
- first bar (session open): `2026-11-25 05:00:00 O=25971.0 C=25983.0 VWAP=25983.326171875` (startup uses close as "price_at_open"; raccoon prints bars only).
- VWAP at 18:15: `25750.525390625`, close-vwap `+42.4746` ticks (raccoon only).
- today H/L: `26170.25/25027.0/1143.25` (neither prints as named scalar).
- round S/R: startup `25900/26000` (computed) vs raccoon default `28621,28600` (stale) — **MISMATCH, harmful**.

**M4 — E2 hardcoded literals in `_raccoon_query.py`.**
Command:
```bash
cd "E:/1TradingApp" && grep -nE "[0-9]{4,}\\.[0-9]|2026-[0-9]{2}-[0-9]{2}|[0-9]{2}:[0-9]{2}-[0-9]{2}:[0-9]{2}|'[0-9]{2}:[0-9]{2}'|default=\"[^\"]*[0-9]" "TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/_raccoon_query.py"
```
Result: 22 matched lines. Categories: 2 stale price levels (`28621,28600` at :15,:46), 10 stale dates (`2026-08-03`×7 doc examples + `2026-07-27/28/29`×3 code loop at :334), 11 session-specific time windows/ranges in code (`08:00-09:00`, `09:00,10:00,11:00,12:00`, `12:50-13:10`, `07:00-15:00`, `09:20-10:10`, `11:55-12:40`, `13:25-14:00`, `11:20-11:36`, `11:36`), 1 generic default (`00:00`).

**M5 — E3 script reachability / dead-pointer check.**
Command:
```bash
cd "E:/1TradingApp" && grep -n "_raccoon_query\|session_startup" .hermes/skills/raccoon-coach/SKILL.md | head -10
cd "E:/1TradingApp" && grep -n "_raccoon_query\|session_startup" .hermes/skills/miniend/SKILL.md | head -10
```
Result: raccoon-coach references both scripts (multiple command examples); miniend references them. S6 M-W1-2/3 confirms they RESOLVE and `--help` exits 0. **Not dead-pointer-only.** Missing `references/operational.md` (S6 D-A/D-B) is a runbook gap.

**M6 — E4 fill/md reconciliation surface.**
Command:
```bash
cd "E:/1TradingApp" && grep -n "fill\|reconcil\|Profit\|commission\|csv\|grid" "TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/_raccoon_query.py" "TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/session_startup.py"
```
Result: **no matches** (exit 1). Neither script reads NinjaTrader CSVs or compares md-vs-fills.

**M7 — E5 order-book columns present (spot check).**
Command:
```bash
"C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -c "import duckdb; con=duckdb.connect('TradingTools/data/replaydata.duckdb',read_only=True); r=con.execute(\"SELECT bucket,spread,book_imbalance_0_5,liquidity_score_0_10,vwap_dev_bps,large_trade_count,bid_price_0,ask_price_0 FROM bars_1min WHERE instrument='NQ' AND date(bucket)='2026-11-25' ORDER BY bucket LIMIT 1\").fetchone(); print(r); con.close()"
```
Result: 2026-11-25 05:00:00 bar returns populated order-book values (spread/bid/ask/imbalance/liquidity/vwap_dev_bps/large_trade_count present). Columns are real, not null placeholders.

**M8 — S6 dead pointer count (inherited).**
Source: S6 M-W1-6: "Total unique broken/wrong targets across 3 skills: 12." Not re-run.

**M9 — E1 runnable proof.**
`_raccoon_query.py --date 2026-11-25 --instrument NQ --to 18:15` exit 0, 2406 lines. `session_startup.py --date 2026-11-25 --instrument NQ --daily-checks-dir C:/Users/cosmin/AppData/Local/Temp/opencode/s5_tinsel` exit 0, wrote markdown. Both used canonical DB.

**M10 — 07-27 CSV ratio (inherited).**
111 fills / $5,852.24 vs 65 md trades / $2,710.55, delta $3,141.69 over 46 fills (S4 M2c / hy4 S1 M3). Not re-run.

---

## 7. Open decisions + recommendation (+ rejected alternative)

| # | Decision | Recommendation | Rejected alternative |
|---|---|---|---|
| D1 | "Overnight" meaning (E1) | Split into two named scalars: `overnight_pre_0700` (same-day `<07:00:00`) and `prev_day_full` (prev calendar day H/L). Never copy one into the other. Label session_startup's "price_at_open" as `first_bar_close`. | Keep startup's copy (`prev_session_high/low = overnight_high/low`) — proven to produce 953-pt error and a cascading wrong midpoint signal. |
| D2 | Stale defaults in `_raccoon_query.py` (E2) | Remove `--levels` default 28621,28600 (require explicit or compute from current price). Convert session-specific date/window analysis modes (`--digestion/--hourly/--mid-setup`) to parameterized windows with no baked-in 2026-07/08 dates. | Leave defaults — they silently return July price levels for a December session (2406 noisy lines, wrong "BROKE" signals). |
| D3 | E4 reconciliation gap | Do not add fill reconciliation to query scripts; add a separate `fills_reconcile` step owned by S1/S4 (reads Grid CSV + md, emits delta). S5 template carries `record_authority` and `fill_count`. | Make `_raccoon_query.py` parse CSVs — wrong tool boundary, mixes query and ingest. |
| D4 | E5 order-book fields in template | Surface **3** fields max in template pre-session/at-signal context: `spread_bps`, `book_imbalance_0_5`, `liquidity_score_0_10`. Treat as optional DB-derivable (bars_1min) with `trade_source=bars_1min`. Do NOT surface raw depth/tick counts by default. | Add all 14 extras to template — noise, schema-churn risk, and miniend already can't document 26 cols. |
| D5 | S1 tree conflict for template/fills | Land scripts at `tooling/live/query-ai/` (agreed). Land session template at `session/template/session_template.md` (node agreed). Do not pick hy4 vs seaglass for `fills/` vs `evidence/fills/` — escalate to S1 coordinator. | Invent a third location — creates a 3-way conflict. |
| D6 | Standing rules (T5) | Park 5 unmapped rules as `UNMAPPED:<slug>` in D-RULES; delete only rule 3 after human confirms rulebook duplicate. Never "cite by R-ID" without verified target. | Bulk-delete 6 as "copies" — loses 5 unmapped operational rules (T5) and risks dead IDs (5 known). |

---

## 8. Risks

- **R0 (load-bearing): wrong "overnight" is a trading-decision bug.** On 2026-11-25 startup reports overnight 26949.5/25998.0 and "491 ticks below midpoint" — but the pre-07:00 overnight was 25996.5/25830.5 and price was ~70 ticks ABOVE that midpoint. A trader acts on the wrong range. (E1)
- **R1 (load-bearing): stale level defaults produce wrong-answer output.** `--levels 28621,28600` makes raccoon_query emit "BROKE" on every bar for a 25,800-price session — output looks authoritative but is nonsense. (E2 #1)
- **R2: DB identity ambiguity.** Root stub exists (12,288 B, 0 tables) alongside canonical 410 MB DB. Scripts don't print which DB they opened. (E6-3)
- **R3: template auto-fill overpromise.** 6 per-trade fields are unrecoverable from bars_1min (fact 4); auto-filling them fabricates the trade record. (E6-4)
- **R4: folder/archive sweep kills live tools.** Scripts live in misspelled `Trading sessons/` which S4 archives; both are skill-referenced. (A1/E3)
- **R5: fill/md reconciliation gap.** CSVs hold 111 fills/$5,852.24 vs md 65/$2,710.55 for 07-27 (2.16×). No script reconciles; S5 templates must not imply md is the record. (E2/E4)
- **R6: dead rule IDs / unmapped standing rules.** 5 dead rule IDs, 14 citations; 0/6 standing rules map to verified R-ID. Bulk citation/deletion loses rules. (E6-7, T5)

---

## 9. What this version does differently vs my v2, P2, P3, raccoon, seaglass AND hy4 — numbered

1. **E1 full scalar sweep (new).** v2 proved only overnight mismatch (T1). v3 ran both scripts on 2026-11-25 and diffed every scalar: overnight H/L/range/midpoint disagree; yesterday values match but semantics broken (startup copies prev-day into both overnight and yesterday); first-bar VWAP/SR/ADX/bar-counts are disjoint; today H/L omitted by both; midpoint cascade produces a wrong "491 ticks below midpoint" signal. v2 never did this sweep.
2. **E2 stale-literal damage ranking (new, actionable).** v2 counted ~36 literals. v3 ranks by damage: #1 `--levels` default `28621,28600` (silent wrong-answer output every run) — fix: require explicit/compute. #2 `prev_session` copy + overnight label (wrong decision scalar) — fix: split windows. #3 hardcoded 2026-07-27/28/29 mid-setup context loop (stale narrative) — fix: parameterize/remove. #4 hardcoded 2026-08-03 doc examples — fix: mark EXAMPLE/STALE. #5 session-specific time windows (digestion/hourly/mid-setup) — fix: parameterize. #6 generic `00:00`/`07:00` — keep but name semantics.
3. **E3 reachability answer (new).** Scripts are **not** reachable only through dead pointers: raccoon-coach and miniend reference them directly and `--help` exits 0 (S6 M-W1-2/3). The dead `references/operational.md` is a runbook gap, not a reachability gap.
4. **E4 reconciliation gap (new).** Neither script touches CSV/fills/profit/commission (grep exit 1). They cannot reconcile the 2.16× fill/md gap (111/$5,852.24 vs 65/$2,710.55). Reconciliation belongs to S1/S4, not query scripts.
5. **E5 order-book column decision (new).** 26-col schema confirmed; 14 extras are real/populated (M7 spot check). Recommend surfacing only 3 (`spread_bps`, `book_imbalance_0_5`, `liquidity_score_0_10`) as optional context; reject all 14 as template noise.
6. **E6 assumption break list (new, mandatory).** 10 facts mapped to v2 lines/assumptions/corrections, including my own 27→26 miscount and missing P2_S5_DATA.md.
7. **S1 landing conflict named (new).** v2 used abstract labels only. v3 maps S5 artefacts to both S1 trees and names agreements/conflicts (scripts/template node agree; fills/broker_export/prep-shape conflict). v2/raccoon/seaglass/hy4 did not do this S5-specific landing map.
8. **DB guard + read_only (new).** v2 didn't require DB identity proof. v3 requires `db_identity` and read_only for session_startup (M2 shows it opens without read_only).
9. **Cascading midpoint bug (new).** v2 reported overnight mismatch but missed the downstream: startup computes "491 ticks below midpoint" from the wrong midpoint; actual position is ~70 ticks above raccoon-overnight midpoint. (E1.3)

**Not re-proposed (ban A/B):** folder collision (A1), skill-ref removal test (A2), dead scripts (A3), EU_session=report (A4), 08-03 triple S4-owned (A5), SECTION_TEMPLATE category (A6), D-LIVE-TOOLING (A7), db_derivable+units+source_lines (A8), T1 mismatch existence (B, extended here by sweep), T2 literal count (B, extended by damage ranking), T3 TOOL-ISSUES tabulation (B), T4 schema drift (B), T5 0/6 R-ID (B), T6 field-union (B), S5-G0..G6.

---

## REVIEW

DONE: FULL-PICTURE S5 correction pass written. E1 sweep executed (both scripts, 2026-11-25) and every comparable scalar diffed. E2 stale literals listed and ranked by damage. E3/E4/E5/E6 answered. 10 sections + REVIEW.

WORK:
- Read 11 of 12 requested files (P2_S5_DATA.md missing on disk; noted). Read dispatch and all required S5/S1/S4/S6 files.
- Ran _raccoon_query.py and session_startup.py on 2026-11-25 (canonical DB) and produced scalar sweep (`sweep.py`) diffing overnight/yesterday/first-bar VWAP/SR/today H/L/session open/VWAP-at-lock/midpoint/bar counts.
- Grepped hardcoded literals in `_raccoon_query.py`; inspected DB-path/read_only/write behavior; checked skill references and reconciliation surface.
- Wrote `S5_TEMPLATES_v3_FULL.md` with E1-E6, landing map, gates, deltas, risks.

DEFERRED:
- P2_S5_DATA.md not read (file missing at named path). If it exists elsewhere, re-run E6 against it.
- Did not quantify 1-min-bar proxy error for MAE/MFE/ETD vs broker values (S5 V1 schema limit already proven).
- Did not run session_startup end-to-end except controlled temp-dir output (it writes files; used temp dir).
- S6 pointer audit not re-run (inherited M-W1-6 = 12 broken/wrong targets).
- 07-27 CSV ratio not re-run (inherited S4 M2c).

FILES:
- `TradingTools v2/pre_approved_plans/model_proposals/Proposals_S5/tinsel-alpha/S5_TEMPLATES_v3_FULL.md`

VERIFIED:
- `DESCRIBE bars_1min` (read_only, `TradingTools/data/replaydata.duckdb`) => 26 cols; NQ 2026-07-30 05:00:00→2026-11-27 18:15:00, 22984 rows; canonical DB 410,529,792 B; root stub 12,288 B. (M1)
- `_raccoon_query.py --date 2026-11-25 --instrument NQ --to 18:15` exit 0, 2406 lines. (M9)
- `session_startup.py --date 2026-11-25 --instrument NQ --daily-checks-dir C:/Users/cosmin/AppData/Local/Temp/opencode/s5_tinsel` exit 0, wrote markdown. (M9)
- Scalar sweep (`sweep.py`, read_only, same DB/date): overnight 25996.5/25830.5 (raccoon) vs 26949.5/25998.0 (startup) mismatch; yesterday value match but startup copies prev-day into overnight+prev_session; first-bar 05:00:00 O25971 H25996.5 L25968 C25983 VWAP25983.326171875; VWAP@18:15 25750.525390625 (+42.4746 ticks); today H/L 26170.25/25027.0; SR 25900/26000 vs 28621/28600. (M3/E1)
- Hardcoded literal grep on `_raccoon_query.py` => 22 matched lines (28621/28600, 2026-08-03×7, 2026-07-27/28/29 loop, session-specific windows). (M4/E2)
- DB-path/read_only/write grep => raccoon read_only=True; startup no read_only and writes to misspelled default dir. (M2)
- Skill ref grep => raccoon-coach and miniend reference both scripts. (M5/E3)
- Fill/csv/reconcile grep in both scripts => no matches. (M6/E4)
- Order-book spot check 2026-11-25 05:00:00 => populated spread/bid/ask/imbalance/liquidity/vwap_dev_bps/large_trade_count. (M7/E5)

UNCERTAIN:
- P2_S5_DATA.md missing at named path; may exist elsewhere.
- PHASE_* token count: my v2 measured 20 unique; coordinator fact states 22 tokens — may be counting occurrences vs unique.
- ETD meaning in templates remains ambiguous (inherited from v2).
- 15-sec bars existence not rechecked (granularity caveat unchanged).

NEXT:
- Coordinator resolves S1 conflict (hy4 vs seaglass on fills/broker_export paths) and confirms template filename.
- Apply S5-G3a stale-literal gate + S5-G3 DB/read_only/overnight fixes before any template merge.
- S6 fixes dead pointers (`references/operational.md`) and stale miniend schema; S5 does not.
- Human confirms D2 (remove stale defaults) and D6 (standing-rule parking vs mapping) before G4/G4b.
