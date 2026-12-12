"""Stage -- verify: end-prep verify ladder as code (S7 §8 stage 6, BUILD_LOG 49).

Hard gate after render (before handoff/stamp/upload): any failed check raises
PipelineError with every problem named — a session that fails verify never
reaches stamp or DB promotion through upload_session (tracer exit != 0).

Checks (5):
 1. trade_num contiguity: sorted nums == 1..N (unique by construction)
 2. dangling block refs: every trade_ids entry in predictions/observations
    exists in trades
 3. rendered block labels: every clock-timed block segment in predictions_md has a
    non-empty **Window:** and a non-empty **Time:** or **Lock:**; **Source:**
    when present must be non-empty. Token-headed blocks (N/A/POST-SESSION, no
    clock token) are exempt from Window — wrap omits it there by design.
 4. arithmetic: recomputed day net + trade count appears in the assembled
    day_doc Arithmetic line (script-computed, never retyped)
 5. DB census vs ctx (TEST db): trades count/pnl, session_blocks count,
    unclassified_blocks count, metrics row present — all equal in-memory truth

Pure except the read-only TEST-db census (mode=ro, ctx.out_dir/test_perf.db,
same derivation as commit). Returns trades unchanged.
"""
import re
import sqlite3
import sys
from pathlib import Path

_TR = Path(__file__).resolve().parents[1]          # the trades_report directory
if str(_TR) not in sys.path:
    sys.path.insert(0, str(_TR))

try:
    from . import PipelineError                       # noqa: E402
except ImportError:  # loaded standalone by tests via importlib
    class PipelineError(Exception):
        pass

NAME = "verify"


def _label_value(segment, label):
    """Value after label anywhere on a line (wrap renders `**Time:** … | **Window:** …`)."""
    for line in segment.splitlines():
        idx = line.find(label)
        if idx >= 0:
            return line[idx + len(label):].strip().split(" |")[0].strip()
    return ""


def _label_ok(segment, label):
    return bool(_label_value(segment, label))


def check_labels(markdown):
    """Problems list for check 3 (empty when every block segment is labelled)."""
    problems = []
    segments = []
    current = []
    for line in str(markdown or "").splitlines():
        if line.startswith("### "):
            if current:
                segments.append("\n".join(current))
            current = [line]
        elif current:
            current.append(line)
    if current:
        segments.append("\n".join(current))
    for idx, seg in enumerate(segments, start=1):
        heading = seg.splitlines()[0] if seg.splitlines() else ""
        if re.search(r"\d{2}:\d{2}", heading) and not _label_ok(seg, "**Window:**"):
            problems.append("block %d missing/empty Window" % idx)
        if not (_label_ok(seg, "**Time:**") or _label_ok(seg, "**Lock:**")):
            problems.append("block %d missing/empty Time/Lock" % idx)
        if "**Source:**" in seg and not _label_ok(seg, "**Source:**"):
            problems.append("block %d empty Source" % idx)
    return problems


def run(trades, ctx):
    notes = getattr(ctx, "notes", None)
    if not isinstance(notes, list):
        notes = []
        setattr(ctx, "notes", notes)
    rendered = getattr(ctx, "rendered", None) or {}
    problems = []

    nums = [t.get("trade_num") for t in trades]
    if sorted(nums) != list(range(1, len(trades) + 1)):
        problems.append("trade_num not contiguous 1..%d: %r" % (len(trades), nums))
    valid = set(nums)

    preds = getattr(ctx, "predictions", None) or []
    obs = getattr(ctx, "observations", None) or []
    for item in list(preds) + list(obs):
        for tid in (item.get("trade_ids") or []):
            if tid not in valid:
                problems.append("dangling trade ref %r" % (tid,))

    if preds or obs:
        problems += check_labels(rendered.get("predictions_md", ""))

    total = round(sum(float(t.get("pnl_usd") or 0.0) for t in trades), 2)
    needle = "Day net %+.2f (%d trades)" % (total, len(trades))
    if needle not in (rendered.get("day_doc") or ""):
        problems.append("day arithmetic mismatch: %r not in day doc" % needle)

    test_db = Path(getattr(ctx, "out_dir", "")) / "test_perf.db"
    session_name = trades[0].get("session_id") if trades else "%s_NQ" % getattr(ctx, "date", "?")
    if not test_db.exists():
        problems.append("test db missing: %s" % test_db)
    else:
        conn = sqlite3.connect("file:%s?mode=ro" % test_db, uri=True)
        try:
            row = conn.execute(
                "SELECT count(*), round(sum(pnl_usd),2) FROM trades WHERE session_id=?",
                (session_name,)).fetchone()
            if int(row[0]) != len(trades) or float(row[1] or 0.0) != total:
                problems.append("db trades census mismatch: db=%s ctx=%d/%.2f"
                                % (row, len(trades), total))
            blocks = conn.execute(
                "SELECT count(*) FROM session_blocks WHERE session_id=?",
                (session_name,)).fetchone()[0]
            if int(blocks) != len(preds) + len(obs):
                problems.append("db session_blocks=%d ctx=%d" % (blocks, len(preds) + len(obs)))
            uncl = conn.execute(
                "SELECT count(*) FROM unclassified_blocks WHERE session_id=?",
                (session_name,)).fetchone()[0]
            want_uncl = len(getattr(ctx, "unclassified", None) or [])
            if int(uncl) != want_uncl:
                problems.append("db unclassified_blocks=%d ctx=%d" % (uncl, want_uncl))
            mets = conn.execute(
                "SELECT count(*) FROM metrics m JOIN sessions s ON s.id=m.session_id "
                "WHERE s.session_name=?", (session_name,)).fetchone()[0]
            if int(mets) != 1:
                problems.append("db metrics rows=%d want 1" % mets)
        except sqlite3.Error as exc:
            problems.append("db census error: %s" % exc)
        finally:
            conn.close()

    if problems:
        notes.append("VERIFY FAIL checks=5 problems=%d" % len(problems))
        raise PipelineError("VERIFY FAIL: " + "; ".join(problems))
    notes.append("VERIFY PASS checks=5 trades=%d pnl=%.2f blocks=%d"
                 % (len(trades), total, len(preds) + len(obs)))
    return trades
