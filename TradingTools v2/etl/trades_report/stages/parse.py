"""Stage 1 -- parse: one Grid CSV per sorted path, concatenated in FILE ORDER.

Row dicts are the pure `csv_to_index_md.parse_csv()` trade dicts: no provenance
key is added, no field is rewritten (the golden parse SHA depends on that).
Per-file counts live in `ctx.notes` only.
"""
import sys
from pathlib import Path

_TR = Path(__file__).resolve().parents[1]          # the trades_report directory
if str(_TR) not in sys.path:
    sys.path.insert(0, str(_TR))

import csv_to_index_md as csv_leaf                # noqa: E402  (read-only leaf)

from . import PipelineError                       # noqa: E402

NAME = "parse"


def _sum_pnl(trades):
    return sum(float(t.get("pnl_usd") or 0.0) for t in trades)


def run(ctx):
    """Return the concatenation of parse_csv() for every path in ctx.csv_paths."""
    paths = sorted(ctx.csv_paths)
    if not paths:
        raise PipelineError("no CSV paths for date %s" % ctx.date)

    trades = []
    for path in paths:
        file_trades = csv_leaf.parse_csv(str(path))
        ctx.notes.append("FILE %s count=%d pnl=%.2f"
                         % (Path(path).name, len(file_trades), _sum_pnl(file_trades)))
        trades.extend(file_trades)
    return trades
