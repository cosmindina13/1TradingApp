"""
test_wrap_predictions_stage.py — gate for the `wrap_predictions` stage (Predictions block).

Run: E:/1TradingApp/.venv/Scripts/python.exe "TradingTools v2/tests/test_wrap_predictions_stage.py"
Exit 0 = every CHECK passes. Exit 2 = any CHECK failed (or the stage is missing/broken).

Contract under test (specs: .opencode/team/runs/20261211-1200-render-stage/
spec_wrap_predictions.md plus the overflow amendment in spec_segment_predictions_v2.md
§"wrap_predictions amendment (minimal)" — both AUTHORITATIVE):
  NAME == "wrap_predictions"; run(trades, ctx) -> trades.
  PURITY: never mutates a trade dict, returns the same list object.
  Input : ctx.predictions via getattr(ctx, "predictions", []) or [].
  Output: ctx.rendered["predictions_md"] = <markdown> (KEY ABSENT when there are no
          predictions); notes / ctx.held entries as specified.
  Overflow: after the linked rows and the missing-trade lines, when the prediction's
          `overflow_count` is a positive int, append exactly ONE line (plain hyphen-minus
          with spaces):
          `+<n> more in window - see trades_render.md (session total <len(trades)> trades)`
          With no `overflow_count` there is NO such line.

Cases:
  import_stage        — `stages.wrap_predictions` imports without raising (guarded)
  markdown_exact      — synthetic 8:36/8:49 fixture == the spec's EXPECTED LITERAL
                        (byte-exact, predictions supplied OUT of order to prove sorting)
  missing_trade       — trade id 99 absent: row for #1 renders, warning line present,
                        exactly one ctx.held entry, note "WRAP predictions=1 linked=1"
  duplicate_trade     — the same trade linked by two predictions -> ONE shared warning
  empty_predictions   — no predictions -> no `predictions_md` key, note predictions=0
  purity              — deepcopy before/after identical; same list object; keys stable
  golden_event        — 11-26 enrich.json + fixture: Pred#2 Facts/exit tokens + rows,
                        Pred#1 has no `Linked trades` (skipped if the snapshot is absent)
  overflow_line       — `overflow_count = 2` over a 5-trade session -> exactly the line
                        `+2 more in window - see trades_render.md (session total 5 trades)`;
                        a prediction with no `overflow_count` renders no such line

No writes, no DB, no shell-outs, no network: pure in-memory. The expected markdown is
copied VERBATIM from the spec's "EXPECTED LITERAL" block, NEVER derived from running the
stage. The golden check only READS the enrich snapshot + the predictions fixture.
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
wrap_stage = None

failures: list[str] = []
results: list[tuple[str, bool, str]] = []

#: Golden-read-only inputs (never written by this test).
SNAPSHOT = (
    V2 / "miniend" / "processed" / "reconciliation" / "2026-11-26_tracer"
    / "snapshots" / "enrich.json"
)
FIXTURE = V2 / "tests" / "fixtures" / "predictions_2026-11-26_first_event.json"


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
    """Bare ctx: `notes` + `held` only — NO `rendered` (the stage must create it)."""
    return types.SimpleNamespace(notes=[], held=[])


def _predictions_md(ctx) -> str:
    rendered = getattr(ctx, "rendered", None)
    if not isinstance(rendered, dict):
        raise AssertionError(f"ctx.rendered is {type(rendered).__name__}, expected dict")
    md = rendered.get("predictions_md")
    if not isinstance(md, str):
        raise AssertionError(
            f"ctx.rendered['predictions_md'] is {type(md).__name__}, expected str"
        )
    return md


def _blocks(md: str) -> list[str]:
    """Split the section into per-prediction blocks on lines starting `### Prediction #`."""
    blocks: list[list[str]] = []
    current: list[str] | None = None
    for line in md.split("\n"):
        if line.startswith("### Prediction #"):
            current = [line]
            blocks.append(current)
        elif current is not None:
            current.append(line)
    return ["\n".join(b) for b in blocks]


def _notes_of(ctx) -> list:
    notes = getattr(ctx, "notes", None)
    if not isinstance(notes, list):
        raise AssertionError(f"ctx.notes is {type(notes).__name__}, expected list")
    return notes


# ---------------------------------------------------------------------------
# fixtures — spec §"Hand-derived expected markdown — test case (a)"
# ---------------------------------------------------------------------------
def _synthetic_trades() -> list[dict]:
    """T1 / T2 exactly as the spec tabulates (minimal keys: row formatter + Facts)."""
    return [
        {
            "session_id": "2026-11-26_NQ",
            "trade_num": 1,
            "entry_time": "2026-11-26T09:12:00",
            "exit_time": "2026-11-26T09:14:30",
            "direction": "Long",
            "ticks": 60.0,
            "pnl_usd": 150.0,
            "exit_price": 30150.25,
        },
        {
            "session_id": "2026-11-26_NQ",
            "trade_num": 2,
            "entry_time": "2026-11-26T09:19:40",
            "exit_time": "2026-11-26T09:20:40",
            "direction": "Short",
            "ticks": -48.0,
            "pnl_usd": -120.0,
            "exit_price": 30120.5,
        },
    ]


def _pred_a() -> dict:
    """A — locks 08:49 (renders #2). Given FIRST in input order to prove sorting."""
    return {
        "lock_time": "08:49:00",
        "window": "US Open",
        "status": "\u2705 CONFIRMED",
        "status_note": "both legs worked",
        "prediction": "flip long at 08:48",
        "rationale": "synthetic rationale",
        "outcome": "CONFIRMED \u2014 net +30.00",
        "trade_ids": [1, 2],
    }


def _pred_b() -> dict:
    """B — locks 08:36 (renders #1). Given SECOND in input order."""
    return {
        "lock_time": "08:36",
        "window": "Pre-London",
        "status": "\u23f8\ufe0f OBSERVING",
        "prediction": "wait for the V",
        "rationale": "synthetic rationale 2",
        "trade_ids": [],
    }


def _overflow_trades() -> list[dict]:
    """Five trades — spec §"wrap test addition": "a trades list of length 5"."""
    rows = [
        (1, "09:12:00", "09:14:30", "Long", 60.0, 150.0, 30150.25),
        (2, "09:19:40", "09:20:40", "Short", -48.0, -120.0, 30120.5),
        (3, "09:31:00", "09:32:00", "Long", 12.0, 30.0, 30160.0),
        (4, "09:41:00", "09:43:00", "Short", -8.0, -20.0, 30110.0),
        (5, "09:51:00", "09:52:30", "Long", 22.0, 55.0, 30180.75),
    ]
    return [
        {
            "session_id": "2026-11-26_NQ",
            "trade_num": number,
            "entry_time": "2026-11-26T" + entry,
            "exit_time": "2026-11-26T" + exit_,
            "direction": direction,
            "ticks": ticks,
            "pnl_usd": pnl,
            "exit_price": price,
        }
        for number, entry, exit_, direction, ticks, pnl, price in rows
    ]


#: EXPECTED MARKDOWN LITERAL — hand-derived from the fixtures above. Empty cells
#: are two spaces (`|  |`). Do NOT regenerate this from stage output. Window line:
#: owner 2026-12-12 rule — script section (from lock clock) first, source label in
#: parens (`7-9am (Pre-London)`), updated by hand here, never copied from output.
EXPECTED_MD = (
    "## \U0001f3af Predictions\n"
    "\n"
    "### Prediction #1 \u2014 08:36 UTC\n"
    "**Time:** 08:36 UTC | **Window:** 7-9am (Pre-London)\n"
    "**Status:** \u23f8\ufe0f OBSERVING\n"
    "**Prediction** (\u226415 words): \"wait for the V\"\n"
    "**Entry rationale:** synthetic rationale 2\n"
    "\n"
    "### Prediction #2 \u2014 08:49 UTC\n"
    "**Time:** 08:49 UTC | **Window:** 7-9am (US Open)\n"
    "**Status:** \u2705 CONFIRMED \u2014 both legs worked\n"
    "**Prediction** (\u226415 words): \"flip long at 08:48\"\n"
    "**Entry rationale:** synthetic rationale\n"
    "**Outcome:** CONFIRMED \u2014 net +30.00\n"
    "\n"
    "Linked trades (2):\n"
    "| # | Entry | Exit | Dir | Ticks | P&L | Pot2m ticks | Pot2m $ | MaxAdv2m | ExitQual | Ref |\n"
    "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
    "| 1 | 09:12:00 | 09:14:30 | Long | 60 | +150.00 |  |  |  |  | 2026-11-26_NQ#1 |\n"
    "| 2 | 09:19:40 | 09:20:40 | Short | -48 | -120.00 |  |  |  |  | 2026-11-26_NQ#2 |\n"
    "\n"
    "Facts (script): net +30.00 (2 trades, 1W/1L) \u00b7 #1 Long exit 09:14:30 @ 30,150.25; "
    "#2 Short exit 09:20:40 @ 30,120.50\n"
)


# ---------------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------------
def check_window_sections():
    """(i) EVERY Window leads with a 7-14:30 section; source label in parens.

    Covers: pre-7am clamp (06:55 Pre-London -> 7-9am), any random designation
    (09:20 'Random EU Label' -> 9-10am (...)), post-14:30 clamp (15:05 -> 1-2:30pm),
    and label == section not repeated (08:00 '7-9am' alone).
    """
    trades = _synthetic_trades()
    ctx = _fake_ctx()
    ctx.predictions = [
        {"lock_time": "06:55", "window": "Pre-London", "status": "\u23f8\ufe0f OBSERVING",
         "prediction": "pre open claim", "trade_ids": [1]},
        {"lock_time": "09:20", "window": "Random EU Label", "status": "\u23f8\ufe0f OBSERVING",
         "prediction": "mid claim", "trade_ids": []},
        {"lock_time": "15:05", "window": "After Hours", "status": "\u23f8\ufe0f OBSERVING",
         "prediction": "late claim", "trade_ids": []},
        {"lock_time": "08:00", "window": "7-9am", "status": "\u23f8\ufe0f OBSERVING",
         "prediction": "same section claim", "trade_ids": []},
    ]
    wrap_stage.run(trades, ctx)
    md = _predictions_md(ctx)
    problems: list[str] = []
    for needle in ("**Window:** 7-9am (Pre-London)", "**Window:** 9-10am (Random EU Label)",
                   "**Window:** 1-2:30pm (After Hours)", "**Window:** 7-9am\n"):
        if needle not in md:
            problems.append(f"missing {needle!r}")
    if not problems:
        return True, "pre/in/post clamp + same-section dedupe ok"
    for p_ in problems:
        print(f"  note: window_sections: {p_}")
    return False, f"problems={len(problems)}"


def check_postsession_token():
    """(j) POST-SESSION token observation renders verbatim (no HH:MM slicing, no crash)."""
    trades = _synthetic_trades()
    ctx = _fake_ctx()
    ctx.predictions = []
    ctx.observations = [
        {"start_time": "POST-SESSION", "window": "Post-London",
         "status": "🌙 POST-SESSION", "user_read": "after close", "trade_ids": []},
        {"start_time": "08:30", "user_read": "timed read", "trade_ids": []},
    ]
    wrap_stage.run(trades, ctx)
    md = _predictions_md(ctx)
    problems: list[str] = []
    if md.index("### 🕕 08:30 UTC") > md.index("### 🕕 POST-SESSION UTC"):
        problems.append("POST-SESSION block rendered before a timed block (must sort last)")
    for needle in ("### 🕕 POST-SESSION UTC — Observation logged (NO prediction committed)",
                   "**Window:** Post-London", "**Status:** 🌙 POST-SESSION",
                   "**User's read:** after close"):
        if needle not in md:
            problems.append(f"missing {needle!r}")
    if not problems:
        return True, "POST-SESSION token renders verbatim ok"
    for p_ in problems:
        print(f"  note: postsession_token: {p_}")
    return False, f"problems={len(problems)}"


def check_observation_interleave():
    """(h) 🕕 observation renders chronologically before the 08:36 prediction, with Facts."""
    trades = _synthetic_trades()
    ctx = _fake_ctx()
    ctx.predictions = [_pred_b()]
    ctx.observations = [{
        "start_time": "08:30",
        "user_read": "early read",
        "locked_read": "below VWAP",
        "trade_ids": [1],
    }]
    wrap_stage.run(trades, ctx)
    md = _predictions_md(ctx)
    problems: list[str] = []
    obs_head = "### 🕕 08:30 UTC — Observation logged (NO prediction committed)"
    pred_head = "### Prediction #1 — 08:36 UTC"
    if obs_head not in md:
        problems.append("observation heading missing")
    elif pred_head not in md or md.index(obs_head) > md.index(pred_head):
        problems.append("observation not interleaved before prediction #1")
    for needle in ("**Time:** 08:30 UTC", "**Window:** 7-9am", "**User's read:** early read",
                   "**Locked read:** below VWAP", "| 1 | 09:12:00",
                   "Facts (script): net +150.00 (1 trades, 1W/0L)"):
        if needle not in md:
            problems.append(f"missing {needle!r}")
    if "WRAP predictions=1 observations=1 linked=1" not in _notes_of(ctx):
        problems.append(f"notes={_notes_of(ctx)!r}")
    if not problems:
        return True, "observation interleaved first with linked trade + Facts ok"
    for p_ in problems:
        print(f"  note: observation_interleave: {p_}")
    return False, f"problems={len(problems)}"


def check_markdown_exact():
    """(a) byte-exact equality against the spec literal (input order A then B)."""
    trades = _synthetic_trades()
    ctx = _fake_ctx()
    ctx.predictions = [_pred_a(), _pred_b()]  # 08:49 first, 08:36 second
    wrap_stage.run(trades, ctx)
    got = _predictions_md(ctx)
    if got == EXPECTED_MD:
        return True, f"bytes={len(got)} blocks=2 exact"
    idx, where = _first_diff(EXPECTED_MD, got)
    print(f"  note: first_diff_index={idx}")
    print(f"  note: expected {EXPECTED_MD!r}")
    print(f"  note: actual   {got!r}")
    return False, f"mismatch {where}"


def check_missing_trade():
    """(b) trade id 99 absent: row #1, warning line, one held entry, linked=1."""
    trades = [_synthetic_trades()[0]]
    ctx = _fake_ctx()
    ctx.predictions = [
        {
            "lock_time": "08:36",
            "window": "Pre-London",
            "status": "\u23f8\ufe0f OBSERVING",
            "prediction": "wait for the V",
            "rationale": "synthetic rationale 2",
            "trade_ids": [1, 99],
        }
    ]
    wrap_stage.run(trades, ctx)
    md = _predictions_md(ctx)
    lines = md.split("\n")

    expected_held = [
        {
            "fingerprint": "prediction#1/trade#99",
            "prediction": 1,
            "trade_id": 99,
            "reason": "trade_num not in session",
        }
    ]
    held = getattr(ctx, "held", None)
    notes = _notes_of(ctx)

    problems: list[str] = []
    if not any(ln.startswith("| 1 |") for ln in lines):
        problems.append("no data row starting '| 1 |'")
    if "\u26a0 trade #99 not in session" not in lines:
        problems.append("warning line '\u26a0 trade #99 not in session' not present as a line")
    if held != expected_held:
        problems.append(f"ctx.held={held!r} want={expected_held!r}")
    if "WRAP predictions=1 linked=1" not in notes:
        problems.append(f"note 'WRAP predictions=1 linked=1' missing from {notes!r}")

    warn_line = "\u26a0 trade #99 not in session"
    row1 = any(ln.startswith("| 1 |") for ln in lines)
    detail = (
        f"row1={row1} warn={warn_line in lines} "
        f"held={len(held) if isinstance(held, list) else type(held).__name__} "
        f"notes={len(notes)}"
    )
    if problems:
        for p in problems:
            print(f"  note: missing_trade: {p}")
        print(f"  note: markdown {md!r}")
        return False, detail + f" problems={len(problems)}"
    return True, detail


def check_duplicate_trade():
    """(c) one trade id linked by two predictions -> the shared warning appears ONCE."""
    trades = [_synthetic_trades()[0]]
    first = _pred_b()
    first["trade_ids"] = [1]
    second = _pred_a()
    second["trade_ids"] = [1]
    ctx = _fake_ctx()
    ctx.predictions = [first, second]
    wrap_stage.run(trades, ctx)
    md = _predictions_md(ctx)
    notes = _notes_of(ctx)

    dup_line = "WRAP duplicate trade #1 shared"
    dup_hits = [n for n in notes if n == dup_line]
    main_hits = [n for n in notes if n == "WRAP predictions=2 linked=2"]

    problems: list[str] = []
    if len(dup_hits) != 1:
        problems.append(f"expected exactly 1 {dup_line!r}, found {len(dup_hits)}")
    if len(main_hits) != 1:
        problems.append(
            "'WRAP predictions=2 linked=2' (duplicates counted per prediction) "
            f"not found exactly once in {notes!r}"
        )

    detail = f"duplicate_lines={len(dup_hits)} main_lines={len(main_hits)} notes={len(notes)}"
    if problems:
        for p in problems:
            print(f"  note: duplicate_trade: {p}")
        print(f"  note: notes {notes!r}")
        print(f"  note: markdown {md!r}")
        return False, detail + f" problems={len(problems)}"
    return True, detail


def check_empty_predictions():
    """(d) no predictions -> no predictions_md key, notes == the predictions=0 line."""
    trades = _synthetic_trades()
    ctx = _fake_ctx()
    ctx.predictions = []
    returned = wrap_stage.run(trades, ctx)

    rendered = getattr(ctx, "rendered", None)
    rendered_is_dict = isinstance(rendered, dict)
    notes = _notes_of(ctx)

    problems: list[str] = []
    if rendered_is_dict and "predictions_md" in rendered:
        problems.append("ctx.rendered['predictions_md'] was set for empty predictions")
    if notes != ["WRAP predictions=0 linked=0"]:
        problems.append(f"notes={notes!r} want ['WRAP predictions=0 linked=0']")
    if returned is not trades:
        problems.append("run() did not return the same list object")

    detail = (
        f"key_absent={not (rendered_is_dict and 'predictions_md' in rendered)} "
        f"notes={notes!r}"
    )
    if problems:
        for p in problems:
            print(f"  note: empty_predictions: {p}")
        return False, detail + f" problems={len(problems)}"
    return True, detail


def check_purity():
    """(e) trades unchanged, the SAME list object comes back, keys stable."""
    trades = _synthetic_trades()
    before = copy.deepcopy(trades)
    before_keys = [tuple(sorted(t)) for t in trades]
    ctx = _fake_ctx()
    ctx.predictions = [_pred_a(), _pred_b()]
    returned = wrap_stage.run(trades, ctx)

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


def check_golden_event():
    """(f) 11-26 enrich snapshot + predictions fixture -> Pred#2 facts/rows, Pred#1 no links."""
    if not SNAPSHOT.is_file():
        raise _Skip(f"enrich snapshot absent: {SNAPSHOT}")
    if not FIXTURE.is_file():
        return False, f"predictions fixture absent: {FIXTURE}"

    trades = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
    predictions = fixture["predictions"] if isinstance(fixture, dict) else fixture
    if not isinstance(trades, list) or not trades:
        return False, f"snapshot is not a non-empty list ({type(trades).__name__})"

    ctx = _fake_ctx()
    ctx.predictions = predictions
    wrap_stage.run(trades, ctx)
    md = _predictions_md(ctx)
    blocks = _blocks(md)
    if len(blocks) != 2:
        print(f"  note: expected 2 prediction blocks, got {len(blocks)}")
        print(f"  note: markdown {md!r}")
        return False, f"blocks={len(blocks)} want=2"

    pred1, pred2 = blocks
    facts = [ln for ln in pred2.split("\n") if ln.startswith("Facts (script):")]
    if len(facts) != 1:
        print(f"  note: Pred#2 facts lines {facts!r}")
        print(f"  note: Pred#2 block {pred2!r}")
        return False, f"Pred#2 Facts lines={len(facts)} want=1"

    tokens = ("net +504.68", "06:59:38", "26,209.25", "07:03:38", "26,229.25")
    missing = [t for t in tokens if t not in facts[0]]
    if missing:
        print(f"  note: Pred#2 facts {facts[0]!r}")
        return False, f"Pred#2 Facts missing tokens {missing}"

    data_rows = [ln for ln in pred2.split("\n") if ln.startswith("| 1 |") or ln.startswith("| 2 |")]
    if len(data_rows) != 2:
        print(f"  note: Pred#2 data rows {data_rows!r}")
        return False, f"Pred#2 data rows={len(data_rows)} want=2 ('| 1 |' and '| 2 |')"

    if "Linked trades" in pred1:
        print(f"  note: Pred#1 block {pred1!r}")
        return False, "Pred#1 block contains 'Linked trades' (should have none)"

    return True, (
        f"trades={len(trades)} predictions={len(predictions)} blocks=2 "
        f"facts_tokens=5/5 rows={len(data_rows)}"
    )


# ---------------------------------------------------------------------------
# checks (continued)
# ---------------------------------------------------------------------------
def check_overflow_line():
    """(g) overflow_count -> exactly ONE `+N more in window ...` line; absent -> none."""
    trades = _overflow_trades()          # exactly 5 trades -> "(session total 5 trades)"
    ctx = _fake_ctx()
    ctx.predictions = [
        {  # #1 (08:36) carries overflow_count 2 -> the line must land in this block
            "lock_time": "08:36",
            "window": "Pre-London",
            "status": "\u23f8\ufe0f OBSERVING",
            "prediction": "wait for the V",
            "rationale": "synthetic rationale 2",
            "trade_ids": [1, 2],
            "overflow_count": 2,
        },
        {  # #2 (08:49) has no overflow_count -> no `more in window` line at all
            "lock_time": "08:49:00",
            "window": "US Open",
            "status": "\u2705 CONFIRMED",
            "prediction": "flip long at 08:48",
            "rationale": "synthetic rationale",
            "trade_ids": [3],
        },
    ]
    wrap_stage.run(trades, ctx)
    md = _predictions_md(ctx)
    lines = md.split("\n")

    expected = "+2 more in window - see trades_render.md (session total 5 trades)"
    hits = [ln for ln in lines if "more in window" in ln]
    exact = [ln for ln in lines if ln == expected]
    blocks = _blocks(md)

    problems: list[str] = []
    if exact != [expected]:
        problems.append(
            f"exact overflow line found {len(exact)}x, want exactly 1 ({expected!r})")
    if len(hits) != 1:
        problems.append(
            f"lines containing 'more in window'={len(hits)}, want 1: {hits!r}")
    if len(blocks) != 2:
        problems.append(f"prediction blocks={len(blocks)}, want 2")
    else:
        first = blocks[0].split("\n")
        second = blocks[1].split("\n")
        if expected not in first:
            problems.append("overflow line missing from prediction #1's block")
        else:
            rows = [
                i for i, ln in enumerate(first)
                if ln.startswith("| 1 |") or ln.startswith("| 2 |")
            ]
            if rows and first.index(expected) < max(rows):
                problems.append("overflow line rendered BEFORE the linked trade rows")
        if any("more in window" in ln for ln in second):
            problems.append(
                "prediction without overflow_count still rendered a 'more in window' line")

    detail = (
        f"exact_lines={len(exact)} more_in_window_lines={len(hits)} "
        f"blocks={len(blocks)} trades={len(trades)}"
    )
    if problems:
        for p in problems:
            print(f"  note: overflow_line: {p}")
        print(f"  note: markdown {md!r}")
        return False, detail + f" problems={len(problems)}"
    return True, detail


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main() -> int:
    global wrap_stage

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:  # pragma: no cover — non-reconfigurable stream
        pass

    print("=" * 64)
    print("WRAP PREDICTIONS STAGE TEST")
    print("=" * 64)
    print(f"v2 root    : {V2}")
    print(f"trades_rep : {TR}")
    print("writes     : NONE (pure in-memory; golden check only READS)")
    print()

    try:
        from stages import wrap_predictions as wrap_stage  # noqa: F811 — guarded import
        print(f"  note: imported stages.wrap_predictions from "
              f"{getattr(wrap_stage, '__file__', '?')}")
    except Exception as exc:  # noqa: BLE001 — clean CHECK fail, never a traceback dump
        print(f"CHECK import_stage FAIL {type(exc).__name__}: {exc}")
        failures.append(f"import_stage: {type(exc).__name__}: {exc}")
        results.append(("import_stage", False, f"{type(exc).__name__}: {exc}"))
        print()
        print("-" * 64)
        print(f"  stage missing or broken: {TR / 'stages' / 'wrap_predictions.py'}")
        print("RESULT FAIL")
        return 2

    name = getattr(wrap_stage, "NAME", None)
    if name == "wrap_predictions":
        print(f"CHECK name PASS NAME={name!r}")
        results.append(("name", True, "NAME='wrap_predictions'"))
    else:
        print(f"CHECK name FAIL NAME={name!r} expected='wrap_predictions'")
        failures.append(f"name: NAME={name!r} expected 'wrap_predictions'")
        results.append(("name", False, f"NAME={name!r}"))
    print()

    _run_check("markdown_exact", check_markdown_exact)
    _run_check("missing_trade", check_missing_trade)
    _run_check("duplicate_trade", check_duplicate_trade)
    _run_check("empty_predictions", check_empty_predictions)
    _run_check("purity", check_purity)
    _run_check("golden_event", check_golden_event)
    _run_check("overflow_line", check_overflow_line)
    _run_check("observation_interleave", check_observation_interleave)
    _run_check("window_sections", check_window_sections)
    _run_check("postsession_token", check_postsession_token)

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
