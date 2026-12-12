"""Stage 4 -- commit: fresh TEST copy of perf.db, commit via leaf, census on the TEST db.

Rules:
  * ctx.perf_source is opened EXACTLY once, strictly read-only
    (`file:<path>?mode=ro`, uri=True) and only as the sqlite3 backup source.
  * All writes go to <out>/test_perf.db.
  * Census is read from the TEST db only.
"""
import sqlite3
import sys
from pathlib import Path

_TR = Path(__file__).resolve().parents[1]          # the trades_report directory
if str(_TR) not in sys.path:
    sys.path.insert(0, str(_TR))

import commit_trades as commit_leaf               # noqa: E402  (read-only leaf)
from .wrap_predictions import _window_text         # section-first Window (single source)

from . import PipelineError                       # noqa: E402

NAME = "commit"


def _ro_source(path):
    """The ONLY connection to perf_source: read-only, URI mode=ro."""
    return sqlite3.connect("file:%s?mode=ro" % path, uri=True)


def _copy_source(ctx, test_db):
    """Fresh test copy of ctx.perf_source via the sqlite3 online backup API."""
    src = None
    dst = None
    try:
        src = _ro_source(ctx.perf_source)
        dst = sqlite3.connect(str(test_db))
        src.backup(dst)
    finally:
        if dst is not None:
            dst.close()
        if src is not None:
            src.close()
    print("TEST_DB copied %s -> %s" % (ctx.perf_source, test_db))


def _hhmm(value):
    text = str(value or "")
    if "T" in text:
        text = text.split("T", 1)[1]
    elif " " in text:
        text = text.rsplit(" ", 1)[1]
    return text[:5]


def _collect_blocks(ctx):
    """Unified session_blocks rows from ctx.predictions+observations (wrap ordering)."""
    predictions = getattr(ctx, "predictions", None) or []
    observations = getattr(ctx, "observations", None) or []
    entries = []  # (timekey, kind_order, seq, kind, item, claim_seq)
    ordered_preds = sorted(
        enumerate(predictions),
        key=lambda p: (_hhmm(p[1].get("lock_time") if isinstance(p[1], dict) else None), p[0]),
    )
    for claim_seq, (_, item) in enumerate(ordered_preds, start=1):
        if isinstance(item, dict):
            entries.append((_hhmm(item.get("lock_time")), 0, claim_seq, "prediction", item, claim_seq))
    ordered_obs = sorted(
        enumerate(observations),
        key=lambda p: (_hhmm(p[1].get("start_time") if isinstance(p[1], dict) else None), p[0]),
    )
    for index, (_, item) in enumerate(ordered_obs):
        if isinstance(item, dict):
            entries.append((_hhmm(item.get("start_time")), 1, index, "observation", item, None))
    entries.sort(key=lambda e: (e[0], e[1], e[2]))

    blocks = []
    for block_seq, (_, _, _, kind, item, claim_seq) in enumerate(entries, start=1):
        lock = item.get("lock_time") if kind == "prediction" else item.get("start_time")
        window_text = _window_text(item, lock)
        expected = item.get("expected_count")
        blocks.append({
            "block_seq": block_seq,
            "claim_seq": claim_seq,
            "kind": kind,
            "status": item.get("status"),
            "status_note": item.get("status_note"),
            "lock_start": lock,
            "lock_end": item.get("end_time") if kind == "observation" else None,
            "window_section": (window_text.split(" (", 1)[0] or None) if window_text else None,
            "window_label": item.get("window"),
            "prediction": item.get("prediction"),
            "user_read": item.get("user_read"),
            "locked_read": item.get("locked_read"),
            "interpretation": item.get("interpretation"),
            "rationale": item.get("rationale"),
            "key_levels": item.get("key_levels"),
            "scenario": item.get("scenario"),
            "risk_plan": item.get("risk_plan"),
            "rules_checked": item.get("rules_checked"),
            "outcome": item.get("outcome"),
            "expected_count": expected if type(expected) is int else None,
            "trade_ids": item.get("trade_ids"),
            "payload": dict(item),
        })
    return blocks


def run(trades, ctx):
    """Commit the trades into the test DB and print the census. Returns `trades`."""
    test_db = Path(ctx.out_dir) / "test_perf.db"
    test_db.parent.mkdir(parents=True, exist_ok=True)

    if ctx.reuse_test_db and test_db.exists():
        print("TEST_DB reused %s" % test_db)
    else:
        # "fresh" == a brand-new copy: drop any previous file first.
        if test_db.exists():
            test_db.unlink()
        _copy_source(ctx, test_db)

    session_name = "%s_NQ" % ctx.date
    blocks = _collect_blocks(ctx)
    conn = sqlite3.connect(str(test_db))
    try:
        written = commit_leaf.commit_trades(trades, conn, replace=True)
        block_count = commit_leaf.commit_blocks(blocks, conn, session_name, replace=True)
        unclassified_count = commit_leaf.commit_unclassified(
            getattr(ctx, "unclassified", None) or [], conn, session_name, replace=True)
        metrics_counts = commit_leaf.commit_metrics(trades, conn, session_name, ctx.date)
    finally:
        conn.close()
    print("COMMIT commit_trades replace=True returned=%d" % written)
    print("BLOCKS session_blocks count=%d predictions=%d observations=%d"
          % (block_count, len(getattr(ctx, "predictions", None) or []),
             len(getattr(ctx, "observations", None) or [])))
    print("UNCLASSIFIED unclassified_blocks count=%d" % unclassified_count)
    print("METRICS metrics=%d daily_sessions=%d session=%s"
          % (metrics_counts[0], metrics_counts[1], session_name))

    conn = sqlite3.connect(str(test_db))
    try:
        t_row = conn.execute(
            "SELECT count(*), round(sum(pnl_usd),2) FROM trades WHERE session_id = ?",
            (session_name,)).fetchone()
        s_row = conn.execute(
            "SELECT total_trades, net_pnl FROM sessions WHERE session_name = ?",
            (session_name,)).fetchone()
        b_row = conn.execute(
            "SELECT count(*) FROM session_blocks WHERE session_id = ?",
            (session_name,)).fetchone()
        u_row = conn.execute(
            "SELECT count(*) FROM unclassified_blocks WHERE session_id = ?",
            (session_name,)).fetchone()
        commit_leaf.create_metrics_schema(conn)
        m_row = conn.execute(
            "SELECT count(*) FROM metrics m JOIN sessions s ON s.id = m.session_id "
            "WHERE s.session_name = ?", (session_name,)).fetchone()
        d_row = conn.execute(
            "SELECT count(*) FROM daily_sessions WHERE session_date = ? AND instrument = 'NQ'",
            (ctx.date,)).fetchone()
    finally:
        conn.close()

    count = int(t_row[0] or 0)
    pnl = float(t_row[1] or 0.0)
    print("CENSUS trades session_id=%s count=%d pnl=%.2f" % (session_name, count, pnl))
    if s_row is None:
        print("CENSUS sessions session_name=%s MISSING" % session_name)
    else:
        print("CENSUS sessions session_name=%s total_trades=%s net_pnl=%.2f"
              % (session_name, s_row[0], float(s_row[1] or 0.0)))
    print("CENSUS session_blocks session_id=%s count=%d" % (session_name, int(b_row[0] or 0)))
    print("CENSUS unclassified_blocks session_id=%s count=%d" % (session_name, int(u_row[0] or 0)))
    print("CENSUS metrics session=%s count=%d" % (session_name, int(m_row[0] or 0)))
    print("CENSUS daily_sessions date=%s count=%d" % (ctx.date, int(d_row[0] or 0)))

    return trades
