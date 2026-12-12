"""Stage test: verify ladder (BUILD_LOG 49).

Synthetic ctx + temp TEST db built through the real leaf functions.
Cases: clean PASS; dangling ref FAIL; empty Window FAIL; arithmetic mismatch
FAIL; DB census tamper (metrics row deleted) FAIL. PipelineError is the gate.
"""
import importlib.util
import sqlite3
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

_HERE = Path(__file__).resolve().parent
_TR = _HERE.parent / "etl" / "trades_report"
sys.path.insert(0, str(_TR))
sys.path.insert(0, str(_HERE.parent))


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, _TR / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


verify = _load("verify_stage", "stages/verify.py")
import commit_trades as leaf  # noqa: E402
from _paths import PERF_DB  # noqa: E402


def _trades():
    base = {"session_id": "2099-01-01_NQ", "grade": "", "exit_type": "Close",
            "direction": "Long", "mae_usd": -10.0, "mfe_usd": 80.0,
            "entry_price": 26200.0, "exit_price": 26210.0, "qty": 1,
            "duration_sec": 60, "rules_violated": [], "pattern_tags": [],
            "exit_timing_quality": 0.5}
    rows = []
    for i, pnl in enumerate((100.0, -40.0), start=1):
        rows.append(dict(base, trade_num=i, pnl_usd=pnl,
                         entry_time=f"2099-01-01 07:0{i}:00", exit_time=f"2099-01-01 07:0{i}:30"))
    return rows


def _ctx(tmpdir, trades, mutate=None):
    import shutil
    db = Path(tmpdir) / "test_perf.db"
    shutil.copyfile(PERF_DB, db)  # schema-complete copy, same as tracer commit
    conn = sqlite3.connect(str(db))
    try:
        leaf.commit_trades(trades, conn, replace=True)
        leaf.commit_blocks([{"block_seq": 1, "claim_seq": 1, "kind": "prediction",
                             "status": "⏳ PENDING", "lock_start": "07:00",
                             "window_section": "7-9am", "prediction": "x",
                             "trade_ids": [1, 2], "payload": {"trade_ids": [1, 2]}}],
                            conn, "2099-01-01_NQ", replace=True)
        leaf.commit_metrics(trades, conn, "2099-01-01_NQ", "2099-01-01", replace=True)
    finally:
        conn.close()
    ctx = SimpleNamespace(
        date="2099-01-01", out_dir=str(tmpdir), notes=[], held=[],
        predictions=[{"trade_ids": [1, 2]}], observations=[], unclassified=[],
        rendered={"predictions_md": "### Prediction #1 — 07:00 UTC\n**Window:** 7-9am\n**Time:** 07:00 UTC\n",
                  "day_doc": "Day net +60.00 (2 trades)"})
    if mutate:
        mutate(ctx, db)
    return ctx


def _run_case(mutate=None):
    trades = _trades()
    with tempfile.TemporaryDirectory() as td:
        ctx = _ctx(td, trades, mutate)
        try:
            verify.run(trades, ctx)
            return ctx, None
        except Exception as exc:  # noqa: BLE001
            return ctx, exc


def check_pass():
    ctx, err = _run_case()
    ok = err is None and any(n.startswith("VERIFY PASS") for n in ctx.notes)
    return ok, f"err={err!r} notes={ctx.notes!r}"


def check_dangling():
    def mut(ctx, db):
        ctx.predictions[0]["trade_ids"] = [99]
    ctx, err = _run_case(mut)
    return err is not None and "dangling trade ref 99" in str(err), f"err={err!r}"


def check_window():
    def mut(ctx, db):
        ctx.rendered["predictions_md"] = "### Prediction #1 — 07:00 UTC\n**Window:**\n**Time:** 07:00 UTC\n"
    ctx, err = _run_case(mut)
    return err is not None and "empty Window" in str(err), f"err={err!r}"


def check_arithmetic():
    def mut(ctx, db):
        ctx.rendered["day_doc"] = "Day net +999.00 (2 trades)"
    ctx, err = _run_case(mut)
    return err is not None and "arithmetic mismatch" in str(err), f"err={err!r}"


def check_db_tamper():
    def mut(ctx, db):
        conn = sqlite3.connect(str(db))
        try:
            conn.execute("DELETE FROM metrics")
            conn.commit()
        finally:
            conn.close()
    ctx, err = _run_case(mut)
    return err is not None and "metrics rows=0" in str(err), f"err={err!r}"


def main():
    checks = [("clean_pass", check_pass), ("dangling_ref", check_dangling),
              ("empty_window", check_window), ("arithmetic", check_arithmetic),
              ("db_tamper", check_db_tamper)]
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
