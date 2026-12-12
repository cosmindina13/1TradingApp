"""Stage 2 -- normalize: session_id override, HELD exclusion, dedupe, sort, renumber.

Order matters and is fixed:
  (a) counts by filename-derived session_id, BEFORE the override -> ctx.notes
  (b) override session_id to f"{entry_time[:10]}_NQ"
  (c) entry date != ctx.date -> ctx.held (excluded from the result)
  (d) dedupe by csv_leaf.make_fingerprint, keep first seen, removed -> ctx.notes
  (e) sort by entry_time
  (f) renumber trade_num 1..N (contiguity asserted)
"""
import sys
from collections import Counter
from pathlib import Path

_TR = Path(__file__).resolve().parents[1]          # the trades_report directory
if str(_TR) not in sys.path:
    sys.path.insert(0, str(_TR))

import csv_to_index_md as csv_leaf                # noqa: E402  (read-only leaf)

from . import PipelineError                       # noqa: E402

NAME = "normalize"


def run(trades, ctx):
    """Return the normalized trades list (same dicts, overridden + filtered)."""
    # (a) filename-derived session_id census, captured before the override.
    filename_counts = Counter(t["session_id"] for t in trades)
    for sid in sorted(filename_counts):
        ctx.notes.append("SESSION_FILENAME %s count=%d" % (sid, filename_counts[sid]))

    # (b) entry-derived session_id override, before any fingerprinting.
    for t in trades:
        t["session_id"] = "%s_NQ" % t["entry_time"][:10]

    # (c) HELD: trades that belong to another session date.
    kept = []
    for t in trades:
        entry_date = t["entry_time"][:10]
        if entry_date != ctx.date:
            ctx.held.append({
                "fingerprint": csv_leaf.make_fingerprint(t),
                "entry_time": t["entry_time"],
                "reason": "entry date %s != %s" % (entry_date, ctx.date),
            })
            continue
        kept.append(t)

    # (d) dedupe by fingerprint (after the override), keep first seen.
    seen = set()
    merged = []
    for t in kept:
        fp = csv_leaf.make_fingerprint(t)
        if fp in seen:
            ctx.notes.append("DEDUPE removed fp=%s" % (fp,))
            continue
        seen.add(fp)
        merged.append(t)

    fingerprints = [csv_leaf.make_fingerprint(t) for t in merged]
    if len(set(fingerprints)) != len(fingerprints):
        raise PipelineError("fingerprint uniqueness violated after dedupe")

    # (e) chronological order.
    merged.sort(key=lambda t: t["entry_time"])

    # (f) renumber 1..N, then assert contiguity.
    for i, t in enumerate(merged, start=1):
        t["trade_num"] = i
    if not all(t["trade_num"] == i for i, t in enumerate(merged, start=1)):
        raise PipelineError("trade_num contiguity violated")

    return merged
