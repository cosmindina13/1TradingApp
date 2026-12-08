# TradingTools v2 — Migration Plan (scripts + data pipeline)

Status: proposal, 2026-11-30. Nothing in this plan has been executed. `TradingTools v2/` does not exist yet.
Ground rule: **v2 is a copy. The live app keeps running from `TradingTools/` until v2 is proven, then a single switch flips it.**

---

## 0. What was actually measured (not guessed)

| Thing | Measured value |
|---|---|
| `TradingTools/miniend/scripts` | 288 `.py` files, 34 MB, 540 git-tracked files |
| Files containing an absolute `E:\1TradingApp\...` literal | **96** |
| Absolute DB-path literals | **87** (`replaydata.duckdb` 109 name-hits, `global_processed.duckdb` 48, `news_sentiment.duckdb` 6) |
| Live stores | **3** DBs in `TradingTools/data/` (replay 410 MB, global_processed 20 MB, historical 11 MB, perf 0.4 MB, news_sentiment 0.5 MB) + parquet in **2** roots (`data/raw/...` 2.6 GB, `data/features/`) |
| Stale duplicates found | `data/replaydata.duckdb` (12 KB, Aug 5), `data/features/replay.duckdb` (0.5 MB) — dead husks, not the live DB |
| `TradingTools/etl` | 18 top-level scripts + `support_tools/`, `trades_report/`; **every path flows through one file**, `etl/config.py` |
| Runtime | `.venv` (Python 3.11.15, duckdb 1.5.5, pandas 3.0.5) — v2 reuses it, no second venv |
| Disk | 202 GB free on E: — a 3 GB copy is free |

---

## PART 1 — Copy `miniend/scripts` into v2

### 1.1 Target layout

```
TradingTools v2/
  README.md              <- "copy, not cutover" banner
  scripts/               <- byte copy of TradingTools/miniend/scripts
  etl/                   <- copy of TradingTools/etl (Part 2)
  data/                  <- NEW: v2's own stores (created empty, see Part 2)
  _migration/
    PATH_SWEEP.md        <- the 96-file list, generated
    SMOKE.md             <- the acceptance commands + results
```

Copy command (run once, re-runnable, never touches the source):

```bash
cd "E:/1TradingApp"
mkdir -p "TradingTools v2/_migration"
cp -r "TradingTools/miniend/scripts" "TradingTools v2/scripts"
cp -r "TradingTools/etl"             "TradingTools v2/etl"
find "TradingTools v2" -name __pycache__ -type d -prune -exec rm -rf {} +
```

### 1.2 What breaks — the four classes, with counts

| # | Break | Count | Symptom in v2 | Fix cost |
|---|---|---|---|---|
| 1 | Absolute DB literals `.../TradingTools/data/X` | 87 hits / 96 files | v2 reads/writes the **OLD** DBs. Silent — no error, wrong source of truth | 1 sweep script, ~30 min, mechanical |
| 2 | `parents[N]` depth anchors (`parents[2]`=scripts, `parents[3]`=TradingTools in `core/store.py`) | ~40 hits | `parents[3]` in v2 = `TradingTools v2` → `TOOLS_ROOT/data/global_processed.duckdb` resolves to a **non-existent** dir; `store.py` asserts and dies | 1 line in `core/store.py` + sweep; `store.py` is the only writer, so this is the highest-value single fix |
| 3 | One hardcoded `sys.path.insert(0, "E:/1TradingApp/TradingTools/miniend/scripts")` | 1 (`07-09am_open/pipelines/scan_07_00am_opening.py:18`) | imports the OLD `shared/` — v2 silently runs old measurement code | delete the line, rely on `parents[2]` |
| 4 | Absolute output dirs in **retired** scanners | 7 (all under `.retired/` or `tools/` of 09-10am) | writes land in the old tree | none needed — retired, excluded from the sweep |

**Not a break:** everything under `charttools/` (`state/*.json`, `pages/`, `vendor/`) is relative to `__file__` — it copies clean.
**Not a break:** the 20 `*/findings`, `*/reports` dirs are `Path(__file__).parent.parent / "findings"` — relative, copies clean.

### 1.3 The fix, in order (one sweep, one verify)

1. Add `scripts/_paths.py` (new, ~40 lines) — the only place a DB path is spelled:
   `REPO_ROOT = Path(__file__).resolve().parents[3]` (v2/scripts/_paths.py → `TradingTools v2`), then `DATA`, `REPLAY_DB`, `GLOBAL_DB`, `HISTORICAL_DB`, `PERF_DB`, `NEWS_DB`.
2. Sweep `scripts/` for `E:[/\\]1TradingApp[/\\]TradingTools[/\\]data` → replace with `_paths` import. 96 files, regex-safe, then `py_compile` all 288.
3. `core/store.py`: `TOOLS_ROOT = parents[3]` stays correct **only because** v2 keeps the same depth (`TradingTools v2/scripts/core/store.py` → parents[3] = `TradingTools v2`). Add a comment + let `_assert_db_path()` prove it.
4. Delete the one hardcoded `sys.path` line.
5. Verify: `python -m compileall -q "TradingTools v2/scripts"` → 0 errors; then the smoke run in §1.4.

### 1.4 Acceptance (the "how hard to fix" answer, made concrete)

```bash
cd "E:/1TradingApp/TradingTools v2/scripts"
../../.venv/Scripts/python.exe 07-09am_open/run_section.py --check      # evidence gate, exit 0
../../.venv/Scripts/python.exe orchestrator/run_all.py --dry-run        # every section resolves
grep -rn "TradingTools[/\\]data" . --include=*.py | grep -v _paths.py   # must be EMPTY
```

**Difficulty: LOW.** No logic changes, no redesign — one mechanical sweep + one new 40-line file. Estimated 2–4 hours including the smoke runs. The risk is not the edit, it's *silence*: without the `grep` gate in §1.4, v2 would happily run on old data and look fine.

---

## PART 2 — Data pipeline into v2, with a better design

### 2.1 Today's spread (the actual 3+2 problem)

| Layer | Where | Verdict |
|---|---|---|
| Final stores | `TradingTools/data/` (5 files) | live, keep |
| Raw parquet | `data/raw/{replay, historical}/...` (2.6 GB) | live, keep |
| Feature parquet | `data/features/` | live, keep |
| Stale husks | `data/replaydata.duckdb`, `data/features/replay.duckdb` | dead (12 KB / 0.5 MB, Aug 5) — delete in the live tree only after a `git log` proves no reader |
| ETL code | `TradingTools/etl/` (18 scripts) + `etl/support_tools/` + `etl/trades_report/` | live, one config |
| Consumer DB literals | 96 files under `scripts/` | the real mess |

So it is **not** 3 DBs scattered — it is **1 config + 96 hardcoded literals** that *look* like 3 folders.

### 2.2 Target design (v2 only)

```
TradingTools v2/
  etl/
    config.py            <- becomes a path *resolver*, not a constant list
    stages/              <- csv_to_parquet, build_l1/l2, build_trades, rollup, views
    support_tools/
  data/
    raw/                 <- v2's own parquet (or a symlink to the shared 2.6 GB, see 2.4)
    stores/              <- replaydata / historicaldata / global_processed / perf / news
  scripts/_paths.py      <- the ONE consumer-side resolver, imports nothing from etl
```

Rules that make it "better" without being a rewrite:
- **One resolver, two consumers.** `etl/config.py` (writer side) and `scripts/_paths.py` (reader side) both derive from `REPO_ROOT`; neither spells a path twice.
- **Stores are named once.** `stores/` replaces the 5 loose files; the stale husks are not copied.
- **No section-named tables** (already enforced by `core/store.py`) — v2 keeps that invariant.
- **Parquet stays outside git** (`.gitignore` already covers `data/`, `*.duckdb`, `*.parquet`) — v2 inherits that for free.

### 2.3 Difficulty

| Step | Difficulty | Why |
|---|---|---|
| Copy `etl/` + rewrite `config.py` as resolver | **LOW** | all 18 scripts already import `config`; only `build_trades.py` (2 lines) and `csv_to_parquet.py` (1 default) carry their own literals |
| Point v2 at a *copy* of the stores | **LOW** | 3 GB copy, 202 GB free |
| Rebuild parquet from source in v2 | **MEDIUM** | source CSVs are under `NinjaTrader Data/` (outside the repo) — must stay readable; a full replay rebuild is hours of CPU, so v2 reuses the existing parquet at first |
| Switch consumers from old literals to `_paths` | **LOW–MEDIUM** | 96 files, mechanical, but needs the `grep` gate to prove zero remain |
| Prove v2 output == v1 output | **MEDIUM** | run both on 1 date, diff the evidence JSON byte-for-byte |

### 2.4 The one decision to make before copying

Shared parquet (2.6 GB) — **symlink** `TradingTools v2/data/raw -> ../../data/raw` (zero copy, both trees read the same immutable source), or **copy** it (full isolation, +2.6 GB, 202 GB free). Recommendation: symlink the raw source (it is immutable and gitignored), copy the small stores.

---

## PART 3 — Multi-day order of operations

| Day | Work | Done when |
|---|---|---|
| 1 | Copy `scripts` + `etl` into v2 (§1.1). Add `_paths.py`. Run the sweep. | `compileall` clean, `grep` gate empty |
| 2 | Copy stores + symlink raw (§2.4). `run_section.py --check` green in v2. | v2 smoke passes on 1 date |
| 3 | Byte-diff v1 vs v2 evidence JSON for 3 dates (07-31, 08-05, 08-11 excluded — rollover days, no session). | 0 diffs |
| 4 | Delete the stale husks in the **live** tree only (after `git log` proves no reader). Update `.hermes/skills/*` pointers to v2. | live app untouched, v2 authoritative for new work |
| 5+ | Move new features into v2 only; never edit v1 again except critical fixes. | v1 frozen |

**Cutover is one line:** the `.hermes.md` / skill `focus_roots` pointer changes from `TradingTools/miniend` to `TradingTools v2/scripts`. Nothing else has to move.

---

## Raccoon notes

- The scariest part isn't the copy, it's that v2 can run **silently on the old DBs** and hand you numbers that look right. The `grep` gate in §1.4 is the whole safety net — don't skip it.
- `core/store.py` is the single writer and already carries a `_assert_db_path()` that *proves* the anchor. That one file is the canary: if v2's `store.py` is happy, the depth is right.
- If it all goes wrong, we live in the walls. 🦝