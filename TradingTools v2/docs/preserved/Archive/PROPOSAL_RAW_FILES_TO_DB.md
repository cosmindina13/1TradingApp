# PROPOSAL — Raw files & prompts → session MD fragments → reviewed JSON → DB
## Update 4/5 answer + Trading PRODUCTION completion plan (2026-12-10, PLAN ONLY)

Status: proposal, no code/data changed. Builds directly in `TradingTools v2/`
(canonical home resolved 2026-12-10); v1 miniend stays untouched archive until
v2 proves out. Companion measured docs: `EXPANSION_PLAN.md`, `MASTER_BUILD_PLAN.md`,
`Trading PRODUCTION/we_forgot_etl/SCRIBE_AND_1126_INTEGRATION.md`.

---

## 1. Answers first (Update 4 Q1–Q6, Update 5)

**Q1 Common session interactions = 2 templates.** Keep exactly two live block
kinds for in-session work, both already in `scribe_pro_prompt.md` (origin T1):
observation (`### 🕕 {{time}} UTC — Observation logged`) and prediction
(`### Prediction #{{N}} — {{time}} UTC ({{window}})`). Changes to make once, at
T1: prediction ≤15 words (was ≤10); drop templated support-level filler from
 rationale; Window falls back to main sections (7–9am, 9–10am…) when unknown;
Lock is a range for multi-trade feedback, e.g. `07:07–07:13 (6 trades)`;
Window/Lock/Source are **validated non-empty in the brief builder (code)**,
never left to prose. Multi-trade observation = same observation template with
a Lock range + trade-id list, not a third template.

**Q2 Undocumented feedback — do NOT just chuck it in a table.** Use a landing
zone with a promotion path: every unfiled block is stored verbatim in an
`unclassified_blocks` table/fragment kind `unfiled` (full text, session date
or NULL, source file, sha256, created_at). A script first tries to classify by
heading/template match; anything that matches nothing PREDICTION/OBSERVATION/
TRADE/LESSON stays verbatim-queryable there forever — never forced into a
typed schema, never lost. Owner/Hermes promotes it later by re-filing it as a
typed fragment; the verbatim row remains as provenance. This is the
quarantine pattern, not a junk drawer: landing is automatic, promotion is a
deliberate act.

**Q3 Is 11-26 organised enough for DB? Structure yes, content no — regenerate,
don't import as-is.** Measured: `2026-11-26_NQ_EU.md` (465 lines) has clean
sections (Pre-Session, Phase Schedule, Predictions, 📊 Trades 40 rows,
Session Summary +$3,518.56/40/62.5%, 📦 Lessons) and its trade table sums
correctly — but P&L cells mix 4 formats (`+$209.84`, `-$515.16`, `$174.84`,
`($245.16)`), the 6-column table drops MAE/MFE/ETD/grade/rules that the CSV
and the ETL 21-column row carry, Prediction #1/#2 both say 06:55 while #1's
body locks 06:48, and several observations are empty placeholders
(`Lock: 06:55 / User's read: "N/A"`, repeated `POST-SESSION` blocks).
Disposition: 11-26 is the **golden prototype** — regenerate its trade table
from CSV via the one parser, salvage its ~17 observations (locked reads +
user words are the irreplaceable evidence), flag placeholders, drop nothing
silently (unmatched → Q2 landing zone).

**Q4 Pipeline order / who runs scripts — hybrid, script-first (cost rule).**
Neither pure option. Rule: *scripts whose output is a file/template Bonsai
only fills run Python-side before dispatch (zero model turns, fail-fast);
scripts whose output text Bonsai must read creatively run Bonsai-side.*
Concretely by mode: `--raw` unchanged (Bonsai queries locked bars itself —
that is perception, §3); `--inbox` scripts attach verified numbers
Python-side, Bonsai (bulk profile) only transcribes Hermes' conclusions;
`--auto-grid` the trader/CSV script builds the trade fragment itself
Python-side — Bonsai is not needed for trade rows at all. "Both run whatever
they like" is rejected: non-deterministic, burns Bonsai context on mechanics,
and a mid-chain failure can leave a partial filing. A Python-side run that
fails costs a free rerun and never dispatches; a Bonsai-side failure costs a
27B turn per retry inside its 3-tool-call budget. Main model never runs
mechanics inline during trading — that is the failure scribe was built to
kill (~24–26 turns saved, ~78%, measured 11-26).

**Q5 Transfer MD → DB mechanism.** Typed fragments → ONE reviewed JSON →
`commit_trades.py` (idempotent `--replace` per session). Fragments are the
live write (already landed in `scribe_pro.py`: `journal/<date>/<HHMMSS>_<kind>.md`,
append-only, never patches the day file); the day MD is **rendered one-way**
from fragments at block close (Production P3.4, still HOLD). DB import parses
fragments (machine header + body, §4), not the rendered prose — so the fragile
MD→JSON scrape of the old Trading_Index becomes unnecessary. The rendered MD
is for humans; fragments+JSON are for the DB. `csv_to_index_md.py --commit`
is deprecated: it bypasses the review gate.

**Q6 Split 11-26's one file into 3?** Logically yes, physically no manual
split. One session = a folder of typed fragments (`prediction`, `observation`,
`trade`-table, `lesson`, `unfiled`), each block one file — the renderer
assembles the single human day file (Pre-Session → Phase Schedule →
Predictions → 📊 Trades → Summary → 📦 Lessons) so you still read one report.
Splitting into 3 hand-edited files would recreate the hand-building pain.
Each fragment carries a small machine header (kind, date, lock, window,
source, trade-ids) above the unchanged human template body — scripts parse
the header, humans read the body. Nothing about the visible report changes.

**Update 5:** Restructure scribe? Yes — later, along existing seams (probe /
brief builders / auto-grid / fragment staging), behind an unchanged CLI
(`--raw/--inbox/--auto-grid/--probe` signatures identical), and retire
`scribe_bridge.py` v0 in the same pass. Scripts maximally, Bonsai creative
only? Yes — that is §3's division. JSON before DB? Split it: **archaic** as
mid-chain transport (two historical JSON schemas feeding one DB — remove);
**necessary** as the single review-gate artifact immediately before commit.
Break scribe first or scripts first? **Scripts first** — breaking scribe
before a script chain exists risks the live workflow for zero gain.

---

## 2. What we must be aware of (measured traps, not opinions)

| Trap | Measured fact | Consequence for the build |
|---|---|---|
| BST→UTC phantom conversion | `parse_grid_csv.py:30,48-52` subtracts 1h assuming BST; `csv_to_index_md.py:103,229` (the one parser, P0.2) says timestamps already UTC, keep as-is. 11-26 CSV trade #1 `6:57:18 AM` == report `06:57:18 UTC` exactly | **No conversion in new pipeline.** parse_grid_csv's shift is a legacy bug — applying it invents a 1-hour error on every trade. Raw CSV never reaches DB; parser emits ISO UTC dicts, DB stores those |
| Two perf.db truths | v1 `TradingTools/data/perf.db` today: 9 sessions / 82 trades. v2 copy: 484 trades / 15 sessions (loop_state, count RESOLVED=484) vs plan claim 504 / $22,374.36 — 20-trade gap (2026-08-03 in DB, not in index) unexplained | Census reconciliation (§6 Ph.4) must name or fix the gap in writing before bulk; never quote either number as truth until then |
| 11-26 CSVs are Dec exports | 3 Grid CSVs exported 2026-12-07/08, 6+21+14=41 rows overlapping, session is 2026-11-26, report has 40 trades | Entry-date parsed in Python (filename = export time, never session date); date-mismatched rows → `HELD`, not filed (LIMITATIONS #1) |
| Dedupe keys disagree | scribe auto_grid stages by trade number / entry time; ETL `csv_to_index_md` fingerprints `(entry_time, entry_price, exit_price, direction)`; LIMITATIONS #2 proposes `(Entry time, Entry price)` | One key only: the ETL 4-field fingerprint. Trade numbers renumber per export. Shared exits exist (trades 38–40 all exit 10:17:52) — never key on exit |
| Scribe writes fragments, nothing renders them | Fragment mode landed (`.bak-pre-fragment`); renderer = P3.4 HOLD; 11-26 day file is the older in-place generation | Two generations coexist — renderer is on the critical path, not polish |
| Production gates blocked on YOU | 11/16 DONE; HOLD P2.3 + P3.1 (issue #13: your formal trade format), P3.2 (your evidence→DB hold), P3.4 (needs P3.1), P4.2 (rollback unproven + ~77-gate coverage audit owed) | §6 Ph.1 (format sign-off) is the single decision that unblocks the chain; this proposal does not lift P3.2 or authorise any delete |
| Definitions still unfrozen | Delta (depth cols audit constant — may be no true delta data), key-levels choice, What-Actually-Happened thresholds (~15 of 24 measurements scriptable, each needs a frozen definition), MFI/OBV 15s averaged 1–2min alignment, rule taxonomy (rules under revision) | Script the mechanical shell now; freeze definitions before promising those numbers. Overall scriptability 5/10 as a system; drops to 3–4 once definitions freeze |
| Bonsai trust limits | 3-tool-call budget + no-future-bars are prompt-level, not harness-enforced (LIMITATIONS #5); `[subjective-unproven]` tags leak into prose; profiles: `thinking` for `--raw`, `bulk` (~59s) for `--inbox/auto-grid` | Verification ladder stays the backstop: `--probe` fingerprint `b12178-03ec60072`, `--dry-run` before dispatch, grep uniqueness + P&L==`Cum. net profit` after filing |
| Toolchain footguns | Pipeline must run under `E:/1TradingApp/.venv/Scripts/python.exe` (pyvsmc only there); bare `python3` on this host is a broken WindowsApps alias (exit 126, measured today) | Every command in §6 pins the venv python explicitly |
| Session isolation | Session folders inherit RULES/DOCTRINES only, never records | Carried-forward rules → DB + Lessons, **not** passed day-to-day as text (your Notes ruling) |
| Old-format value is real but narrow | FORMAT_FILTER: NEW (11-26) dropped Risk plan, Scenario Trigger/Action table, Rules checked, PARTIAL outcome, capture rate, Rules-to-drill — all present in 08-10 EU/MID templates | The one-format union (§6 Ph.1) imports these six; Feedback-era bloat (per-trade cards ~35 lines, ROAST blocks) stays dropped |

---

## 3. How it works today (so the proposal changes only what's broken)

**Scribe v1** (`miniend/scripts/scribe_v1/scribe_pro.py`, ~290 lines, 4 modes):
Hermes writes a tiny brief → Bonsai 27B (`-t file,terminal`, 3 calls) queries
locked tape or reads staged rows → files ONE fragment. Python owns: server
probe/auto-start, `--lock` no-future-bars, dedupe staging, `--dry-run`,
state files (now under `<session>/.scribe/`). Bonsai never touches DB/deletes.
Modes: `--raw "words" --lock HH:MM` (Bonsai queries `_raccoon_query.py` +
OBV/MFI, deduces, files prediction); `--inbox file --lock POST-SESSION`
(Hermes-verified conclusions, Bonsai transcribes verbatim); `--auto-grid`
(Python dedupes newest Grid CSV, Bonsai files new trade rows; repeat = free
no-op exit 0). Templates in `scribe_pro_prompt.md` are byte-stable.

**"Finally some quality" ETL** (`TradingTools/etl/trades_report/`, copies in
v2): `csv_to_index_md.py` (936 lines, the formatting prototype: parse (timestamps already UTC — NO conversion; see BST trap below),
`clean_money` handles `($615.16)`, enrich exit quality from 15-sec bars,
fingerprint-merge into `Trading_Index.md` preserving manual grades/notes) →
`migrate_index_md.py` (MD→JSON) → `review_trades.py` (review gate) →
`commit_trades.py` → perf.db. Known duplication: `auto_grid()` re-parses what
`csv_to_index_md` already parses better (21-col row vs scribe's 6-col), and
`csv_to_index_md --commit` bypasses the review gate. P0.2 already ruled:
**one CSV parser only — `csv_to_index_md`**.

**Trading PRODUCTION** provides the frozen frame this lands inside: pinned DB
roots (P0.1), copied/separated v2 tree (P1.x), tree freeze + `record_class`/
`source_layer` on every row (P2.4), frozen 8-section template + 32-rule
namespace (P3.3 DONE). The union format must land *inside* P3.3, not beside it.

---

## 4. Target pipeline: raw files & prompts → DB (the whole process)

```
RAW INPUTS (per session folder, .scribe/ holds state — never in templates)
  NinjaTrader Grid CSV (22 cols: MAE/MFE/ETD precomputed; Entry time is truth)
  user words / Hermes inbox note        scribe_pro_prompt.md  (T1 templates)
  trade-analysis.md (T2 model)          session template      (T3 origins)
  replaydata.duckdb bars (15s/1min)     news_sentiment.duckdb (stored daily)
        │
 1 PARSE    csv_to_index_md.py — ONE parser (P0.2): timestamps already UTC, NO offset, clean_money, in-memory
        │   dicts (no JSON leg). Python-enforced: entry-date == session date
        │   else HELD; dedupe by 4-field fingerprint across overlapping exports.
 2 MEASURE  _raccoon_query dissected into a library (returns rows, CLI kept):
        │   overnight H/L, price@startup, VWAP@open (query_* fns exist) ·
        │   stored sentiment lookup · phase schedule from scripts/sections
        │   event_data (major/custom only, ≤14:30 UTC) · per-trade WAH pack
        │   from 15-sec bars (scriptable core ~15/24) · enrich_exit_quality
        │   (potential_2min etc.) · MAE/MFE/ETD pass-through from CSV.
        │   BATCH trigger at assembly — never scribe-triggered measurements.
 3 BUILD    Template builder extracted from csv_to_index_md formatting
        │   (format_trade_row/write_index_md): chronological order, ONE
        │   21-col trade row, subtotals, summary P&L checked vs CSV
        │   `Cum. net profit` final row. Pre-Session keepers only (drop
        │   Regime/Round numbers/Bars verified). Emits typed fragments with
        │   machine header (kind/date/lock/window/source/trade_ids) + body.
 4 SCRIBE   --raw: Bonsai (thinking) queries locked bars, fills creative
        │   slots (prediction text, verdict, lesson) into the built template.
        │   --inbox: scripts attach verified numbers; Bonsai (bulk) transcribes.
        │   trades: script-written fragment, no Bonsai. Outcome/verdict text
        │   stays model/human — scripts supply facts/flags, never judgement.
 5 REVIEW   migrate (fragments → ONE reviewed JSON per session) — the only
        │   JSON in the chain. Human/Hermes checks Bonsai-filled grades/rules
        │   here. Unmatched blocks → unclassified_blocks (Q2), not dropped.
 6 COMMIT   commit_trades.py --replace → perf.db (sessions, trades,
        │   rule_violations, trade_patterns, daily_sessions exist today).
        │   Idempotent: rerun replaces per session, never appends duplicates.
 7 MIRROR   Normalized evidence JSON → v2 DuckDB (Production P3.2 — only
        │   when you lift the hold; not part of the session-day path).
 8 RENDER   Fragments → day MD one-way (P3.4). Verify: grep trade numbers
            unique; summary P&L == CSV cum. net; predictions scored/pending.
```

Division of labour, fixed: **scripts own** parse/dedupe/order/arithmetic/
measurements/template bytes · **Bonsai owns** transcription + `--raw`
perception · **Hermes/main owns** deductions/judgement only · **you own**
format sign-off, review gate, and any `--replace` commit during live use.

### DB shape — provisional candidate (NOT frozen, per your ruling)

Final table shape waits for the scripts + Ph.1 sign-off. Candidate delta on
top of today's perf.db (82 trades v1 / 484 v2): `predictions` (session_date,
num, lock_time, window, status, text≤15w, scenario, outcome incl. PARTIAL,
2h horizon), `observations` (lock_start/end, window, source, user_text,
locked_read, interpretation, trade_ids), `lessons` (rule_ids, text, kind:
learned/improved-on/drill-next), `trade_measurements` (1–1 with trades: WAH
core fields; MAE/MFE stay on trades), `unclassified_blocks` (verbatim +
sha256 + source), `daily_sessions` gains Phase-Schedule/sentiment refs.
Every row: `record_class` + `source_layer` (P2.4). Broker CSV is the record;
MD is authored; DB is derived — never the reverse.

---

> **ERRATUM 2026-12-10 (JSON skipped):** §4 Step 5's "ONE reviewed JSON" is superseded by S7 plan §6 — no JSON file in the new chain; fragments+CSV parsed in memory, gated by a sha256 review stamp (`processed/reconciliation/<date>_review.tsv`), committed by the `upload_reports` trigger. §4's remaining steps stand.

## 5. Template origins (edit once, never generated instances)

| Origin | File | Change |
|---|---|---|
| T2 model first | `TradingWorkflow/trade-analysis.md` | Redefine per-trade Analysis + Raccoon Feedback; Level1/2/3 structure survives, ~35-line cards do not |
| T3 session report | `testing_trading-11_26/template_NQ_EU_session.md` (+v2 copies) | Pre-Session keepers; import Risk plan / Scenario table / Rules checked / PARTIAL / capture rate / Rules-to-drill (FORMAT_FILTER six) |
| T1 scribe blocks | `scribe_v1/scribe_pro_prompt.md` | ≤15 words; Window fallback; Lock range; multi-trade observation variant; validation in builder code |

---

## 6. Implementation plan (order matters — each phase gates the next)

| Ph | Work | Acceptance (exact) | Unblocks |
|---|---|---|---|
| 0 | Gathering audit: checklist every MASTER_BUILD_PLAN §0 asset → present-in-v2 or waived; signed inventory, no code | Inventory file exists, every row marked; gaps listed | Everything — can't build on unlocated assets |
| 1 | **One format**: union field table across Feedback/Index/MID/11-26 generations inside P3.3's frozen 8-section/32-rule frame; edit T2→T3→T1 | **Your sign-off on the field table** | HOLD P2.3, P3.1 (issue #13) — the decision |
| 2 | Query lib dissection (`_raccoon_query` returns rows; CLI wrapper kept) + template builder extracted from `csv_to_index_md` | Builder regenerates 11-26 trade table from its 3 CSVs: 40 unique trades, P&L == `Cum. net profit`, diff clean on rows+summary | Pipeline proof |
| 3 | Pipeline proof §4 steps 1–6+8 on golden 11-26 + one sample per generation (Feedback, Index-era, MID); log every homeless field (= format-gap list) | End-to-end run on samples; gap log empty or Ph.1 amended | Bulk safety |
| 4 | Scribe expansion (EXPANSION_PLAN A–E): `--auto-grid` stages script-built rows (retire its CSV parsing), Python date filter + fingerprint dedupe + `.scribe/` state (LIMITATIONS #1–3), split `scribe_pro.py` per mode behind same CLI, retire `scribe_bridge.py`, deprecate `csv_to_index_md --commit` | `--probe` fingerprint unchanged; `--auto-grid --dry-run` shows built rows; repeat run = free no-op; `py_compile` clean | Live-session use of new chain |
| 5 | Bulk ingestion: per-session `commit_trades --replace` over all sessions incl. MD-carried manual grades/rules; re-copy news_sentiment; **census reconciliation: 484 vs 504 gap named in writing** | DB census == CSV/index census per session, discrepancies explained; rerun = no-op | P3.1 close |
| 6 | Rules last (~4 files: TradingRuleBook ×2, OBV_MFI_RuleBook, trade-analysis): region-targeted repeat-rule counters (violation counts by section/window); doctrine table only when rules revision lands | Counters queryable by region; no rule *content* edited by this plan | Lessons automation |
| 7 | Render (P3.4) + evidence mirror (P3.2 when you lift hold) | Day file renders from fragments one-way; re-render byte-stable | Production report product |
| 8 | Delete gate (P4.2): remove v1 originals ONLY after rollback proof + ~77-gate coverage audit | Rollback rehearsed once; audit signed | — |

First three concrete steps (start Monday, <1 day total): **(1)** Ph.0 checklist
by grep/ls — half an hour, no building. **(2)** Ph.1 union field table — your
sign-off resolves issue #13. **(3)** Ph.2 golden run with *existing* scripts
manually sequenced on 11-26 CSV only — proves §4 before any new code is written.

**Open decisions needing you:** (a) Ph.1 format sign-off — the blocker;
(b) Delta: define from 15s bars or park as needs-data; (c) key-levels recipe
(swing + prior-day/overnight extremes proposed, no round numbers);
(d) Trading_Index.md fate — proposed: generated view, manual fields live in
fragments + DB; (e) 484/504 census gap — explain-or-fix at Ph.5.
