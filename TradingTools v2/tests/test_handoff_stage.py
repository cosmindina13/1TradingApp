"""Stage test: handoff (end-prep stage 10, BUILD_LOG 48).

Contract: pure run(trades, ctx) -> same list object, dicts untouched;
ctx.handoff blocks -> rendered handoff_doc (BUG/OBS carry, isolation line, NO records);
no blocks -> no doc, note only.
"""
import copy
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

_HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location(
    "handoff_stage", _HERE.parent / "etl" / "trades_report" / "stages" / "handoff.py")
handoff = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(handoff)


def check_doc():
    trades = [{"trade_num": 1, "pnl_usd": 50.0}]
    before = copy.deepcopy(trades)
    ctx = SimpleNamespace(date="2026-11-26", notes=[], rendered={},
                          handoff=[{"start_time": "10:05", "kind": "handoff",
                                    "user_read": '"BUG: wrap renumbering needs a second look"',
                                    "interpretation": "[subjective-unproven] carry: check counts."}])
    ret = handoff.run(trades, ctx)
    problems = []
    if ret is not trades or trades != before:
        problems.append("purity violated")
    doc = ctx.rendered.get("handoff_doc", "")
    for needle in ("# Handoff — 2026-11-26 session", "BUG: wrap renumbering",
                   "no trade records", "10:05 UTC"):
        if needle not in doc:
            problems.append(f"doc missing {needle!r}")
    if "50.0" in doc or "trade_num" in doc:
        problems.append("trade records leaked into handoff doc")
    if not any(n.startswith("HANDOFF blocks=1") for n in ctx.notes):
        problems.append(f"notes={ctx.notes!r}")
    return (not problems), ("; ".join(problems) or "doc built, records excluded, purity ok")


def check_none():
    trades = []
    ctx = SimpleNamespace(date="2026-11-26", notes=[], rendered={}, handoff=[])
    ret = handoff.run(trades, ctx)
    ok = ret is trades and "handoff_doc" not in ctx.rendered and \
        ctx.notes == ["HANDOFF none (no kind=handoff blocks)"]
    return ok, f"notes={ctx.notes!r}"


def main():
    checks = [("handoff_doc", check_doc), ("handoff_none", check_none)]
    failed = 0
    for name, fn in checks:
        ok, note = fn()
        print(f"CHECK {name:<14} {'PASS' if ok else 'FAIL'} {note}")
        failed += 0 if ok else 1
    print(f"RESULT {'PASS' if not failed else 'FAIL'} — {len(checks) - failed}/{len(checks)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
