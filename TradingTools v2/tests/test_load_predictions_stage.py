"""
test_load_predictions_stage.py — gate for the `load_predictions` stage (markdown -> predictions).

Run: E:/1TradingApp/.venv/Scripts/python.exe "TradingTools v2/tests/test_load_predictions_stage.py"
Exit 0 = every CHECK passes. Exit 2 = any CHECK failed (or the stage is missing/broken).

Contract under test (spec: load_predictions stage):
  NAME == "load_predictions"; run(trades, ctx) -> trades (same list object, pass-through).
  Input : ctx.fragment_paths (list[str]) — markdown files, in order.
  Effect: ctx.predictions = the loaded list (in file order);
          ctx.notes.append("LOAD predictions=<n> sources=<files attempted count>").
  - Empty/absent fragment_paths -> ctx.predictions left untouched, trades returned as-is.
  - Missing file -> ctx.held.append({"fingerprint": "load:<path>", "reason": "missing file"}), continue.
  - Blocks split at every "###" heading; only prediction headings yield a dict.
  - Required: lock_time, status, prediction; missing -> skip block +
          ctx.held.append({"fingerprint": "load:<path>#<num>", "reason": "missing <field>"}).
  - pred-meta footer: only lock_start/outcome_at/planned_direction/max_trades/trade_ids
          are passed through; JSON error -> held {"reason": "bad pred-meta"}.
  - status split on first " — "; prediction strips one surrounding quote pair.

Cases:
  import_stage   — stages.load_predictions imports without raising (guarded)
  legacy_2block  — 2-block markdown (06:55 Pre-London, em-dash status note, quoted
                   Prediction (≤10 words) label) -> dicts compared field-by-field.
  footer_passthrough — footer trade_ids + max_trades passed through; a block with a
                   bad footer still loads (footer ignored).
  missing_prediction — block lacking the Prediction label is skipped + held contains
                   the missing-field message.
  missing_file     — a missing path is held; the other file still loads.
  empty_fragments  — empty fragment_paths leaves the preset ctx.predictions untouched.
  returns_empty    — run(trades, ctx) returns the same trades list object.

No writes, no DB, no network: pure in-memory (tempfile only for the fixture strings).
Every expected value is HAND-DERIVED from the spec — never captured from stage output.
"""

from __future__ import annotations

import sys
import tempfile
import types
from pathlib import Path

V2 = Path(__file__).resolve().parents[1]
TR = V2 / "etl" / "trades_report"

# --- path bootstrap (never rely on cwd) -------------------------------------
for _p in (str(TR), str(V2)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

#: Bound in main() inside a guard so a missing/broken stage is a CLEAN failure.
load_stage = None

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


def _fake_ctx(predictions=None, fragment_paths=None) -> types.SimpleNamespace:
    """Bare ctx with the attributes the stage reads/writes."""
    ctx = types.SimpleNamespace(
        predictions=list(predictions) if predictions is not None else [],
        fragment_paths=list(fragment_paths) if fragment_paths is not None else [],
        held=[],
        notes=[],
    )
    return ctx


def _write_tmp_md(content: str) -> Path:
    """Write content to a temp file and return its path (caller is responsible for cleanup)."""
    fd, path = tempfile.mkstemp(prefix="load_pred_", suffix=".md", text=True)
    with open(fd, "w", encoding="utf-8") as fh:
        fh.write(content)
    return Path(path)


def _cleanup(paths) -> None:
    for p in paths:
        try:
            Path(p).unlink()
        except OSError:
            pass


# ---------------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------------
def check_import_stage():
    """import_stage — the module imports and exposes NAME."""
    global load_stage
    try:
        from stages import load_predictions as stage  # noqa: F811
    except Exception as exc:  # noqa: BLE001
        print(f"CHECK import_stage FAIL {type(exc).__name__}: {exc}")
        failures.append(f"import_stage: {type(exc).__name__}: {exc}")
        results.append(("import_stage", False, f"{type(exc).__name__}: {exc}"))
        return
    load_stage = stage  # bound for the rest of the module
    name = getattr(stage, "NAME", None)
    if name == "load_predictions":
        print(f"CHECK name PASS NAME={name!r}")
        results.append(("name", True, "NAME='load_predictions'"))
    else:
        print(f"CHECK name FAIL NAME={name!r} expected='load_predictions'")
        failures.append(f"name: NAME={name!r} expected 'load_predictions'")
        results.append(("name", False, f"NAME={name!r}"))


def check_unified_status():
    """(h) unified status gates: claim-bearing 🕕 promotes; status/claim mismatches HELD."""
    content = (
        "### 🕕 07:07 UTC — Observation logged (NO prediction committed)\n"
        "**Window:** Pre-London\n"
        "**Status:** ✅ CONFIRMED\n"
        "**Prediction:** \"longs follow\"\n"
        "**User's read:** early read\n"
        "**Interpretation:** wait for long\n"
        "\n"
        "### 🕕 08:30 UTC — Observation logged (NO prediction committed)\n"
        "**User's read:** plain read\n"
        "\n"
        "### 🕕 2026-11-26 10:00-10:05 UTC — Observation logged (NO prediction committed)\n"
        "**User's read:** ranged read\n"
        "\n"
        "### 🕕 POST-SESSION UTC — Observation logged (NO prediction committed)\n"
        "**User's read:** after close\n"
        "\n"
        "### 🕕 N/A UTC — Observation logged (NO prediction committed)\n"
        "**User's read:** N/A\n"
        "**Locked read:** N/A\n"
        "\n"
        "### 🕕 09:00 UTC — Observation logged (NO prediction committed)\n"
        "**Status:** 🕕 OBSERVATION\n"
        "**Prediction:** \"should not score\"\n"
        "\n"
        "### Prediction #9 — 09:10 UTC\n"
        "**Status:** 🕕 OBSERVATION\n"
        "**Prediction:** \"mislabelled heading\"\n"
        "\n"
        "### 🕕 POST-SESSION UTC — Observation logged (NO prediction committed)\n"
        "**User's read:** \"N/A\"\n"
        "**Locked read:** N/A — post-session lock, no live bars read (no future data)\n"
        "**Interpretation:** [subjective-unproven] 3 new grid fills appended to the Trades table (09:47–10:17); session totals updated.\n"
        "\n"
        "### 🕕 10:05 UTC — Observation logged (NO prediction committed)\n"
        "**Kind:** handoff\n"
        "**User's read:** \"BUG: wrap renumbering needs a second look tomorrow\"\n"
        "**Interpretation:** [subjective-unproven] carry: check linked counts on next session.\n"
    )
    p = _write_tmp_md(content)
    ctx = _fake_ctx(fragment_paths=[str(p)])
    load_stage.run([], ctx)
    _cleanup([p])
    problems: list[str] = []
    want_pred = [{
        "lock_time": "07:07", "window": "Pre-London", "status": "✅ CONFIRMED",
        "prediction": "longs follow", "rationale": "early read", "scenario": "wait for long",
    }]
    if ctx.predictions != want_pred:
        problems.append(f"predictions={ctx.predictions!r} want promoted {want_pred!r}")
    want_obs = [
        {"start_time": "08:30", "window": "7-9am", "user_read": "plain read",
         "status": "🕕 OBSERVATION"},
        {"start_time": "10:00", "end_time": "10:05", "window": "10-11am",
         "user_read": "ranged read", "status": "🕕 OBSERVATION"},
        {"start_time": "POST-SESSION", "user_read": "after close",
         "status": "🌙 POST-SESSION"},
        {"start_time": "N/A", "user_read": "N/A", "locked_read": "N/A",
         "status": "⚪ FILLS ONLY"},
    ]
    if getattr(ctx, "observations", None) != want_obs:
        problems.append(f"observations={getattr(ctx, 'observations', None)!r} want {want_obs!r}")
    reasons = [h.get("reason") for h in (ctx.held or [])]
    if reasons != ["observation status with prediction", "observation status on prediction block"]:
        problems.append(f"held reasons={reasons!r}")
    want_uncl = [{
        "fingerprint": "unclassified/POST-SESSION/09:47–10:17",
        "heading": "### 🕕 POST-SESSION UTC — Observation logged (NO prediction committed)",
        "content": "[subjective-unproven] 3 new grid fills appended to the Trades table (09:47–10:17); session totals updated.",
        "reason": "append-stub: 3 new grid fills appended (09:47–10:17); session totals updated",
        "payload": {"start_time": "POST-SESSION", "user_read": '"N/A"',
                    "locked_read": "N/A — post-session lock, no live bars read (no future data)",
                    "interpretation": "[subjective-unproven] 3 new grid fills appended to the Trades table (09:47–10:17); session totals updated.",
                    "status": "🌙 POST-SESSION", "fills": 3, "fills_range": "09:47–10:17"},
    }]
    if getattr(ctx, "unclassified", None) != want_uncl:
        problems.append(f"unclassified={getattr(ctx, 'unclassified', None)!r} want {want_uncl!r}")
    handoff = getattr(ctx, "handoff", None) or []
    if len(handoff) != 1 or handoff[0].get("kind") != "handoff" or "BUG" not in (handoff[0].get("user_read") or ""):
        problems.append(f"handoff routing wrong: {handoff!r}")
    if not problems:
        return True, "promote claim-bearing obs; obs/claim mismatches held ok"
    for p_ in problems:
        print(f"  note: unified_status: {p_}")
    return False, f"problems={len(problems)}"


def check_observation_parse():
    """(g) 🕕 block: bold labels, Lock/Source dropped, count parsed, window fallback;
    prediction with arrow status + Scenario analysis/Risk plan/Rules checked labels."""
    content = (
        "### 🕕 07:07–07:13 UTC — Observation logged (NO prediction committed)\n"
        "**Window:** N/A\n"
        "**Lock:** 07:07 UTC\n"
        "**Source:** replaydata.duckdb\n"
        "**User's read:** noisy tape\n"
        "**Locked read:** price below VWAP\n"
        "**Interpretation:** [subjective-unproven] wait\n"
        "**Time:** 07:07–07:13 UTC (2 trades)\n"
        "\n"
        "### Prediction #5 — 08:10 UTC\n"
        "**Status:** ⏸️ OBSERVING → PENDING outcome\n"
        "**Prediction** (≤15 words): \"momentum may continue up\"\n"
        "**Scenario analysis:** A: continuation\n"
        "**Risk plan:** stop below entry\n"
        "**Rules checked:** R-ENTRY-01\n"
    )
    p = _write_tmp_md(content)
    ctx = _fake_ctx(fragment_paths=[str(p)])
    load_stage.run([], ctx)
    _cleanup([p])

    problems: list[str] = []
    want_obs = [{
        "start_time": "07:07",
        "end_time": "07:13",
        "window": "7-9am",
        "user_read": "noisy tape",
        "locked_read": "price below VWAP",
        "interpretation": "[subjective-unproven] wait",
        "expected_count": 2,
        "status": "🕕 OBSERVATION",
    }]
    if getattr(ctx, "observations", None) != want_obs:
        problems.append(f"observations={getattr(ctx, 'observations', None)!r} want {want_obs!r}")
    want_pred = [{
        "lock_time": "08:10",
        "window": "7-9am",
        "status": "⏳ PENDING",
        "status_note": "PENDING outcome",
        "prediction": "momentum may continue up",
        "scenario": "A: continuation",
        "risk_plan": "stop below entry",
        "rules_checked": "R-ENTRY-01",
    }]
    if ctx.predictions != want_pred:
        problems.append(f"predictions={ctx.predictions!r} want {want_pred!r}")
    if ctx.held:
        problems.append(f"held={ctx.held!r} want []")
    if not problems:
        return True, "observation + arrow/scenario/risk/rules parse ok"
    for p_ in problems:
        print(f"  note: observation_parse: {p_}")
    return False, f"problems={len(problems)}"


def check_legacy_2block():
    """(a) legacy 2-block parse: field-by-field comparison against hand-derived dicts."""
    content = (
        "### Prediction #1 — 06:55 UTC (Pre-London)\n"
        "Status: \u23f8\u2618 OBSERVING \u2014 re-check of 06:48 V hypothesis\n"
        'Prediction (\u226410 words): "V-shape open: give back 40-60%, then build upward"\n'
        "Entry rationale: User read: news signalled bullish for 26th.\n"
        "Key levels: 26,300 support / 26,500 resistance\n"
        "Scenario: A: V gives back then builds up\n"
        "Outcome: PENDING \u2014 score after 07:00\n"
        "\n"
        "### Prediction #2 — 06:55 UTC (Pre-London)\n"
        "Status: \u2705 CONFIRMED \u2014 V-shape directionally correct\n"
        'Prediction (\u226410 words): "V-open: short 06:55 range, flip long"\n'
        "Entry rationale: OBV+MFI rising, people priming.\n"
        "Key levels: 06:55 range 26,214.50-26,228.50\n"
        "Scenario: A: consume range then V up\n"
        "Outcome: CONFIRMED\n"
    )
    p = _write_tmp_md(content)
    ctx = _fake_ctx(fragment_paths=[str(p)])
    load_stage.run([], ctx)
    _cleanup([p])

    expected = [
        {
            "lock_time": "06:55",
            "window": "Pre-London",
            "status": "\u23f3 PENDING",
            "status_note": "re-check of 06:48 V hypothesis",
            "prediction": "V-shape open: give back 40-60%, then build upward",
            "rationale": "User read: news signalled bullish for 26th.",
            "key_levels": "26,300 support / 26,500 resistance",
            "scenario": "A: V gives back then builds up",
            "outcome": "PENDING \u2014 score after 07:00",
        },
        {
            "lock_time": "06:55",
            "window": "Pre-London",
            "status": "\u2705 CONFIRMED",
            "status_note": "V-shape directionally correct",
            "prediction": "V-open: short 06:55 range, flip long",
            "rationale": "OBV+MFI rising, people priming.",
            "key_levels": "06:55 range 26,214.50-26,228.50",
            "scenario": "A: consume range then V up",
            "outcome": "CONFIRMED",
        },
    ]
    problems: list[str] = []
    got = ctx.predictions
    if len(got) != 2:
        problems.append(f"len(predictions)={len(got)} want 2")
    for i, (g, e) in enumerate(zip(got, expected), start=1):
        for key, want in e.items():
            if g.get(key) != want:
                problems.append(f"#.{i} {key}={g.get(key)!r} want {want!r}")
        extra = set(g) - set(e)
        if extra:
            problems.append(f"#.{i} unexpected keys {sorted(extra)}")
    if ctx.notes != ["LOAD predictions=2 sources=1"]:
        problems.append(f"notes={ctx.notes!r} want ['LOAD predictions=2 sources=1']")
    if ctx.held:
        problems.append(f"held={ctx.held!r} want []")
    if not problems:
        return True, f"predictions=2 fields match, notes ok"
    for p_ in problems:
        print(f"  note: legacy_2block: {p_}")
    return False, f"problems={len(problems)}"


def check_footer_passthrough():
    """(b) footer passthrough (trade_ids + max_trades); bad footer block still loads."""
    content = (
        "### Prediction #1 — 06:55 UTC (Pre-London)\n"
        "Status: PENDING\n"
        'Prediction (\u226410 words): "test one"\n'
        "Outcome: PENDING\n"
        '<!-- pred-meta {"trade_ids": [1, 2], "max_trades": 2, "lock_start": "06:55"} -->\n'
        "\n"
        "### Prediction #2 — 07:00 UTC (Pre-London)\n"
        "Status: PENDING\n"
        'Prediction (\u226410 words): "test two"\n'
        "Outcome: PENDING\n"
        '<!-- pred-meta {"trade_ids": not json -->\n'
    )
    p = _write_tmp_md(content)
    ctx = _fake_ctx(fragment_paths=[str(p)])
    load_stage.run([], ctx)
    _cleanup([p])

    problems: list[str] = []
    got = ctx.predictions
    if len(got) != 2:
        problems.append(f"len(predictions)={len(got)} want 2")
    if len(got) >= 1:
        g1 = got[0]
        if g1.get("trade_ids") != [1, 2]:
            problems.append(f"#1 trade_ids={g1.get('trade_ids')!r} want [1, 2]")
        if g1.get("max_trades") != 2:
            problems.append(f"#1 max_trades={g1.get('max_trades')!r} want 2")
        if g1.get("lock_start") != "06:55":
            problems.append(f"#1 lock_start={g1.get('lock_start')!r} want '06:55'")
    if len(got) >= 2:
        g2 = got[1]
        if "trade_ids" in g2:
            problems.append(f"#2 trade_ids should be absent (bad footer ignored), got {g2.get('trade_ids')!r}")
    if ctx.held != [{"fingerprint": "load:%s#2" % p, "reason": "bad pred-meta"}]:
        problems.append(f"held={ctx.held!r} want bad pred-meta dict for block 2")
    if not problems:
        return True, "footer passthrough + bad-footer-ignore ok"
    for p_ in problems:
        print(f"  note: footer_passthrough: {p_}")
    return False, f"problems={len(problems)}"


def check_missing_prediction():
    """(c) block missing the Prediction label -> skipped + held has the missing-field note."""
    content = (
        "### Prediction #1 — 06:55 UTC (Pre-London)\n"
        "Status: PENDING\n"
        "Outcome: PENDING\n"
    )
    p = _write_tmp_md(content)
    ctx = _fake_ctx(fragment_paths=[str(p)])
    load_stage.run([], ctx)
    _cleanup([p])

    problems: list[str] = []
    if ctx.predictions != []:
        problems.append(f"predictions={ctx.predictions!r} want []")
    if ctx.held != [{"fingerprint": "load:%s#1" % p, "reason": "missing prediction"}]:
        problems.append(f"held={ctx.held!r} want missing-prediction dict for block 1")
    if ctx.notes != ["LOAD predictions=0 sources=1"]:
        problems.append(f"notes={ctx.notes!r} want ['LOAD predictions=0 sources=1']")
    if not problems:
        return True, "missing Prediction -> skipped + held ok"
    for p_ in problems:
        print(f"  note: missing_prediction: {p_}")
    return False, f"problems={len(problems)}"


def check_missing_file():
    """(d) missing file held; the other file still loads."""
    content = (
        "### Prediction #1 — 06:55 UTC (Pre-London)\n"
        "Status: PENDING\n"
        'Prediction (\u226410 words): "loaded"\n'
        "Outcome: PENDING\n"
    )
    p = _write_tmp_md(content)
    missing = str(p) + "__does_not_exist__"
    ctx = _fake_ctx(fragment_paths=[missing, str(p)])
    load_stage.run([], ctx)
    _cleanup([p])

    problems: list[str] = []
    if ctx.predictions != [
        {
            "lock_time": "06:55",
            "window": "Pre-London",
            "status": "⏳ PENDING",
            "prediction": "loaded",
            "outcome": "PENDING",
        }
    ]:
        problems.append(f"predictions={ctx.predictions!r} want single loaded dict")
    if ctx.held != [{"fingerprint": "load:%s" % missing, "reason": "missing file"}]:
        problems.append(f"held={ctx.held!r} want missing-file dict")
    if ctx.notes != ["LOAD predictions=1 sources=2"]:
        problems.append(f"notes={ctx.notes!r} want ['LOAD predictions=1 sources=2']")
    if not problems:
        return True, "missing file held + other file loaded ok"
    for p_ in problems:
        print(f"  note: missing_file: {p_}")
    return False, f"problems={len(problems)}"


def check_empty_fragments():
    """(e) empty fragment_paths leaves the preset ctx.predictions untouched."""
    preset = [{"lock_time": "06:55", "prediction": "preset"}]
    ctx = _fake_ctx(predictions=preset, fragment_paths=[])
    load_stage.run([], ctx)
    problems: list[str] = []
    if ctx.predictions != preset:
        problems.append(f"predictions changed: {ctx.predictions!r}")
    if ctx.notes:
        problems.append(f"notes should stay empty, got {ctx.notes!r}")
    if not problems:
        return True, "empty fragment_paths -> predictions untouched"
    for p_ in problems:
        print(f"  note: empty_fragments: {p_}")
    return False, f"problems={len(problems)}"


def check_returns_empty():
    """(f) run(trades, ctx) returns the SAME trades list object (pass-through)."""
    p = _write_tmp_md(
        "### Prediction #1 — 06:55 UTC (Pre-London)\n"
        "Status: PENDING\n"
        'Prediction (\u226410 words): "x"\n'
        "Outcome: PENDING\n"
    )
    ctx = _fake_ctx(fragment_paths=[str(p)])
    sentinel = [{"trade_num": 1}]
    ret = load_stage.run(sentinel, ctx)
    _cleanup([p])
    problems: list[str] = []
    if ret is not sentinel:
        problems.append(f"run() returned {ret!r}, want the same trades list object")
    if not problems:
        return True, "run() returned trades unchanged (same object)"
    for p_ in problems:
        print(f"  note: returns_empty: {p_}")
    return False, f"problems={len(problems)}"


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main() -> int:
    global load_stage

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:  # pragma: no cover — non-reconfigurable stream
        pass

    print("=" * 64)
    print("LOAD PREDICTIONS STAGE TEST")
    print("=" * 64)
    print(f"v2 root    : {V2}")
    print(f"trades_rep : {TR}")
    print("writes     : NONE (pure in-memory; temp files only)")
    print()

    check_import_stage()
    if load_stage is None:
        print()
        print("-" * 64)
        print(f"  stage missing or broken: {TR / 'stages' / 'load_predictions.py'}")
        print("RESULT FAIL")
        return 2
    print()

    _run_check("legacy_2block", check_legacy_2block)
    _run_check("footer_passthrough", check_footer_passthrough)
    _run_check("missing_prediction", check_missing_prediction)
    _run_check("missing_file", check_missing_file)
    _run_check("empty_fragments", check_empty_fragments)
    _run_check("returns_empty", check_returns_empty)
    _run_check("observation_parse", check_observation_parse)
    _run_check("unified_status", check_unified_status)

    print()
    print("-" * 64)
    print(f"{'CHECK':<22} {'RESULT':<6} DETAIL")
    print("-" * 64)
    for check, ok, detail in results:
        print(f"{check:<22} {'PASS' if ok else 'FAIL':<6} {detail}")
    print("-" * 64)
    print()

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
