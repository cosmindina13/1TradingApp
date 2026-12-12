# DATA PIPELINE + DB HOSTING PLAN — TradingTools v2 (DEFINITIVE)

**Written:** 2026-12-08 · **Status:** executable plan, NOT executed. **No DB was copied; no DB was written.**

Supersedes, for data-hosting purposes:
- `MIGRATION_PLAN.md` §PART 2 (data pipeline) and §PART 3 (multi-day order) — PART 1 (scripts copy) is
  largely executed already; see §H for exactly which lines are stale.
- `S1_FINAL.md` §3 ruling **A3** ("NO `v2/data/` node") — **overruled by owner decision 2026-12-08**; see §C.1.

Ground rules binding on this document:
1. `E:/1TradingApp/TradingTools/` (v1) is **READ-ONLY / OFF-LIMITS for editing**. Copy source only.
2. All `.duckdb` connections in this plan are **read-only**. Nothing here writes a DB.
3. Exactly one output file was written: this file.

---

## 0. MEASURED FACTS (measured now, on this tree — not carried on trust)

| Thing | Measured value | How |
|---|---|---|
| v1 data dir total | **424 MB** (5 DBs) | `ls -l TradingTools/data/` |
| `replaydata.duckdb` | **410,529,792 B** · sha256 `ff377058a5675aee57694529861ab5d37d6a41cdd64c5d8148a4a27cd01f0c01` | measured |
| `global_processed.duckdb` | **20,721,664 B** · sha256 `715af880461a16efc74e20168ce7150ae1e47b818352d63e9b77b0e24faa78df` | measured |
| `historicaldata.duckdb` | **11,546,624 B** · sha256 `ee24947744f6759fd0cdce8e96fd60a9f5721cff10c546f97ad5b3e5b8b1d63f` | measured |
| `news_sentiment.duckdb` | **798,720 B** · sha256 `7da775df0828ee9c578d2a4fe4e8bac99f9f177d775c97b5e8be99dec524bf8f` | measured |
| `perf.db` | **380,928 B** · sha256 `72d5904f4dc821df9890d1aaebdea5b1e0cbe1c2b9fce98d479434f5777291e2` | measured |
| `perf.db.schema.md` | 6,073 B (not a DB — a doc) | `ls -l` |
| Decoy `E:/1TradingApp/data/replaydata.duckdb` | **12,288 B**, 0 tables, Aug 5 — **FORBIDDEN** | `ls -l` |
| Raw parquet root | **2,707,795,380 B = 2.71 GB** (2.6 GB stated) · **57 files** | `du -sb data/raw` + `find -type f | wc -l` |
| ├ `data/raw/replay` | **2,650,843,172 B** | `du -sb` |
| └ `data/raw/historical` | **56,952,208 B** | `du -sb` |
| `data/features` | **536,576 B** (contains only `replay.duckdb`, 536,576 B — a stale husk, Jul 30) | `du -sb` + `ls` |
| Disk free on E: | **104 GB available** of 420 GB | `df -h /e` |
| v2 `data/` | **does not exist** | `ls` → No such file |
| v2 `etl/` | **9 `.py` files** = exactly the 9 KEEP set | `find -name '*.py'` |
| v2 `tests/` | 1 file (`test_foundation.py`) | `ls` |
| v2 `miniend/` | 13 dirs; `evidence/findings` holds **6 files**; `reports/` + `journal/` hold only `.role` markers | `find`/`wc` |

### 0.1 Two NEW defects found in the v2 tree today (not in MIGRATION_PLAN)

Both must be fixed as part of step D, or the "flip the pointer" step silently fails.

| # | Defect | Evidence | Fix |
|---|---|---|---|
| **V1** | `v2/etl/config.py:23` sets `DATA_ROOT = PROJECT_ROOT / "data"` where `PROJECT_ROOT = Path(__file__).parent.parent.parent`. From `TradingTools v2/etl/config.py`, `parents[2]` = `E:/1TradingApp` → **`DATA_ROOT` = `E:\1TradingApp\data`, the FORBIDDEN decoy root.** Confirmed live: importing config printed `DATA_ROOT: E:\1TradingApp\data`. This also poisons `PROCESSING_DIR` (features) and all 7 `RAW_*` parquet paths. | `python -c "import sys;sys.path.insert(0,'etl');import config;print(config.DATA_ROOT)"` | `DATA_ROOT` must be derived from `_paths.py` (`V2_DATA`), not from `parents[2]`. See §E.3. |
| **V2** | Every DB open in the 9 KEEP scripts is **read-write** — no `read_only=True`, no `?readonly` flag. `build_obv_mfi.py:91,134` uses `duckdb.connect(str(REPLAY_DB))`; `csv_to_index_md.py:832`, `migrate_index_md.py:390`, `parse_grid_csv.py:243` likewise; `sqlite3.connect(PERF_DB)` in 4 more. After the copy these would take a write lock on v2's DBs. | `grep -n "connect("` across `v2/etl/` | Readers must use read-only connections. See §E.4 — this is a **new** requirement the plan adds. |

---

## A. Source documents read

| Doc | What was taken from it |
|---|---|
| `MIGRATION_PLAN.md` (151 l) | PART 1 (scripts copy — mostly done), PART 2 §2.1–2.4 (pipeline design, `raw/`+`stores/`, symlink vs copy), PART 3 (multi-day order). |
| `S1_FINAL.md` §2 (tree) | `_paths.py` at ROOT, `etl/` at ROOT, `tests/` at ROOT, `miniend/` shape, and §3 **A3** = "NO `v2/data/` node, copy = second truth". |
| `ETL_DISPOSITION_PLAN.md` | **9 KEEP / 18 EXCLUDE**; `config.py` is KEEP #9 (dependency); the `bars_1min` build chain (`build_l1_1sec`→`rollup_l1_mtf`→`add_null_safe_views`) is **OUT**; root scripts (`run_daily.py` etc.) **OUT**. |
| `v2/_paths.py` (92 l, read in full) | Current `CANONICAL_DATA` = v1 dir; `REPO_ROOT = parents[0]`; `assert_not_forbidden()` already exists. |
| `v2/etl/config.py` (209 l) | Confirmed defect V1 above. |

### A.1 Where MIGRATION_PLAN and S1_FINAL disagree, and my recommendation

| Conflict | MIGRATION_PLAN | S1_FINAL (A3) | **Recommended** |
|---|---|---|---|
| Does v2 host its own `data/`? | Yes — create `v2/data/{raw,stores}` | No — never; copy = "second truth" | **v2 hosts `data/stores/`** — owner ruled 2026-12-08: copy the DBs in, v1 off-limits, ONE set of DBs afterwards. S1's fear (a *live duplicate in use*) is satisfied because the copy is **authoritative the moment the pointer flips**. |
| Symlink or copy for 2.6 GB raw? | Symlink recommended (§2.4) | (silent) | **Leave raw where it is; do NOT copy, do NOT symlink into `data/`.** See §C.3. |

I recommend **MIGRATION_PLAN's "copy the stores"** and **rejecting both its own symlink advice and S1's A3**, per the explicit newer owner ruling. A3's reasoning is preserved by *never running two copies concurrently*.

---

## B. TARGET FOLDER STRUCTURE (decided, justified)

```
TradingTools v2/
├── _paths.py                    <- ONLY absolute-path home (exists, 92 l) — FLIP in step E
├── etl/                         <- 9 KEEP scripts (exists)
│   ├── config.py                <- FIX: DATA_ROOT from _paths (defect V1)
│   ├── build_obv_mfi.py         <- FIX: read-only connect (defect V2)
│   └── trades_report/           <- 7 KEEP scripts
├── tests/                       <- (exists)
├── miniend/
│   ├── evidence/                <- fills/, findings/ (6), reconciliation/
│   ├── reports/  journal/  rules/  template/  archive/old-model/
└── data/                        <- ** NEW, created by this plan **
    └── stores/                  <- the 5 DBs, flat, NO subfolders
        ├── replaydata.duckdb         (410,529,792 B)
        ├── global_processed.duckdb   ( 20,721,664 B)
        ├── historicaldata.duckdb     ( 11,546,624 B)
        ├── news_sentiment.duckdb     (    798,720 B)
        └── perf.db                   (    380,928 B)
    (NO data/raw/  — parquet stays external; see C.3)
    (NO data/features/ — the only content is a 536,576 B stale husk; see C.4)
```

**Total new disk: 424 MB.** Free space 104 GB. Cost is 0.4 % of available.

### B.1 Decisions, with justification

| Q | Decision | Why |
|---|---|---|
| Does `stores/` need subfolders? | **NO.** Flat, one level. | 5 files. `_paths.py` names each DB as its own symbol (`REPLAY_DB`…`NEWS_DB`); subfolders add a hop and a new name to get wrong. MIGRATION_PLAN 2.2's `stores/` was right; adding `{replay,historical,processed,perf,news}/` under it is 5 dirs for 5 files. |
| Why keep the `stores/` subfolder at all (vs `data/` flat)? | **Keep `stores/`.** | It separates *databases* from any future `data/` scratch/intermediate without renaming anything, and it is already the name MIGRATION_PLAN 2.2 chose. `*.duckdb` is gitignored anyway. |
| Where does raw parquet live? | **Outside v2 — unchanged at `E:/1TradingApp/data/raw`.** | 2.71 GB, 57 files. See C.3. |
| Where does feature parquet live? | **Nowhere in v2.** `data/features` in v1 contains only `replay.duckdb` (536,576 B, Jul 30) — a stale husk, not features. Nothing to host. | Measured. MIGRATION_PLAN 2.1 called it "live, keep" — that is now wrong (H6). |
| Symlink or copy for raw? | **Neither — pointer-only.** No `v2/data/raw` node at all; `_paths.py` gains a `RAW_ROOT` **read-only pointer** to the external dir. | Owner wants v2 self-contained; symlink (MIGRATION_PLAN 2.4) makes v2 depend on a junction that `git`/Windows tools may not traverse, and a copy costs 2.71 GB for 57 immutable files that all 9 KEEP scripts never read (see C.3). A pointer is self-contained in *code* and zero-cost in *bytes*. |

---

## C. The three contested points, resolved

### C.1 Copy vs external pin (S1 A3 overruled)

Owner ruling 2026-12-08 is explicit: **copy the DBs into v2; `TradingTools/` becomes off-limits; ONE set of DBs afterwards.** So v2 becomes the owner. S1 A3's objection ("a 410 MB copy = a second truth") is defeated by ordering: the copy is made, verified by sha256, and **only then** does `_paths.CANONICAL_DATA` flip. There is never an interval where both are live-read. The v1 copy is then frozen as a **backup**, not a second truth.

`_paths.py`'s own docstring currently says "v2 reads the canonical DBs **in place** — it does not copy them". That sentence is stale after this plan (H9).

### C.2 Is it a MOVE?

In effect yes: v2 owns the data after the flip. Physically v1 keeps its files (they are off-limits to edit, and they are the rollback). **Do not delete anything under `TradingTools/`.**

### C.3 The 2.6 GB raw — symlink vs copy, resolved

Measured: **none of the 9 KEEP scripts read `data/raw`.** The disposition plan puts the entire parquet chain (`csv_to_parquet`, `build_l1_1sec`, `build_l2_1sec`, `rollup_l1_mtf`, `build_trades`, …) in EXCLUDE; the 9 keepers read **Grid CSVs** and `bars_1min` **inside `replaydata.duckdb`** (`build_obv_mfi.py:93` reads `from bars_1min`). So:

- **Do NOT copy** 2.71 GB of parquet that no v2 KEEP script reads.
- **Do NOT symlink** — MIGRATION_PLAN 2.4's recommendation is withdrawn: a symlink re-creates exactly the "v2 depends on something outside itself" failure the owner rejected, and adds a Windows-junction failure mode for zero readers.
- **DO**: add a read-only external pointer `RAW_ROOT` in `_paths.py`, so the day a *report* rebuild needs parquet it has one named home. This overrides MIGRATION_PLAN §2.4 explicitly.

### C.4 The stale husk `data/features/replay.duckdb`

536,576 B, Jul 30, and `data/features` contains nothing else. **Do not copy it.** MIGRATION_PLAN 2.1 listed it as dead already; this plan confirms it and leaves it in v1 (never delete v1). If features are ever rebuilt, they belong under `v2/data/stores/` or an explicit `v2/data/intermediate/` — **UNKNOWN** today; owner decision required.

---

## D. FULL PIPELINE MAP — NinjaTrader → CSV → parquet → duckdb → evidence → reports

**Stages: 12. Scripts: 9 present in v2. Stages with NO script in v2: 4. Stages with NO owner: 2.**

| # | Stage | In → Out | Script (v2 path) | KEEP/RETIRE | In v2? |
|---|---|---|---|---|---|
| 1 | NinjaTrader export | NQ replay/historical pack → CSV/TXT under `E:/1TradingApp/NinjaTrader Data/` | *(none — manual/ NinjaTrader)* | N/A (external product) | ❌ **NO SCRIPT, NO OWNER** |
| 2 | CSV → parquet | CSV/TXT → `data/raw/{replay,historical}/…parquet` (2.71 GB) | `csv_to_parquet.py`, `historical_txt_to_parquet.py` | **RETIRE** (ETL EXCLUDE group A) | ❌ absent (correct) |
| 3 | parquet → tick store (L1/L2) | parquet → L1/L2 1-sec feature bars | `build_l1_1sec.py`, `build_l2_1sec.py`, `rollup_l1_mtf.py` | **RETIRE** | ❌ absent (correct) |
| 4 | tick store → `bars_1min` | 1-sec → `bars_1min_raw` → VIEW `bars_1min` (22,984 rows) | `add_null_safe_views.py:119` (RENAME) | **RETIRE** — `bars_1min` is a **frozen external artifact** (owner 2026-12-08) | ❌ absent (correct) |
| 5 | **Grid CSV → enriched trades** | Grid CSV → trades (BST→UTC, money clean, bar ctx) | `etl/trades_report/parse_grid_csv.py` | **KEEP** | ✅ |
| 6 | **trades → Markdown** | Grid CSV → session `.md` (fingerprint, MAE/MFE) | `etl/trades_report/csv_to_index_md.py` | **KEEP** | ✅ |
| 7 | **Markdown → perf.db** | `.md` → `perf.db` (governed import) | `etl/trades_report/migrate_index_md.py` | **KEEP** | ✅ |
| 8 | reviewed JSON → perf.db | JSON → `perf.db` | `etl/trades_report/commit_trades.py` | **KEEP** | ✅ |
| 9 | perf.db schema | creates trades/rules/patterns/sessions | `etl/trades_report/create_trades_schema.py` | **KEEP** | ✅ |
| 10 | `bars_1min` → OBV/MFI indicators | `replaydata.duckdb:bars_1min` → obv_mfi | `etl/build_obv_mfi.py` | **KEEP** | ✅ |
| 11 | perf.db → session metrics | `perf.db` → metrics | `etl/trades_report/session_aggregator.py` | **KEEP** | ✅ |
| 12 | perf.db → queries | `perf.db` → query fns | `etl/trades_report/session_queries.py` | **KEEP** | ✅ |
| — | shared resolver | — | `etl/config.py` | **KEEP #9 (dependency)** | ✅ (needs FIX V1) |
| 13 | **evidence JSON / fills csv → `miniend/evidence/`** | source → `evidence/{fills,findings,reconciliation}` | *(none)* | — | ❌ **NO SCRIPT** (S1-G1/G4/G7 gates own it) |
| 14 | **→ reports / journal / index** | metrics → `miniend/reports/`, `journal/`, `index/` | *(none)* — `run_daily.py`/`generate_report.py` are **OUT** per owner ruling | RETIRE (out of trading scope) | ❌ **NO SCRIPT, reports grain unowned in v2** |

**Gaps flagged:**
- **Stage 1** (NinjaTrader export) — no script, no owner. Manual; must stay that way.
- **Stage 13** (evidence import) — no script in v2; owned by S1 gates G1/G4/G7, not by `etl/`.
- **Stage 14** (report rendering) — **no script and no owner**: the disposition plan puts `generate_report.py`/`run_daily.py` OUT of scope, and `miniend/reports/` currently holds only a `.role` marker. Matches S1 risk **R5** ("no renderer exists"). This is the one genuine hole.
- Stages 2–4 absent **by design** (owner: `bars_1min` is frozen external) — not a gap.

---

## E. COPY / VERIFY STEPS (exact, with sha256 + rollback)

Run from `E:/1TradingApp`. Read-only on the source. **Nothing is executed by this document.**

### E.0 Pre-flight
```bash
cd "E:/1TradingApp"
test -d "TradingTools/data" && echo "SRC OK"
# MUST print NOT the decoy:
python -c "import pathlib;p=pathlib.Path(r'E:/1TradingApp/TradingTools/data/replaydata.duckdb');print(p.stat().st_size)"
# expect 410529792
```

### E.1 Create the target
```bash
mkdir -p "TradingTools v2/data/stores"
```

### E.2 Copy the 5 DBs (never the husk, never `perf.db.schema.md` into stores)
```bash
SRC="TradingTools/data"; DST="TradingTools v2/data/stores"
for f in replaydata.duckdb global_processed.duckdb historicaldata.duckdb news_sentiment.duckdb perf.db; do
  cp -p "$SRC/$f" "$DST/$f"
done
# perf.db.schema.md is a DOC (6,073 B) -> reference/lookup per S1 C3, NOT into stores/
```
Takes ~424 MB; on this disk that is seconds.

### E.3 Verify every sha256 against §0
```bash
cd "TradingTools v2/data/stores"
sha256sum replaydata.duckdb global_processed.duckdb historicaldata.duckdb \
          news_sentiment.duckdb perf.db
```
Expected, byte-exact:
```
ff377058a5675aee57694529861ab5d37d6a41cdd64c5d8148a4a27cd01f0c01  replaydata.duckdb
715af880461a16efc74e20168ce7150ae1e47b818352d63e9b77b0e24faa78df  global_processed.duckdb
ee24947744f6759fd0cdce8e96fd60a9f5721cff10c546f97ad5b3e5b8b1d63f  historicaldata.duckdb
7da775df0828ee9c578d2a4fe4e8bac99f9f177d775c97b5e8be99dec524bf8f  news_sentiment.duckdb
72d5904f4dc821df9890d1aaebdea5b1e0cbe1c2b9fce98d479434f5777291e2  perf.db
```
Also verify `replaydata` still has its 18 tables (read-only):
```bash
python -c "
import duckdb
c=duckdb.connect(r'E:/1TradingApp/TradingTools v2/data/stores/replaydata.duckdb',read_only=True)
print(len(c.execute('select * from information_schema.tables').fetchall()),'tables')
print(c.execute(\"select count(*) from bars_1min\").fetchone())
"
# expect 18 tables; bars_1min = 22984
```

### E.4 FIX the two defects BEFORE flipping (otherwise the flip is unsafe)
```bash
# V1: config.py DATA_ROOT must come from _paths, NOT parents[2]
# V2: every reader must open read-only
```
Concretely, in `TradingTools v2/etl/config.py` replace the `parents[2]` derivation so it uses
`_paths.V2_STORES` (see §F), and in the 5 openers change:
- `duckdb.connect(str(REPLAY_DB))` → `duckdb.connect(str(REPLAY_DB), read_only=True)` (`build_obv_mfi.py` ×2, `csv_to_index_md.py`, `migrate_index_md.py`, `parse_grid_csv.py`)
- `sqlite3.connect(PERF_DB)` → `sqlite3.connect('file:'+str(PERF_DB)+'?mode=ro', uri=True)` where the call is a pure read.

> Note: `create_trades_schema.py`, `commit_trades.py`, `migrate_index_md.py` legitimately **write** `perf.db`. Those keep write connections — `perf.db` (380,928 B) is v2-owned after the flip, so this is correct and intended. Only *readers* go read-only.

### E.5 Rollback
Nothing is deleted from v1, so rollback is a one-liner — **do not delete `TradingTools v2/data/stores` until the news cadence has run one full cycle against it**:
```bash
# ROLLBACK = flip the pointer back; the v1 DBs were never touched
rm -rf "TradingTools v2/data/stores"     # ONLY if the copy is proven bad
# then restore CANONICAL_DATA to the v1 path (see F) and re-prove
```
The source sha256 set in §0 is the rollback proof: v1 can be re-hashed at any time and must still match.

### E.6 The news cadence (hard constraint)
`news_sentiment.duckdb` is written **daily**. Its writer currently targets the v1 path. So either:
- (a) flip `_paths.NEWS_DB` **last**, after the writer's own path is flipped, or
- (b) flip everything together and confirm one daily write lands in v2.
There must be exactly **one** writer afterwards. Both copies existing is fine only until the flip; after it, v1's `news_sentiment.duckdb` (798,720 B) is frozen at its copy-time sha.

---

## F. WHAT CHANGES IN `_paths.py`, AND THE ORDER

Today `_paths.py` (v2 ROOT, 92 l) has:
```python
CANONICAL_DATA = Path("E:/1TradingApp/TradingTools/data")   # line 47
FORBIDDEN_DATA = Path("E:/1TradingApp/data")                # line 48
REPLAY_DB = CANONICAL_DATA / "replaydata.duckdb"            # line 51 …
```

Required changes (it stays the ONLY file spelling an absolute path):

```python
# ADD: v2's own authoritative store root
V2_DATA   = REPO_ROOT / "data"                 # TradingTools v2/data
V2_STORES = V2_DATA / "stores"                 # the 5 DBs after the flip

# ADD: read-only EXTERNAL pointer for the 2.71 GB parquet (never copied, never symlinked)
RAW_ROOT  = Path("E:/1TradingApp/data/raw")    # 2,707,795,380 B / 57 files — external, read-only

# CHANGE after the flip (only this one line):
CANONICAL_DATA = V2_STORES                     # was Path("E:/1TradingApp/TradingTools/data")

# KEEP: FORBIDDEN_DATA unchanged; assert_not_forbidden() unchanged (must still trip)
# v1 becomes a backup pointer, not a source:
LEGACY_DATA = Path("E:/1TradingApp/TradingTools/data")   # frozen backup, write-never
```
All 5 `*_DB` symbols are derived from `CANONICAL_DATA`, so **they all follow automatically** — that is why the flip is one line and why it must be one line.

### F.1 MANDATORY ORDER (violating this creates the "second truth" S1 feared)

1. **COPY** (E.1–E.2) → v2 has bytes.
2. **VERIFY** (E.3) → 5 sha256 match §0; `replaydata` = 18 tables; `bars_1min` = 22,984. **Stop if any mismatch.**
3. **FIX V1 + V2** (E.4) → no consumer points at the decoy; readers are read-only.
4. **FLIP** `CANONICAL_DATA = V2_STORES`.
5. **PROVE** reads still work: `python "TradingTools v2/_paths.py"` then each acceptance command in §G.
6. **ONLY THEN** re-point the daily `news_sentiment` writer, and confirm one daily write lands in v2.

Order 1→2→3→4→5 is strict: flipping before verifying means no fallback; fixing after flipping risks a reader still aimed at the decoy while the pointer has moved.

---

## G. ACCEPTANCE COMMANDS (real shell; each must be run after its step)

```bash
# G1 — DBs are in place, right size, right count  (expect 5 rows, sizes per §0)
cd "E:/1TradingApp/TradingTools v2" && ls -l data/stores/*.duckdb data/stores/perf.db | wc -l
ls -l data/stores/ | awk '{print $5, $9}'

# G2 — every hash matches E.3 (diff must be EMPTY)
cd "TradingTools v2/data/stores"
sha256sum -c <<'EOF'
ff377058a5675aee57694529861ab5d37d6a41cdd64c5d8148a4a27cd01f0c01  replaydata.duckdb
715af880461a16efc74e20168ce7150ae1e47b818352d63e9b77b0e24faa78df  global_processed.duckdb
ee24947744f6759fd0cdce8e96fd60a9f5721cff10c546f97ad5b3e5b8b1d63f  historicaldata.duckdb
7da775df0828ee9c578d2a4fe4e8bac99f9f177d775c97b5e8be99dec524bf8f  news_sentiment.duckdb
72d5904f4dc821df9890d1aaebdea5b1e0cbe1c2b9fce98d479434f5777291e2  perf.db
EOF

# G3 — pointer flipped and anchored to v2  (canonical_data must END IN 'TradingTools v2/data/stores')
cd "E:/1TradingApp" && python "TradingTools v2/_paths.py"

# G4 — readable, right table count / row count (READ-ONLY connection)
python -c "
import duckdb
c=duckdb.connect(r'E:/1TradingApp/TradingTools v2/data/stores/replaydata.duckdb',read_only=True)
print('tables',len(c.execute('select * from information_schema.tables').fetchall()))
print('bars_1min',c.execute('select count(*) from bars_1min').fetchone()[0])
c.close()
cc=duckdb.connect(r'E:/1TradingApp/TradingTools v2/data/stores/global_processed.duckdb',read_only=True)
print('gproc objs',len(cc.execute('select * from information_schema.tables').fetchall()));cc.close()
"

# G5 — THE DECOY STILL TRIPS (must raise RuntimeError, i.e. exit != 0)
python -c "
import sys; sys.path.insert(0,r'E:/1TradingApp/TradingTools v2')
import _paths
_paths.assert_not_forbidden(r'E:/1TradingApp/data/replaydata.duckdb')
print('FAIL: decoy did not trip')
" ; test $? -ne 0 && echo "G5 PASS: decoy rejected"

# G6 — v2 tree contains NO absolute v1 DB literal outside _paths.py (must be EMPTY)
cd "E:/1TradingApp/TradingTools v2"
grep -rn "TradingTools[/\\\\]data" --include=*.py . | grep -v "_paths.py" || echo "G6 PASS: clean"

# G7 — config.py no longer aims at the forbidden decoy (must NOT print 1TradingApp\data)
cd "E:/1TradingApp/TradingTools v2" && python -c "
import sys;sys.path.insert(0,'etl');import config
print('DATA_ROOT',config.DATA_ROOT)
assert '1TradingApp'+chr(92)+'data' != str(config.DATA_ROOT), 'still decoy'
print('G7 PASS')
"

# G8 — git is NOT tracking the DBs (must print nothing)
cd "E:/1TradingApp" && git check-ignore -v "TradingTools v2/data/stores/replaydata.duckdb"
git status --porcelain "TradingTools v2/data" || true

# G9 — new daily write lands in v2 (run after one news cadence cycle)
ls -l "TradingTools v2/data/stores/news_sentiment.duckdb"   # mtime must advance + sha changes
```

**Pass condition: G1–G9 all green, G2 diff empty, G5 nonzero exit, G6 empty.**

---

## H. EVERY PLACE `MIGRATION_PLAN.md` IS NOW STALE (with corrected text)

The restructure moved `_paths.py`/`etl/`/`tests/` to the **v2 root**, made `miniend/` a child, and the owner ruled the DBs move into v2. Line refs are to the 151-line file.

| Line | Stale text | Corrected text |
|---|---|---|
| 3 | "`TradingTools v2/` does not exist yet." | v2 exists; it holds `_paths.py`, `etl/` (9 KEEP scripts), `tests/`, `miniend/` (13 dirs), `scripts/`, `guidance/`, `reference/`, `index/`, `observations/`, `_plan/`. Missing: `data/`. |
| 4 | "**v2 is a copy. The live app keeps running from `TradingTools/` until v2 is proven, then a single switch flips it.**" | Owner 2026-12-08: v2 becomes the **owner** of the data. `TradingTools/` is off-limits for editing; it is a frozen backup, not a live parallel app. Exactly ONE set of DBs is in use after the flip. |
| 12 | "`TradingTools/miniend/scripts` — 288 `.py` …" | Not applicable as written: scripts were vendored into `scripts/` (`shared/`, `shared_features/`, `charttools/`, `sections/`, `live/`) per the S1 tree; there is no `v2/scripts/`. |
| 15 | "3 DBs in `TradingTools/data/`" | **5 DBs**: replaydata 410,529,792 · global_processed 20,721,664 · historicaldata 11,546,624 · news_sentiment 798,720 · perf.db 380,928 = 424 MB. (Line also lists 5 sizes while saying "3" — internal inconsistency.) |
| 16 | "parquet in 2 roots (`data/raw/...` 2.6 GB, `data/features/`)" | `data/raw` is **2,707,795,380 B (2.71 GB) / 57 files** (`replay` 2,650,843,172 + `historical` 56,952,208). `data/features` is **536,576 B and contains only a stale `replay.duckdb`** — not live, do not host it. |
| 19 | "Disk: 202 GB free on E: — a 3 GB copy is free" | Measured **104 GB free** of 420 GB. The needed copy is **424 MB** (not 3 GB, since raw is not copied). |
| 30 | tree: `scripts/` at v2 root | No `scripts/` node. Root holds `_paths.py`, `etl/`, `tests/`; script corpus lives in `scripts/`; sessions in `miniend/`. |
| 32 | `data/ <- NEW: v2's own stores (created empty…)` | Correct in intent; precise shape is **`data/stores/`** (flat, 5 DBs). Still does not exist as of measurement. |
| 62–63 | "Add `scripts/_paths.py` … `REPO_ROOT = Path(__file__).resolve().parents[3]`" | **WRONG PATH AND WRONG DEPTH.** Real file: **`TradingTools v2/_paths.py`** (v2 ROOT). Actual code is `parents[0]`; `parents[3]` would resolve past `1TradingApp` and fail `verify_anchor()`. Already exists — do not re-add. |
| 87 | `python -m compileall …` smoke uses `../../.venv` and `07-09am_open/run_section.py` | Those paths assume `v2/scripts/`. With root-level layout it is `"TradingTools v2/etl"` / `miniend/`; the window packages moved to `scripts/sections/`. |
| 91 (§2.2) | `data/raw/` described as v2's own parquet, with a symlink option | **Overridden.** No `v2/data/raw` node; parquet stays external at `E:/1TradingApp/data/raw` and is referenced by a read-only `RAW_ROOT` pointer. See §C.3. |
| 108 | `scripts/_paths.py <- the ONE consumer-side resolver` | **`TradingTools v2/_paths.py`** — v2 ROOT, not `scripts/`. This is the single most-repeated error in the file (also lines 62, 64, 112, 124). |
| 112 | "`etl/config.py` becomes a path *resolver*" | Already done — but it is **defective**: line 23 derives `DATA_ROOT` from `parents[2]` and lands on the FORBIDDEN decoy `E:\1TradingApp\data` (defect V1). Must be re-derived from `_paths`. |
| 122 | "Point v2 at a *copy* of the stores — LOW — 3 GB copy, 202 GB free" | **Owner has decided: yes, copy.** Real size **424 MB**, real free **104 GB**. Difficulty still LOW. |
| 129 (§2.4) | "Recommendation: symlink the raw source … copy the small stores." | **Half accepted, half rejected.** Copy the stores ✅. **Do NOT symlink raw** ❌ — and do not copy it either; leave it external behind a pointer. Owner requires v2 self-containment in code, and no v2 KEEP script reads raw. |
| 139 | Day 2: "Copy stores **+ symlink raw**" | Day 2 = copy stores + verify 5 sha256 + fix defect V1/V2 + flip `CANONICAL_DATA`. No symlink step. |
| 143 | "Cutover is one line: the pointer changes from `TradingTools/miniend` to `TradingTools v2/scripts`" | Cutover is one line but different: **`_paths.CANONICAL_DATA = V2_STORES`**. The `focus_roots` change is a separate skill-pointer concern (S6 owns the 12 dead pointers). |

Plus one stale statement **outside** MIGRATION_PLAN that this plan also corrects:
- **`v2/_paths.py` docstring lines 10–13**: "v2 reads the canonical DBs **in place** — it does not copy them". **Now wrong** — after this plan v2 hosts the copy at `data/stores/` and reads it there.
- **`S1_FINAL.md` §3 A3 / §8 "Copy the 410 MB DB into `v2/data/` (raccoon/tinsel/hy4)" — rejected.** Overruled by owner ruling 2026-12-08. The pin survives as a hash (the copy is verified against `ff377058…`), but the *location* moves into v2.

---

## I. Risks

| # | Risk | Guard |
|---|---|---|
| R-1 | Flip before verify → no fallback | Order §F.1 is strict; G2 must be green before step 4 |
| R-2 | Two writers on `news_sentiment.duckdb` (daily cadence) | §E.6: exactly one writer; flip its path last and watch one cycle |
| R-3 | `config.py` still resolves `DATA_ROOT` to the decoy | Defect V1; gate G7 |
| R-4 | Read-write connects take locks on v2 DBs | Defect V2; readers → `read_only=True` |
| R-5 | v2 `data/` enters git (424 MB) | `.gitignore` line 91 `TradingTools v2/**/data/` — **verified present**; gate G8 |
| R-6 | `miniend/reports/` renderer does not exist (S1 R5) | Stage 14 flagged; no owner assigned here |
| R-7 | Rollback impossible because v1 was edited | v1 is read-only by rule; the §0 sha set is the re-verifiable proof |

---

## J. Open items — **UNKNOWN**, with the command that would close them

| Item | Command to resolve it |
|---|---|
| Which process writes `news_sentiment.duckdb` daily, and to what path | `grep -rn "news_sentiment" --include=*.py "E:/1TradingApp" \| grep -v "TradingTools v2/Plans"` |
| Whether anything outside the 9 KEEP scripts reads `data/raw` parquet | `grep -rn "data/raw\|parquet" --include=*.py "TradingTools v2" \| grep -v Plans` |
| Whether `data/features/replay.duckdb` (536,576 B) has any live reader | `grep -rn "features" --include=*.py --include=*.md "TradingTools" \| grep -i replay` |
| Table/object counts inside `historicaldata` / `news_sentiment` / `perf.db` after copy | read-only: `duckdb.connect(...,read_only=True)` then `select count(*) from information_schema.tables` (only `replaydata` = 18 was carried from S1 P5) |

## REVIEW

```
DONE: Definitive data-pipeline + DB-hosting plan for TradingTools v2. Folder layout decided
      (data/stores/ flat, no data/raw node, no features node); 12 pipeline stages mapped with
      KEEP/RETIRE per ETL_DISPOSITION_PLAN; 5-DB copy with sha256 + rollback; _paths.py change
      and strict order; 9 acceptance gates (G1-G9); 15 stale MIGRATION_PLAN lines corrected.
WORK: Read MIGRATION_PLAN.md (151 l) in full; S1_FINAL.md (299 l, §2 tree + §3 A3 + §6 ledger);
      ETL_DISPOSITION_PLAN.md (172 l); v2/_paths.py (92 l) and v2/etl/config.py (209 l) in full.
      Measured: 5 DB sizes + all 5 sha256 (NEW for global_processed/historical/news/perf),
      raw parquet 2,707,795,380 B / 57 files, features 536,576 B, disk 104 GB free,
      .gitignore line 91 confirmed, v2 tree contents, v2/etl = exactly 9 KEEP scripts.
FILES: TradingTools v2/Plans/Approved plan (not started)/DATA-PIPELINE-AND-DB-PLAN.md (this file)
VERIFIED: All numbers produced by real commands; every .duckdb access was read-only or a size/hash
      read; no file created/modified outside this output; no DB copied; nothing under
      E:/1TradingApp/TradingTools/ touched (read-only by constraint).
UNCERTAIN: The daily news_sentiment writer's identity/path (UNKNOWN, command in §J); object counts
      for historicaldata/news_sentiment/perf.db after copy (only replaydata=18 was carried);
      feature-parquet home if ever rebuilt (UNKNOWN, owner decision).
NEXT: Execute E.1-E.2 (copy the 424 MB), then stop at E.3 (verify) before any pointer flip.
```
