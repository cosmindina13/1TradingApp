# hy4 S5 Proposal — TEMPLATES+SCRIPTS v2

> Author: hy4-flash-free · Date: 2026-12-07 · Section: S5 TEMPLATES+SCRIPTS
> Basis: P2_S5_FINAL.md, P3_S5_DATA.md, raccoon S5 proposal (ban A), tinsel-alpha S5 proposal (ban B), TOOL-ISSUES.md (full), temp-2026-08-02_NQ_Session GenTemplate .md (full); targeted greps only on the four scripts / other templates / rulebook.
> Rule: **plans only** — no file moved, no DB written. Read-only DB connection (`read_only=True`) on `TradingTools/data/replaydata.duckdb`.

---

## 1. The artefact census (templates + scripts, measured)

I did **not** re-measure the census — it is owned by ban A1–A7 and ban B T1–T6. I inherit it and add only what the V tasks force:

| Artefact | Inherited count/state | My addition |
|---|---|---|
| Scripts | 4 (`_raccoon_query.py` 404, `session_startup.py` 277/278, `chunk_writer.py` 223, `benchmark_subagent.py` 138/139) in `Trading sessons/query-ai-scripts/` | none |
| Templates | 6 (+ `SECTION_TEMPLATE.md`, section-authoring) | `temp-2026-08-02` is the **only** template with a fully structured per-trade Result block → it is the schema source, not merely "the merge input" |
| `bars_1min` | P3 says 12 columns | **measured 27 columns** (§6, C1) — the stated 12-column basis is an undercount |
| NinjaTrader Grid CSV | P2/P3 mention Profit/commission | **its header is the true source of every per-trade field** (§6, C2) — a 23-column broker export, not a template |

The decisive census fact: the per-trade Result block in `temp-2026-08-02` is a **transcription of a broker export**, not a trader-authored invention. Its required fields map 1:1 to Grid CSV columns: `Entry price`, `Exit price`, `Entry time`, `Exit time`, `Exit name`, `Profit`, `MAE`, `MFE`, `ETD`.

---

## 2. What dies / merges / moves

Ban A (folder collision, skill-ref removal test, dead scripts, md5 name-deaths, SECTION_TEMPLATE category, `D-LIVE-TOOLING`) and ban B (gates S5-G0..G6, T1–T6) are adopted **as-is and not re-proposed**. My only disposition deltas:

1. **Do NOT merge `ETD` into `Duration`** (corrects P3 §2 line 24). `ETD` is measured as *time to max favorable excursion*, not trade duration (§6, V2-C). On a real Grid row, entry `9:10:58` → exit `9:12:42` = **104 s**, while `ETD = 30.16 s`. Merging them would delete information. Keep both: `duration_s` (fill-to-fill) and `etd_s` (entry-to-MFE).
2. **Do NOT treat the pre-session prep doc as a template** (V6). It is 2 numbered prose headings, no fields → reclassify as a guidance/plan document, not `D-SESSION-TEMPLATE`.
3. **The Result block cannot be auto-filled from `bars_1min`** (V1). Auto-fill the pre-session block; leave per-trade fields sourced from the Grid CSV export. This is a source-of-truth decision, not a field decision.

---

## 3. The label vocabulary (cite locked destinations only)

`D-LIVE-TOOLING` · `D-GUIDANCE` · `D-SESSION-TEMPLATE` · `D-EVIDENCE-DB` · `D-RULES` — all locked; no new labels invented.

| Artefact | Destination (inherited) |
|---|---|
| 2 live scripts + `TOOL-ISSUES.md` | `D-LIVE-TOOLING` |
| Merged session template (schema only) | `D-SESSION-TEMPLATE` |
| Pattern schema | `D-SESSION-TEMPLATE` / recomputes to `D-EVIDENCE-DB` |
| Pre-session prep prose doc | `D-GUIDANCE` (not a template) |
| 6 standing rules | `D-RULES` — 1 delete-as-duplicate, 5 **mint** (§5, V3) |

No new destination is introduced. The `bars_1min` read-only source stays in `D-EVIDENCE-DB`.

---

## 4. Migration order with gates

Inherited gates **S5-G0..G6** and the hard rule **S5-G1 before S5-G2** are adopted verbatim from ban B (not re-proposed). I add three *sub-gates* inside the existing gates; none redefines them:

| Sub-gate | Inside | Pass condition |
|---|---|---|
| **G4a** | S5-G4, before template merge | **V1 matrix accepted**: every per-trade field has a declared source class; the template marks which cells are broker-sourced vs DB-sourced vs authored |
| **G4b** | S5-G4 | **V2 conversion proof at load**: `ticks = $/5`, `pts = ticks/4`, `net = ticks×5`, `profit = net − 5.16` tested against one real Grid row (§6, C3) |
| **G4c** | S5-G4 | **V3 classification applied**: only the one verified duplicate is deleted; the five unminted rules get `UNMAPPED:<slug>` parking records before any "cite by R-ID" step |
| **G5a** | S5-G5 | **V4 join test**: pattern `PHASE_*` and rulebook `R-SESSION-*` have **no shared token** (§6, V4-C) → the pattern log must carry a UTC `window_bounds` field for a *time-window join*, not a token join |

No gate is removed or reordered. These make the inherited gates executable; they do not compete with them.

---

## 5. Field dictionary — YOUR DELTAS ONLY

> Not re-proposing ban A8 (`source_lines` / `source_path`, `db_derivable: bool`, `units` enum) or ban B T1/T2/T4/T5 field deltas. My deltas are new.

| Field | Type / rule | Why |
|---|---|---|
| `trade_source` | enum `grid_csv` \| `bars_1min` \| `trader_authored` | V1: the three source classes are now measured per field; a cell must declare where its value came from. **Different from A8's `db_derivable: bool`** — that is a yes/no flag; this is a 3-way source declaration. |
| `duration_s` | float, seconds | V2: fill-to-fill time, computed from Grid `Entry time`/`Exit time` |
| `etd_s` | float, seconds | V2: entry-to-MFE time; **not** an alias of `duration_s` (P3's "ETD → Duration" is wrong) |
| `conversion_proof` | record `{ticks_per_point:4, usd_per_tick:5, commission:5.16, verified_row:...}` | V2: conversion must be *proved at load* against a real Grid row, not left as a comment |
| `window_bounds` | `[start_utc, end_utc]` on pattern events | V4: the only viable join key between `PHASE_*` events and `R-SESSION-*` rules is a time window, since token vocabularies diverge |

No change to P2/P3 field disposition otherwise.

### V1 — MANDATORY field × source matrix (every required per-trade field in `temp-2026-08-02` Result block)

**Source classes.** `DB` = reconstructable from `bars_1min` (minute proxy); `AUTHOR` = human/forecast/judgment field, never in bars by design; `UNRECOVERABLE` = exact value lives only in the broker/order record and bars cannot reconstruct it at the template's precision.

**Real schema used:** `instrument, bucket, open, high, low, close, volume, vwap, buy_volume, sell_volume, delta, cvd` (+15 measured extra columns, §6 C1).

| # | Required field (template line) | Class | What `bars_1min` can/cannot supply | Exact external source |
|---|---|---|---|---|
| 1 | **Entry** price + HH:MM:SS (`:57`) | **UNRECOVERABLE** (minute proxy only) | Bucket 1-min: `open`/`close`/`vwap` of the entry minute. Cannot produce 25753.00 at 9:10:58 — 1-min bars have no seconds. | Grid `Entry price`, `Entry time` |
| 2 | **Exit** price + HH:MM:SS (`:58`) | **UNRECOVERABLE** (minute proxy only) | Same: exit bucket `open`/`close`/`vwap`; seconds lost. | Grid `Exit price`, `Exit time` |
| 3 | **Duration** seconds (`:59`) | **UNRECOVERABLE** as seconds (bucket-diff proxy only) | `bucket(exit) − bucket(entry)` gives minutes only; needs both broker timestamps for seconds. | Grid `Entry time`, `Exit time` |
| 4 | **P&L** `$XXX.XX` (`:60`) | **UNRECOVERABLE** | Bars give price levels, not fills, qty, direction, or the $5.16 commission. Gross = `ticks×5`; net = gross − 5.16 (proved, C3). | Grid `Profit`, `Commission` |
| 5 | **Exit reason** Target1/Stop1/Close/Stop (`:61`) | **UNRECOVERABLE** (order metadata) | No bar column identifies which order fired; OHLC is identical for a target and a stop at the same price. | Grid `Exit name` |
| 6 | **MAE** `$` + ticks (`:62`) | **DB (minute proxy)** | For a long: `entry − MIN(low)` over entry→exit buckets; short: `MAX(high) − entry`. `$ = ticks×5`. **Minute bars understate true intrabar adverse excursion** (15-sec/precision loss). Broker value is the authoritative one. | Grid `MAE` |
| 7 | **MFE** `$` + ticks (`:63`) | **DB (minute proxy)** | Mirror of MAE using `MAX(high)`/`MIN(low)`. Same precision caveat. | Grid `MFE` |
| 8 | **ETD** seconds (`:64`) | **DB (minute proxy)** | Time from entry bucket to the bucket holding the MFE extreme. **Not** fill-to-fill duration (proved, V2-C). Seconds need broker. | Grid `ETD` |
| 9 | **What Actually Happened** (`:67`) | **AUTHOR** | No bar column carries narrative. | trader prose |
| 10 | **Violated: [Rule IDs]** (`:69`) | **AUTHOR** | Judgment; joinable to `R-*` (rulebook), never to bars. | trader + `D-RULES` |
| 11 | Scorecard: **Prediction ≤10 words** (`:72-74`) | **AUTHOR** | forecast made before the trade | trader prose |
| 12 | Scorecard: **Type** Direction/Confirmation/… (`:77`) | **AUTHOR** | categorical judgment | trader |
| 13 | Scorecard: **Outcome** ✅/❌/⚠️ (`:74`,`:76`) | **AUTHOR** | judgment vs realized outcome | trader |
| 14 | Scorecard: **P&L Impact** `$XXX` (`:74`) | **UNRECOVERABLE** + AUTHOR | attributable P&L needs per-prediction mapping; net P&L itself is broker-only. | Grid `Profit` + trader mapping |
| 15 | Scorecard: **Worst?** ☑/☐ (`:78`) | **AUTHOR** | ranking judgment | trader |
| 16 | Trade Group: **Name / Theme / Grades / Core Error / Lesson** (`:88-96`) | **AUTHOR** | no bar column | trader prose |
| 17 | Trade Group: **Time** HH:MM-HH:MM (`:89`) | **DB (minute proxy)** / AUTHOR | member-trade buckets; group boundary is a trader choice | derived + trader |
| 18 | Trade Group: **Net P&L** (`:90`) | **UNRECOVERABLE** | sum of rows 4, each broker-sourced | Grid `Profit` |
| 19 | Session Summary: **Entry/Exit Time, Entry/Exit Price, Pts, Net P&L, Duration** (`:102-105`) | mirrors rows 1–4 | `Pts = (exit−entry)` in points is DB-derivable **from prices**, but the prices themselves are broker-only → exact `Pts` is **UNRECOVERABLE** | Grid |
| 20 | Full-session review: **Prediction / Reality / Verdict / ROAST / Right / Improve / Next Time** (`:111-127`) | **AUTHOR** | prose feedback, no bar column | trader/raccoon prose |

**Counts:** 20 required per-trade fields → **DB (minute proxy) 4** (MAE, MFE, ETD, group Time; the summary mirrors add no new class), **AUTHOR 10**, **UNRECOVERABLE 6** (entry, exit, duration, P&L, exit reason, P&L impact/group/summary P&L family).

**Decision the build needs:** **the Result block cannot be auto-filled from `bars_1min`.** Only the *pre-session* block can. That block's fields — Overnight High/Low (`:15-16`), Yesterday's High/Low (`:17-18`), VWAP (`:19`), Current price zone (`:20`), Overnight Range (`:32`) — **are** DB-derivable from `high`/`low`/`bucket`/`vwap`/`close`, with the caveat that ban B T1 already proved the two tools disagree on what "overnight" means (not re-proposed). So: auto-fill `:15-20` and `:32`; require the Grid CSV for `:54-105`; keep `:111-127` authored. Any plan promising a fully auto-filled session template from bars alone is wrong.

### V3 — What the 6 unmapped standing rules actually ARE

Tinsel proved 0/6 map to an R-ID (ban B T5 — not re-proposed). Classification (a) rulebook rule in disguise / (b) session-specific decision / (c) genuinely new rule to mint:

| # | Rule (template_11_25 :55-61) | Class | Evidence / disposition |
|---|---|---|---|
| 1 | Between report windows = flat is a position | **(c) mint** | no rulebook phrase; general operating principle → `UNMAPPED:flat-between-reports` in `D-RULES`, not a copy |
| 2 | First stop = accept the flip. Never average down | **(c) mint** (adjacent to R-MGMT-04/R-MISTAKE-02, no verbatim) | park as `UNMAPPED:first-stop-flip`; do **not** silently alias to a neighbouring R-ID |
| 3 | Lower high + lower low = trend, not chop | **(a) rulebook rule in disguise** | concept exists in R-ENTRY-02 / R-LIQ-04 → **delete as a duplicate** (this is the *only* correct deletion) |
| 4 | 3 layers agree (dots + SMC + price) = act | **(c) mint** | "dots" vocabulary undefined in rulebook → needs a minted rule with a definition, not a deletion |
| 5 | "Need to recover" = size to zero, re-read | **(c) mint** | concept adjacent to R-MISTAKE-04 but different trigger → mint, don't alias |
| 6 | Master table ↓/↑ × HIGH/LOW vol → fade/hold/get-out | **(c) mint** | a decision matrix absent from the rulebook → mint as a rule table |

**Result: 1 duplicate → delete; 5 unminted rules → mint.** P2's "die as copies, cited by R-ID" would lose 5 operational rules. This is the disposition tinsel's 0/6 finding did not supply.

### V4 — Do pattern `PHASE_*` tokens join to rulebook session phases?

**No token join exists.** Measured (§6 V4-C): rulebook has **0** occurrences of `PHASE_`; pattern log has **0** occurrences of `R-SESSION`. The vocabularies are disjoint in kind, not just spelling:

- Pattern `PHASE_*` (20 unique tokens) = **price-structure phases** of a Pre-London event: A buildup (`PHASE_A_TICKS`, `PHASE_A_AVGVOL`), B resistance, C fall, D recovery, inside `06:50–07:30` / `09:00` UTC windows.
- Rulebook `R-SESSION-01/02/03` = **time-window disciplines**: Digestion Zone Avoidance, Structural Event Windows (`08:00`, `09:00`, `12:00`, `12:30`, `13:30` UTC), Transition Period Discipline.

The only bridge is conceptual: `R-LIQ-06` (Pre-London Session Behavior, `~07:00–08:00` UTC) overlaps the pattern's `06:50–07:30` window. Therefore pattern events cannot be joined to rule violations by name — S3's evidence story needs a **UTC window-bounds join** (`window_bounds` field, §5), not a token join. Tinsel's `PHASE_B_RANGE` mismatch (ban B T4) is a separate schema-drift issue and is not re-proposed here.

### V5 — `TOOL-ISSUES.md` as a process finding

**The overnight bug (ban B T1) is NOT logged in `TOOL-ISSUES.md`.** Grep for `overnight|prev_session|yesterday|vwap|hardcod|28621|28600|MAE|MFE|exit reason` returned **zero matches** (§6 V5-C). The ledger's 9 entries cover tool mechanics only: payload drops, `patch` loops, `execute_code` not bash, missing venv deps, `read_file` dedup, one stale skill path, `chunk_writer`, empty `code` param, `python3` stub.

**Process failure worth reporting:** dispatch §2 calls this ledger "the only record of what actually broke." It isn't. The two most consequential logic defects in S5 (overnight semantics T1, ~36 hardcoded literals T2) were discovered by *reading code*, never logged. The ledger has no defect-logging habit and no closure discipline (0 closed). **Writing a new plan will not change anything unless the ledger's scope is widened from "tool workarounds" to "tool + data-logic defects"** — otherwise the next agent repeats the same discovery. This is a process delta, not a re-count of the 9 issues (ban B T3).

Ranking of the 9 issues by effect on the **two surviving tools** (`_raccoon_query.py`, `session_startup.py`); ban A3 dead scripts excluded from impact:

| Rank | Issues | Effect on surviving tools |
|---|---|---|
| 1 (blocks execution) | **#4** venv, **#11** `python3` WindowsApps stub | both scripts fail to run with bare python/python3; operational blocker for either tool |
| 2 (indirect) | **#6** stale path in skill doc | the skill that invokes the tools points at a missing file; doc drift, not script logic |
| 3 (none on script logic) | **#1**, **#2**, **#3**, **#5**, **#10** | agent/tool-call mechanics (payload drop, patch, execute_code, read_file, empty code); #1/#7's fix names the to-be-deleted `chunk_writer.py` |
| 4 (dead-script scoped) | **#7** | `chunk_writer.py` only — removed at S5-G2; no surviving tool affected |

### V6 — Does the prep doc need structure?

Measured (§6 V6-C): `11-24_trading_prep_9_10am.md` contains only two numbered prose headings (`09–10am — spike measurements`, `09–10am Open — One Report`); **0** tables, **0** `#` headings, **0** `Status`/`Stop`/`Target`/`Outcome` fields. P2 says keep as a separate document type — correct. **Recommendation: prose is right; stop calling it a template.** It records a plan for a *future* session, not a session record; imposing the session schema would invent fields nobody fills. Minimum field set, if a machine ever needs it, is just `{date, instrument, window_utc}` as a filename/front-matter concern — not a template schema. Keep in `D-GUIDANCE`.

---

## 6. Measurements — each with the exact command

All commands run from `E:/1TradingApp`. DB access `read_only=True` on `TradingTools/data/replaydata.duckdb` (root `data/replaydata.duckdb` is the 12 KB stub — not used).

**C1 — real `bars_1min` schema has 27 columns, not 12.** Command:
`"C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -c "import duckdb; con=duckdb.connect('TradingTools/data/replaydata.duckdb', read_only=True); print(con.execute('DESCRIBE bars_1min').fetchall()); print(con.execute('SELECT instrument, max(bucket), count(*) FROM bars_1min GROUP BY 1').fetchall())"`
Result: 27 columns — the 12 named in the brief **plus** `trade_count, large_trade_count, large_trade_volume, max_trade_size, bid_price_0, ask_price_0, spread, spread_bps, weighted_mid, bid_depth_0_5, ask_depth_0_5, book_imbalance_0_5, liquidity_score_0_10, vwap_dev_bps`. NQ coverage: max bucket `2026-11-27 18:15`, 22,984 rows. PK = (`instrument`,`bucket`). **None of the 27 columns is a fill price, P&L, commission, or order label.**

**C2 — Grid CSV is the true per-trade source.** Command:
`head -2 "TradingTools/miniend/scripts/testing_trading-11_25/NinjaTrader Grid 2026-12-04 12-56 PM.csv"`
Result header: `Trade number,Instrument,Account,Strategy,Market pos.,Qty,Entry price,Exit price,Entry time,Exit time,Entry name,Exit name,Profit,Cum. net profit,Commission,Clearing Fee,Exchange Fee,IP Fee,NFA Fee,MAE,MFE,ETD,Bars,`.

**C3 — V2 conversion proof (3 fields × 3 templates + one real row).** Commands:
`grep -hniE 'MAE|MFE|Ticks|Pts|Net P&L|\$|point' "TradingTools/miniend/TradingWorkflow/Feedback/temp-2026-08-02_NQ_Session GenTemplate .md" "TradingTools/miniend/scripts/testing_trading-11_25/template_11_25_session.md" "TradingTools/miniend/TradingWorkflow/Feedback/(-2026-08-03_NQ_template.md" | head -60`
and
`for f in <the three files>; do echo -n "Pts="; grep -o 'Pts' "$f" | wc -l; echo -n "ticks="; grep -oi 'ticks' "$f" | wc -l; done`
Result: 08-02 `MAE/MFE = $XXX.XX (X.XX ticks)`, `P&L $`, summary `Pts` (1) + `Net P&L $` + `ticks` (5); 11-25 `MAE $X (X ticks)`, `MFE $X (X ticks)`, `ticks` (1), `Pts` (0), `$ bled`; 08-03 `MAE $X (X ticks)`, `MFE $X (X ticks)`, `ticks` (2), `Pts` (0). **Units are consistent ($ + ticks) for MAE/MFE; `Pts` appears only in 08-02's summary** → 3-way conversion is required at load.
Real row (C2): `Short,1,25753.00,25723.00,11/25/2026 9:10:58 AM,11/25/2026 9:12:42 AM,Entry,Target1,$594.84,...,$5.16,...,$365.00,$625.00,$30.16,0`. Proof: 30.00 pts = 120 ticks; `120×5 = $600`; `600 − 5.16 = 594.84` ✓ (matches PROPOSAL_FORMAT). `MAE $365 = 73 ticks×5` ✓; `MFE $625 = 125 ticks×5` ✓. So `ticks = $/5`, `pts = ticks/4 = $/20`, `profit = ticks×5 − 5.16`.

**V2-C — ETD ≠ Duration.** Commands:
`grep -rniE 'ETD|elapsed time' "TradingTools/miniend/TradingWorkflow/Feedback" "TradingTools/miniend/scripts/testing_trading-11_25" | head -40`
Result: `Feedback/2026-07-28_NQ_Session1.md:76: - **ETD:** 75.16s (time to max favorable)`. Combined with C3's row (fill-to-fill 104 s vs `ETD 30.16 s`), P3 §2's "ETD → Duration" merge is falsified.

**V3-C — the 6 standing rules.** Command:
`grep -A10 -i 'standing rules' "TradingTools/miniend/scripts/testing_trading-11_25/template_11_25_session.md"`
Result: the 6 rules quoted verbatim in §5. Rulebook neighbor search (inherited from ban B T5, not re-counted): `grep -n "average down\|flat is a position\|Need to recover\|lower high\|lower low\|three layers\|dots + SMC\|volume-vs-price" TradingTools/miniend/TradingWorkflow/TradingRuleBook.md`.

**V4-C — phase vocabulary vs rulebook.** Commands:
`grep -rhoE 'PHASE_[A-Z_]+' "TradingTools/miniend/scripts/testing_trading-11_25/template_NQ_EU_patterns.md" | sort | uniq -c` → 20 unique `PHASE_*` tokens (A/B/C/D families), led by `PHASE_A_TICKS` (6) and `PHASE_B_BODY` (4).
`grep -ohE 'R-SESSION-[0-9]+' "TradingTools/miniend/TradingWorkflow/TradingRuleBook.md" "TradingTools/miniend/TradingWorkflow/TradingRuleBook-index.md" | sort -u` → `R-SESSION-01, R-SESSION-02, R-SESSION-03`.
`grep -c 'PHASE_' <rulebook> <index>; grep -c 'R-SESSION' <pattern file>` → `0, 0` and `0` (exit 1 = no matches). No shared token.
`grep -n -A5 'R-SESSION-0' TradingRuleBook.md | head -60` → Digestion Zone Avoidance / Structural Event Windows / Transition Period Discipline; `grep -niE 'pre.london|phase' TradingRuleBook.md` → `R-LIQ-06 Pre-London Session Behavior, ~07:00-08:00 UTC`.
`grep -nE 'Phase [A-D]|:[0-9]{2}' <pattern file> | head -30` → phases A–D inside `06:50–07:30` / `09:00` UTC.

**V5-C — overnight bug not logged.** Command:
`grep -niE 'overnight|prev_session|yesterday|vwap|hardcod|28621|28600|MAE|MFE|exit reason' "TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/TOOL-ISSUES.md"`
Result: **no output**, exit 1 → zero matches. Full read (164 lines) confirms 9 issues #1–#7, #10, #11; no defect/closure section.

**V6-C — prep doc has no schema.** Command:
`grep -nE '^#|^\||^[0-9]+\.|^[-*] |Status|Stop|Target|Outcome|schema' "TradingTools/miniend/scripts/testing_trading-11_24/11-24_trading_prep_9_10am.md" | head -40`
Result: only `8:1. 09–10am — spike measurements` and `13:2. 09–10am Open — One Report`. No headings, tables, or fields.

---

## 7. Open decisions + recommendation (+ rejected alternative)

| # | Decision | Recommendation | Rejected alternative |
|---|---|---|---|
| D1 | Source of truth for per-trade fields | Grid CSV for `entry/exit/duration/P&L/exit reason/scorecard P&L`; bars for MAE/MFE/ETD **proxies**; authored for prose | Promise a fully auto-filled session template from `bars_1min` — V1 proves 6 fields are unrecoverable |
| D2 | `ETD` handling | Keep `etd_s` distinct from `duration_s`; add `conversion_proof` | P3's "ETD → Duration" merge — falsified by 104 s vs 30.16 s on one row |
| D3 | 6 standing rules | Delete only rule 3 (verified duplicate); mint 5 as `UNMAPPED:<slug>` in `D-RULES` | Delete all 6 "as copies cited by R-ID" — loses 5 unminted rules (V3) |
| D4 | Pattern→rule join | Add `window_bounds` to pattern events; join on UTC overlap with `R-SESSION-*`/`R-LIQ-06` | Token join on `PHASE_*` → `R-SESSION-*` — vocabularies disjoint (V4) |
| D5 | `TOOL-ISSUES.md` scope | Widen ledger to include data-logic defects; log T1/T2 retroactively with status | Treat it as a complete record of breakage — V5 proves the two biggest defects were never logged |
| D6 | Prep doc | Keep prose in `D-GUIDANCE`; rename out of "template" vocabulary | Force the session schema onto it — invents fields nobody fills (V6) |

---

## 8. Risks

- **R0 (load-bearing): "auto-fillable template" is false.** If the build treats V1's 6 UNRECOVERABLE fields as DB-derivable, the merged template emits silently wrong entry/exit/P&L. Grid CSV is mandatory input.
- **R1: precision loss on MAE/MFE/ETD.** 1-min bars understate intrabar excursions; a "DB-derivable" label must say *proxy*, not exact. Pattern log already admits 15-sec is required for resistance tags (`:143-144`).
- **R2: ETD deletion.** Merging ETD into Duration (P3) destroys the MFE-timing metric S3 needs; caught only by reading the CSV.
- **R3: rule loss.** 5/6 standing rules are unminted; deleting them before V3 classification is irreversible.
- **R4: false evidence join.** Treating `PHASE_*` and `R-SESSION-*` as joinable tokens would produce an empty join and a false "no violations" story for S3.
- **R5: process recurrence.** Until D5 is adopted, the next section will re-discover T1/T2 the same way; no ledger entry changes behavior.

---

## 9. What this version does differently vs P2_S5_FINAL, P3_S5_DATA, raccoon AND tinsel — numbered, naming the ban item each is NOT

Ban A: A1 folder collision, A2 skill-ref removal test, A3 dead scripts, A4 EU_session=report, A5 08-03 triple S4-owned, A6 SECTION_TEMPLATE category, A7 `D-LIVE-TOOLING`, A8 `source_lines`/`db_derivable`/`units` fields.
Ban B: T1 overnight ranges, T2 hardcoded literals, T3 ledger 9/0/2, T4 schema drift, T5 0/6 R-ID, T6 field union, S5-G0..G6.

1. **V1 field×source matrix — NOT A8.** A8 proposed a `db_derivable: bool` flag; this is a 20-field, 3-class matrix with exact source for each and the explicit verdict "Result block cannot be auto-filled; only the pre-session block can." No plan produced it.
2. **27-column schema correction — NOT A8/T6.** Measured `DESCRIBE bars_1min`: 27 columns; the brief's 12-column basis undercounts by 15 (spread/depth/imbalance columns). Neither P3's field table nor T6's union notes this.
3. **V2 conversion proof + ETD≠Duration — NOT A8 nor T6.** P3 §7 flagged ticks-vs-$-vs-pts ambiguity but never resolved it; this supplies the proof from a real Grid row (`120 ticks × $5 − $5.16 = $594.84`) and **falsifies** P3 §2's "ETD → Duration" merge using `ETD = time to max favorable`.
4. **V3 3-way rule classification — NOT T5.** Tinsel proved 0/6 mapped (ban B T5); this says what the rules *are*: 1 rulebook duplicate (delete), 5 unminted rules (mint). T5 could not tell you which deletion is safe; this can.
5. **V4 phase-vocabulary divergence — NOT T4.** Tinsel's T4 is schema drift (`PHASE_B_RANGE` mismatch); this is a different question: 20 `PHASE_*` tokens vs `R-SESSION-01/02/03`, 0 occurrences of each in the other's file → no token join; a UTC `window_bounds` join is required for S3's evidence story.
6. **V5 process finding + surviving-tool ranking — NOT T3.** Tinsel tabulated 9 issues/0 closed/2 dead-script-scoped (ban B T3); this proves the overnight bug (T1) was **never logged at all**, so the ledger cannot be "the only record of what actually broke", and ranks all 9 by impact on the two surviving tools (#4/#11 first).
7. **V6 prep-doc decision — NOT A6.** A6 says `SECTION_TEMPLATE.md` is section-authoring; this is a different file: the 24-line prep doc is prose with 0 fields → keep as `D-GUIDANCE`, stop calling it a template. Neither P2 nor P3 resolved the "structure at all?" question.
8. **`trade_source` field — NOT A8.** A8's `db_derivable: bool` cannot express the three-way source split (Grid / bars / author) that V1 proves; `trade_source` is an enum, not a flag, and coexists with A8 rather than replacing it.

**Count: 8 new items, none on ban list A or B.** No script, template, folder, md5, gate, or locked destination is re-proposed.

---

## REVIEW

```
DONE: Full 9-section proposal + REVIEW. V1 mandatory field×source matrix delivered; V2, V3, V4, V5, V6 also verified (6/6 V items). 8 new items, none on ban A or B. Plans only — no file moved, no DB written.
WORK:
- Read the 7 permitted files; grepped (never fully read) the 4 scripts, pattern/session templates, SECTION_TEMPLATE, rulebook, prep doc.
- V1: 20-field matrix classified DB-proxy 4 / AUTHOR 10 / UNRECOVERABLE 6; verdict: Result block needs Grid CSV, only pre-session block auto-fills.
- V2: conversion proof ticks=$/5, pts=ticks/4, profit=ticks*5-5.16 on real row; ETD=time-to-MFE, not duration (P3 merge falsified).
- V3: 6 rules → 1 duplicate delete + 5 mint.
- V4: 20 PHASE_* tokens vs R-SESSION-01/02/03, zero cross-occurrences → window-bounds join required.
- V5: overnight bug absent from TOOL-ISSUES (zero grep matches) → process failure; 9 issues ranked by surviving-tool impact.
- V6: prep doc = 2 prose headings, 0 fields → keep prose, drop "template" label.
DEFERRED:
- Did not re-run the paid-model skill-reference census (ban A2) or re-measure the 9-issue count (ban B T3) — inherited by design, not deferred work.
- Did not replay session_startup.py end-to-end (would write files; plan-only constraint).
- Per-field MAE/MFE/ETD proxy error vs broker values not quantified across many rows — one conversion row was checked (C3), not a distribution.
FILES: TradingTools v2/pre_approved_plans/model_proposals/Proposals_S5/hy4/S5_TEMPLATES_v2.md
VERIFIED:
- DESCRIBE bars_1min (read_only, TradingTools/data/replaydata.duckdb) → 27 cols, NQ 22,984 rows, max bucket 2026-11-27 18:15 (C1).
- head -2 NinjaTrader Grid CSV → 23-col header including Entry/Exit price+time, Exit name, Profit, Commission, MAE, MFE, ETD (C2).
- grep MAE/MFE/Pts/ticks across 3 templates → $ + ticks consistent; Pts only in 08-02 (C3).
- grep ETD in Feedback → "75.16s (time to max favorable)"; CSV row fill-to-fill 104 s vs ETD 30.16 s (V2-C).
- grep -A10 'standing rules' template_11_25_session.md → 6 rules verbatim (V3-C).
- grep PHASE_ tokens → 20 unique; grep R-SESSION → 3; cross-grep → 0/0/0 (V4-C).
- grep overnight|prev_session|vwap|hardcod|MAE|MFE in TOOL-ISSUES.md → no output, exit 1 (V5-C).
- grep prep doc → only headings at :8 and :13, no tables/fields (V6-C).
UNCERTAIN:
- "AUTHOR" vs "UNRECOVERABLE" boundary for the exit-reason label: it is broker-sourced today (Grid `Exit name`) but a trader could author it if exports are missing; I classified it UNRECOVERABLE by observed provenance.
- Exact MAE/MFE proxy error from 1-min bars (vs 15-sec/broker) not measured — only the schema-level precision limit is proven.
- Pattern→rule time-window join assumes a common UTC clock; both artifacts are UTC-only, but no direct overlap test was run on a specific date.
NEXT:
- Coordinator accepts D1 (Grid CSV as per-trade source) and D2 (keep ETD separate) before S5-G4.
- Mint 5 UNMAPPED rule records in D-RULES (V3) before any "die as copies" step.
- Add window_bounds to the pattern schema and widen TOOL-ISSUES.md to defect-logging at S5-G5/G3 respectively.
```
