#!/usr/bin/env python
"""test_assemble_stage — per-section archived docs (BUILD_LOG 40).

Hand-derived expectations: trades #1/#2 in 7-9am EU (net +60.00), #3 in 9-10am EU
(+50.00), #4 at 15:00 in US clamped section 1-2:30pm (+10.00); day net +120.00.
A POST-SESSION observation lands in its own post-session doc. Pure: same list
object returned, trade dicts deep-equal after run.
"""
import copy
import sys
import types
from pathlib import Path

_V2 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_V2 / "etl" / "trades_report"))
sys.path.insert(0, str(_V2))

from stages import assemble as assemble_stage  # noqa: E402


def _trade(num, entry, pnl):
    return {
        "session_id": "2026-11-26_NQ", "trade_num": num,
        "entry_time": "2026-11-26T" + entry, "exit_time": "2026-11-26T" + entry,
        "direction": "Long", "entry_price": 26000.0, "exit_price": 26010.0,
        "qty": 1, "ticks": 40.0, "pnl_usd": pnl, "commission_usd": 5.16,
        "exit_type": "Close", "duration_sec": 60, "grade": "",
        "rules_followed": [], "rules_violated": [], "pattern_tags": [], "notes": "",
        "potential_ticks_2min": None, "potential_pnl_2min": None,
        "max_adverse_2min": None, "exit_timing_quality": "just_right",
        "confidence": 0.5, "instrument": "NQ", "entry_name": "Entry", "exit_name": "Close",
    }


def _run():
    trades = [
        _trade(1, "08:10:00", 100.0),
        _trade(2, "08:20:00", -40.0),
        _trade(3, "09:05:00", 50.0),
        _trade(4, "15:00:00", 10.0),
    ]
    before = copy.deepcopy(trades)
    ctx = types.SimpleNamespace(
        date="2026-11-26", notes=[], held=[], rendered={},
        predictions=[{"lock_time": "08:00", "window": "London Open", "status": "✅ CONFIRMED",
                      "prediction": "longs follow", "rationale": "r", "trade_ids": [1]}],
        observations=[
            {"start_time": "09:05", "window": "London Open", "status": "🕕 OBSERVATION",
             "user_read": "mid read", "trade_ids": [3]},
            {"start_time": "POST-SESSION", "status": "🌙 POST-SESSION",
             "user_read": "after close", "trade_ids": []},
        ],
    )
    ret = assemble_stage.run(trades, ctx)
    return trades, before, ret, ctx


def main():
    problems = []
    trades, before, ret, ctx = _run()
    docs = (getattr(ctx, "rendered", None) or {}).get("section_docs") or {}
    want_keys = {"2026-11-26_EU_7-9am.md", "2026-11-26_EU_9-10am.md",
                 "2026-11-26_US_1-2:30pm.md", "2026-11-26_EU_post-session.md"}
    if set(docs) != want_keys:
        problems.append(f"section_docs keys={sorted(docs)} want {sorted(want_keys)}")
    d79 = docs.get("2026-11-26_EU_7-9am.md", "")
    for needle in ("### Prediction #1 — 08:00 UTC", "**Window:** 7-9am (London Open)",
                   "| 1 | 08:10:00", "| 2 | 08:20:00",
                   "Section net +60.00 (2 trades) · Day net +120.00 (4 trades)"):
        if needle not in d79:
            problems.append(f"7-9am doc missing {needle!r}")
    if "| 3 |" in d79:
        problems.append("7-9am doc contains trade #3 (wrong section)")
    d910 = docs.get("2026-11-26_EU_9-10am.md", "")
    if "mid read" not in d910 or "| 3 | 09:05:00" not in d910:
        problems.append("9-10am doc missing obs/trade #3")
    if "after close" not in docs.get("2026-11-26_EU_post-session.md", ""):
        problems.append("post-session doc missing POST-SESSION block")
    if ret is not trades:
        problems.append("run() did not return the same trades list object")
    if trades != before:
        problems.append("trade dicts mutated")
    if ctx.rendered.get("day_doc_name") != "2026-11-26_NQ_day.md":
        problems.append(f"day_doc_name={ctx.rendered.get('day_doc_name')!r}")
    day = ctx.rendered.get("day_doc", "")
    for needle in ("### Prediction #1 — 08:00 UTC", "| 4 | 15:00:00",
                   "Day net +120.00 (4 trades)", "POST-SESSION"):
        if needle not in day:
            problems.append(f"day doc missing {needle!r}")
    assemble_notes = [n for n in ctx.notes if n.startswith("ASSEMBLE ")]
    if len(assemble_notes) != 4:
        problems.append(f"ASSEMBLE notes={assemble_notes!r} want 4")

    for p in problems:
        print(f"  note: {p}")
    print("-" * 64)
    if problems:
        print(f"RESULT FAIL ({len(problems)} problems)")
        return 2
    print("CHECK assemble_sections PASS keys/net/purity ok")
    print("RESULT PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
