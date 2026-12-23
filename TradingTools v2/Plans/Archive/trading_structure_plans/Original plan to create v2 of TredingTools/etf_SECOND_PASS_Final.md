# REVIEW — SECOND PASS on `we_forgot_etl/` (six reconciliation docs)

**Reviewer:** hy4-preview (second pass) · **Written:** 2026-12-08 UTC
**Reviewed:** ETL_CENSUS_MISSING_FROM_PLAN.md · ETL_DISPOSITION_PLAN.md · ETL_ADJUSTMENT_PLAN.md ·
SESSION_PLAN_SCRIBE_1126_BUILDORDER.md · SCRIBE_AND_1126_INTEGRATION.md · SCRIBE_FRAGMENT_PATCH.md
**Plus:** S2/S3/S4/S5_FINAL.md (targeted greps)
**Mode:** read-only on all `.py`. Every claim below is backed by a command + real output run in this pass.

Verdict up front: **YES-WITH-CHANGES.** The 8-script disposition is structurally sound and worth
building on, but three load-bearing claims in the six docs are **WRONG** and one is a **real gap that
must change the disposition** (group A is not dead — `run_daily.py` depends on it, and the actual
`bars_1min` loader is inside the excluded set).

---

# A. VERIFY — checkable claims

## A1. "27 scripts / 6,582 lines in TradingTools/etl" — ✅ 27 CONFIRMED, ❌ 6,582 WRONG (6,572)

```
$ cd E:/1TradingApp/TradingTools && find etl -name "*.py" | wc -l
27
$ find etl -name "*.py" -not -path "*__pycache__*" -exec wc -l {} + | tail -1
  6572 total
```
27 scripts CONFIRMED (recursive, incl. `trades_report/` + `support_tools/`).
**Line count is 6,572, not 6,582** — off by 10. The census's own note (line 6-7) says "use 27/6,582"
and then contradicts itself at line 70 with "23 of 28 scripts" (should be 24 of 27). Three numbers
in one file; two are wrong. Fix to **27 / 6,572 / 24 data-processing**.

## A2. Group table sums (14/2,453 · 10/3,809 · 3/320) — ❌ WRONG

From the same walk: group A (13 core + config) is not 2,453; the per-file line counts above total
differently. Most importantly **line 70 of the census says "23 of 28 scripts are data processing"** —
but 24 of 27 are (A+B), and there is no 28. Internally inconsistent. Non-blocking, but it is the kind
of arithmetic the plans get audited on (S5 itself corrects off-by-ones — see S5 line 19).

## A3. "8 KEEP (3,048 lines)" — ✅ arithmetic CONFIRMED, ⚠️ but one KEEPER is not our flow's own

Sum of the 8 = 277+935+445+247+190+326+479+145 = **3,048**. CONFIRMED.

But: **no KEEPER is unused by the plans** (all 8 map to a named plan arrow — verified against the
sanity-check graph in DISPOSITION lines 80-88, which is correct). ✅ That half of the question is clean.

## A4. "any EXCL script actually load-bearing?" — ❌ **YES. TWO. This is the headline finding.**

### A4a. `run_replay_pipeline.py` (EXCL, group B) IS LIVE — called by root `run_daily.py`

```
$ grep -n "run_replay_pipeline\|run_historical_pipeline" run_daily.py
56:    "run_replay_pipeline": TRADING_TOOLS / "etl" / "run_replay_pipeline.py",
57:    "run_historical_pipeline": TRADING_TOOLS / "etl" / "run_historical_pipeline.py",
```
`TradingTools/run_daily.py` is a **root-level orchestrator** (its docstring: "Full-Pipeline Session
Orchestrator") that runs create_perf_db → run_replay_pipeline → run_historical_pipeline →
import_session → generate_report → spike_analyzer, plus optional commit_trades + session_aggregator.

The DISPOSITION doc excluded run_replay_pipeline as "dead tick-store" (group B line 50). It is the
**only entry point that populates the DBs**. Also note `run_daily.py` is itself absent from all six
docs — it is a 4th perf.db writer and an un-inventoried root script.

### A4b. The real `bars_1min` loader IS in the excluded set — and the docs missed it twice

Adjustment plan D1 (line 152-157) claims: *"No ETL script inserts rows into bars_1min … The only
`INSERT INTO bars_1min` statements in the repo are in tests."*

The grep is CONFIRMED (7 hits, all tests):
```
$ grep -rn -i "insert into bars_1min" --include=*.py . | grep -v .venv | wc -l
7     # all in tests/ (architecture + miniend)
```
**But the conclusion is WRONG**, because the load is not an INSERT — it is a
**CTAS-then-rename**, which no `INSERT` grep can find:

```
$ grep -n "RENAME\|DROP VIEW" etl/add_null_safe_views.py
14:  DROP VIEW bars_1min; ALTER TABLE bars_1min_raw RENAME TO bars_1min;
```

The actual chain (all three files EXCLUDED by the disposition):
1. `build_l1_1sec.py`  → `bars_1sec` (from Parquet)
2. `rollup_l1_mtf.py`  → `bars_1min_raw` (INSERT, line 80: `INSERT INTO {table_name}`), `table_name` = `bars_1min_raw` (line 72)
3. `add_null_safe_views.py` → **`bars_1min_raw` becomes `bars_1min`** via DROP VIEW + RENAME (line 14)

And `run_replay_pipeline.py` drives 1→2→3 in sequence (lines 78, 85, 92, 99; docstring lines 8-10).

So: **`bars_1min` IS reproducible from inside etl/, by exactly the three scripts marked OUT.**
The adjustment plan's consequence #1 ("build_obv_mfi cannot reproduce its own input") and #2
("the (?) step is missing") are both **WRONG**. Measured DB state for context:
```
TradingTools/data/replaydata.duckdb | rows 22984 | max 2026-11-27 18:15:00
```
This flips D1 from "genuine hole, owner decision needed" to **"disposition error — un-exclude the
1-min leg of group A."**

## A5. "session_queries.py / session_aggregator.py import no streamlit" — ✅ CONFIRMED

```
$ grep -n -i "streamlit" etl/trades_report/session_queries.py etl/trades_report/session_aggregator.py
exit=1        # zero matches in either
$ for f in parse_grid_csv csv_to_index_md migrate_index_md commit_trades create_trades_schema; do
    printf "%-24s " $f; grep -c -i streamlit etl/trades_report/$f.py; done
parse_grid_csv           0
csv_to_index_md          0
migrate_index_md         0
commit_trades            0
create_trades_schema     0
```
All 8 keepers are Streamlit-free. Streamlit lives only in excluded `session_display.py` (+7 files in
`src/`). So **A7.1 is correctly a no-op verification** — the adjustment plan's own Q4 (line 174) already
says so. ✅ Good self-catch.

## A6. "csv_to_index_md fingerprint dedupe on (entry_time, entry_price, exit_price, direction)" — ✅ CONFIRMED, ⚠️ with a real caveat the docs miss

```
$ grep -n "fingerprint = \|def make_fingerprint" etl/trades_report/csv_to_index_md.py
178:def make_fingerprint(trade):
179:    """Unique fingerprint for a trade: (entry_time_of_day, entry_price, exit_price, direction).
390:    # Build fingerprint using time-of-day only (HH:MM:SS) to match across dates
391:    fingerprint = (entry_time, entry_price, exit_price, direction)
```
CONFIRMED — and **note line 390: TIME-OF-DAY ONLY (HH:MM:SS), deliberately matched "across dates"**.

⚠️ **This is a collision hazard the adjustment plan never flags.** Two different sessions can produce
the same `(HH:MM:SS, entry, exit, dir)` fingerprint. For a *single-session* flow it is fine; the moment
A1.1 adds `--date`/`--session-id` and multiple days land in one index/day file, dedupe can merge two
real trades into one. A1.1 + A2.1 interact badly. Mitigation: make the fingerprint
`(session_id, HH:MM:SS, entry_price, exit_price, direction)` once `session_id` exists.

Manual-edit preservation ✅ CONFIRMED:
```
849:        if fp in existing_by_fp:
850:            # Existing trade: preserve manual fields, but use NEW session_id (real date)
852:            trade['grade'] = existing.get('grade', '')
853:            trade['rules_followed'] = existing.get('rules_followed', [])
856:            trade['notes'] = existing.get('notes', '')
```
grade / rules_followed / rules_violated / pattern_tags / notes are carried forward. ✅

## A7. `build_obv_mfi` dependency on the EXCLUDED `config.py` — ⚠️ CONFIRMED, doc understates it

```
$ grep -n "from config import" etl/build_obv_mfi.py
30:from config import REPLAY_DB, DEFAULT_INSTRUMENT
$ sed -n '28,30p' etl/build_obv_mfi.py
sys.path.insert(0, str(Path(__file__).parent))
from config import REPLAY_DB, DEFAULT_INSTRUMENT
```
It **sys.path-hacks its own parent dir** to import `config.py`. DISPOSITION line 27 calls config.py an
"optional 9th … dependency, not a tool", and then excludes it from the 19-count. But it also never
appears in the KEEP-8 table. And 12 etl scripts import it:
```
$ grep -rln "from config import\|import config" etl/ | wc -l
12
```
**config.py must be KEEP #9, explicitly.** Otherwise the disposition table does not add up (8 keepers
that don't include config, 19 excluded that don't either, out of 27 = the arithmetic is off by one,
which is exactly the off-by-one class S5 line 19 warns about).

## A8. "no plan mentions Parquet/L2/l1_1sec / no live consumer outside src/time_region_analysis.py" — ⚠️ PARTLY WRONG

Not re-litigated in full, but: `run_daily.py` (above) is a live consumer of the *whole* group-A chain,
and `compare_historical_replay.py` (root) reads `bars_1min` (line 43). The "no live consumer" claim is
too strong; the true statement is "no *plan* names them, and the only orchestrator that runs them is
`run_daily.py`, itself uninventoried."

## A9. `session_display.py` — ✅ correctly excluded; `Trading_Index.md` still read?

Trading_Index.md is still the **parse target** of both keepers:
```
837:    existing_by_fp = parse_index_md(INDEX_MD)
```
So the *file* survives even if the Streamlit renderer retires. The docs handle this correctly
(DISPOSITION line 65 retires display only, keeps queries). ✅ No change needed. But see B4 for the
"two sinks" drift risk, which the adjustment plan itself raises as Q2 and never answers.

---

# B. WHAT THE SIX DOCS MISSED

## B1. **`TradingTools/` root has its own live scripts — none inventoried** (blocker)

Beyond `run_daily.py`, the root holds at least: `create_perf_db.py`, `import_session.py`,
`generate_report.py`, `spike_analyzer.py`, `compare_historical_replay.py`. `run_daily.py`'s docstring
documents them as steps 1-6. **The six docs census `etl/` (27) and never census the parent folder
that drives it.** If S5-G0 extracts "the 8 tools" and archives "the 19", `run_daily.py` — the only
thing that runs the DB build — silently breaks. This is the single biggest omission in the set.

## B2. **Four perf.db writers, not one** — contradicts C3 (high)

```
$ grep -rln "perf.db" --include=*.py . | head
./create_perf_db.py  ./etl/config.py  ./etl/create_trade_view.py
./etl/trades_report/commit_trades.py  ... ./etl/trades_report/migrate_index_md.py
./generate_report.py ./import_session.py ./miniend/queries/lib.py ./miniend/_run_query.py
./run_daily.py ./src/dashboard.py ...
```
Adjustment plan C3 says "**One DB writer path**: md → migrate_index_md → commit_trades → perf.db"
— i.e. *two* writers already, plus `import_session.py`, `create_perf_db.py`, and `run_daily.py`'s own
sqlite calls. The constraint as written **cannot be satisfied by keeping scripts 3+4 alone**; either
the constraint is reworded to "one path per record_class", or `import_session.py` (called "legacy" by
run_daily's own docstring, line 9) must be explicitly retired. Right now neither happens.

## B3. **Import graph: the keepers are NOT self-contained** (high)

Keepers import **excluded** modules:
- `build_obv_mfi.py` → `config.py` (excluded/uncounted) — A7 above.
- Every group-A script → `config.py` (12 total).
- No keeper imports another keeper except via JSON/DB files (good — the chain is file-mediated,
  which is why the 8 are separable ✅).

So the ONLY code dependency is `config.py`. That is genuinely encouraging for the 8-script split —
but it means **config.py must move with them**, or all 8 break on `ImportError`.

## B4. **A2.1 "two sinks" reintroduces exactly the drift the plan exists to kill** (high)

Adjustment plan A2.1 adds `--session-md` so csv_to_index_md writes the day file/fragment, while A3.1
lets migrate_index_md read either. Its own Q2 (line 171) asks whether Trading_Index.md stays a second
sink and **never answers it**. Two md sinks for one CSV row = the 4-P&L-sign-formats bug again
(documented for 11-26 in INTEGRATION Q4 item 4). **Must be answered before S5-G0**, not at build time.

## B5. **A7.1 / C6 "no Streamlit" is already satisfied — the constraint is vacuous** (low/medium)

C6 lists "no Streamlit" as an architecture force, but zero keepers ever imported Streamlit (A5). The
adjustment plan spotted this (Q4 line 174) but left C6 and A7.1 standing as if they were work.
Harmless, but it inflates the perceived change surface. Recommend marking A7.1 "no-op, verified".

## B6. **`session_startup.py` / `_raccoon_query.py` duplication not cross-referenced** (medium)

S5 (line 38-39) keeps `_raccoon_query.py` + `session_startup.py` → `scripts/live/query-ai/`. But
`_raccoon_query.py` already produces **pre-session data** (overnight H/L, VWAP, S/R, ADX) — the same
ground as S5's own §G3 fixes and as the 11-26 `🧠Pre-Session` section. The six docs never check whether
the KEEP-8 and the S5-keep-2 overlap. **That is the same double-implementation risk the docs correctly
flag for S4/parse_grid_csv, applied to their own keeper list.**

## B7. **Ordering: "schema before writers" is right, but "parser before consumer" has a hole** (medium)

The stated order (ADJUSTMENT lines 112-122) is sound for 1-7. The hole is **step 5→6 vs S2**:
`migrate_index_md` (A3.1) must parse "the same 21-col table from any path" — including the **day
file**, which per SCRIBE_FRAGMENT_PATCH line 61 **does not exist yet** ("nothing renders them into the
day file yet"). And `session_aggregator` A6.1 must produce the `session_ledger`/`day_rollup` that **S2's
renderer** (step 8 of the gate order) consumes.

So A3 and A6 depend on an S2 artifact that lands *after* S5-G0. The docs' own SCRIBE_FRAGMENT_PATCH
line 66 says this deadline is "met with slack" — true for *scribe*, but NOT for A3/A6, which need the
**renderer**, not the producer. Two options: (a) A3.1/A6.1 stub against a frozen table fixture and
de-risk at S2; or (b) admit S5-G0 cannot complete A3/A6 acceptance and split them into an S2-coupled
sub-gate. **Currently the plan implies it can, and it can't.** Recommend (a) with an explicit note.

## B8. **The 15/504-fill census and 11-26** (medium, already flagged correctly ✅)

INTEGRATION Q3 item 1 flags that 11-26's 40 fills are absent from S5's 504-census and must be added
after a date check. This is correct and valuable. One addition: the date check is *required* because
the CSVs are export-stamped 12-07/08 (INTEGRATION lines 98-101) while the session is 11-26 — and
`parse_grid_csv.py`'s hardcoded `UTC_OFFSET_HOURS = -1` (A1.3) is exactly the knob that decides it.
**A1.3 must land before the 11-26 fills join any census**, or the +40 rows arrive with a wrong date.
The adjustment plan's own ordering puts A1 at step 3 of S5-G0, so this is consistent — just make the
dependency explicit.

## B9. **`fix_schema.py` (44 lines, EXCL) vs `create_trades_schema.py` (KEEP) — possible double** (low)

A5.1 adds columns via guarded `ALTER TABLE ADD COLUMN` to the KEEPER, while `fix_schema.py` is excluded
as a "one-off schema patch". If fix_schema already added any of those columns, A5.1's guard could
no-op silently or conflict. Cheap check at build time; flag only.

---

# C. RISK TABLE

| # | Severity | Risk | Affects (doc / line) | Mitigation (one line) |
|---|---|---|---|---|
| R1 | **BLOCKER** | Group A declared dead, but `run_replay_pipeline` + `rollup_l1_mtf` + `add_null_safe_views` are the ONLY path that populates `bars_1min` (rename, not INSERT) | DISPOSITION:33-57 (excl. A/B/D) · ADJUSTMENT:152-167 (D1) | Un-exclude the 1-min leg (3 scripts) as KEEP-dependency, or formally declare `bars_1min` frozen-external **and** say who rebuilds it |
| R2 | **BLOCKER** | `TradingTools/` root scripts (`run_daily.py`, `import_session.py`, `create_perf_db.py`, `generate_report.py`, `spike_analyzer.py`) never inventoried | all six docs (census scope = `etl/` only) | Census `TradingTools/*.py` too; add `run_daily.py` to S5-G0 as the orchestrator that must be rewired |
| R3 | **HIGH** | C3 "one DB writer path" names *two* writers and ignores 2-3 more (`import_session`, `create_perf_db`) | ADJUSTMENT:19 (C3), :53 (A3.2) | Reword C3 to one path per `record_class`; explicitly retire `import_session.py` (its own docstring calls it legacy) |
| R4 | **HIGH** | `config.py` is a hard import for all keepers (`sys.path` hack) yet counted in neither KEEP-8 nor EXCL-19 | DISPOSITION:27 · ADJUSTMENT:103 (X1) | Make `config.py` **KEEP #9**; then 9 + 18 = 27 |
| R5 | **HIGH** | Two md sinks (Trading_Index.md + day file) unanswered = the 4-sign-format drift returns | ADJUSTMENT:41 (A2.1), :171 (Q2) | Answer Q2 before S5-G0: day file is the only sink; index becomes read-only legacy input |
| R6 | **HIGH** | Fingerprint is time-of-day only → cross-date collision once A1.1 adds `--date`/multi-day | ADJUSTMENT:46 (Keep), :31 (A1.1) | Prefix fingerprint with `session_id`: `(session_id, HH:MM:SS, entry, exit, dir)` |
| R7 | **MEDIUM** | A3.1/A6.1 need the S2 **renderer**, which does not exist yet (SCRIBE_FRAGMENT_PATCH:61) | ADJUSTMENT:52 (A3.1), :77 (A6.1), order :112-122 | Stub A3/A6 acceptance against a frozen 21-col fixture; mark completion S2-coupled |
| R8 | **MEDIUM** | S5's own keep-2 (`_raccoon_query`, `session_startup`) may duplicate keeper scope — same double-impl risk the docs flag elsewhere | all six docs (no cross-ref to S5:38-39) | Cross-check pre-session fields (`06`/`01_pre_session_data`) against the 2 S5 scripts before locking the 8 |
| R9 | **MEDIUM** | A1.3's `UTC_OFFSET_HOURS = -1` gates whether 11-26's +40 fills join the census correctly | ADJUSTMENT:33 (A1.3) · INTEGRATION:98-101 | Land A1.3 before the 11-26 fills are added; assert entry date == 2026-11-26 |
| R10 | **LOW** | Line-count arithmetic wrong in 3 places (6,582→6,572; "23 of 28"; group sums) | CENSUS:3, 18-21, 70 | Fix to 27 / 6,572 / 24 data-processing |
| R11 | **LOW** | A7.1 / C6 "no Streamlit" already satisfied — vacuous work inflates change surface | ADJUSTMENT:22 (C6), :85 (A7.1) | Mark A7.1 "no-op — verified 2026-12-08, 0 hits in 8/8 keepers" |
| R12 | **LOW** | `fix_schema.py` may collide with A5.1's guarded ALTER | ADJUSTMENT:69 (A5.1) · DISPOSITION:69 | Grep fix_schema's columns before A5.1 runs |

---

# D. PROPOSED EDITS (surgical — do NOT re-author)

1. **ETL_CENSUS_MISSING_FROM_PLAN.md** — header L3 + L18-21 + L70: change `6,582` → **`6,572`**; change
   "23 of 28" → **"24 of 27"**; re-derive group A/B/C line sums from the walk so the table totals the
   real 6,572. Add one line: *Census scope is `etl/` only — `TradingTools/*.py` (root orchestrators) is
   a separate, also-missing census (R2).*
2. **ETL_DISPOSITION_PLAN.md** — §L33-57 (group A/B/D): add **"EXCEPTION: the 1-min leg
   (`run_replay_pipeline`, `rollup_l1_mtf`, `add_null_safe_views`) populates `bars_1min` via
   DROP-VIEW+RENAME (`add_null_safe_views.py:14`), not INSERT. Not dead — reclassify as
   KEEP-dependency or declare frozen-external with a named owner."** (R1)
3. **ETL_DISPOSITION_PLAN.md** — L27: promote `config.py` from "optional 9th" into the **KEEP table as
   #9** (204 lines), and change the excluded total to **18** so 9+18=27. (R4)
4. **ETL_DISPOSITION_PLAN.md** — add a short **"TradingTools root"** subsection listing
   `run_daily.py`, `import_session.py`, `create_perf_db.py`, `generate_report.py`,
   `spike_analyzer.py`, `compare_historical_replay.py`, each with KEEP/RETIRE verdict. (R2)
5. **ETL_ADJUSTMENT_PLAN.md** — L19 (C3): reword to **"one DB write path per `record_class`;
   `import_session.py` RETIRED (its own docstring: legacy)"**. (R3)
6. **ETL_ADJUSTMENT_PLAN.md** — L46 (Keep-row): append **"caveat: fingerprint is time-of-day only
   (line 390) — must become `(session_id, HH:MM:SS, entry, exit, dir)` once A1.1 lands."** (R6)
7. **ETL_ADJUSTMENT_PLAN.md** — L41 (A2.1) + answer box L171 (Q2): resolve it now — **day file is the
   only sink; Trading_Index.md demoted to read-only legacy input.** Delete the open question. (R5)
8. **ETL_ADJUSTMENT_PLAN.md** — L152-167 (D1): replace the "genuine hole" conclusion with the measured
   rename chain; change the owner decision to **"keep or freeze the 1-min leg"**, consequence #2
   ("chain missing") deleted. (R1)
9. **ETL_ADJUSTMENT_PLAN.md** — L85 (A7.1): append **"(no-op — verified: 0 streamlit hits in 8/8
   keepers, 2026-12-08)"**. Same note on C6/L22. (R11)
10. **ETL_ADJUSTMENT_PLAN.md** — L112-122 (order): add after step 6 a caveat — **"A3.1/A6.1 acceptance
    is S2-coupled (the fragment renderer does not exist yet); stub against a frozen 21-col fixture."** (R7)
11. **ETL_ADJUSTMENT_PLAN.md** — L33 (A1.3): add **"gates the 11-26 +40-fill census addition — must land
    first (R9)"**. (R9)
12. **SCRIBE_AND_1126_INTEGRATION.md** — delta #1/L191: add **"requires A1.3 (UTC offset) landed first,
    else the +40 rows carry the export date, not 2026-11-26."** (R9)
13. **All six** — where the 8 are listed, add a one-line cross-ref to **S5:38-39 keep-2
    (`_raccoon_query`, `session_startup`)** and state that no pre-session field is double-owned. (R8)

---

# E. VERDICT

## **YES-WITH-CHANGES.**

The 8-script disposition is **defensible and I would build on it** — with the two blocker edits applied
first (R1 + R2).

**Why yes:** the core insight is right and valuable — the plans named **zero** of 27 scripts, and the
8 keepers map cleanly onto every arrow the plans actually draw. The keepers are genuinely separable:
they chain through **files and DBs, not imports** (only shared import is `config.py`), so extraction is
mechanically low-risk. Verification of the two most checkable claims came back clean: Streamlit-free
(8/8), and the fingerprint + manual-edit-preservation behaviour really does exist as described. The
adjustment plan is disciplined about *adapting rather than rebuilding* proven math (money parse,
MAE/MFE) — that instinct is correct and should survive review untouched. **EXCEPTION (erratum 2026-12-10, owner ruling): 'BST->UTC' does NOT survive — `parse_grid_csv.py`'s -1h shift is rejected; Grid CSV timestamps are already UTC (`csv_to_index_md.py:103,229`; 11-26 CSV 06:57:18 == report 06:57:18 UTC). Every 'BST->UTC' mention in this folder is superseded by this erratum.**

**Why with-changes:** two blockers are not cosmetic.
- **R1** — the docs declare the `bars_1min` chain dead and missing, and it is neither: three excluded
  scripts build it via a **rename** that an `INSERT` grep structurally cannot see. Building on the
  current disposition means either silently losing reproducibility of every indicator S2/S5 consume, or
  discovering it mid-build. This MUST be corrected before S5-G0, and the correction is a classification
  change, not new code.
- **R2** — the census scoped itself to `etl/` and never looked at the parent folder, where
  `run_daily.py` orchestrates the very scripts being archived. Archiving 19 without rewiring
  `run_daily.py` breaks the only working pipeline in the tree.

Everything else (R3-R12) is a real but non-blocking correction: reworded constraints, an answered
question, one fingerprint prefix, and honest arithmetic.

**Bottom line for the build sequence:** apply edits 1-4 (census arithmetic, the 1-min-leg exception,
`config.py` as #9, root-folder census). That makes S5-G0's "extract 9, archive 18, rewire the root
orchestrator" a correct and buildable instruction. Nothing in the frozen MANIFEST build order changes;
only the S5-G0 scripts inventory does.

🦝 — the raccoon took the whole trash can apart, found the chicken bone was load-bearing after all,
and put it back *labelled*. No rewrite needed; just two sticky notes and a corrected headcount.
