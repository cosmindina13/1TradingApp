#!/usr/bin/env python3
"""Render the T4 instance table as LESSON SHEETS (prediction-shaped, cross-referenced).

Owner (2026-12-19): a lesson is NOT a trade list. It is a *sheet* like a prediction block:
a few authored text lines (Event, Lesson, Rule, Cluster) + a block of script-filled
measurements (facets A1-C4) + back-links to the report (Related: Prediction #N,
Observation N, Trades #a). The report keeps ONE pointer line per block (`**Lesson:** <id|None>`)
- this file is where the whole story lives.

READ-ONLY: reads INSTANCE-TABLE-v1.csv + perf.db (ro). Writes ONE markdown preview file.
"""
from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import sys
from pathlib import Path

V2 = Path(__file__).resolve().parents[2]
if str(V2) not in sys.path:
    sys.path.insert(0, str(V2))
from _paths import PERF_DB  # noqa: E402

DEFAULT_CSV = V2 / "miniend" / "rules" / "INSTANCE-TABLE-v1.csv"
DEFAULT_OUT = V2 / "miniend" / "trading_sessions" / "2026-11-26" / "lessons_sheets.md"

_SECTION_ORDER = ["7-9am", "9-10am", "10-11am", "11-12am", "12-1pm", "1-2:30pm", "post-session"]


def _section(clock: str) -> str:
    """Map an HH:MM clock to the report's section name (same clamping as assemble)."""
    try:
        hh, mm = clock.split(":")[:2]
        minutes = int(hh) * 60 + int(mm)
    except (ValueError, TypeError):
        return "post-session"
    if minutes < 9 * 60:
        return "7-9am"
    if minutes < 10 * 60:
        return "9-10am"
    if minutes < 11 * 60:
        return "10-11am"
    if minutes < 12 * 60:
        return "11-12am"
    if minutes < 13 * 60:
        return "12-1pm"
    if minutes < 14 * 60 + 30:
        return "1-2:30pm"
    return "post-session"


def _load_contract(perf_db: Path, date: str) -> dict:
    """Per-trade and per-block context: clock, status, linked trade nums."""
    con = sqlite3.connect(f"file:{perf_db}?mode=ro", uri=True)
    try:
        sid = f"{date}_NQ"
        trades = {}
        for n, t, mae, mfe, pnl, ex, dur in con.execute(
                "SELECT trade_num, entry_time, mae_usd, mfe_usd, pnl_usd, exit_type, duration_sec "
                "FROM trades WHERE session_id=?", (sid,)):
            trades[str(n)] = {"time": (t or "")[11:16], "mae": mae or 0.0, "mfe": mfe or 0.0,
                              "pnl": pnl or 0.0, "exit": ex or "-", "dur": dur or 0}
        blocks = {}
        for seq, kind, ls, status, trade_ids in con.execute(
                "SELECT block_seq, kind, lock_start, status, trade_ids FROM session_blocks "
                "WHERE session_id=?", (sid,)):
            try:
                ids = json.loads(trade_ids) if trade_ids else []
            except Exception:
                ids = []
            blocks[str(seq)] = {"kind": (kind or ""), "time": (ls or "")[11:16] if len(str(ls or "")) > 10
                                else str(ls or "")[:5], "status": status or "", "trade_ids": ids}
        return {"trades": trades, "blocks": blocks}
    finally:
        con.close()


def _row_section(row: dict, contract: dict) -> str:
    ids = row.get("lesson_id", "")
    if ids.startswith(f"L-{row.get('date')}-T"):
        num = ids.split("-T")[-1].lstrip("0") or "0"
        return _section(contract["trades"].get(num, {}).get("time", ""))
    if ids.startswith(f"L-{row.get('date')}-B"):
        seq = ids.split("-B")[-1].lstrip("0") or "0"
        return _section(contract["blocks"].get(seq, {}).get("time", ""))
    return "post-session"


def _row_clock(row: dict, contract: dict) -> str:
    ids = row.get("lesson_id", "")
    if "-T" in ids:
        num = ids.split("-T")[-1].lstrip("0") or "0"
        return contract["trades"].get(num, {}).get("time", "?")
    if "-B" in ids:
        seq = ids.split("-B")[-1].lstrip("0") or "0"
        return contract["blocks"].get(seq, {}).get("time", "?")
    return "?"


def _related(row: dict, contract: dict) -> str:
    """Build 'Prediction #N · Observation N · Trades #a' from the row + perf.db clocks."""
    ids = row.get("lesson_id", "")
    refs = []
    seq = None
    if "-B" in ids:
        seq = ids.split("-B")[-1].lstrip("0") or "0"
    elif row.get("block_seq") not in (None, "", "UNLINKED", "-"):
        seq = str(row["block_seq"]).lstrip("0") or "0"
    if seq and seq in contract["blocks"]:
        b = contract["blocks"][seq]
        k = (b.get("kind") or "").lower()
        if k == "prediction":
            refs.append(f"Prediction #{seq}")
        else:
            refs.append(f"Observation {seq}")
        if b.get("trade_ids"):
            refs.append("Trades " + ", ".join(f"#{t}" for t in b["trade_ids"]))
    elif seq:
        refs.append(f"Block #{seq}")
    if "-T" in ids:
        num = ids.split("-T")[-1].lstrip("0") or "0"
        notes = " · ".join(refs)
        if f"#{num}" not in notes:
            refs.append(f"Trades #{num}")
    return " · ".join(refs) if refs else "-"


def _author_fields(row: dict) -> tuple[str, str, str, str]:
    """Event / Lesson / Rule / Cluster for the sheet.

    34-col schema: event_desc + lesson_text are authored in LESSON-TEXT-<session>.csv and
    merged by t4_write.py; rule_ids/cluster come from the same side file ('-' = real gap).
    """
    text = (row.get("lesson_text") or "").strip()
    if "event_desc" in row:
        # 34-col schema: both slots are authored in LESSON-TEXT-<session>.csv.
        event = (row.get("event_desc") or "").strip() or "-"
        lesson = text or "-"
    else:
        # 25-col schema: lesson_text was a measurement copy -> shown as the visible gap.
        is_auto = text.startswith("#") or text.startswith("Block ")
        event = "-" if is_auto else text
        lesson = text if is_auto else "-"
    rule = row.get("rule_ids") if row.get("rule_ids") not in ("", "-", None) else "-"
    cluster = row.get("cluster") if row.get("cluster") not in ("", "-", None) else "-"
    return event, lesson, rule, cluster


def _facets(row: dict) -> list[tuple[str, str]]:
    return [(k, (row.get(k) or "?")) for k in
            ("A1", "A2", "A3", "A4", "B1", "B2", "B3", "B4", "C1", "C2", "C3", "C4")]


def render(csv_path: Path, perf_db: Path, date: str) -> str:
    rows = list(csv.DictReader(csv_path.open(encoding="utf-8")))
    contract = _load_contract(perf_db, date)
    by_section: dict[str, list[dict]] = {s: [] for s in _SECTION_ORDER}
    for r in rows:
        by_section[_row_section(r, contract)].append(r)

    from collections import Counter
    verdicts = Counter(r.get("verdict", "?") for r in rows)

    out = [
        f"# {date} — Lesson sheets (preview, prediction-shaped)",
        "",
        f"Session: {date}_NQ · source: `miniend/rules/INSTANCE-TABLE-v1.csv` ({len(rows)} rows) · "
        "read-only preview · the report points here (`**Lesson:** <id|None>`), nothing is repeated there",
        "",
        "## Summary",
        f"- sheets: {len(rows)} · verdicts: " + " · ".join(f"{k}={v}" for k, v in sorted(verdicts.items())),
        "",
    ]
    for sec in _SECTION_ORDER:
        group = by_section.get(sec) or []
        if not group:
            continue
        out += [f"# {sec}", ""]
        for r in group:
            event, lesson, rule, cluster = _author_fields(r)
            lid = r.get("lesson_id", "")
            out.append(f"### {lid} — {cluster}")
            out.append(f"**Time:** {_row_clock(r, contract)} UTC | **Window:** {sec} | "
                       f"**Verdict:** {r.get('verdict', '?')}")
            out.append(f"**Related:** {_related(r, contract)}")
            out.append(f"**Event:** {event}")
            out.append(f"**Lesson:** {lesson}")
            out.append(f"**Rule:** {rule}")
            out.append(f"**Cluster:** {cluster} · recurrence {r.get('recurrence_count', '1')} · "
                       f"{r.get('escalation_state', 'open')}")
            out.append("")
            out.append("| facet | value | | facet | value |")
            out.append("|---|---|---|---|---|")
            fs = _facets(r)
            for i in range(0, len(fs), 2):
                a = fs[i]
                b = fs[i + 1] if i + 1 < len(fs) else ("", "")
                out.append(f"| {a[0]} | {a[1]} | | {b[0]} | {b[1]} |")
            out.append("")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--csv", default=str(DEFAULT_CSV))
    p.add_argument("--perf-db", default=str(PERF_DB))
    p.add_argument("--date", default="2026-11-26")
    p.add_argument("--out", default=str(DEFAULT_OUT))
    a = p.parse_args(argv)
    text = render(Path(a.csv), Path(a.perf_db), a.date)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(f"LESSONS-SHEETS {out} sheets")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
