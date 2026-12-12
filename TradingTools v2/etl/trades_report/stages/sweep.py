"""Stage 4 -- sweep: final auto-grid sweep (S7 §8 stage 1, BUILD_LOG 49).

Re-parses the incoming Grid CSVs (same ctx.csv_paths as parse) and compares
fingerprints against the current normalized trades. NEW incoming rows (in CSV,
not in pipeline) and MISSING rows (in pipeline, not in CSV) become HELD entries
for the report — the sweep never merges; merging is a full pipeline rerun
(idempotent replace). Other-date rows are excluded exactly like normalize.
Pure delta logic lives in delta_report() for unit testing.
"""
import sys
from pathlib import Path

_TR = Path(__file__).resolve().parents[1]          # the trades_report directory
if str(_TR) not in sys.path:
    sys.path.insert(0, str(_TR))

import csv_to_index_md as csv_leaf                # noqa: E402  (read-only leaf)

NAME = "sweep"


def delta_report(current_fps, incoming_fps):
    """(new, missing) fingerprint lists: incoming-not-current, current-not-incoming."""
    current = set(current_fps)
    incoming = set(incoming_fps)
    return sorted(incoming - current, key=repr), sorted(current - incoming, key=repr)


def run(trades, ctx):
    notes = getattr(ctx, "notes", None)
    if not isinstance(notes, list):
        notes = []
        setattr(ctx, "notes", notes)
    held = getattr(ctx, "held", None)
    if not isinstance(held, list):
        held = []
        setattr(ctx, "held", held)

    date = getattr(ctx, "date", "")
    incoming_fps = []
    other_date = 0
    for path in sorted(getattr(ctx, "csv_paths", None) or []):
        for trade in csv_leaf.parse_csv(str(path)):
            if str(trade.get("entry_time") or "")[:10] != date:
                other_date += 1
                continue
            row = dict(trade)
            row["session_id"] = "%s_NQ" % date   # same override as normalize
            incoming_fps.append(csv_leaf.make_fingerprint(row))

    current_fps = [csv_leaf.make_fingerprint(t) for t in trades]
    new, missing = delta_report(current_fps, incoming_fps)
    for fp in new:
        held.append({"fingerprint": "sweep/%s" % (fp,),
                     "reason": "sweep: new grid rows not in pipeline — rerun full pipeline"})
    for fp in missing:
        held.append({"fingerprint": "sweep/%s" % (fp,),
                     "reason": "sweep: pipeline trade has no incoming CSV row"})
    notes.append("SWEEP incoming=%d current=%d new=%d missing=%d other_date=%d"
                 % (len(incoming_fps), len(current_fps), len(new), len(missing), other_date))
    return trades
