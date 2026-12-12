"""
test_render_trades_stage.py — gate for the `render` stage (leaf zero of the tracer).

Run: E:/1TradingApp/.venv/Scripts/python.exe "TradingTools v2/tests/test_render_trades_stage.py"
Exit 0 = every CHECK passes. Exit 2 = any CHECK failed (or the stage is missing/broken).

Contract under test (spec: .opencode/team/runs/20261211-1200-render-stage/spec.md):
  NAME == "render"; run(trades, ctx) -> trades.
  PURITY: never mutates a trade dict, returns the same list object.
  Output: ctx.rendered["trades_md"] = <markdown>, created if ctx has no `rendered`.
  Notes : exactly ONE ctx.notes line starting "RENDER rows=".

Cases:
  import_stage   — `stages.render` imports without raising (guarded, no traceback dump)
  markdown_exact — 3-trade hand-derived fixture == the spec's EXPECTED MARKDOWN LITERAL (byte-exact)
  purity         — deepcopy before/after run is identical; same list object; no key added/removed
  golden_row     — the 11-26 golden dict renders a row carrying every required token
  parse_back     — P&L column of the synthetic markdown sums to the fixture total (0.40)
  notes_line     — exactly one "RENDER rows=" note, reporting the row count

No writes, no DB, no shell-outs, no network: pure in-memory. The expected markdown is
hand-derived from the fixture (spec "Derivation" block), NEVER from running the stage.
"""

from __future__ import annotations

import copy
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
render_stage = None

failures: list[str] = []
results: list[tuple[str, bool, str]] = []


# ---------------------------------------------------------------------------
# harness
# ---------------------------------------------------------------------------
def _run_check(name: str, fn) -> None:
    """Execute one check body; failures and exceptions are recorded, never swallowed."""
    try:
        ok, detail = fn()
    except Exception as exc:  # noqa: BLE001 — reported as a CHECK line, not a traceback
        print(f"CHECK {name} EXCEPTION {type(exc).__name__}: {exc}")
        failures.append(f"{name}: EXCEPTION {type(exc).__name__}: {exc}")
        results.append((name, False, f"exception {type(exc).__name__}"))
        return
    print(f"CHECK {name} {'PASS' if ok else 'FAIL'} {detail}")
    results.append((name, ok, detail))
    if not ok:
        failures.append(f"{name}: {detail}")


def _first_diff(want: str, got: str) -> tuple[int, str]:
    """Index of the first differing character plus a short readable window."""
    for i, (a, b) in enumerate(zip(want, got)):
        if a != b:
            lo = max(0, i - 30)
            return i, f"at {i}: want {want[lo:i + 30]!r} got {got[lo:i + 30]!r}"
    if len(want) != len(got):
        lo = min(len(want), len(got))
        return lo, (
            f"length want={len(want)} got={len(got)}; "
            f"tail want {want[lo:]!r} got {got[lo:]!r}"
        )
    return -1, "identical"


def _fake_ctx() -> types.SimpleNamespace:
    """Bare ctx: `notes` only — the stage is REQUIRED to create `rendered`."""
    return types.SimpleNamespace(notes=[])


def _markdown_of(ctx) -> str:
    rendered = getattr(ctx, "rendered", None)
    if not isinstance(rendered, dict):
        raise AssertionError(f"ctx.rendered is {type(rendered).__name__}, expected dict")
    md = rendered.get("trades_md")
    if not isinstance(md, str):
        raise AssertionError(f"ctx.rendered['trades_md'] is {type(md).__name__}, expected str")
    return md


# ---------------------------------------------------------------------------
# fixture — spec §"Test — hand-derived fixture" (session_id = PT_NQ for all)
# ---------------------------------------------------------------------------
def _synthetic_trades() -> list[dict]:
    """3 trades, exactly the keys the spec tabulates.

    trade 2 deliberately has NO `exit_timing_quality` key at all and None potentials;
    trade 3 uses "" (empty string) for both potential fields.
    """
    return [
        {
            "session_id": "PT_NQ",
            "trade_num": 1,
            "entry_time": "2026-12-11T14:30:05",
            "exit_time": "2026-12-11T14:35:40",
            "direction": "Long",
            "ticks": 43.0,
            "pnl_usd": 209.84,
            "potential_ticks_2min": 24.0,
            "potential_pnl_2min": 120.0,
            "max_adverse_2min": 565.0,
            "exit_timing_quality": "just_right",
        },
        {
            "session_id": "PT_NQ",
            "trade_num": 2,
            "entry_time": "2026-12-11T15:01:11",
            "exit_time": "2026-12-11T15:07:02",
            "direction": "Short",
            "ticks": -12.5,
            "pnl_usd": -515.16,
            "potential_ticks_2min": None,
            "potential_pnl_2min": None,
            "max_adverse_2min": -80.4,
            # exit_timing_quality: KEY ABSENT (spec) — must render as an empty cell
        },
        {
            "session_id": "PT_NQ",
            "trade_num": 3,
            "entry_time": "2026-12-11T15:30:00",
            "exit_time": "2026-12-11T15:31:00",
            "direction": "Long",
            "ticks": 8.0,
            "pnl_usd": 305.72,
            "potential_ticks_2min": "",
            "potential_pnl_2min": "",
            "max_adverse_2min": 15.0,
            "exit_timing_quality": "early",
        },
    ]


#: EXPECTED MARKDOWN LITERAL — copied VERBATIM from spec §"Test — hand-derived
#: fixture" (lines 100-108 of spec.md), joined with "\n" and terminated by exactly
#: one "\n". Empty cells are two spaces (`|  |`). Do not regenerate this from output.
EXPECTED_MD = (
    "## \U0001f4ca Trades\n"
    "\n"
    "| # | Entry | Exit | Dir | Ticks | P&L | Pot2m ticks | Pot2m $ | MaxAdv2m | ExitQual | Ref |\n"
    "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
    "| 1 | 14:30:05 | 14:35:40 | Long | 43 | +209.84 | 24 | 120.00 | 565.00 | just_right | PT_NQ#1 |\n"
    "| 2 | 15:01:11 | 15:07:02 | Short | -12.5 | -515.16 |  |  | -80.40 |  | PT_NQ#2 |\n"
    "| 3 | 15:30:00 | 15:31:00 | Long | 8 | +305.72 |  |  | 15.00 | early | PT_NQ#3 |\n"
    "\n"
    "Total (3 trades): +0.40\n"
)


# ---------------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------------
def check_markdown_exact():
    """(a) byte-exact equality against the spec literal."""
    trades = _synthetic_trades()
    ctx = _fake_ctx()
    render_stage.run(trades, ctx)
    got = _markdown_of(ctx)
    if got == EXPECTED_MD:
        return True, f"bytes={len(got)} rows=3 exact"
    idx, where = _first_diff(EXPECTED_MD, got)
    print(f"  note: first_diff_index={idx}")
    print(f"  note: expected {EXPECTED_MD!r}")
    print(f"  note: actual   {got!r}")
    return False, f"mismatch {where}"


def check_purity():
    """(b) trades unchanged, and the SAME list object comes back."""
    trades = _synthetic_trades()
    before = copy.deepcopy(trades)
    before_keys = [tuple(sorted(t)) for t in trades]
    ctx = _fake_ctx()
    returned = render_stage.run(trades, ctx)

    problems: list[str] = []
    if returned is not trades:
        problems.append(f"returned is not the passed-in list (got {type(returned).__name__})")
    if trades != before:
        for i, (a, b) in enumerate(zip(trades, before)):
            if a != b:
                problems.append(f"trade[{i}] changed: before={b!r} after={a!r}")
        if len(trades) != len(before):
            problems.append(f"length changed {len(before)} -> {len(trades)}")
    after_keys = [tuple(sorted(t)) for t in trades]
    for i, (ka, kb) in enumerate(zip(after_keys, before_keys)):
        if ka != kb:
            added = sorted(set(ka) - set(kb))
            removed = sorted(set(kb) - set(ka))
            problems.append(f"trade[{i}] keys added={added} removed={removed}")

    detail = (
        f"deep_equal={trades == before} same_object={returned is trades} "
        f"keys_stable={after_keys == before_keys} dicts={len(trades)}"
    )
    if problems:
        for p in problems:
            print(f"  note: purity: {p}")
        return False, detail + f" problems={len(problems)}"
    return True, detail


def check_golden_row():
    """(c) the 11-26 golden dict renders a row carrying every required token."""
    golden = {
        "session_id": "2026-11-26_NQ",
        "trade_num": 1,
        "entry_time": "2026-11-26T06:57:18",
        "exit_time": "2026-11-26T06:59:38",
        "direction": "Short",
        "ticks": 43.0,
        "pnl_usd": 209.84,
        "potential_ticks_2min": 24.0,
        "potential_pnl_2min": 120.0,
        "max_adverse_2min": 565.0,
        "exit_timing_quality": "just_right",
    }
    ctx = _fake_ctx()
    render_stage.run([dict(golden)], ctx)
    md = _markdown_of(ctx)

    rows = [ln for ln in md.split("\n") if ln.startswith("| 1 |")]
    if not rows:
        print(f"  note: no data row starting '| 1 |' in {md!r}")
        return False, "data row '| 1 |' not found"
    if len(rows) != 1:
        print(f"  note: ambiguous rows: {rows!r}")
        return False, f"expected 1 data row, found {len(rows)}"
    row = rows[0]
    tokens = (
        "06:57:18",
        "43",
        "+209.84",
        "24",
        "120.00",
        "565.00",
        "just_right",
        "2026-11-26_NQ#1",
    )
    missing = [t for t in tokens if t not in row]
    if missing:
        print(f"  note: golden row: {row!r}")
        return False, f"row missing tokens {missing}"
    return True, f"tokens={len(tokens)}/8 row_bytes={len(row)}"


def check_parse_back():
    """(d) P&L column of the synthetic markdown sums to the fixture total (0.40)."""
    trades = _synthetic_trades()
    ctx = _fake_ctx()
    render_stage.run(trades, ctx)
    md = _markdown_of(ctx)

    pnls: list[float] = []
    for line in md.split("\n"):
        stripped = line.strip()
        # data rows only: header starts "| #", separator "| ---", footer "Total"
        if not stripped.startswith("| "):
            continue
        cells = stripped.split("|")
        if len(cells) < 13:  # 11 cells + leading/trailing empty
            continue
        if not cells[1].strip().isdigit():
            continue
        # cells[0] = "" ; 1=# 2=Entry 3=Exit 4=Dir 5=Ticks 6=P&L (the 6th cell)
        pnls.append(float(cells[6].strip()))

    if len(pnls) != 3:
        print(f"  note: parsed P&L cells {pnls!r} from {md!r}")
        return False, f"expected 3 P&L cells, parsed {len(pnls)}"
    total = sum(pnls)
    ok = abs(total - 0.40) <= 1e-9
    return ok, f"pnls={['%+.2f' % p for p in pnls]} sum={total:+.12f} expected=+0.400000000000"


def check_notes_line():
    """Exactly one ctx.notes line starting 'RENDER rows=', reporting the row count."""
    trades = _synthetic_trades()
    ctx = _fake_ctx()
    render_stage.run(trades, ctx)

    notes = getattr(ctx, "notes", None)
    if not isinstance(notes, list):
        return False, f"ctx.notes is {type(notes).__name__}, expected list"
    hits = [n for n in notes if isinstance(n, str) and n.startswith("RENDER rows=")]
    if len(hits) != 1:
        print(f"  note: notes={notes!r}")
        return False, f"expected exactly 1 'RENDER rows=' line, found {len(hits)}"

    # Spec fixes only the prefix; the count must appear as the first integer after it.
    tail = hits[0][len("RENDER rows="):]
    digits = ""
    for ch in tail:
        if ch.isdigit():
            digits += ch
        elif digits:
            break
    if not digits:
        return False, f"no count found after prefix: {hits[0]!r}"
    ok = int(digits) == len(trades)
    return ok, f"line={hits[0]!r} count={int(digits)} expected={len(trades)}"


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main() -> int:
    global render_stage

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:  # pragma: no cover — non-reconfigurable stream
        pass

    print("=" * 64)
    print("RENDER TRADES STAGE TEST")
    print("=" * 64)
    print(f"v2 root    : {V2}")
    print(f"trades_rep : {TR}")
    print("writes     : NONE (pure in-memory)")
    print()

    try:
        from stages import render as render_stage  # noqa: F811 — guarded import
        print(f"  note: imported stages.render from {getattr(render_stage, '__file__', '?')}")
    except Exception as exc:  # noqa: BLE001 — clean CHECK fail, never a traceback dump
        print(f"CHECK import_stage FAIL {type(exc).__name__}: {exc}")
        failures.append(f"import_stage: {type(exc).__name__}: {exc}")
        results.append(("import_stage", False, f"{type(exc).__name__}: {exc}"))
        print()
        print("-" * 64)
        print(f"  stage missing or broken: {TR / 'stages' / 'render.py'}")
        print("RESULT FAIL")
        return 2

    name = getattr(render_stage, "NAME", None)
    if name == "render":
        print(f"CHECK name PASS NAME={name!r}")
        results.append(("name", True, "NAME='render'"))
    else:
        print(f"CHECK name FAIL NAME={name!r} expected='render'")
        failures.append(f"name: NAME={name!r} expected 'render'")
        results.append(("name", False, f"NAME={name!r}"))
    print()

    _run_check("markdown_exact", check_markdown_exact)
    _run_check("purity", check_purity)
    _run_check("golden_row", check_golden_row)
    _run_check("parse_back", check_parse_back)
    _run_check("notes_line", check_notes_line)

    print()
    print("-" * 64)
    print(f"{'CHECK':<20} {'RESULT':<6} DETAIL")
    print("-" * 64)
    for check, ok, detail in results:
        print(f"{check:<20} {'PASS' if ok else 'FAIL':<6} {detail}")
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
