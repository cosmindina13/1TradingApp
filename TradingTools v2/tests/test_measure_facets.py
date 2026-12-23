"""
Tests for scripts/core/measure_facets.py — P2+P3 (session 2026-11-26 only).

Covers:
1. The hand-checked 5-bar fixture pinned in
   .opencode/team/runs/20261219-0235-loop-p2p4/spec.md §P3 (arithmetic shown
   inline so a human can verify each expected value).
2. A1.window / A1.late (registry CASE literals, verbatim semantics).
3. CLI: --session 2026-11-26 prints exactly 40 data lines, pipe-separated,
   ordered by trade_num; two runs are byte-identical.

Stdlib + pytest only. READ-ONLY: no DB writes, no file writes (besides nothing).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

# Bootstrap the v2 tree (tests/test_measure_facets.py -> parents[1] == v2 root),
# then the core package dir so `measure_facets` imports without a package.
V2_ROOT = Path(__file__).resolve().parents[1]
CORE = V2_ROOT / "scripts" / "core"
for _p in (str(V2_ROOT), str(CORE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import measure_facets as mf  # noqa: E402

SCRIPT = V2_ROOT / "scripts" / "core" / "measure_facets.py"
PY = sys.executable
SESSION = "2026-11-26"


# ── P3 pinned 5-bar fixture (spec §P3) ──────────────────────────────────────
#
# bars (open, high, low, close, volume, delta, obv, mfi):
#   1. 100.00,100.50,99.75,100.25,100,+10,1000,50.0
#   2. 100.25,101.00,100.00,100.75,120,+20,1120,55.0
#   3. 100.75,101.50,100.50,101.25,150,+30,1270,60.0
#   4. 101.25,101.75,101.00,101.50,200,+15,1470,65.0
#   5. 101.50,102.25,101.25,102.00,500,+40,1970,72.0
#
# vwap: only vwap_last is used by A3; spec pins vwap_last = 101.5.
# (Bars 1-4 vwap values are irrelevant to any expected output.)

FIXTURE_BARS = [
    {"bucket": "2026-11-26T09:00:00", "open": 100.00, "high": 100.50, "low": 99.75, "close": 100.25, "volume": 100, "delta": 10, "vwap": 100.12, "obv": 1000, "mfi_14": 50.0},
    {"bucket": "2026-11-26T09:01:00", "open": 100.25, "high": 101.00, "low": 100.00, "close": 100.75, "volume": 120, "delta": 20, "vwap": 100.50, "obv": 1120, "mfi_14": 55.0},
    {"bucket": "2026-11-26T09:02:00", "open": 100.75, "high": 101.50, "low": 100.50, "close": 101.25, "volume": 150, "delta": 30, "vwap": 101.00, "obv": 1270, "mfi_14": 60.0},
    {"bucket": "2026-11-26T09:03:00", "open": 101.25, "high": 101.75, "low": 101.00, "close": 101.50, "volume": 200, "delta": 15, "vwap": 101.375, "obv": 1470, "mfi_14": 65.0},
    {"bucket": "2026-11-26T09:04:00", "open": 101.50, "high": 102.25, "low": 101.25, "close": 102.00, "volume": 500, "delta": 40, "vwap": 101.50, "obv": 1970, "mfi_14": 72.0},
]


def _test_a2() -> None:
    # A2 = chop.
    # avg_range_ticks = mean((high-low)*4) over the 5 bars:
    #   (100.50-99.75)*4 = 3.0; (101.00-100.00)*4 = 4.0; (101.50-100.50)*4 = 4.0;
    #   (101.75-101.00)*4 = 3.0; (102.25-101.25)*4 = 4.0  -> (3+4+4+3+4)/5 = 3.6 t
    # 3.6 < 30 -> chop. (All 5 closes are up, so same_dir_count = 5, but the
    # chop threshold wins first.)
    assert mf.compute_a2(FIXTURE_BARS) == "chop"


def _test_a4() -> None:
    # A4 = HH/HL.
    # consec: close > open on all 5 bars (100.25>100.00, 100.75>100.25,
    # 101.25>100.75, 101.50>101.25, 102.00>101.50) -> trailing same-sign run = 5 >= 3.
    # staircase (last 3 bars): highs 101.50 < 101.75 < 102.25 (rising) and
    # lows 100.50 < 101.00 < 101.25 (rising) -> rising staircase.
    # consec >= 3 and rising -> HH/HL.
    assert mf.compute_a4(FIXTURE_BARS) == "HH/HL"


def _test_b1() -> None:
    # B1 = agree.
    # prev = bar 4, last = bar 5:
    #   s_price = sign(102.00 - 101.50) = +1
    #   s_obv   = sign(1970 - 1470)     = +1
    #   s_mfi   = sign(72.0 - 65.0)     = +1
    #   s_delta = sign(40)              = +1
    # all four non-zero signs equal -> agree.
    assert mf.compute_b1(FIXTURE_BARS[3], FIXTURE_BARS[4]) == "agree"


def _test_b2() -> None:
    # B2 = 2.34x(climax).
    # avg = mean(volume of last min(10, available)=5 bars)
    #     = (100 + 120 + 150 + 200 + 500) / 5 = 1070 / 5 = 214.0
    # ratio = round(500 / 214.0, 2) = round(2.33645..., 2) = 2.34
    # 2.34 > 2.0 -> (climax).
    assert mf.compute_b2(FIXTURE_BARS) == "2.34x(climax)"


def _test_b3() -> None:
    # B3 = MFI>70+climax.
    # mfi_last = 72.0 > 70 -> cond = "MFI>70".
    # climax: B2 ratio 2.34 > 2.0 -> append "+climax".
    b2_ratio = round(FIXTURE_BARS[4]["volume"] / (sum(b["volume"] for b in FIXTURE_BARS) / len(FIXTURE_BARS)), 2)
    assert mf.compute_b3(FIXTURE_BARS, b2_ratio) == "MFI>70+climax"


def _test_a3() -> None:
    # A3 = vwap_ticks=-2;range_pos=90.0%;level=?
    # vwap_ticks = (vwap_last - close_last) / 0.25
    #            = (101.50 - 102.00) / 0.25 = -0.50 / 0.25 = -2.0  -> "-2"
    # range_pos_pct = (close_last - session_low) / (session_high - session_low) * 100
    #               = (102.00 - 99.75) / (102.25 - 99.75) * 100 = 2.25 / 2.5 * 100 = 90.0
    # level not built -> level=?
    assert mf.compute_a3(FIXTURE_BARS, session_low=99.75, session_high=102.25) == (
        "vwap_ticks=-2;range_pos=90.0%;level=?"
    )


def _test_b4() -> None:
    # B4 = mid-bar;chase=0t.
    # Entry at bar 5, no bars after -> "mid-bar".
    # chase = round(abs(entry_price - close_last) / 0.25)
    #       = round(abs(102.00 - 102.00) / 0.25) = round(0.0) = 0 -> "0t".
    assert mf.compute_b4([], direction="Long", entry_price=102.00, close_last=102.00) == (
        "mid-bar;chase=0t"
    )


def test_fixture_all_facets() -> None:
    """The pinned fixture end-to-end across all pure functions."""
    _test_a2()
    _test_a4()
    _test_b1()
    _test_b2()
    _test_b3()
    _test_a3()
    _test_b4()


def test_a1_window() -> None:
    # Mirrors A1_WINDOW_CASE (BETWEEN is inclusive; ELSE -> '13:00-14:30').
    assert mf.a1_window("09:15") == "9-10am"
    assert mf.a1_window("07:30") == "7-9am"
    assert mf.a1_window("12:45") == "12-1pm"
    assert mf.a1_window("13:10") == "13:00-14:30"


def test_a1_late() -> None:
    # Registry literal is always 1 (hhmm >= '00:30' OR hhmm < '14:30' is
    # always true). Preserved verbatim — never "fixed".
    for hhmm in ("00:00", "00:29", "00:30", "09:15", "14:29", "14:30", "23:59"):
        assert mf.a1_late(hhmm) == 1


def _run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [PY, str(SCRIPT), *args],
        cwd=V2_ROOT,
        capture_output=True,
        text=True,
    )


def test_cli_prints_40_lines() -> None:
    proc = _run_cli("--session", SESSION)
    assert proc.returncode == 0, proc.stderr
    lines = [ln for ln in proc.stdout.splitlines() if ln]
    assert len(lines) == 40, f"expected 40 data lines, got {len(lines)}"
    # Each line: trade_num | entry_time | A1 | A1late | A2 | A3 | A4 | B1 | B2 | B3 | B4
    for i, line in enumerate(lines, start=1):
        fields = line.split(" | ")
        assert len(fields) == 11, f"line {i}: expected 11 fields, got {len(fields)}: {line!r}"
        assert int(fields[0]) == i, f"line {i}: trade_num out of order: {fields[0]!r}"


def test_cli_deterministic() -> None:
    a = _run_cli("--session", SESSION)
    b = _run_cli("--session", SESSION)
    assert a.returncode == 0 and b.returncode == 0
    assert a.stdout == b.stdout, "two runs must be byte-identical"


def test_cli_out_csv() -> None:
    """--out writes header + 40 rows (no stdout requirement, but must exit 0)."""
    import tempfile

    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
        out_path = Path(f.name)
    proc = _run_cli("--session", SESSION, "--out", str(out_path))
    assert proc.returncode == 0, proc.stderr
    rows = out_path.read_text().splitlines()
    assert rows[0] == "trade_num,entry_time,A1,A1late,A2,A3,A4,B1,B2,B3,B4"
    assert len(rows) == 41
    out_path.unlink()
