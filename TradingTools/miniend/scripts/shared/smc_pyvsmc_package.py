"""Thin boundary to pyvsmc for the miniend event sections.

WHY A WRAPPER AND NOT A FORK. pyvsmc is a dependency, not a section. Every
other section in this project will want the same two calls, so they live here
once. If pyvsmc is ever replaced, this is the only file that changes.

WHAT pyvsmc GIVES US that nothing else does: a CAUSAL structure break. Every
detector in this project so far is retrospective - it describes a stretch of
bars AFTER the fact. `detect_structure` reports the bar at which the market
actually broke, which is the only "is a leg starting now" signal we have.
See PLAN.md section 12 for why that is the open problem.

WHAT IT DOES NOT GIVE US, and this is not a small thing:
  - no notion of a clock window (it never sees 11:00 or a timezone);
  - no LEG_UP / LEG_DOWN / FLAT / CONFLICT atoms;
  - no V / BOX / LADDER grammar;
  - no day-relative yardstick - it has no "today" concept;
  - no data access. It takes numpy arrays and returns arrays. DuckDB, the
    report pipeline and the JSON storage all stay ours.

So it is a PRIMITIVE, not a replacement. The atoms, the structure grammar and
the census remain the only things that describe what the market was doing.

Imports are LAZY so that importing this module does not pay the polars import
cost, and so a missing pyvsmc degrades to a clear error at call time rather
than an import-time crash in unrelated code.
"""

from __future__ import annotations

from typing import Any, Sequence

#: Bars in a window are (bucket, open, high, low, close) tuples.
B_TIME, B_OPEN, B_HIGH, B_LOW, B_CLOSE = 0, 1, 2, 3, 4


def _require():
    try:
        from pyvsmc import detect_structure, detect_swings  # noqa: N813
    except ImportError as exc:                                    # pragma: no cover
        raise ImportError(
            "pyvsmc is required for structure-break detection. "
            "Install: E:/1TradingApp/.venv/Scripts/python.exe -m pip install pyvsmc"
        ) from exc
    return detect_swings, detect_structure


def swings(bars: Sequence[Sequence[Any]], window: int = 2,
           tie: str = "first") -> dict[str, Any]:
    """Fractal swing highs and lows.

    `window` is the fractal lookback/lookahead in bars - pyvsmc's scale knob.
    `tie="first"` is the deterministic plateau rule; the 0.3.x default
    ("all") returns a pivot on EVERY bar of a flat top, which would flood
    the structure detector with meaningless breaks.
    """
    import numpy as np
    detect_swings, _ = _require()
    high = np.asarray([b[B_HIGH] for b in bars], dtype=float)
    low = np.asarray([b[B_LOW] for b in bars], dtype=float)
    res = detect_swings(high, low, window_size=window, tie=tie)
    return _as_dict(res, bars)


def structure_breaks(bars: Sequence[Sequence[Any]], window: int = 2,
                     break_mode: str = "close") -> dict[str, Any]:
    """BOS / CHOCH - break of structure and change of character.

    `break_mode="close"` means a level must be closed through, not wicked.
    That is deliberately the conservative choice: a wick through a level is
    not a structural break, and counting it would fire on noise.

    Every returned event carries `idx` - the bar at which the break happened,
    not the bar at which we could have known about it. That distinction is the
    entire reason this wrapper exists; do not drop the field.
    """
    import numpy as np
    _, detect_structure = _require()
    high = np.asarray([b[B_HIGH] for b in bars], dtype=float)
    low = np.asarray([b[B_LOW] for b in bars], dtype=float)
    close = np.asarray([b[B_CLOSE] for b in bars], dtype=float)
    res = detect_structure(high, low, close, window_size=window,
                           break_mode=break_mode, tie="first")
    return _as_dict(res, bars)


def _as_dict(res: Any, bars: Sequence[Sequence[Any]]) -> dict[str, Any]:
    """Normalise a pyvsmc result into plain dicts keyed by bar time.

    pyvsmc returns typed results with numpy arrays. This converts them once,
    here, so no caller ever has to know that. Timestamps come from OUR bars -
    pyvsmc has no idea what time it is.
    """
    import numpy as np
    out: dict[str, Any] = {}
    for field in dir(res):
        if field.startswith("_"):
            continue
        val = getattr(res, field)
        if isinstance(val, np.ndarray) and val.dtype == bool:
            out[field] = np.flatnonzero(val).tolist()
        elif isinstance(val, np.ndarray) and val.ndim == 1 and len(val) == len(bars):
            out[field] = [None if (isinstance(v, float) and np.isnan(v)) or v is None
                          else (float(v) if val.dtype.kind == "f" else v)
                          for v in val.tolist()]
        elif isinstance(val, np.ndarray):
            out[field] = val.tolist()
        elif isinstance(val, (int, float, str, bool)) or val is None:
            out[field] = val
    return out
