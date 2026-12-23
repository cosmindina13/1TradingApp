#!/usr/bin/env python3
"""Parallel preview: the 2026-11-26 report sections + their T4 lessons side by side.

For each section file in `miniend/trading_sessions/2026-11-26/sections/`, print a
"LESSONS (T4)" block after the section's own content, using the same section name.
This is the evaluation view the owner asked for BEFORE the DB shape is decided:
the lessons as they would sit INSIDE the report's section structure.

Read-only: reads the section .md files + INSTANCE-TABLE-v1.csv + perf.db (ro).
Writes ONE file: `lessons_parallel.md` in the same session folder.
"""
from __future__ import annotations

import argparse
import csv
import sqlite3
import sys
from pathlib import Path

V2 = Path(__file__).resolve().parents[2]
if str(V2) not in sys.path:
    sys.path.insert(0, str(V2))
from _paths import PERF_DB  # noqa: E402

SESSION_DIR = V2 / "miniend" / "trading_sessions" / "2026-11-26"
CSV_PATH = V2 / "miniend" / "rules" / "INSTANCE-TABLE-v1.csv"
OUT_PATH = SESSION_DIR / "lessons_parallel.md"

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


def _load_contract_clocks(perf_db: Path, date: str) -> dict:
    """trade_num -> entry HH:MM and block_seq -> lock HH:MM (for section grouping)."""
    con = sqlite3.connect(f"file:{perf_db}?mode=ro", uri=True)
    try:
        sid = f"{date}_NQ"
        trades = {str(n): (t or "")[11:16] for n, t in
                  con.execute("SELECT trade_num, entry_time FROM trades WHERE session_id=?", (sid,))}
        blocks = {str(seq): (ls or "")[11:16] if len(str(ls or "")) > 10 else str(ls or "")[:5]
                  for seq, ls in con.execute(
                      "SELECT block_seq, lock_start FROM session_blocks WHERE session_id=?", (sid,))}
        return {"trades": trades, "blocks": blocks}
    finally:
        con.close()


def _row_section(row: dict, clocks: dict) -> str:
    ids = row.get("lesson_id", "")
    if ids.startswith(f"L-{row.get('date')}-T"):
        num = ids.split("-T")[-1].lstrip("0") or "0"
        return _section(clocks["trades"].get(num, ""))
    if ids.startswith(f"L-{row.get('date')}-B"):
        seq = ids.split("-B")[-1].lstrip("0") or "0"
        return _section(clocks["blocks"].get(seq, ""))
    return "post-session"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--session-dir", default=str(SESSION_DIR))
    p.add_argument("--csv", default=str(CSV_PATH))
    p.add_argument("--out", default=str(OUT_PATH))
    a = p.parse_args(argv)


    rows = list(csv.DictReader(open(a.csv, encoding="utf-8")))
    clocks = _load_contract_clocks(PERF_DB, "2026-11-26")
    by_section: dict[str, list[dict]] = {s: [] for s in _SECTION_ORDER}
    for r in rows:
        by_section[_row_section(r, clocks)].append(r)

    lines = ["# 2026-11-26 — REPORT + LESSONS parallel view (evaluation only)", ""]
    for fname in sorted(Path(a.session_dir).glob("sections/*.md")):
        section = fname.stem.split("_")[-1]
        text = fname.read_text(encoding="utf-8")
        # keep the section body but drop its trailing newline
        lines.append(f"---")
        lines.append(f"## [{section}] report section: `{fname.name}`")
        lines.append("")
        lines.append(text.rstrip())
        lines.append("")
        group = by_section.get(section) or []
        lines.append(f"### Lessons (T4) for section `{section}` — {len(group)} rows")
        if not group:
            lines.append("NULL — no lessons authored for this section")
        else:
            lines.append("| lesson_id | lesson_text | cluster | trade_ref | rec | esc | verdict |")
            lines.append("|---|---|---|---|---|---|---|")
            for r in group:
                t = (r.get("lesson_text") or "").replace("|", "/").replace("\n", " ").strip()
                lines.append(
                    f"| {r.get('lesson_id','')} | {t[:140]} | {r.get('cluster','')} | "
                    f"{r.get('trade_ref','')} | {r.get('recurrence_count','')} | "
                    f"{r.get('escalation_state','')} | {r.get('verdict','')} |")
        lines.append("")

    out = Path(a.out)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"PARALLEL-VIEW {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
