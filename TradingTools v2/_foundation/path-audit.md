# Path audit — `TradingTools v2/miniend/`

Scope: every `.py` file under `E:/1TradingApp/TradingTools v2/miniend/`.
Method: regex sweep for `os.path.join`, `Path()`, `open()`, `glob()`, `parents[]`,
`__file__`, `os.getcwd`, `_paths` imports, and `'..'` / separator-bearing literals;
then each hit resolved numerically and checked against the filesystem and against
`Plans/Approved plan (not started)/Trading PRODUCTION/S1_FINAL.md` §2.

Reference anchor (`_paths.py` L25): `REPO_ROOT = Path(__file__).resolve().parents[1]`
→ `E:/1TradingApp/TradingTools v2`. Exports: `APP_ROOT`, `CANONICAL_DATA`,
`FORBIDDEN_DATA`, `REPLAY_DB`, `GLOBAL_DB`, `HISTORICAL_DB`, `PERF_DB`, `NEWS_DB`.

## File classification

| file | classification | evidence (line numbers + snippet) |
|---|---|---|
| `miniend/_paths.py` | RESOLVER (the resolver itself) | L32–33 only absolute literals: `CANONICAL_DATA = Path("E:/1TradingApp/TradingTools/data")` / `FORBIDDEN_DATA = Path("E:/1TradingApp/data")`; L25 `REPO_ROOT = Path(__file__).resolve().parents[1]` |
| `etl/config.py` | RESOLVER-CLEAN (with 2 internal-only caveats) | L18–19 `sys.path.insert(0, str(Path(__file__).resolve().parents[1]))` / `from _paths import APP_ROOT, CANONICAL_DATA, HISTORICAL_DB, PERF_DB, REPLAY_DB`; L26 `TRADINGTOOLS_DATA = CANONICAL_DATA`; L45 `MARKET_DATA_DB = CANONICAL_DATA / "market_data.db"`; L48–49 `NINJA_REPLAY_DIR = APP_ROOT / "NinjaTrader Data" / "NQ Replay data"` |
| `etl/build_obv_mfi.py` | RESOLVER-CLEAN | L30–31 `sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # miniend/ (holds _paths.py)` / `from _paths import REPLAY_DB`; L91, L134 `con = duckdb.connect(str(REPLAY_DB))` |
| `tooling/live/query-ai/_raccoon_query.py` | RESOLVER-CLEAN | L36–37 `sys.path.insert(0, str(Path(__file__).resolve().parents[3]))` / `from _paths import REPLAY_DB`; L57 `con = duckdb.connect(str(REPLAY_DB), read_only=True)` |
| `tooling/live/query-ai/session_startup.py` | RESOLVER-CLEAN (one `_paths`-derived default) | L19–20 `sys.path.insert(0, str(Path(__file__).resolve().parents[3]))` / `from _paths import REPLAY_DB, REPO_ROOT`; L29 `default=str(REPLAY_DB)`; L30 `default=str(REPO_ROOT / "miniend" / "TradingWorkflow" / "Trading sessons")` |
| `etl/trades_report/session_queries.py` | RESOLVER-CLEAN | L22–23 `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))` / `from _paths import PERF_DB`; L28 `conn = sqlite3.connect(str(PERF_DB))` (same pattern L42/44, 116/120, 148/152, 174/178, 205/209, 236/240) |
| `etl/trades_report/session_aggregator.py` | RESOLVER-CLEAN | L24–26 `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))` / `from _paths import PERF_DB as _PERF_DB`; L315 `conn = sqlite3.connect(PERF_DB)` |
| `etl/trades_report/create_trades_schema.py` | RESOLVER-CLEAN | L15–16 `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))` / `from _paths import PERF_DB as _PERF_DB`; L189 `conn = sqlite3.connect(PERF_DB)`; L184 `print(f"✅ Schema created/updated in {PERF_DB}")` |
| `etl/trades_report/commit_trades.py` | RESOLVER-CLEAN | L22–24 `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))` / `from _paths import PERF_DB as _PERF_DB`; L233 `conn = sqlite3.connect(PERF_DB)`. L228 `with open(filepath, 'r') as f:` where `filepath = sys.argv[1]` (L221) — caller-supplied, not self-derived |
| `etl/trades_report/migrate_index_md.py` | **SUSPECT** | L29–31 `TRADING_TOOLS_DIR = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))` / `INDEX_MD = os.path.join(TRADING_TOOLS_DIR, 'miniend', 'TradingWorkflow', 'Trading sessons', 'Trading_Index.md')`; L32 `OUTPUT_JSON = os.path.join(SCRIPT_DIR, 'migrated_trades.json')` (LOCAL-RELATIVE-OK) |
| `etl/trades_report/parse_grid_csv.py` | **SUSPECT** | L29–30 `TRADING_TOOLS_DIR = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))` / `CSV_DIR = os.path.join(TRADING_TOOLS_DIR, 'miniend', 'TradingWorkflow', 'Trading sessons')`; L214–215 `pattern = os.path.join(CSV_DIR, 'NinjaTrader Grid *.csv')` / `files = glob.glob(pattern)`; L258 `output_file = os.path.join(SCRIPT_DIR, 'enriched_trades.json')` (LOCAL-RELATIVE-OK) |
| `etl/trades_report/csv_to_index_md.py` | **SUSPECT** | L84–86 `TRADING_TOOLS_DIR = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))` / `CSV_DIR = os.path.join(TRADING_TOOLS_DIR, 'miniend', 'TradingWorkflow', 'Trading sessons')` / `INDEX_MD = os.path.join(..., 'Trading_Index.md')`; L786–787 `pattern = os.path.join(CSV_DIR, 'NinjaTrader Grid *.csv')` / `files = glob.glob(pattern)` |
| `tests/test_foundation.py` | RESOLVER-CLEAN (the guard) | L28 `MINIEND_ROOT = Path(__file__).resolve().parents[1]`; L32 `import _paths`; L44 `anchor = _paths.verify_anchor()`; L98 `pattern = re.compile(r"[A-Za-z]:[/\\]+" + GATED_TOKEN, re.IGNORECASE)` |

## SUSPECT FILES

### 1. The shared defect — `TRADING_TOOLS_DIR` lands in the wrong tree (3 files)

All three use the identical three-`dirname` climb:

```python
TRADING_TOOLS_DIR = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))
```

- `csv_to_index_md.py` **L84** (then L85 `CSV_DIR`, L86 `INDEX_MD`)
- `migrate_index_md.py` **L29** (then L30–31 `INDEX_MD`)
- `parse_grid_csv.py` **L29** (then L30 `CSV_DIR`)

`SCRIPT_DIR` is `miniend/etl/trades_report/` (set at `csv_to_index_md.py` L78:
`SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))`). Resolving the climb:

```
dirname x1 -> E:\1TradingApp\TradingTools v2\miniend\etl
dirname x2 -> E:\1TradingApp\TradingTools v2\miniend
dirname x3 -> E:\1TradingApp\TradingTools v2      <-- TRADING_TOOLS_DIR
```

So `CSV_DIR` becomes:

```
E:\1TradingApp\TradingTools v2\miniend\TradingWorkflow\Trading sessons   (does NOT exist)
```

The directory that actually exists is one tree over:

```
E:\1TradingApp\TradingTools\miniend\TradingWorkflow\Trading sessons      (exists — verified)
```

A repo-wide walk for a directory named `Trading sessons` returns exactly one hit:
`E:/1TradingApp\TradingTools\miniend\TradingWorkflow`.

**Why this is a real defect, and why the guard cannot see it:**

1. **It is the same failure class as the prior `miniend/miniend` incident.** The path is
   assembled from non-literal pieces (`SCRIPT_DIR` + three `dirname` calls + string
   segments `'miniend'`, `'TradingWorkflow'`, `'Trading sessons'`), so it contains no
   absolute literal. `test_foundation.py` L98 greps for a `[A-Za-z]:[/\\]+` drive-letter
   literal and therefore passes — exactly the blind spot described in the brief.
2. **No `'TradingTools v2'` name assertion catches it.** The resolved string contains
   `TradingTools v2` and does not double `miniend`, so the L11
   `test_no_doubled_segment` canary (`"miniend/miniend"`) is also silent.
   The prior bug produced a *doubled segment*; this one produces a *wrong parent* —
   it silently points into the **target** tree (`TradingTools v2`) instead of the
   **source** tree (`TradingTools`). Same symptom: every downstream path is dead.
3. **§2 of S1_FINAL.md confirms the node should not be there.** The frozen tree
   listing (L42–135) has **no `miniend/` child under `TradingTools v2/`** at all, and
   L39 pins `SRC = E:/1TradingApp/TradingTools/miniend/` as the source of that data.
   L135 further states `(NO data/ node — canonical DB external + pinned)`.
4. **Failure is silent.** `parse_grid_csv.py` L215–219 and `csv_to_index_md.py`
   L787 do `glob.glob(pattern)` and branch on emptiness; `find_latest_csv()`
   returns `None` rather than erroring. Nothing raises.

Fix direction (not applied — read-only): derive from `_paths.py` rather than a
`dirname` climb, e.g. an explicit sibling-root anchor for the source tree, since
`_paths.py` currently exports no name for `E:/1TradingApp/TradingTools`.

### 2. Secondary — `'..'` escape in `parse_grid_csv.py` L218

```python
old_pattern = os.path.join(CSV_DIR, '..', 'Old TradingSessons', 'NinjaTrader Grid *.csv')
```

This is the only `'..'` in the tree. It stays inside `TradingWorkflow/` (it is one
level up from `Trading sessons`), so it does **not** leave `TradingTools v2` — but it
is a relative escape built on the already-wrong `CSV_DIR`, so it inherits defect #1
and compounds it. Also note this literal preserves the misspelling `Sessons`, which
`S1_FINAL.md` L138 forbids for *new* paths (`No new path may contain
Sessons/sessons`).

### 3. Not a defect, but worth recording — `config.py` L22–23

```python
PROJECT_ROOT = Path(__file__).parent.parent.parent  # etl -> miniend -> TradingTools v2
DATA_ROOT = PROJECT_ROOT / "data"  # <1TradingApp>/data (raw data)
```

The comment on L23 says `<1TradingApp>/data` but the code resolves to
`E:\1TradingApp\TradingTools v2\data`, which does not exist (verified), and per
S1_FINAL.md L135 there is deliberately **no `data/` node** under the target root.
Everything derived from `DATA_ROOT` (L35–42, the `RAW_*` raw-data paths) therefore
points at a nonexistent tree. These are currently unused processing-intermediate
constants, so nothing breaks today — but the comment is wrong and the derivation
bypasses `_paths.py`, which exports no raw-data root. Classified RESOLVER-CLEAN for
DB access (all DB names come from `_paths.py`) with this caveat recorded.

## Answers to the two specific questions

- **Does anything resolve to `TradingTools/data/` (canonical DB)?** Yes, correctly —
  and only via `_paths.py`. `_paths.py` L32 `CANONICAL_DATA` feeds `REPLAY_DB`,
  `GLOBAL_DB`, `HISTORICAL_DB`, `PERF_DB`, `NEWS_DB` (L36–40), and every DB consumer
  imports those names. No file re-derives a DB path. The decoy root
  `E:/1TradingApp/data` is referenced only inside `_paths.py` (L33, as
  `FORBIDDEN_DATA`) — never by a consumer. **Clean.**
- **Does anything reach OUTSIDE `TradingTools v2` via `'..'`?** No. The single `'..'`
  (`parse_grid_csv.py` L218) stays within `TradingWorkflow/`. `_paths.py` does reach
  outside deliberately via `APP_ROOT` (`REPO_ROOT.parent`, L29) for the NinjaTrader
  exports, used at `config.py` L48–49 — that is a named, intentional anchor, not an
  escape.

## SUMMARY

- **Files scanned:** 13 `.py` files (including `_paths.py` itself and the test guard).
- **RESOLVER-CLEAN:** 10 — `_paths.py` (the resolver), `etl/config.py`,
  `etl/build_obv_mfi.py`, `tooling/live/query-ai/_raccoon_query.py`,
  `tooling/live/query-ai/session_startup.py`, `etl/trades_report/session_queries.py`,
  `etl/trades_report/session_aggregator.py`,
  `etl/trades_report/create_trades_schema.py`, `etl/trades_report/commit_trades.py`,
  `tests/test_foundation.py`.
- **LOCAL-RELATIVE-OK:** 0 standalone; 2 such constructions occur inside SUSPECT files
  (`migrate_index_md.py` L32, `parse_grid_csv.py` L258 — both write output JSON next
  to the script, acceptable).
- **SUSPECT:** 3 — `csv_to_index_md.py`, `migrate_index_md.py`, `parse_grid_csv.py`.

All three share one root cause: the three-`dirname` `TRADING_TOOLS_DIR` climb whose
hard-coded count is one short for this tree layout, landing every derived path in
`TradingTools v2/miniend/TradingWorkflow/Trading sessons` instead of the real
`TradingTools/miniend/TradingWorkflow/Trading sessons`.

Note on the pytest guard: `tests/test_foundation.py` (6 tests) passes throughout —
it greps for absolute drive-letter literals and for `miniend/miniend`, and neither
pattern matches a path built by climbing `dirname` three times. This is precisely
the "what the guard cannot see" class the brief asked about.
