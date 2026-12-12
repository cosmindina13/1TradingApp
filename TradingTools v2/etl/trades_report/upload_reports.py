#!/usr/bin/env python
"""S7 thinnest vertical tracer -- orchestrator + CLI (the ONLY entrypoint).

Stages run in the FIXED order parse -> normalize -> enrich -> segment_predictions ->
wrap_predictions -> commit -> assemble -> render, stopping after the stage named by --through
(`all` == render).
After every executed stage the trades list is written to <out>/snapshots/<stage>.json
as canonical bytes and one line is printed:

    STAGE <name> count=<n> pnl=<sum:.2f> sha=<sha256 of those utf-8 bytes>

Provenance (source filenames, session-id censuses, dedupe removals, HELD trades,
enrich tracebacks) lives ONLY in ctx.notes / ctx.held -- never inside row dicts,
because the golden stage SHAs are hashes of the row dicts themselves.

Read-only guarantees: perf.db is opened only as a `?mode=ro` sqlite backup source
and all writes land in <out>/test_perf.db; duckdb is opened with read_only=True.
The render and wrap_predictions stages are pure in-memory: their markdown lands in
ctx.rendered and is written to <v2>/miniend/trading_sessions/<date>/trades_render.md
and predictions_render.md by main(), never by the stage (snapshots + test_perf.db
stay in <out>).
"""
import argparse
import hashlib
import json
import sys
import traceback
from dataclasses import dataclass, field
from pathlib import Path

_HERE = Path(__file__).resolve().parent           # .../TradingTools v2/etl/trades_report
_V2_ROOT = _HERE.parents[1]                       # .../TradingTools v2
for _p in (str(_HERE), str(_V2_ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from _paths import PERF_DB as _PERF_DB, REPLAY_DB as _REPLAY_DB   # noqa: E402
import serialize                                  # noqa: E402
from stages import STAGE_ORDER, REGISTRY, PipelineError           # noqa: E402

INCOMING_ROOT = _V2_ROOT / "miniend" / "raw" / "incoming"
RECON_ROOT = _V2_ROOT / "miniend" / "processed" / "reconciliation"
TRADING_SESSIONS_ROOT = _V2_ROOT / "miniend" / "trading_sessions"

ALL_STAGE = "handoff"
GOLDEN_STAGES = ("parse", "load_predictions", "normalize", "enrich", "segment_predictions",
                 "wrap_predictions", "render")
SINKS = (("trades_md", "trades_render.md"), ("predictions_md", "predictions_render.md"))


@dataclass
class Context:
    """Everything the stages need, plus the provenance they report (notes/held)."""

    date: str
    csv_paths: list
    replay_db: str
    perf_source: str
    out_dir: Path
    reuse_test_db: bool = False
    held: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    rendered: dict = field(default_factory=dict)
    predictions: list = field(default_factory=list)
    fragment_paths: list = field(default_factory=list)
    observations: list = field(default_factory=list)


def total_pnl(trades):
    return sum(float(t.get("pnl_usd") or 0.0) for t in trades)


def emit_stage(name, trades, ctx):
    """Write <out>/snapshots/<name>.json, verify the bytes, print the STAGE line."""
    data = serialize.canonical(trades)
    sha = hashlib.sha256(data).hexdigest()

    path = Path(ctx.out_dir) / "snapshots" / ("%s.json" % name)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)

    # Snapshot invariant: what is on disk must be exactly the hashed bytes.
    with open(path, "rb") as f:
        written = f.read()
    if written != data:
        raise PipelineError("snapshot write mismatch: %s" % path)

    print("STAGE %s count=%d pnl=%.2f sha=%s"
          % (name, len(trades), total_pnl(trades), sha))
    return sha


def run_pipeline(ctx, through):
    """Execute STAGE_ORDER up to `through`; return (trades, {stage: sha})."""
    resolved = ALL_STAGE if through == "all" else through
    if resolved not in STAGE_ORDER:
        raise PipelineError("unknown stage: %s" % through)
    level = STAGE_ORDER.index(resolved)

    trades = []
    stage_shas = {}
    for i, name in enumerate(STAGE_ORDER[:level + 1]):
        stage = REGISTRY[name]
        trades = stage.run(ctx) if i == 0 else stage.run(trades, ctx)
        stage_shas[name] = emit_stage(name, trades, ctx)
    return trades, stage_shas


def check_golden(trades, stage_shas, ctx, through):
    """Compare against golden_<date>.json once the pipeline reached commit or deeper."""
    resolved = ALL_STAGE if through == "all" else through
    if STAGE_ORDER.index(resolved) < STAGE_ORDER.index("commit"):
        return 0

    path = _HERE / ("golden_%s.json" % ctx.date)
    if not path.exists():
        return 0

    with open(path, "r", encoding="utf-8") as f:
        golden = json.load(f)

    problems = []
    if len(trades) != int(golden["count"]):
        problems.append("GOLDEN FAIL count expected=%s actual=%d"
                        % (golden["count"], len(trades)))
    actual_pnl = round(total_pnl(trades), 2)
    expected_pnl = round(float(golden["pnl"]), 2)
    if actual_pnl != expected_pnl:
        problems.append("GOLDEN FAIL pnl expected=%.2f actual=%.2f"
                        % (expected_pnl, actual_pnl))
    for name in GOLDEN_STAGES:
        # Only stages present in BOTH the baseline and this pass are compared:
        # --through commit has no render sha; --through render has all four.
        if name not in stage_shas or name not in golden["stage_sha"]:
            continue
        expected = golden["stage_sha"][name]
        actual = stage_shas.get(name)
        if expected != actual:
            problems.append("GOLDEN FAIL stage_sha %s expected=%s actual=%s"
                            % (name, expected, actual))

    if problems:
        print("GOLDEN FAIL")
        for problem in problems:
            print(problem)
        return 2

    print("GOLDEN PASS")
    return 0


def parse_args(argv=None):
    ap = argparse.ArgumentParser(
        description="S7 thinnest vertical tracer "
                    "(parse -> load_predictions -> normalize -> enrich -> segment_predictions -> "
                    "wrap_predictions -> commit -> assemble -> render)")
    ap.add_argument("--date", default="2026-11-26", help="session date (default 2026-11-26)")
    ap.add_argument("--through", default="render",
                    choices=["parse", "load_predictions", "normalize", "enrich", "segment_predictions",
                             "wrap_predictions", "commit", "assemble", "render", "all"],
                    help="stop after this stage "
                         "(default render; parse -> load_predictions -> normalize -> enrich -> "
                         "segment_predictions -> wrap_predictions -> commit -> render, "
                         "all == render)")
    ap.add_argument("--out", default=None,
                    help="output root (default <reconciliation>/<date>_tracer)")
    ap.add_argument("--reuse-test-db", action="store_true",
                    help="reuse an existing <out>/test_perf.db instead of a fresh copy")
    ap.add_argument("--predictions", default=None, metavar="PATH",
                    help="JSON predictions list (or {\"predictions\": [...]}) fed to the "
                         "wrap_predictions stage")
    ap.add_argument("--fragments", nargs="*", default=None, metavar="PATH",
                    help="prediction fragment MD files or directories (dirs expand to "
                         "sorted *.md, non-recursive); loaded by load_predictions and "
                         "takes precedence over --predictions")
    return ap.parse_args(argv)


def load_predictions(path):
    """--predictions PATH -> list of prediction dicts (JSON list or {"predictions": [...]})."""
    if not path:
        return []
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise PipelineError("cannot read --predictions %s: %s" % (path, exc))
    try:
        data = json.loads(text)
    except ValueError as exc:
        raise PipelineError("invalid JSON in --predictions %s: %s" % (path, exc))
    if isinstance(data, dict):
        data = data.get("predictions")
    if not isinstance(data, list):
        raise PipelineError(
            '--predictions %s must be a JSON list or {"predictions": [...]}' % path)
    for index, item in enumerate(data):
        if not isinstance(item, dict):
            raise PipelineError("--predictions %s item %d is not an object"
                                % (path, index))
    return data


def build_context(args):
    """Resolve CLI flags into a Context; empty CSV selection is a pipeline failure."""
    csv_paths = sorted((INCOMING_ROOT / args.date).glob("*.csv"))
    if not csv_paths:
        raise PipelineError("no *.csv in %s" % (INCOMING_ROOT / args.date))

    out_dir = Path(args.out) if args.out else (RECON_ROOT / ("%s_tracer" % args.date))
    out_dir.mkdir(parents=True, exist_ok=True)

    fragment_paths = []
    for raw in (args.fragments or []):
        path = Path(raw)
        if path.is_dir():
            fragment_paths.extend(str(p) for p in sorted(path.glob("*.md")))
        else:
            fragment_paths.append(str(path))

    return Context(
        date=args.date,
        csv_paths=[str(p) for p in csv_paths],
        replay_db=str(_REPLAY_DB),
        perf_source=str(_PERF_DB),
        out_dir=out_dir,
        reuse_test_db=bool(args.reuse_test_db),
        predictions=[] if fragment_paths else load_predictions(args.predictions),
        fragment_paths=fragment_paths,
    )


def report_provenance(ctx):
    """Print the notes/held summary (the only place provenance is reported)."""
    print("NOTES %d" % len(ctx.notes))
    for note in ctx.notes:
        print("  NOTE %s" % note)
    print("HELD count=%d" % len(ctx.held))
    for held in ctx.held:
        print("  HELD fp=%s reason=%s" % (held["fingerprint"], held["reason"]))


def write_sink(ctx, filename, markdown):
    """Write one rendered markdown to its live-session home; print `RENDERED <path> bytes=<n>`.

    Simulated live-session output lands in miniend/trading_sessions/<date>/ (owner
    2026-12-11), never in the tracer scratch dir: snapshots + test_perf.db stay in <out>.
    The directory and its `.role` marker are created only when absent.
    """
    date_dir = TRADING_SESSIONS_ROOT / ctx.date
    date_dir.mkdir(parents=True, exist_ok=True)
    role_path = date_dir / ".role"
    if not role_path.exists():
        role_path.write_text(
            "owner 2026-12-11: miniend/trading_sessions/%s simulated live-session output\n"
            % ctx.date, encoding="utf-8")
    path = date_dir / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    utf8_bytes = markdown.encode("utf-8")
    path.write_bytes(utf8_bytes)
    print("RENDERED %s bytes=%d" % (path, len(utf8_bytes)))


def main(argv=None):
    args = parse_args(argv)
    ctx = build_context(args)

    print("TRACER date=%s through=%s out=%s" % (ctx.date, args.through, ctx.out_dir))

    trades, stage_shas = run_pipeline(ctx, args.through)

    resolved = ALL_STAGE if args.through == "all" else args.through
    rendered = getattr(ctx, "rendered", None) or {}
    if STAGE_ORDER.index(resolved) >= STAGE_ORDER.index("render"):
        for key, filename in SINKS:
            markdown = rendered.get(key)
            if markdown:
                write_sink(ctx, filename, markdown)
    if STAGE_ORDER.index(resolved) >= STAGE_ORDER.index("assemble"):
        for filename, markdown in (rendered.get("section_docs") or {}).items():
            if markdown:
                write_sink(ctx, "sections/" + filename, markdown)
        if rendered.get("day_doc") and rendered.get("day_doc_name"):
            write_sink(ctx, "archive/" + rendered["day_doc_name"], rendered["day_doc"])
        if rendered.get("handoff_doc"):
            journal = _ultimate_root() / "processed" / "journal" / ctx.date
            journal.mkdir(parents=True, exist_ok=True)
            (journal / rendered.get("handoff_name", "handoff.md")).write_text(
                rendered["handoff_doc"], encoding="utf-8")

    report_provenance(ctx)
    return check_golden(trades, stage_shas, ctx, args.through)


def run(argv=None):
    try:
        return main(argv)
    except PipelineError as exc:
        print("PIPELINE FAILURE: %s" % exc, file=sys.stderr)
        return 1
    except Exception:
        sys.stderr.write(traceback.format_exc())
        return 1


if __name__ == "__main__":
    sys.exit(run())
