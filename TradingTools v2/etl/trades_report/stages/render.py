"""Stage 5 -- render: reduced `## Trades` markdown built from the enriched trades.

PURE LEAF -- the export step of the tracer:
  * run(trades, ctx) returns the SAME list object and never mutates a trade dict, so
    the render snapshot SHA equals the enrich/commit SHA (rows are unchanged).
  * Output channel: ctx.rendered["trades_md"]; `rendered` is created on the ctx when
    absent (a bare SimpleNamespace(notes=[]) ctx is enough).
  * Provenance stays in ctx only: exactly ONE ctx.notes line, `RENDER rows=<n>`.
  * No paths, no DB, no sinks, no file writes, no prints -- the orchestrator owns the
    file write (the trading_sessions trades fragment).

Columns (frozen, 11 cells):
  | # | Entry | Exit | Dir | Ticks | P&L | Pot2m ticks | Pot2m $ | MaxAdv2m | ExitQual | Ref |
Values: trade_num, entry_time, exit_time, direction, ticks, pnl_usd,
potential_ticks_2min, potential_pnl_2min, max_adverse_2min, exit_timing_quality,
session_id. Entry/Exit drop the date part (text after the first `T`); Ticks and
Pot2m ticks print as ints when integral, else `%g`; P&L is signed 2dp; Pot2m $ and
MaxAdv2m are unsigned 2dp; None / missing / "" numerics are empty cells (never a
KeyError); `|` inside a string cell is escaped.
"""
import sys
from pathlib import Path

_TR = Path(__file__).resolve().parents[1]          # the trades_report directory
if str(_TR) not in sys.path:
    sys.path.insert(0, str(_TR))

# No leaf import: render is pure in-memory (nothing is read from trades_report).

NAME = "render"

HEADER = (
    "| # | Entry | Exit | Dir | Ticks | P&L | Pot2m ticks | Pot2m $ "
    "| MaxAdv2m | ExitQual | Ref |"
)
SEPARATOR = "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"


def _cell_str(value):
    """String cell: None -> '', and `|` escaped so the table cannot break."""
    if value is None:
        return ""
    return str(value).replace("|", "\\|")


def _after_t(value):
    """ISO time -> the part after the first `T`; anything else passes through whole."""
    if value is None:
        return ""
    text = str(value)
    idx = text.find("T")
    return text[idx + 1:] if idx >= 0 else text


def _as_float(value):
    """Numeric value, or None: None / missing / '' / non-numeric -> None (empty cell)."""
    if value is None:
        return None
    if isinstance(value, str):
        if not value.strip():
            return None
        try:
            return float(value)
        except ValueError:
            return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _ticks_cell(value):
    """`43` when integral, `-12.5` when fractional (`%g`), empty when absent."""
    number = _as_float(value)
    if number is None:
        return ""
    if number.is_integer():
        return str(int(number))
    return "%g" % number


def _signed_cell(value):
    """Signed 2dp cell (`+209.84`); empty when absent."""
    number = _as_float(value)
    return "" if number is None else "%+.2f" % number


def _plain_cell(value):
    """2dp cell (`565.00`, a negative keeps its minus); empty when absent."""
    number = _as_float(value)
    return "" if number is None else "%.2f" % number


def _row(trade):
    """One data row; every key is read with .get() so a short dict cannot KeyError."""
    session_id = trade.get("session_id")
    trade_num = trade.get("trade_num")
    if session_id is None or trade_num is None:
        ref = ""                    # no join key -> empty Ref cell (never "#None")
    else:
        ref = _cell_str("%s#%s" % (session_id, trade_num))
    cells = [
        _cell_str(trade_num),
        _cell_str(_after_t(trade.get("entry_time"))),
        _cell_str(_after_t(trade.get("exit_time"))),
        _cell_str(trade.get("direction")),
        _ticks_cell(trade.get("ticks")),
        _signed_cell(trade.get("pnl_usd")),
        _ticks_cell(trade.get("potential_ticks_2min")),
        _plain_cell(trade.get("potential_pnl_2min")),
        _plain_cell(trade.get("max_adverse_2min")),
        _cell_str(trade.get("exit_timing_quality")),
        ref,
    ]
    return "| " + " | ".join(cells) + " |"


def trade_row(trade):
    """Public alias of _row for other leaves (wrap_predictions); the bytes are unchanged."""
    return _row(trade)


def render_markdown(trades):
    """The reduced `## Trades` section for `trades`, in given order, one trailing NL."""
    lines = ["## 📊 Trades", "", HEADER, SEPARATOR]
    lines.extend(_row(t) for t in trades)
    total = sum((_as_float(t.get("pnl_usd")) or 0.0) for t in trades)
    lines.extend(["", "Total (%d trades): %+.2f" % (len(trades), total)])
    return "\n".join(lines) + "\n"


def run(trades, ctx):
    """Render into ctx.rendered["trades_md"] and note the row count. Returns `trades`."""
    rendered = getattr(ctx, "rendered", None)
    if not isinstance(rendered, dict):
        rendered = {}
        setattr(ctx, "rendered", rendered)
    rendered["trades_md"] = render_markdown(trades)
    ctx.notes.append("RENDER rows=%d" % len(trades))
    return trades
