"""
test_segment_predictions_stage.py — gate for the `segment_predictions` stage (trade→prediction linking).

Run: E:/1TradingApp/.venv/Scripts/python.exe "TradingTools v2/tests/test_segment_predictions_stage.py"
Exit 0 = every CHECK passes. Exit 2 = any CHECK failed (or the stage is missing/broken).

Contract under test (spec: .opencode/team/runs/20261211-1200-render-stage/
spec_segment_predictions_v2.md — AUTHORITATIVE):
  NAME == "segment_predictions"; run(trades, ctx) -> trades (SAME list object).
  Input : ctx.predictions via getattr(ctx, "predictions", []) or [].
  Constants: DEFAULT_EXPIRY_MINUTES = 15 (measured from the RAW lock_start by ENTRY
             time), DEFAULT_MAX_TRADES = 3 (per-prediction `max_trades` overrides when
             it is an int >= 1; anything else — e.g. 0 — falls back to the default).
  Effect: item["trade_ids"] is set ONLY on predictions whose "trade_ids" KEY IS ABSENT;
          explicit lists (including []) are never touched, gain NO `overflow_count`,
          and emit NO note.
          `linked` = candidates linked in (entry_time, trade_num) order while
          entry_time < primary_end AND len(linked) < cap; `overflow` = every other
          candidate inside full_end. item["overflow_count"] = len(overflow) ONLY when
          overflow is non-empty (otherwise never set / removed).
  PURITY: trade dicts are NEVER mutated.
  Notes : one `SEGMENT #<n> trades=[..] overflow=[..] boundary=[..] flags=<..>` line
          per AUTO prediction (sorted order), then exactly one
          `SEGMENT predictions=<p> assigned=<total> explicit=<count>` line.
          Flags, fixed order: `expired`, `capped`, `tail`, `direction-mismatch:<ids>`.
  A bare ctx has `notes` only — NO `rendered`.

Cases:
  import_stage          — `stages.segment_predictions` imports without raising (guarded)
  synthetic_assignments — spec case (a): predictions in INPUT order A(08:36, outcome_at
                          08:44:00, planned_direction long), B(08:49), C(08:00, trade_ids
                          []), D(09:10, max_trades 1), E(09:30, max_trades 0 -> default
                          3); 14 trades. Sorted -> #1 C, #2 A, #3 B, #4 D, #5 E.
                          A == [1, 2] (boundary [1], direction-mismatch:2), B == [4, 5, 6]
                          + overflow [7, 8] (expired, capped), D == [9] + overflow [10]
                          (capped), E == [11, 12, 13] + overflow [14] (expired, tail),
                          C == [] untouched with no `overflow_count`; notes list EXACTLY
                          the five spec lines; trade dicts pure, same list object.
  golden_all            — 11-26 enrich.json (40 trades) + predictions_2026-11-26_all.json:
                          6 predictions/40 trades -> #1 [], #2 [1, 2] explicit, #3 [7]
                          (boundary [7]), #4 [8], #5 linked [9, 10, 11] + overflow
                          [12..21] (overflow_count 10, expired, capped), #6 linked
                          [22, 23, 24] + overflow [25..40] (overflow_count 16, expired,
                          tail), summary `SEGMENT predictions=6 assigned=8 explicit=2` and
                          the exact five note lines (skipped if the snapshot is absent).
  purity                — deepcopy before/after identical, same list object, explicit
                          `trade_ids` lists untouched (same object identity, incl. `[]`),
                          auto predictions gain a list, explicit dicts gain no key.
  no_predictions        — bare ctx, no `predictions` attribute -> notes ==
                          ["SEGMENT predictions=0 assigned=0"], trades untouched, and NO
                          `rendered` attribute appears.

No writes, no DB, no shell-outs, no network: pure in-memory. Every expected value is
HAND-DERIVED from the spec's tables — never captured from stage output. The golden check only
READS the enrich snapshot + the predictions fixture.
"""

from __future__ import annotations

import copy
import json
import sys
import types
from pathlib import Path

V2 = Path(__file__).resolve().parents[1]
TR = V2 / "etl" / "trades_report"

# --- path bootstrap (never rely on cwd) -------------------------------------
for _p in (str(TR), str(V2)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

#: Bound in main() inside a guard so a missing/broken stage is a CLEAN failure.
segment_stage = None

failures: list[str] = []
results: list[tuple[str, bool, str]] = []

#: Golden-read-only inputs (never written by this test).
SNAPSHOT = (
    V2 / "miniend" / "processed" / "reconciliation" / "2026-11-26_tracer"
    / "snapshots" / "enrich.json"
)
FIXTURE = V2 / "tests" / "fixtures" / "predictions_2026-11-26_all.json"

#: Predicted lines from spec §"Synthetic case (a)" — typed out, not regenerated.
EXPECTED_SYNTHETIC_NOTES = [
    "SEGMENT #2 trades=[1, 2] overflow=[] boundary=[1] flags=direction-mismatch:2",
    "SEGMENT #3 trades=[4, 5, 6] overflow=[7, 8] boundary=[] flags=expired, capped",
    "SEGMENT #4 trades=[9] overflow=[10] boundary=[] flags=capped",
    "SEGMENT #5 trades=[11, 12, 13] overflow=[14] boundary=[] flags=expired, tail",
    "SEGMENT predictions=5 assigned=9 explicit=1",
]


class _Skip(Exception):
    """Raised by a check whose external input is legitimately absent (reported as SKIP)."""


# ---------------------------------------------------------------------------
# harness
# ---------------------------------------------------------------------------
def _run_check(name: str, fn) -> None:
    """Execute one check body; failures and exceptions are recorded, never swallowed."""
    try:
        ok, detail = fn()
    except _Skip as skip:  # external input absent -> graceful skip, not a failure
        print(f"CHECK {name} SKIP {skip}")
        results.append((name, True, f"SKIP {skip}"))
        return
    except Exception as exc:  # noqa: BLE001 — reported as a CHECK line, not a traceback
        print(f"CHECK {name} EXCEPTION {type(exc).__name__}: {exc}")
        failures.append(f"{name}: EXCEPTION {type(exc).__name__}: {exc}")
        results.append((name, False, f"exception {type(exc).__name__}"))
        return
    print(f"CHECK {name} {'PASS' if ok else 'FAIL'} {detail}")
    results.append((name, ok, detail))
    if not ok:
        failures.append(f"{name}: {detail}")


def _fake_ctx() -> types.SimpleNamespace:
    """Bare ctx: `notes` ONLY — no `predictions`, no `rendered`."""
    return types.SimpleNamespace(notes=[])


def _notes_of(ctx) -> list:
    notes = getattr(ctx, "notes", None)
    if not isinstance(notes, list):
        raise AssertionError(f"ctx.notes is {type(notes).__name__}, expected list")
    return notes


def _ids_line(label: str, ids, overflow, boundary, flags: str) -> str:
    """Render one expected `SEGMENT #n ...` note line exactly as the spec prints it."""
    return (
        f"{label} trades=[{', '.join(str(i) for i in ids)}] "
        f"overflow=[{', '.join(str(i) for i in overflow)}] "
        f"boundary=[{', '.join(str(i) for i in boundary)}] flags={flags}"
    )


# ---------------------------------------------------------------------------
# fixtures — spec §"Synthetic case (a)" (14 trades, predictions A..E)
# ---------------------------------------------------------------------------
def _synthetic_trades() -> list[dict]:
    """t1..t14 with the five keys the stage reads (not one more)."""
    rows = [
        (1, "08:35:30", "08:36:10", "Long", 120.00),
        (2, "08:40:00", "08:58:00", "Short", -80.00),   # EXIT overruns expiry; entry counts
        (3, "08:45:00", "08:46:00", "Long", 45.00),
        (4, "08:50:00", "08:52:00", "Long", 210.00),
        (5, "08:52:30", "08:53:00", "Short", -35.00),
        (6, "08:55:00", "08:56:00", "Long", 65.00),
        (7, "09:00:00", "09:01:00", "Short", -50.00),
        (8, "09:06:00", "09:07:00", "Long", 90.00),
        (9, "09:10:00", "09:11:00", "Long", 110.00),
        (10, "09:11:00", "09:12:00", "Short", -25.00),
        (11, "09:30:00", "09:31:00", "Long", 130.00),
        (12, "09:35:00", "09:36:00", "Long", 70.00),
        (13, "09:40:00", "09:41:00", "Long", 55.00),
        (14, "09:50:00", "09:51:00", "Long", -40.00),
    ]
    return [
        {
            "trade_num": number,
            "entry_time": "2026-11-26T" + entry,
            "exit_time": "2026-11-26T" + exit_,
            "direction": direction,
            "pnl_usd": pnl,
        }
        for number, entry, exit_, direction, pnl in rows
    ]


def _synthetic_predictions() -> list[dict]:
    """A, B, C, D, E in INPUT order (the spec's order — sorting is the stage's job)."""
    return [
        {  # A -> sorted #2
            "lock_time": "08:36",
            "window": "W1",
            "outcome_at": "08:44:00",
            "planned_direction": "long",
        },
        {  # B -> sorted #3
            "lock_time": "08:49",
            "window": "W2",
        },
        {  # C -> sorted #1, explicit []
            "lock_time": "08:00",
            "window": "W3",
            "trade_ids": [],
        },
        {  # D -> sorted #4, per-prediction cap of 1
            "lock_time": "09:10",
            "window": "W4",
            "max_trades": 1,
        },
        {  # E -> sorted #5, max_trades 0 is INVALID -> DEFAULT_MAX_TRADES (3), tail
            "lock_time": "09:30",
            "window": "W5",
            "max_trades": 0,
        },
    ]


# ---------------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------------
def check_synthetic_assignments():
    """(1) spec case (a): linked/overflow/cap/expiry/boundary/flags + summary counts."""
    trades = _synthetic_trades()
    before = copy.deepcopy(trades)
    preds = _synthetic_predictions()
    pred_a, pred_b, pred_c, pred_d, pred_e = preds
    c_list_obj = pred_c["trade_ids"]

    ctx = _fake_ctx()
    ctx.predictions = preds
    returned = segment_stage.run(trades, ctx)
    notes = _notes_of(ctx)

    problems: list[str] = []
    for label, pred, want in (
        ("A", pred_a, [1, 2]),          # [08:35, 08:44) -> t1, t2 (t2's exit overruns)
        ("B", pred_b, [4, 5, 6]),       # [08:48, 09:09) capped at 3, all < 09:04
        ("C", pred_c, []),              # explicit, untouched
        ("D", pred_d, [9]),             # max_trades 1, [09:09, 09:29)
        ("E", pred_e, [11, 12, 13]),    # max_trades 0 -> 3, tail
    ):
        got = pred.get("trade_ids")
        if got != want:
            problems.append(f"{label}.trade_ids={got!r} want {want!r}")
    if pred_c.get("trade_ids") is not c_list_obj:
        problems.append("C's explicit [] was replaced by a new list object")

    # overflow_count: set ONLY when overflow is non-empty (spec case (a)).
    for label, pred, want in (
        ("A", pred_a, None),
        ("B", pred_b, 2),
        ("C", pred_c, None),
        ("D", pred_d, 1),
        ("E", pred_e, 1),
    ):
        if want is None:
            if "overflow_count" in pred:
                problems.append(
                    f"{label}.overflow_count={pred.get('overflow_count')!r} present, "
                    f"want the key absent")
        elif pred.get("overflow_count") != want:
            problems.append(
                f"{label}.overflow_count={pred.get('overflow_count')!r} want {want}")

    if notes != EXPECTED_SYNTHETIC_NOTES:
        problems.append(f"notes={notes!r} want={EXPECTED_SYNTHETIC_NOTES!r}")
    if returned is not trades:
        problems.append("run() did not return the same trades list object")
    if trades != before:
        problems.append("trade dicts were mutated")

    detail = (
        f"A={pred_a.get('trade_ids')!r} B={pred_b.get('trade_ids')!r} "
        f"D={pred_d.get('trade_ids')!r} E={pred_e.get('trade_ids')!r} "
        f"overflow_counts="
        f"{[p.get('overflow_count') for p in (pred_a, pred_b, pred_c, pred_d, pred_e)]!r} "
        f"notes={len(notes)} same_list={returned is trades}"
    )
    if problems:
        for p in problems:
            print(f"  note: synthetic_assignments: {p}")
        print(f"  note: actual notes {notes!r}")
        return False, detail + f" problems={len(problems)}"
    return True, detail


def check_golden_all():
    """(2) 2026-11-26 golden: 6 predictions/40 trades -> linked, overflow, exact notes."""
    if not SNAPSHOT.is_file():
        raise _Skip(f"enrich snapshot absent: {SNAPSHOT}")
    if not FIXTURE.is_file():
        return False, f"predictions fixture absent: {FIXTURE}"

    trades = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
    predictions = fixture["predictions"] if isinstance(fixture, dict) else fixture
    if not isinstance(trades, list) or not trades:
        return False, f"snapshot is not a non-empty list ({type(trades).__name__})"
    if len(predictions) != 6:
        return False, f"fixture has {len(predictions)} predictions, expected 6"

    before = copy.deepcopy(trades)
    ctx = _fake_ctx()
    ctx.predictions = predictions
    segment_stage.run(trades, ctx)
    notes = _notes_of(ctx)

    # Hand-derived from the spec's "Derived golden expectations" table.
    want_ids = [
        [],                  # #1 lock 06:55 explicit []
        [1, 2],              # #2 lock 06:55 explicit [1, 2]
        [7],                 # #3 07:58 <= entry < 08:01, capped at 3 by expiry
        [8],                 # #4 08:01 <= entry < 08:09
        [9, 10, 11],         # #5 08:09 <= entry < 08:43, cap 3, expired 08:25
        [22, 23, 24],        # #6 08:43 .. open tail, cap 3, expired 08:59
    ]
    want_overflow_count = [None, None, None, None, 10, 16]  # None = key absent
    want_segment_notes = [
        _ids_line("SEGMENT #3", [7], [], [7], "none"),
        _ids_line("SEGMENT #4", [8], [], [], "none"),
        _ids_line("SEGMENT #5", [9, 10, 11], list(range(12, 22)), [],
                  "expired, capped"),
        _ids_line("SEGMENT #6", [22, 23, 24], list(range(25, 41)), [],
                  "expired, capped, tail"),
        "SEGMENT predictions=6 assigned=8 explicit=2",
    ]

    problems: list[str] = []
    for i, (pred, want) in enumerate(zip(predictions, want_ids), start=1):
        got = pred.get("trade_ids")
        if got != want:
            show = want if len(want) <= 3 else f"[{want[0]}..{want[-1]}] ({len(want)})"
            problems.append(f"prediction #{i} trade_ids={got!r} want {show}")
    for i, (pred, want) in enumerate(zip(predictions, want_overflow_count), start=1):
        if want is None:
            if "overflow_count" in pred:
                problems.append(
                    f"prediction #{i} overflow_count={pred.get('overflow_count')!r} "
                    f"present, want the key absent")
        elif pred.get("overflow_count") != want:
            problems.append(
                f"prediction #{i} overflow_count={pred.get('overflow_count')!r} "
                f"want {want}")
    segment_notes = [n for n in notes if isinstance(n, str) and n.startswith("SEGMENT")]
    if segment_notes != want_segment_notes:
        problems.append(f"segment notes={segment_notes!r} want={want_segment_notes!r}")
    if trades != before:
        problems.append("trade dicts were mutated by the stage")

    assigned = sum(len(v) for v in want_ids[2:])
    detail = (
        f"trades={len(trades)} predictions={len(predictions)} "
        f"assigned={assigned} explicit=2 segment_notes={len(segment_notes)}"
    )
    if problems:
        for p in problems:
            print(f"  note: golden_all: {p}")
        print(f"  note: actual segment notes {segment_notes!r}")
        return False, detail + f" problems={len(problems)}"
    return True, detail


def check_purity():
    """(3) trades untouched + explicit trade_ids lists keep identity and value (incl. [])."""
    trades = _synthetic_trades()
    before = copy.deepcopy(trades)
    preds = _synthetic_predictions()
    preds.append({"lock_time": "10:10", "window": "W6", "trade_ids": [2, 3]})

    # Capture the EXPLICIT prediction dicts themselves (not a post-run filter: auto
    # predictions also gain the key, so re-filtering would mix the two groups).
    explicit = [p for p in preds if "trade_ids" in p]
    auto = [p for p in preds if "trade_ids" not in p]
    explicit_ids = [id(p["trade_ids"]) for p in explicit]
    explicit_vals = [list(p["trade_ids"]) for p in explicit]
    explicit_keys = [tuple(sorted(p)) for p in explicit]
    dict_objs = [p for p in preds]

    ctx = _fake_ctx()
    ctx.predictions = preds
    returned = segment_stage.run(trades, ctx)

    problems: list[str] = []
    if returned is not trades:
        problems.append(f"returned is not the passed-in list ({type(returned).__name__})")
    if trades != before:
        for i, (a, b) in enumerate(zip(trades, before)):
            if a != b:
                problems.append(f"trade[{i}] changed: before={b!r} after={a!r}")
        if len(trades) != len(before):
            problems.append(f"trades length changed {len(before)} -> {len(trades)}")
    for p, want_id, want_val in zip(explicit, explicit_ids, explicit_vals):
        got = p.get("trade_ids")
        if not isinstance(got, list):
            problems.append(f"trade_ids is {type(got).__name__}, expected list")
            continue
        if id(got) != want_id:
            problems.append(f"explicit trade_ids list object replaced for {want_val!r}")
        if got != want_val:
            problems.append(f"explicit trade_ids {want_val!r} -> {got!r}")
    for p, want_keys in zip(explicit, explicit_keys):
        got_keys = tuple(sorted(p))
        if got_keys != want_keys:
            added = sorted(set(got_keys) - set(want_keys))
            problems.append(f"explicit prediction keys changed, added={added}")
    if any(p is not q for p, q in zip(preds, dict_objs)):
        problems.append("prediction dict objects were replaced instead of mutated in place")
    all_with_key = [p for p in preds if "trade_ids" in p]
    if len(all_with_key) != len(explicit) + len(auto):
        problems.append(
            f"predictions carrying trade_ids={len(all_with_key)}, "
            f"expected {len(explicit)} explicit + {len(auto)} auto "
            f"= {len(explicit) + len(auto)}"
        )

    auto_new = [p.get("trade_ids") for p in auto]
    if len(auto_new) != len(auto) or not all(isinstance(v, list) for v in auto_new):
        problems.append(f"auto predictions did not all gain a list: {auto_new!r}")

    detail = (
        f"deep_equal={trades == before} same_object={returned is trades} "
        f"explicit={len(explicit)} auto={len(auto)} dicts={len(trades)}"
    )
    if problems:
        for p in problems:
            print(f"  note: purity: {p}")
        return False, detail + f" problems={len(problems)}"
    return True, detail


def check_observations():
    """observations — range attach (no cap), single-time 15min sector, count-mismatch held."""
    trades = _synthetic_trades()
    ctx = _fake_ctx()
    ctx.predictions = []
    ctx.observations = [
        {"start_time": "08:49", "end_time": "08:55", "expected_count": 3},
        {"start_time": "09:30", "expected_count": 2},
    ]
    segment_stage.run(trades, ctx)
    problems: list[str] = []
    want_obs = [
        {"start_time": "08:49", "end_time": "08:55", "expected_count": 3, "trade_ids": [4, 5, 6]},
        {"start_time": "09:30", "expected_count": 2, "trade_ids": [11, 12, 13]},
    ]
    if ctx.observations != want_obs:
        problems.append(f"observations={ctx.observations!r} want {want_obs!r}")
    want_notes = [
        "OBSERVE trades=[4, 5, 6] range=08:49-08:55 flags=none",
        "OBSERVE trades=[11, 12, 13] range=09:30-09:45 flags=count-mismatch",
        "OBSERVE observations=2 assigned=6",
        "SEGMENT predictions=0 assigned=0 explicit=0",
    ]
    if _notes_of(ctx) != want_notes:
        problems.append(f"notes={_notes_of(ctx)!r} want {want_notes!r}")
    held = getattr(ctx, "held", None)
    if not (isinstance(held, list) and len(held) == 1
            and held[0].get("reason") == "count mismatch expected=2 actual=3"):
        problems.append(f"held={held!r} want one count-mismatch dict")
    if not problems:
        return True, "observations attached [4,5,6]/[11,12,13], mismatch held ok"
    for p_ in problems:
        print(f"  note: observations: {p_}")
    return False, f"problems={len(problems)}"


def check_no_predictions():
    """(4) no `predictions` attribute at all -> one summary note, nothing else touched."""
    trades = _synthetic_trades()
    before = copy.deepcopy(trades)
    ctx = _fake_ctx()  # notes only: no predictions, no rendered
    returned = segment_stage.run(trades, ctx)
    notes = _notes_of(ctx)

    problems: list[str] = []
    if notes != ["SEGMENT predictions=0 assigned=0"]:
        problems.append(f"notes={notes!r} want ['SEGMENT predictions=0 assigned=0']")
    if trades != before:
        problems.append("trade dicts were mutated")
    if returned is not trades:
        problems.append("run() did not return the same list object")
    ctx_attrs = vars(ctx) if hasattr(ctx, "__dict__") else {}
    if "rendered" in ctx_attrs:
        problems.append(f"stage added a `rendered` attribute ({ctx_attrs['rendered']!r})")

    detail = f"notes={notes!r} rendered_added={'rendered' in ctx_attrs} same_list={returned is trades}"
    if problems:
        for p in problems:
            print(f"  note: no_predictions: {p}")
        return False, detail + f" problems={len(problems)}"
    return True, detail


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main() -> int:
    global segment_stage

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:  # pragma: no cover — non-reconfigurable stream
        pass

    print("=" * 64)
    print("SEGMENT PREDICTIONS STAGE TEST")
    print("=" * 64)
    print(f"v2 root    : {V2}")
    print(f"trades_rep : {TR}")
    print("writes     : NONE (pure in-memory; golden check only READS)")
    print()

    try:
        from stages import segment_predictions as segment_stage  # noqa: F811 — guarded import
        print(f"  note: imported stages.segment_predictions from "
              f"{getattr(segment_stage, '__file__', '?')}")
    except Exception as exc:  # noqa: BLE001 — clean CHECK fail, never a traceback dump
        print(f"CHECK import_stage FAIL {type(exc).__name__}: {exc}")
        failures.append(f"import_stage: {type(exc).__name__}: {exc}")
        results.append(("import_stage", False, f"{type(exc).__name__}: {exc}"))
        print()
        print("-" * 64)
        print(f"  stage missing or broken: {TR / 'stages' / 'segment_predictions.py'}")
        print("RESULT FAIL")
        return 2

    name = getattr(segment_stage, "NAME", None)
    if name == "segment_predictions":
        print(f"CHECK name PASS NAME={name!r}")
        results.append(("name", True, "NAME='segment_predictions'"))
    else:
        print(f"CHECK name FAIL NAME={name!r} expected='segment_predictions'")
        failures.append(f"name: NAME={name!r} expected 'segment_predictions'")
        results.append(("name", False, f"NAME={name!r}"))
    print()

    _run_check("synthetic_assignments", check_synthetic_assignments)
    _run_check("golden_all", check_golden_all)
    _run_check("purity", check_purity)
    _run_check("no_predictions", check_no_predictions)
    _run_check("observations", check_observations)

    print()
    print("-" * 64)
    print(f"{'CHECK':<22} {'RESULT':<6} DETAIL")
    print("-" * 64)
    for check, ok, detail in results:
        print(f"{check:<22} {'PASS' if ok else 'FAIL':<6} {detail}")
    print("-" * 64)
    print()

    # Failure detail goes BEFORE the verdict: the last line printed must START with
    # exactly "RESULT PASS" / "RESULT FAIL" (no colon).
    if failures:
        print("failures:")
        for f in failures:
            print("  -", f)
        print()
        print("RESULT FAIL")
        return 2
    print("RESULT PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
