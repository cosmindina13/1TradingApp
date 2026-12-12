"""Stage 3 -- enrich: duckdb READ-ONLY exit-quality metrics. Never aborts the tracer.

The four enrichment fields are snapshotted first; on ANY exception the snapshot is
restored key-for-key (keys assigned back, never deleted) and the verbatim traceback
is appended to ctx.notes. The stage always returns the trades list.
"""
import copy
import sys
import traceback
from pathlib import Path

_TR = Path(__file__).resolve().parents[1]          # the trades_report directory
if str(_TR) not in sys.path:
    sys.path.insert(0, str(_TR))

import csv_to_index_md as csv_leaf                # noqa: E402  (read-only leaf)

NAME = "enrich"

ENRICH_FIELDS = (
    "potential_ticks_2min",
    "potential_pnl_2min",
    "max_adverse_2min",
    "exit_timing_quality",
)


def run(trades, ctx):
    """Enrich in place via csv_leaf.enrich_exit_quality(); restore on any failure."""
    snapshot = [{k: copy.deepcopy(t.get(k)) for k in ENRICH_FIELDS} for t in trades]

    conn = None
    try:
        import duckdb                                # missing module == caught failure
        conn = duckdb.connect(str(ctx.replay_db), read_only=True)
        csv_leaf.enrich_exit_quality(trades, conn)
    except Exception:
        ctx.notes.append("ENRICH failed: enrichment fields left untouched (tracer continues)")
        ctx.notes.append(traceback.format_exc())
        for t, snap in zip(trades, snapshot):
            for k in ENRICH_FIELDS:
                t[k] = snap[k]
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass

    return trades
