"""P1.2 — PROVE that every path constant resolves to something that EXISTS on disk.

Why this file exists
--------------------
The gate's stated failure mode: a previous sweep left ``TRADING_TOOLS_DIR`` one
``parents[]`` short, so ``CSV_DIR`` resolved to ``miniend/miniend/TradingWorkflow``.
``compileall`` passed. The grep gate passed. Every CSV path was dead — and a dead
path **raises nothing**: it returns an empty glob, or opens a 0-row DB. Green is
not evidence.

So this test does the one thing a grep cannot: it imports the two canonical path
modules and asserts ``os.path.exists()`` is True for EVERY path constant they
export.

Run it:
    C:/Python314/python.exe "TradingTools v2/tests/test_paths_resolve.py"

Exit 0 = every resolvable path exists. Non-zero = at least one dead path.

What counts as "resolvable"
---------------------------
Some constants legitimately do not exist yet and are not expected to (they are
directories the pipeline creates on demand, e.g. ``OUT_ROOT`` before a first
merge, or inputs that live outside the repo like the NinjaTrader export folders).
Those are declared explicitly in ``ALLOWED_MISSING`` with a reason. **Adding a
name to that set is a build decision, not a test fix** — if you find yourself
adding one, you have found a dead path, so go fix the path.
"""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

V2_ROOT = Path(__file__).resolve().parents[1]

# ── Constants allowed to be absent, each with a reason ───────────────────────
ALLOWED_MISSING = {
    # Created by ensure_directories()/first run; not required to pre-exist.
    ("etl.config", "PROCESSING_DIR"): "created on demand by ensure_directories()",
    ("etl.config", "RAW_REPLAY_L1"): "structure-only mirror, created on demand",
    ("etl.config", "RAW_REPLAY_L2"): "structure-only mirror, created on demand",
    ("etl.config", "RAW_HISTORICAL_TICK_BID"): "structure-only mirror, created on demand",
    ("etl.config", "RAW_HISTORICAL_TICK_ASK"): "structure-only mirror, created on demand",
    ("etl.config", "RAW_HISTORICAL_TICK_LAST"): "structure-only mirror, created on demand",
    ("etl.config", "RAW_HISTORICAL_BARS_1MIN"): "structure-only mirror, created on demand",
    ("etl.config", "RAW_HISTORICAL_BARS_15SEC"): "structure-only mirror, created on demand",
    ("etl.config", "RAW_HISTORICAL_BARS_5SEC"): "structure-only mirror, created on demand",
    ("etl.config", "MARKET_DATA_DB"): "legacy sqlite DB, never copied into v2",
    # Live outside the repo entirely.
    ("etl.config", "NINJA_HISTORICAL_DIR"): "external NinjaTrader export folder (NQ 07-29), absent on this box",
    ("etl.config", "NINJA_REPLAY_DIR"): "external NinjaTrader export folder, absent on some boxes",
    ("etl.config", "DATA_ROOT"): "may be created on demand",
}

# These must be FILES, not just existing things (a dir named like a DB is a bug).
MUST_BE_FILE = {
    ("_paths", "REPLAY_DB"),
    ("_paths", "GLOBAL_DB"),
    ("_paths", "HISTORICAL_DB"),
    ("_paths", "PERF_DB"),
    ("_paths", "NEWS_DB"),
    ("_paths", "V2_INDEX_MD"),
}

# These must be DIRECTORIES.
MUST_BE_DIR = {
    ("_paths", "REPO_ROOT"),
    ("_paths", "DATA_ROOT"),
    ("_paths", "DUCKDB_ROOT"),
    ("_paths", "PARQUET_ROOT"),
    ("_paths", "RAW_ROOT"),
    ("_paths", "CANONICAL_DATA"),
    ("_paths", "SRC_ROOT"),
}


def _load(mod_name: str, path: Path):
    spec = importlib.util.spec_from_file_location(mod_name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def _iter_path_constants(mod, mod_name: str):
    """Yield (name, Path) for every module-level Path constant."""
    for name in sorted(dir(mod)):
        if name.startswith("_"):
            continue
        val = getattr(mod, name)
        if isinstance(val, Path):
            yield (mod_name, name), val
        elif isinstance(val, (tuple, list)) and val and all(isinstance(x, Path) for x in val):
            for i, item in enumerate(val):
                yield (mod_name, f"{name}[{i}]"), item


def main() -> int:
    if str(V2_ROOT) not in sys.path:
        sys.path.insert(0, str(V2_ROOT))

    modules = {}
    try:
        modules["_paths"] = _load("_paths", V2_ROOT / "_paths.py")
    except Exception as exc:                                   # pragma: no cover
        print(f"FATAL: cannot import _paths.py: {exc}")
        return 2
    try:
        modules["etl.config"] = _load("etl.config", V2_ROOT / "etl" / "config.py")
    except Exception as exc:                                   # pragma: no cover
        print(f"FATAL: cannot import etl/config.py: {exc}")
        return 2

    failures: list[str] = []
    passes = 0
    allowed = 0

    for mod_name, mod in modules.items():
        print(f"\n=== {mod_name} ===")
        for key, val in _iter_path_constants(mod, mod_name):
            reason = ALLOWED_MISSING.get(key)
            exists = os.path.exists(str(val))

            if exists:
                detail = ""
                if key in MUST_BE_FILE and not val.is_file():
                    failures.append(f"{mod_name}.{key[1]} exists but is NOT a file: {val}")
                    print(f"  FAIL  {key[1]:26s} {val}  (expected a FILE)")
                    continue
                if key in MUST_BE_DIR and not val.is_dir():
                    failures.append(f"{mod_name}.{key[1]} exists but is NOT a directory: {val}")
                    print(f"  FAIL  {key[1]:26s} {val}  (expected a DIR)")
                    continue
                if key in MUST_BE_FILE:
                    detail = " [file]"
                elif key in MUST_BE_DIR:
                    detail = " [dir]"
                passes += 1
                print(f"  ok    {key[1]:26s} {val}{detail}")
            elif reason:
                allowed += 1
                print(f"  skip  {key[1]:26s} {val}  ({reason})")
            else:
                failures.append(f"{mod_name}.{key[1]} resolves to a DEAD path: {val}")
                print(f"  FAIL  {key[1]:26s} {val}  <-- DEAD PATH")

    # ── Extra assertions that a grep can never give you ──────────────────────
    p = modules["_paths"]
    print("\n=== semantic assertions ===")

    def check(label, cond, detail=""):
        nonlocal passes
        if cond:
            passes += 1
            print(f"  ok    {label}")
        else:
            failures.append(f"{label} {detail}".strip())
            print(f"  FAIL  {label} {detail}")

    check("REPO_ROOT is named 'TradingTools v2'", p.REPO_ROOT.name == "TradingTools v2",
          f"(got {p.REPO_ROOT})")
    check("every ALL_DBS entry is a file", all(d.is_file() for d in p.ALL_DBS),
          f"(got {[str(d) for d in p.ALL_DBS if not d.is_file()]})")
    check("no DB lives under FORBIDDEN_DATA",
          all(str(p.FORBIDDEN_DATA).lower() not in str(d).lower() for d in p.ALL_DBS))
    check("CANONICAL_DATA != FORBIDDEN_DATA", p.CANONICAL_DATA != p.FORBIDDEN_DATA,
          f"({p.CANONICAL_DATA} vs {p.FORBIDDEN_DATA})")

    # The two corpora that gate P1.2 must be reachable AND populated.
    for label, d in (("V2_TRADING_WORKFLOW_ROOT", p.V2_TRADING_WORKFLOW_ROOT),
                     ("V2_TRADING_SESSONS", p.V2_TRADING_SESSONS),
                     ("TRADING_SESSIONS (v1)", p.TRADING_SESSIONS)):
        populated = d.is_dir() and any(d.iterdir())
        check(f"{label} exists and is non-empty", populated, f"({d})")

    # csv_to_index_md must resolve its CSV_DIR to something that ACTUALLY HAS CSVs.
    try:
        spec = importlib.util.spec_from_file_location(
            "csv_to_index_md", V2_ROOT / "etl" / "trades_report" / "csv_to_index_md.py")
        c = importlib.util.module_from_spec(spec)
        sys.modules["csv_to_index_md"] = c
        spec.loader.exec_module(c)
        import glob as _glob
        found = _glob.glob(os.path.join(c.CSV_DIR, "NinjaTrader Grid *.csv"))
        check("csv_to_index_md.CSV_DIR contains Grid CSVs", len(found) > 0,
              f"(CSV_DIR={c.CSV_DIR}, found {len(found)})")
        check("csv_to_index_md.INDEX_MD exists", os.path.isfile(c.INDEX_MD), f"({c.INDEX_MD})")
        check("csv_to_index_md.PERF_DB exists", os.path.isfile(c.PERF_DB), f"({c.PERF_DB})")
    except Exception as exc:
        failures.append(f"csv_to_index_md import failed: {exc}")
        print(f"  FAIL  csv_to_index_md import: {exc}")

    # Every trades_report module must resolve PERF_DB to a real file.
    for name in ("commit_trades", "create_trades_schema", "migrate_index_md",
                 "parse_grid_csv", "session_aggregator", "session_queries"):
        try:
            m = _load(f"tr_{name}", V2_ROOT / "etl" / "trades_report" / f"{name}.py")
            db = getattr(m, "PERF_DB", None)
            ok = db is not None and os.path.isfile(str(db))
            check(f"{name}.PERF_DB is a real file", ok, f"(got {db})")
        except Exception as exc:
            failures.append(f"{name} failed to import: {exc}")
            print(f"  FAIL  {name} import: {exc}")

    print("\n" + "=" * 70)
    print(f"PASSED: {passes}   ALLOWED-MISSING: {allowed}   FAILED: {len(failures)}")
    if failures:
        print("\nDEAD PATHS / FAILURES:")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("ALL PATH CONSTANTS RESOLVE TO SOMETHING THAT EXISTS ON DISK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
