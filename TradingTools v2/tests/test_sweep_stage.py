"""Stage test: sweep (final auto-grid sweep, BUILD_LOG 49).

delta_report pure logic with fabricated fingerprints + run() wiring against the
real 2026-11-26 incoming CSVs: full set -> new=0 missing=0; one trade dropped
from ctx -> missing=1 HELD entry.
"""
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

_HERE = Path(__file__).resolve().parent
_TR = _HERE.parent / "etl" / "trades_report"
sys.path.insert(0, str(_TR))
sys.path.insert(0, str(_HERE.parent))  # v2 root for _paths
_spec = importlib.util.spec_from_file_location("sweep_stage", _TR / "stages" / "sweep.py")
sweep = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sweep)
import csv_to_index_md as csv_leaf  # noqa: E402


def check_delta():
    new, missing = sweep.delta_report([("a", 1), ("b", 2)], [("b", 2), ("c", 3)])
    ok = new == [("c", 3)] and missing == [("a", 1)]
    return ok, f"new={new!r} missing={missing!r}"


def _normalized_current():
    incoming = _HERE.parent / "miniend" / "raw" / "incoming" / "2026-11-26"
    paths = sorted(incoming.glob("*.csv"))
    trades = []
    seen = set()
    for p in paths:
        for t in csv_leaf.parse_csv(str(p)):
            if str(t.get("entry_time") or "")[:10] != "2026-11-26":
                continue
            t = dict(t, session_id="2026-11-26_NQ")
            fp = csv_leaf.make_fingerprint(t)
            if fp in seen:
                continue
            seen.add(fp)
            trades.append(t)
    return [str(p) for p in paths], trades


def check_run_clean():
    paths, trades = _normalized_current()
    ctx = SimpleNamespace(date="2026-11-26", csv_paths=paths, notes=[], held=[])
    ret = sweep.run(trades, ctx)
    ok = ret is trades and ctx.held == [] and any(
        n.startswith("SWEEP incoming=") and "new=0 missing=0" in n for n in ctx.notes)
    return ok, f"notes={ctx.notes!r} held={ctx.held!r}"


def check_run_new():
    paths, trades = _normalized_current()
    ctx = SimpleNamespace(date="2026-11-26", csv_paths=paths, notes=[], held=[])
    sweep.run(trades[1:], ctx)
    ok = len(ctx.held) == 1 and "new grid rows not in pipeline" in ctx.held[0]["reason"]
    return ok, f"held={ctx.held!r}"


def main():
    checks = [("delta_report", check_delta), ("run_clean", check_run_clean),
              ("run_new", check_run_new)]
    failed = 0
    for name, fn in checks:
        try:
            ok, note = fn()
        except Exception as exc:  # noqa: BLE001
            ok, note = False, f"exception {type(exc).__name__}: {exc}"
        print(f"CHECK {name:<14} {'PASS' if ok else 'FAIL'} {note}")
        failed += 0 if ok else 1
    print(f"RESULT {'PASS' if not failed else 'FAIL'} — {len(checks) - failed}/{len(checks)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
