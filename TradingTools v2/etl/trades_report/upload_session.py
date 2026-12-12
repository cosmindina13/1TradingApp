#!/usr/bin/env python
"""upload_session — ONE command: full pipeline + DB upload + flattened archive.

Usage:
    python upload_session.py --date 2026-11-26 --fragments <dir-or-files...>
    python upload_session.py --date 2026-11-26 --fragments ... --target live --stamp

What it does, in order:
  1. Runs the whole tracer (upload_reports, --through all). Only a GOLDEN PASS
     (exit 0) may proceed — the canonical-shape filter (parse -> normalize ->
     enrich -> segment -> wrap -> commit -> assemble -> render) is the gate:
     no variant trade shapes ever reach an upload (owner rule, BUILD_LOG 26/39).
  2. Prints the TEST census (trades + session_blocks in the test copy).
     Default --target test stops here: pipeline + archive writes only.
  3. --target live REQUIRES --stamp (the §6 owner stamp, explicit flag).
     Without it the command refuses (exit 2) before doing anything.
     With it: creates Step 9 schema on LIVE perf.db, commits the canonical
     snapshot trades (snapshots/render.json) via commit_trades leaf and the
     session_blocks rows copied from the proven TEST copy via commit_blocks
     (both replace=True, idempotent), then verifies live counts == test counts.

Side effects of the tracer run (any target): snapshots + test_perf.db under
<out>, trades/predictions renders + sections/ + archive/<date>_NQ_day.md
(flattened one-file day doc) under miniend/trading_sessions/<date>/.
LIVE perf.db is written ONLY in step 3 with --stamp.
"""
import argparse
import hashlib
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

_HERE = Path(__file__).resolve().parent                    # .../etl/trades_report
_V2_ROOT = _HERE.parents[1]                                  # .../TradingTools v2
for _p in (str(_HERE), str(_V2_ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import upload_reports as tracer          # noqa: E402
import commit_trades as leaf             # noqa: E402


def _sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _fragment_files(paths):
    files = []
    for raw in (paths or []):
        p = Path(raw)
        if p.is_dir():
            files.extend(sorted(p.glob("*.md")))
        elif p.is_file():
            files.append(p)
    return [str(p.resolve()) for p in files]


def write_stamp(out_dir, session_id, fragment_paths):
    """Owner-approval stamp (BUILD_LOG 48): hashes of fragment inputs + render snapshot."""
    stamp = {
        "session_id": session_id,
        "fragments": [{"path": p, "sha256": _sha256_file(p)}
                      for p in _fragment_files(fragment_paths)],
        "render_sha256": _sha256_file(Path(out_dir) / "snapshots" / "render.json"),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    (Path(out_dir) / "stamp.json").write_text(
        json.dumps(stamp, indent=1, sort_keys=True), encoding="utf-8")
    return stamp


def verify_stamp(out_dir, fragment_paths):
    """Return None if live promotion inputs match the stamp, else an error string."""
    stamp_path = Path(out_dir) / "stamp.json"
    if not stamp_path.exists():
        return "no stamp.json in %s — run --stamp-create after review" % out_dir
    stamp = json.loads(stamp_path.read_text(encoding="utf-8"))
    current = {p: _sha256_file(p) for p in _fragment_files(fragment_paths)}
    stamped = {f["path"]: f["sha256"] for f in stamp.get("fragments", [])}
    if current != stamped:
        return "fragment inputs differ from stamp (changed since approval)"
    if _sha256_file(Path(out_dir) / "snapshots" / "render.json") != stamp.get("render_sha256"):
        return "render snapshot differs from stamp (inputs changed since approval)"
    return None


def _census(db_path, session_id):
    conn = sqlite3.connect("file:%s?mode=ro" % db_path, uri=True)
    try:
        trades = conn.execute(
            "SELECT count(*), round(sum(pnl_usd),2) FROM trades WHERE session_id=?",
            (session_id,)).fetchone()
        blocks = conn.execute(
            "SELECT count(*) FROM session_blocks WHERE session_id=?",
            (session_id,)).fetchone()[0]
        unclassified = conn.execute(
            "SELECT count(*) FROM unclassified_blocks WHERE session_id=?",
            (session_id,)).fetchone()[0]
        try:
            metrics = conn.execute(
                "SELECT count(*) FROM metrics m JOIN sessions s ON s.id = m.session_id "
                "WHERE s.session_name=?", (session_id,)).fetchone()[0]
            daily = conn.execute(
                "SELECT count(*) FROM daily_sessions WHERE session_date=? AND instrument='NQ'",
                (session_id[:10],)).fetchone()[0]
        except sqlite3.OperationalError:
            metrics, daily = 0, 0
        return (int(trades[0] or 0), float(trades[1] or 0.0), int(blocks),
                int(unclassified), int(metrics), int(daily))
    finally:
        conn.close()


def promote(test_db, live_db, snapshot_json, session_id):
    """Copy proven TEST results into live_db (schema + trades + blocks). Returns counts."""
    with open(snapshot_json, encoding="utf-8") as fh:
        trades = json.load(fh)

    src = sqlite3.connect("file:%s?mode=ro" % test_db, uri=True)
    src.row_factory = sqlite3.Row
    try:
        block_rows = [dict(r) for r in src.execute(
            "SELECT * FROM session_blocks WHERE session_id=? ORDER BY block_seq",
            (session_id,))]
        unclassified_rows = [dict(r) for r in src.execute(
            "SELECT * FROM unclassified_blocks WHERE session_id=? ORDER BY id",
            (session_id,))]
    finally:
        src.close()

    blocks = []
    for row in block_rows:
        row = dict(row)
        row["trade_ids"] = json.loads(row["trade_ids"] or "[]")
        row["payload"] = json.loads(row["payload"] or "{}")
        row.pop("id", None)
        row.pop("created_at", None)
        blocks.append(row)

    unclassified = []
    for row in unclassified_rows:
        row = dict(row)
        row["payload"] = json.loads(row["payload"] or "{}")
        row.pop("id", None)
        row.pop("created_at", None)
        unclassified.append(row)

    dst = sqlite3.connect(str(live_db))
    try:
        leaf.create_block_schema(dst)
        written = leaf.commit_trades(trades, dst, replace=True)
        block_count = leaf.commit_blocks(blocks, dst, session_id, replace=True)
        unclassified_count = leaf.commit_unclassified(unclassified, dst, session_id, replace=True)
        leaf.commit_metrics(trades, dst, session_id, session_id[:10], replace=True)
    finally:
        dst.close()
    return written, block_count, unclassified_count


def parse_args(argv=None):
    ap = argparse.ArgumentParser(
        description="One-command session upload: pipeline + DB + flattened archive")
    ap.add_argument("--date", default="2026-11-26", help="session date (default 2026-11-26)")
    ap.add_argument("--fragments", nargs="*", default=None, metavar="PATH",
                    help="prediction fragment MD files/dirs for the tracer")
    ap.add_argument("--out", default=None, help="tracer output root (default: reconciliation/<date>_tracer)")
    ap.add_argument("--target", choices=["test", "live"], default="test",
                    help="test = TEST copy only (default); live = promote to live perf.db (needs --stamp)")
    ap.add_argument("--stamp", action="store_true",
                    help="§6 owner stamp: required with --target live")
    ap.add_argument("--stamp-create", action="store_true",
                    help="after review: write <out>/stamp.json hashing fragments + render (then live runs verify it)")
    return ap.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    session_id = "%s_NQ" % args.date

    if args.target == "live" and not args.stamp:
        print("REFUSED: --target live requires --stamp (owner §6 gate). Nothing written.",
              file=sys.stderr)
        return 2

    targv = ["--date", args.date, "--through", "all"]
    if args.fragments:
        targv += ["--fragments"] + list(args.fragments)
    if args.out:
        targv += ["--out", args.out]
    code = tracer.run(targv)
    if code != 0:
        print("REFUSED: tracer did not GOLDEN PASS (exit %d) — no upload." % code,
              file=sys.stderr)
        return code

    out_dir = Path(args.out) if args.out else (tracer.RECON_ROOT / ("%s_tracer" % args.date))
    test_db = out_dir / "test_perf.db"
    if args.stamp_create:
        stamp = write_stamp(out_dir, session_id, args.fragments)
        print("STAMP-CREATED session=%s fragments=%d render_sha=%s file=%s"
              % (session_id, len(stamp["fragments"]), stamp["render_sha256"][:16],
                 out_dir / "stamp.json"))
        return 0
    if args.target == "live":
        err = verify_stamp(out_dir, args.fragments)
        if err:
            print("STAMP VERIFY FAIL: %s — refusing live promotion." % err, file=sys.stderr)
            return 2
        print("STAMP-VERIFIED session=%s" % session_id)
    t_count, t_pnl, t_blocks, t_uncl, t_met, t_daily = _census(test_db, session_id)
    print("UPLOAD-TEST session=%s trades=%d pnl=%.2f blocks=%d unclassified=%d metrics=%d daily=%d db=%s"
          % (session_id, t_count, t_pnl, t_blocks, t_uncl, t_met, t_daily, test_db))

    if args.target == "test":
        print("DONE (test target): archive day doc + renders written; live DB untouched. "
              "Promote with --target live --stamp.")
        return 0

    live_db = tracer._PERF_DB
    written, block_count, unclassified_count = promote(
        test_db, live_db, out_dir / "snapshots" / "render.json", session_id)
    l_count, l_pnl, l_blocks, l_uncl, l_met, l_daily = _census(live_db, session_id)
    print("UPLOAD-LIVE session=%s trades=%d (live %d) pnl=%.2f blocks=%d (live %d) "
          "unclassified=%d (live %d) metrics=%d (live %d) daily=%d (live %d) db=%s"
          % (session_id, written, l_count, l_pnl, block_count, l_blocks,
             unclassified_count, l_uncl, l_met, l_met, t_daily, l_daily, live_db))
    if (l_count, l_blocks, l_uncl, l_met, l_daily) != (t_count, t_blocks, t_uncl, t_met, t_daily):
        print("VERIFY FAIL: live counts differ from proven test counts.", file=sys.stderr)
        return 3
    print("DONE (live target): verified live counts match proven test counts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
