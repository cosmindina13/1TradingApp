"""S7 tracer stages: parse -> load_predictions -> normalize -> enrich -> segment_predictions ->
wrap_predictions -> commit -> render (fixed order).

Every stage imports its leaves (`csv_to_index_md`, `commit_trades`) READ-ONLY
from the trades_report directory, so that directory is anchored on sys.path[0]
here before the stage modules are imported.
"""
import sys
from pathlib import Path


class PipelineError(Exception):
    """Fatal pipeline failure -> non-zero exit."""


_TR = Path(__file__).resolve().parents[1]          # the trades_report directory
if str(_TR) not in sys.path:
    sys.path.insert(0, str(_TR))

from . import (    # noqa: E402
    load_predictions, parse, normalize, sweep, enrich, segment_predictions, wrap_predictions, commit, assemble, render, verify, handoff,
)

STAGE_ORDER = ["parse", "load_predictions", "normalize", "sweep", "enrich", "segment_predictions",
               "wrap_predictions", "commit", "assemble", "render", "verify", "handoff"]

REGISTRY = {
    "load_predictions": load_predictions,
    "parse": parse,
    "normalize": normalize,
    "sweep": sweep,
    "enrich": enrich,
    "segment_predictions": segment_predictions,
    "wrap_predictions": wrap_predictions,
    "commit": commit,
    "assemble": assemble,
    "render": render,
    "verify": verify,
    "handoff": handoff,
}
