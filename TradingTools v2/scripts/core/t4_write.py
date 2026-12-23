#!/usr/bin/env python3
"""T4: write the instance-table CSV for one trading session (read-only).

Builds the 34-column lesson-sheet instance rows (40 trade rows + 17 block rows for
2026-11-26) from perf.db (sqlite, read-only), replaydata.duckdb (read-only), and the
authored side file (LESSON-TEXT-2026-11-26.csv; missing file -> '-' slots), then
writes exactly ONE file: the CSV. No DB is ever written.

Spec: .opencode/team/runs/20261219-p4b-lesson-tpl2/spec.md (v2 34-col lesson sheet).
Facet formulas are imported from measure_facets.py — never re-implemented here.
"""

from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import sys
from pathlib import Path

# Bootstrap the v2 root so `_paths` resolves (script lives at <root>/scripts/core/).
V2 = Path(__file__).resolve().parents[2]
if str(V2) not in sys.path:
    sys.path.insert(0, str(V2))
from _paths import PERF_DB, REPLAY_DB  # noqa: E402
from measure_facets import (  # noqa: E402
    a1_late,
    a1_window,
    load_bars,
    load_trades,
    measure_trade,
)

COLUMNS = [
    "lesson_id",
    "date",
    "time_utc",
    "window",
    "verdict",
    "block_seq",
    "prediction_ref",
    "observation_ref",
    "trade_ref",
    "event_desc",
    "lesson_text",
    "rule_ids",
    "cluster",
    "A1",
    "A2",
    "A3",
    "A4",
    "B1",
    "B2",
    "B3",
    "B4",
    "C1",
    "C2",
    "C3",
    "C4",
    "outcome",
    "mae_usd",
    "mfe_usd",
    "pnl_usd",
    "exit_type",
    "duration_sec",
    "recurrence_count",
    "escalation_state",
    "source",
]


def fmt(value) -> str:
    """None -> '?'; never blank."""
    return "?" if value is None else str(value)


def _window(clock: str) -> str:
    try:
        hh, mm = clock.split(":")[:2]
        m = int(hh) * 60 + int(mm)
    except (ValueError, TypeError):
        return "post-session"
    if m < 9 * 60: return "7-9am"
    if m < 10 * 60: return "9-10am"
    if m < 11 * 60: return "10-11am"
    if m < 12 * 60: return "11-12am"
    if m < 13 * 60: return "12-1pm"
    if m < 14 * 60 + 30: return "1-2:30pm"
    return "post-session"


def _num(value) -> str:
    """float -> '%.2f'; anything not numeric (incl. None) -> '-'."""
    try:
        return f"{float(value):.2f}"
    except (TypeError, ValueError):
        return "-"


def _load_side(path: Path) -> dict:
    """lesson_id -> side-file row (CSV cols: lesson_id,event_desc,lesson_text,rule_ids,cluster,source)."""
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as fh:
        return {r["lesson_id"]: r for r in csv.DictReader(fh)}


def _load_blocks(perf_db: Path, session: str) -> list[dict]:
    """session_blocks rows for the session, ordered by block_seq."""
    conn = sqlite3.connect(f"file:{perf_db}?mode=ro", uri=True)
    try:
        rows = conn.execute(
            """
            SELECT block_seq, kind, status, lock_start, prediction, user_read, trade_ids
            FROM session_blocks
            WHERE session_id = ?
            ORDER BY block_seq
            """,
            (f"{session}_NQ",),
        ).fetchall()
    finally:
        conn.close()
    return [
        {
            "block_seq": block_seq,
            "kind": kind,
            "status": status,
            "lock_start": lock_start,
            "prediction": prediction,
            "user_read": user_read,
            "trade_ids": trade_ids,
        }
        for block_seq, kind, status, lock_start, prediction, user_read, trade_ids in rows
    ]


def _trade_block_map(blocks: list[dict]) -> dict[int, int]:
    """trade_num -> min block_seq whose trade_ids JSON list contains it."""
    mapping: dict[int, int] = {}
    for block in blocks:
        try:
            trade_ids = json.loads(block["trade_ids"]) if block["trade_ids"] else []
        except json.JSONDecodeError:
            trade_ids = []
        for trade_num in trade_ids:
            seq = block["block_seq"]
            if trade_num not in mapping or seq < mapping[trade_num]:
                mapping[trade_num] = seq
    return mapping


def _load_trade_extras(perf_db: Path, session: str) -> dict[int, dict]:
    """Extra trade columns (load_trades omits these), keyed by trade_num."""
    conn = sqlite3.connect(f"file:{perf_db}?mode=ro", uri=True)
    try:
        rows = conn.execute(
            """
            SELECT trade_num, mae_usd, mfe_usd, pnl_usd, duration_sec, exit_type
            FROM trades
            WHERE session_id = ?
            """,
            (f"{session}_NQ",),
        ).fetchall()
    finally:
        conn.close()
    return {
        trade_num: {
            "mae_usd": mae_usd,
            "mfe_usd": mfe_usd,
            "pnl_usd": pnl_usd,
            "duration_sec": duration_sec,
            "exit_type": exit_type,
        }
        for trade_num, mae_usd, mfe_usd, pnl_usd, duration_sec, exit_type in rows
    }


def _build_trade_rows(
    session: str,
    trades: list[dict],
    extras: dict[int, dict],
    blocks_by_trade: dict[int, int],
    bars: list[dict],
    side: dict[str, dict],
    block_kinds: dict[int, str],
) -> list[dict]:
    rows: list[dict] = []
    for trade in trades:
        n = trade["trade_num"]
        lid = f"L-{session}-T{n:02d}"
        s = side.get(lid, {})
        seq = blocks_by_trade.get(n)
        time_utc = trade["entry_time"][11:16]
        prediction_ref = str(seq) if seq is not None and block_kinds.get(seq) == "prediction" else "-"
        observation_ref = str(seq) if seq is not None and block_kinds.get(seq) == "observation" else "-"
        extra = extras.get(n, {})
        mae = extra.get("mae_usd")
        mfe = extra.get("mfe_usd")
        pnl = extra.get("pnl_usd")

        if bars:
            a1, _a1late, a2, a3, a4, b1, b2, b3, b4 = measure_trade(trade, bars)
        else:
            # No bars for the date: only the entry-time facets are computable.
            a1 = a1_window(trade["entry_time"][11:16])
            a2 = a3 = a4 = b1 = b2 = b3 = b4 = "?"

        outcome = f"MAE ${_num(mae)} / MFE ${_num(mfe)}; pnl {_num(pnl)}"
        c2 = f"in-trade({mae},{mfe},{extra['duration_sec']},{extra['exit_type']})"

        if mae is None or mfe is None:
            verdict = "UNKNOWN"
        elif mae > mfe:
            verdict = "VIOLATED"
        else:
            verdict = "COMPLIED"

        rows.append(
            {
                "lesson_id": lid,
                "date": session,
                "time_utc": time_utc,
                "window": _window(time_utc),
                "verdict": verdict,
                "block_seq": blocks_by_trade.get(n, "UNLINKED"),
                "prediction_ref": prediction_ref,
                "observation_ref": observation_ref,
                "trade_ref": f"[{n}]",
                "event_desc": (s.get("event_desc") or "").strip() or "-",
                "lesson_text": (s.get("lesson_text") or "").strip() or "-",
                "rule_ids": (s.get("rule_ids") or "").strip() or "-",
                "cluster": (s.get("cluster") or "").strip() or "-",
                "A1": fmt(a1),
                "A2": fmt(a2),
                "A3": fmt(a3),
                "A4": fmt(a4),
                "B1": fmt(b1),
                "B2": fmt(b2),
                "B3": fmt(b3),
                "B4": fmt(b4),
                "C1": "?",
                "C2": c2,
                "C3": "?",
                "C4": "?",
                "outcome": outcome,
                "mae_usd": _num(mae),
                "mfe_usd": _num(mfe),
                "pnl_usd": _num(pnl),
                "exit_type": str(extra.get("exit_type") or "-"),
                "duration_sec": str(extra["duration_sec"]) if extra.get("duration_sec") is not None else "-",
                "recurrence_count": "1",
                "escalation_state": "open",
                "source": f"trades_render#{n}",
                "_kind": "observation",
            }
        )
    return rows


def _build_block_rows(
    session: str, blocks: list[dict], side: dict[str, dict]
) -> list[dict]:
    rows: list[dict] = []
    for block in blocks:
        seq = block["block_seq"]
        lid = f"L-{session}-B{seq:02d}"
        s = side.get(lid, {})
        trade_ids = block["trade_ids"]
        trade_ref = trade_ids if trade_ids not in (None, "", "[]") else "-"

        status = block["status"] or ""
        if "CONFIRMED" in status:
            verdict = "COMPLIED"
        elif "WRONG" in status:
            verdict = "VIOLATED"
        elif "PENDING" in status:
            verdict = "UNKNOWN"
        else:
            verdict = "UNKNOWN"

        raw_ls = str(block["lock_start"] or "")[:5]
        hh, _, mm = raw_ls.partition(":")
        time_utc = raw_ls if (len(hh) == 2 and hh.isdigit() and len(mm) == 2 and mm.isdigit()) else "?"

        rows.append(
            {
                "lesson_id": lid,
                "date": session,
                "time_utc": time_utc,
                "window": _window(time_utc),
                "verdict": verdict,
                "block_seq": seq,
                "prediction_ref": str(seq) if block["kind"] == "prediction" else "-",
                "observation_ref": str(seq) if block["kind"] == "observation" else "-",
                "trade_ref": trade_ref,
                "event_desc": (s.get("event_desc") or "").strip() or "-",
                "lesson_text": (s.get("lesson_text") or "").strip() or "-",
                "rule_ids": (s.get("rule_ids") or "").strip() or "-",
                "cluster": (s.get("cluster") or "").strip() or "-",
                "A1": "?",
                "A2": "?",
                "A3": "?",
                "A4": "?",
                "B1": "?",
                "B2": "?",
                "B3": "?",
                "B4": "?",
                "C1": "?",
                "C2": "?",
                "C3": "?",
                "C4": "?",
                "outcome": f"status {status}",
                "mae_usd": "-",
                "mfe_usd": "-",
                "pnl_usd": "-",
                "exit_type": "-",
                "duration_sec": "-",
                "recurrence_count": "1",
                "escalation_state": "open",
                "source": f"predictions_render#{seq}",
                "_kind": "feedback",
            }
        )
    return rows


def build_rows(
    session: str = "2026-11-26", text_path: Path | str | None = None
) -> list[dict]:
    """Build the 57 instance rows (40 trade rows then 17 block rows) for a session."""
    trades = load_trades(PERF_DB, session)
    extras = _load_trade_extras(PERF_DB, session)
    blocks = _load_blocks(PERF_DB, session)
    bars_by_date = load_bars(REPLAY_DB)
    bars = bars_by_date.get(session, [])

    if text_path is None:
        text_path = V2 / "miniend" / "rules" / f"LESSON-TEXT-{session}.csv"
    side = _load_side(Path(text_path))
    block_kinds = {b["block_seq"]: b["kind"] for b in blocks}
    rows = _build_trade_rows(
        session,
        trades,
        extras,
        _trade_block_map(blocks),
        bars,
        side,
        block_kinds,
    )
    rows.extend(_build_block_rows(session, blocks, side))
    return rows


def write_csv(rows: list[dict], path: Path | str) -> None:
    """Write header + rows as CSV (utf-8, LF line endings, QUOTE_MINIMAL)."""
    path = Path(path)
    if path.parent.exists() is False:
        path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(COLUMNS)
        for row in rows:
            writer.writerow([row[col] for col in COLUMNS])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Write the T4 instance-table CSV for one trading session (read-only)."
    )
    parser.add_argument(
        "--session",
        metavar="DATE",
        default="2026-11-26",
        help="bare date, e.g. 2026-11-26 (session_id = <date>_NQ)",
    )
    parser.add_argument(
        "--out",
        metavar="CSV",
        default=str(V2 / "miniend" / "rules" / "INSTANCE-TABLE-v1.csv"),
        help="output CSV path (default: miniend/rules/INSTANCE-TABLE-v1.csv)",
    )
    parser.add_argument(
        "--text",
        metavar="CSV",
        default=None,
        help="authored lesson side file (default: miniend/rules/LESSON-TEXT-<session>.csv)",
    )
    args = parser.parse_args(argv)

    rows = build_rows(args.session, args.text)
    write_csv(rows, args.out)

    n_trades = sum(1 for r in rows if r["_kind"] == "observation")
    n_blocks = sum(1 for r in rows if r["_kind"] == "feedback")
    print(f"rows={len(rows)} trades={n_trades} blocks={n_blocks}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
